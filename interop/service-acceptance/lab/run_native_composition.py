"""Same-job synthetic orchestration, not a verifier of untrusted result files.
No imports from Arm B. Native verdicts preserved; no payment/settlement authority.
"""
import hashlib
import json
from pathlib import Path
import subprocess
import sys

def main():
    if len(sys.argv)!=4:
        raise SystemExit('usage: python run_native_composition.py opa shared-test native-dsse-results.json')
    opa,p,native_path=sys.argv[1],Path(sys.argv[2]),Path(sys.argv[3])
    files={n:(p/n).read_bytes() for n in ('evidence.json','anchors.json','oracle.json')}
    hashes={n:hashlib.sha256(b).hexdigest() for n,b in files.items()}
    e,a,oracle=(json.loads(files[n]) for n in ('evidence.json','anchors.json','oracle.json'))
    native=json.loads(native_path.read_bytes())
    if native['input_sha256']!={n:hashes[n] for n in ('evidence.json','anchors.json')}:
        raise ValueError('native input digest mismatch')
    if native['payment_authority'] is not False or native['settlement_execution'] is not False:
        raise ValueError('unexpected authority')
    ids={f'STD-{i:03d}' for i in range(1,9)}
    case_ids=[c['id'] for c in oracle['cases']]
    if len(case_ids)!=8 or set(case_ids)!=ids or set(e['cases'])!=ids or set(a['cases'])!=ids:
        raise ValueError('unexpected corpus')
    rows={(r['id'],r['phase']):r for r in native['rows']}
    phases={(cid,phase) for cid in ids for phase in e['cases'][cid]}
    if len(native['rows'])!=11 or len(rows)!=11 or set(rows)!=phases:
        raise ValueError('native phase mismatch')
    policy=Path(__file__).with_name('opa_composition.rego')
    subprocess.run([opa,'check','--strict',str(policy)],check=True,timeout=30)
    results=[]
    for case in oracle['cases']:
        cid=case['id']
        def phase_input(phase):
            ev,an=e['cases'][cid][phase],a['cases'][cid][phase]
            return dict(native=rows[cid,phase],policy=ev['policy'],policy_pin=an['policy_pin'],executor=an['executor'],acceptor=an['context']['acceptor'])
        doc=dict(current=phase_input('current'),prior=phase_input('prior') if (cid,'prior') in rows else None)
        raw=json.loads(subprocess.check_output([opa,'eval','--format=json','--stdin-input','--data',str(policy),'data.sac_composition.result'],input=json.dumps(doc),text=True,timeout=30))
        result=raw['result'][0]['expressions'][0]['value']
        match=result['acceptance']==case['expected_acceptance'] and result['continuation']==case['expected_continuation'] and result['payment_authority'] is False and result['settlement_execution'] is False
        if cid in ('STD-005','STD-007','STD-008'):
            match=match and result['prior_acceptance']=='ACCEPTED'
        results.append(dict(id=cid,native_current=doc['current']['native'],native_prior=doc['prior']['native'] if doc['prior'] else None,native_opa=raw,normalized=result,match=match))
    print(json.dumps(dict(scope='Arm A synthetic Go DSSE plus OPA composition candidate; no AMEP or independent replication',input_sha256=hashes,native_results_sha256=hashlib.sha256(native_path.read_bytes()).hexdigest(),policy_sha256=hashlib.sha256(policy.read_bytes()).hexdigest(),opa_version=subprocess.check_output([opa,'version'],text=True,timeout=15),rows=results),indent=2))
    return int(not all(r['match'] for r in results))

if __name__=='__main__':
    raise SystemExit(main())
