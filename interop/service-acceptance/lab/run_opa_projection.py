"""Native OPA policy subtest. No imports from PayGod verifier or its verdicts.
Fixed expectations below are for policy projection, not full Arm A outcomes.
"""
import hashlib
import json
from pathlib import Path
import subprocess
import sys

FIELDS=('claim_present','type_matches','output_matches','role_satisfied','grant_active','policy_changed')
EXPECTED={
    'STD-001':(True,True,True,True,True,False),
    'STD-002':(True,False,True,True,True,False),
    'STD-003':(True,True,True,True,True,False),
    'STD-004':(True,True,False,True,True,False),
    'STD-005':(True,True,True,True,True,True),
    'STD-006':(False,False,True,True,True,False),
    'STD-007':(True,True,True,True,False,False),
    'STD-008':(True,True,True,True,True,False),
}

def main():
    if len(sys.argv)!=3:
        raise SystemExit('usage: python run_opa_projection.py /path/to/opa shared-test')
    opa,p=sys.argv[1],Path(sys.argv[2])
    inputs={name:(p/name).read_bytes() for name in ('evidence.json','anchors.json','oracle.json')}
    evidence,anchors,oracle=(json.loads(inputs[n]) for n in ('evidence.json','anchors.json','oracle.json'))
    ids=[c['id'] for c in oracle['cases']]
    if len(ids)!=8 or set(ids)!=set(EXPECTED) or set(evidence['cases'])!=set(EXPECTED) or set(anchors['cases'])!=set(EXPECTED):
        raise ValueError('unexpected corpus')
    policy=Path(__file__).with_name('opa_projection.rego')
    subprocess.run([opa,'check','--strict',str(policy)],check=True,timeout=30)
    version=subprocess.check_output([opa,'version'],text=True,timeout=15)
    rows=[]
    for cid in ids:
        e,a=evidence['cases'][cid],anchors['cases'][cid]
        doc=dict(current=dict(evidence=e['current'],anchors=a['current']),prior=dict(evidence=e['prior'],anchors=a['prior']) if 'prior' in e else None)
        native=json.loads(subprocess.check_output([opa,'eval','--format=json','--stdin-input','--data',str(policy),'data.sac_projection.result'],input=json.dumps(doc),text=True,timeout=30))
        result=native['result'][0]['expressions'][0]['value']
        match=all(result[k] is v for k,v in zip(FIELDS,EXPECTED[cid]))
        match=match and result['signature_verification']=='NOT_EVALUATED' and result['trust_pin_verification']=='NOT_EVALUATED' and result['payment_authority'] is False and result['settlement_execution'] is False
        rows.append(dict(id=cid,expected=dict(zip(FIELDS,EXPECTED[cid])),native=native,projection_match=match,full_comparison='NOT_RUN'))
    print(json.dumps(dict(scope='native OPA policy subtest only; not Arm A end-to-end',version=version,input_sha256={k:hashlib.sha256(v).hexdigest() for k,v in inputs.items()},policy_sha256=hashlib.sha256(policy.read_bytes()).hexdigest(),rows=rows),indent=2))
    return int(not all(r['projection_match'] for r in rows))

if __name__=='__main__':
    raise SystemExit(main())
