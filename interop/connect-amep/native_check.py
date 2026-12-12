"""Synthetic native verification experiment. Not a network API or trust attestation."""
import base64
import copy
import json
from pathlib import Path
import sys
from jsonschema import Draft202012Validator
from adapter import capture, verify_capture, sha, unique

# Fixed test pins from previous observed CI, not from submitted capture.
KEYS_PIN = "10644f2211b7713bdfd8a2d552753bb20034f2ad3b3862f0d9e07cb7cd40f2ca"
CASES = (
    ("positive/valid-preserved-flow.json","6e2720ec7037c49de3a112238dc9d6d4707d4b91044a7381d313ec0189ffbe4b","preserved","-"),
    ("positive/deny-honoured-on-fail-closed-host--no-effect.json","78acbb5bc4e78c06a57772736f50f4845465dc927ad86535bfe754bc6f92edd1","preserved","-"),
    ("must-reject/missing-effect-receipt.json","d986a39d79bd441c271ed0f06bfcde21db118cef69804341641dbe8f5cb11d5f","unresolved","I7"),
    ("must-reject/payment-over-the-per-call-limit-without-approval.json","86fc198dbf24b5fb63de052b41b91dcb63479f48cb24298dc90c9f3f5b290303","violated","I2"),
)
SCHEMA=json.loads(Path(__file__).with_name("capture.schema.json").read_text())
Draft202012Validator.check_schema(SCHEMA)
VALIDATOR=Draft202012Validator(SCHEMA)

def assess(bundle, pin, keys_raw, evaluate, verdict):
    result=dict(capture_integrity="NOT_VERIFIED",native_amep=None,
                native_execution="NOT_RUN",issuer_authenticity="NOT_VERIFIED",
                acceptance="UNKNOWN",payment_authority=False,settlement_execution=False)
    if not VALIDATOR.is_valid(bundle):
        return dict(result,reason="CAPTURE_SCHEMA_INVALID")
    check=verify_capture(bundle,pin)
    result["capture_integrity"]=check["integrity"]
    if check["integrity"]!="MATCHED":
        return dict(result,reason="CAPTURE_NOT_MATCHED")
    if sha(keys_raw)!=KEYS_PIN:
        return dict(result,reason="KEYSET_PIN_MISMATCH")
    vector=json.loads(base64.b64decode(bundle["source_base64"],validate=True),object_pairs_hook=unique)
    keys=json.loads(keys_raw,object_pairs_hook=unique)
    native=verdict(evaluate(vector["packet"],keys,state=copy.deepcopy(vector.get("state"))))
    return dict(result,native_execution="EVALUATED",reason="NATIVE_RESULT_PRESERVED",
                native_amep=dict(outcome=native.outcome,invariant=native.invariant))

def main():
    upstream=Path(sys.argv[1]).resolve()
    sys.path.insert(0,str(upstream/"packages/python/src"))
    from amep_protocol.core import evaluate, verdict
    keys_raw=(upstream/"vectors/keys.json").read_bytes()
    if sha(keys_raw)!=KEYS_PIN:
        raise ValueError("pinned keyset changed")
    rows=[]
    def record(case,bundle,pin,keybytes,expected,reason):
        actual=assess(bundle,pin,keybytes,evaluate,verdict)
        match=(actual["native_amep"]==expected and actual["reason"]==reason
               and actual["acceptance"]=="UNKNOWN"
               and actual["payment_authority"] is False and actual["settlement_execution"] is False)
        rows.append(dict(case=case,recipient_source_pin=pin,**actual,match=match))
    for name,pin,outcome,invariant in CASES:
        raw=(upstream/"vectors"/name).read_bytes()
        if sha(raw)!=pin:
            raise ValueError("source bytes diverged: "+name)
        record(name,capture(raw),pin,keys_raw,dict(outcome=outcome,invariant=invariant),"NATIVE_RESULT_PRESERVED")
    name,pin,_,_=CASES[0]
    bundle=capture((upstream/"vectors"/name).read_bytes())
    record("wrong-recipient-pin",bundle,"0"*64,keys_raw,None,"CAPTURE_NOT_MATCHED")
    record("wrong-keyset",bundle,pin,keys_raw+b" ",None,"KEYSET_PIN_MISMATCH")
    changed=copy.deepcopy(bundle)
    changed["native_verdict"]="preserved"
    record("producer-asserted-verdict",changed,pin,keys_raw,None,"CAPTURE_SCHEMA_INVALID")
    changed=copy.deepcopy(bundle)
    changed["projection"]["effect_ids"]=["substituted"]
    record("projection-substitution",changed,pin,keys_raw,None,"CAPTURE_NOT_MATCHED")
    print(json.dumps(dict(scope="same-process pinned synthetic native evaluation; not production authenticity or commercial acceptance",keyset_sha256=sha(keys_raw),rows=rows),indent=2))
    return int(not all(r["match"] for r in rows))

if __name__=="__main__":
    raise SystemExit(main())
