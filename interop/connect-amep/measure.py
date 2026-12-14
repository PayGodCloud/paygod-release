"""Paired microbenchmark, not hosted latency, production throughput or independent replication."""
import copy
import json
from pathlib import Path
import platform
import statistics
import subprocess
import sys
import time
from adapter import capture, sha
from native_check import assess, CASES, KEYS_PIN

N=30
POLICY=Path(__file__).with_name("obligation_policy.rego")

def canonical(x):
    return json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=True).encode()

def stats(values):
    ordered=sorted(values)
    return dict(samples=len(values),median_ms=round(statistics.median(values),6),
                p95_ms=round(ordered[(95*len(values)+99)//100-1],6))

def timed(fn):
    start=time.perf_counter_ns()
    result=fn()
    return result,(time.perf_counter_ns()-start)/1e6

def main():
    upstream=Path(sys.argv[1]).resolve()
    opa=str(Path(sys.argv[2]).resolve())
    sys.path.insert(0,str(upstream/"packages/python/src"))
    from amep_protocol.core import evaluate, verdict
    keys_raw=(upstream/"vectors/keys.json").read_bytes()
    assert sha(keys_raw)==KEYS_PIN
    subprocess.run([opa,"check","--strict",str(POLICY)],check=True)
    def policy(facts):
        raw=subprocess.check_output([opa,"eval","--format=json","--stdin-input","--data",str(POLICY),"data.obligation_research.result"],input=canonical(facts))
        return json.loads(raw)["result"][0]["expressions"][0]["value"]
    rows=[]
    for name,pin,outcome,invariant in CASES:
        raw=(upstream/"vectors"/name).read_bytes()
        assert sha(raw)==pin
        expected=dict(outcome=outcome,invariant=invariant)
        # Baseline includes parsing source and keyset bytes, and fresh copied state.
        def direct():
            vector=json.loads(raw)
            v=verdict(evaluate(vector["packet"],json.loads(keys_raw),state=copy.deepcopy(vector.get("state"))))
            return dict(outcome=v.outcome,invariant=v.invariant)
        def wrapped():
            return assess(capture(raw),pin,keys_raw,evaluate,verdict)
        for _ in range(3):
            assert direct()==expected and wrapped()["native_amep"]==expected
        dts,wts=[],[]
        for i in range(N):
            # Alternate order to reduce systematic warm-cache bias.
            if i%2:
                w,wt=timed(wrapped); d,dt=timed(direct)
            else:
                d,dt=timed(direct); w,wt=timed(wrapped)
            assert d==expected and w["native_amep"]==expected
            dts.append(dt);wts.append(wt)
        p,pt=timed(lambda:policy(w))
        reason={"preserved":"NATIVE_PRESERVED_ACCEPTANCE_UNKNOWN","unresolved":"NATIVE_UNRESOLVED","violated":"NATIVE_VIOLATED"}[outcome]
        assert p==dict(reason=reason,progression="WITHHOLD",payment_authority=False,settlement_execution=False)
        rows.append(dict(case=name,source_sha256=pin,source_bytes=len(raw),capture_json_bytes=len(canonical(capture(raw))),
            native=stats(dts),captured=stats(wts),paired_median_overhead_ms=round(statistics.median([b-a for a,b in zip(dts,wts)]),6),
            native_verdict=expected,policy=p,opa_single_cli_ms=round(pt,6)))
    negative=[]
    raw=(upstream/"vectors"/CASES[0][0]).read_bytes()
    for label,facts,reason in [
        ("wrong-pin",assess(capture(raw),"0"*64,keys_raw,evaluate,verdict),"CAPTURE_NOT_MATCHED"),
        ("wrong-keyset",assess(capture(raw),CASES[0][1],keys_raw+b" ",evaluate,verdict),"NATIVE_NOT_EVALUATED"),
        ("absent-facts",{},"CAPTURE_NOT_MATCHED"),
    ]:
        # Missing input fields are undefined in Rego; an explicit default catches them.
        p=policy(facts)
        assert p==dict(reason=reason,progression="WITHHOLD",payment_authority=False,settlement_execution=False)
        negative.append(dict(case=label,policy=p))
    print(json.dumps(dict(scope="four pinned synthetic vectors, paired local Python microbenchmark; OPA CLI separately sampled; no network or production throughput measurement",python=sys.version,platform=platform.platform(),opa_version=subprocess.check_output([opa,"version"],text=True),policy_sha256=sha(POLICY.read_bytes()),keyset_sha256=KEYS_PIN,rows=rows,negative=negative),indent=2))
    return 0

if __name__=="__main__":
    raise SystemExit(main())
