"""Partial Arm B execution; native verdicts retained, no Arm A claims."""
import hashlib
import json
from pathlib import Path
import test_adversarial
from sac import encode
from role_policy import assess_roles
from continuation import assess_continuation

def digest(x):
    return hashlib.sha256(encode(x)).hexdigest()

def run(case):
    if case == 'STD-002':
        return dict(status='UNSUPPORTED',reason='No authenticated envelope payload type implemented')
    f=test_adversarial.Adversarial()
    f.setUp()
    p=dict(schema='sac-role-policy-v1',require_distinct_actor=False)
    if case=='STD-007':
        f.grant['revoked_at']=14
    s=f.snapshot()
    claims=[] if case=='STD-006' else [f.claim(f.executor if case=='STD-003' else f.buyer)]
    files=dict(f.files)
    if case=='STD-004':
        files['output']=b'substituted'
    a=assess_roles(claims,f.ctx,s,f.root.public_key(),digest(s),files,15,p,digest(p),'buyer')
    previous=dict(assessment=a,policy_digest=digest(p))
    current=digest(dict(p,require_distinct_actor=True)) if case=='STD-005' else digest(p)
    c=assess_continuation(previous,digest(previous),current)
    normalized={'INVALID_CLAIM':'INVALID_EVIDENCE','ARTIFACT_MISMATCH':'CONTEXT_MISMATCH'}.get(a['acceptance'],a['acceptance'])
    return dict(status='EXECUTED',native=a,continuation=c,normalized_acceptance=normalized)

def main():
    oracle=json.loads((Path(__file__).resolve().parent.parent/'comparison-oracle.json').read_text())
    rows=[]
    for case in oracle['cases']:
        r=run(case['id'])
        r['id']=case['id']
        if r['status']=='EXECUTED':
            r['match']=r['normalized_acceptance']==case['expected_acceptance'] and r['continuation']['continuation']==case['expected_continuation']
        rows.append(r)
    print(json.dumps(dict(arm='B',scope='synthetic partial execution; not cross-arm comparison',rows=rows),indent=2))
    return int(any(r.get('match') is False for r in rows))

if __name__=='__main__':
    raise SystemExit(main())
