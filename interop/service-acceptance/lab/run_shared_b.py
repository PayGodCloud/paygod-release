"""Arm B only, using exported shared synthetic files. No external execution."""
import json
import hashlib
import sys
from pathlib import Path
from verify_portable import load, evaluate
from continuation import assess_continuation
from portable_fixture import digest

def run(evidence, anchors, oracle):
    expected={f'STD-{i:03d}' for i in range(1,9)}
    ids=[c['id'] for c in oracle['cases']]
    if evidence['schema']!='sac-shared-evidence-test-v1' or anchors['schema']!='sac-shared-anchors-test-v1' or oracle['schema']!='research-comparison-v1':
        raise ValueError('schema mismatch')
    if len(ids)!=8 or set(ids)!=expected or set(evidence['cases'])!=expected or set(anchors['cases'])!=expected:
        raise ValueError('case mismatch')
    rows=[]
    for case in oracle['cases']:
        cid=case['id']
        e,a=evidence['cases'][cid],anchors['cases'][cid]
        phases={'prior','current'} if cid in ('STD-005','STD-007','STD-008') else {'current'}
        if set(e)!=phases or set(a)!=phases:
            raise ValueError('phase mismatch')
        current=evaluate(e['current'],a['current'])
        prior=evaluate(e['prior'],a['prior']) if 'prior' in phases else None
        if current['progression']!='ELIGIBLE_FOR_ASSESSMENT':
            continuation='WITHHOLD'
        else:
            # Recompute prior assessment from supplied test inputs, not an
            # independently timestamped historical receipt.
            base=prior if prior is not None else current
            record=dict(assessment={k:v for k,v in base.items() if k!='envelope'},policy_digest=a.get('prior',a['current'])['policy_pin'])
            continuation=assess_continuation(record,digest(record),a['current']['policy_pin'])['continuation']
        normalized='INVALID_EVIDENCE' if current['envelope']=='INVALID' else {'INVALID_CLAIM':'INVALID_EVIDENCE','ARTIFACT_MISMATCH':'CONTEXT_MISMATCH'}.get(current['acceptance'],current['acceptance'])
        match=normalized==case['expected_acceptance'] and continuation==case['expected_continuation']
        match=match and all(r['payment_authority'] is False and r['settlement_execution'] is False for r in (current,prior) if r is not None)
        rows.append(dict(id=cid,native_current=current,native_prior=prior,normalized_acceptance=normalized,continuation=continuation,match=match))
    return dict(arm='B',scope='shared synthetic inputs; no external comparison or consumption proof',rows=rows)

def main(argv):
    if len(argv)!=1:
        raise SystemExit('usage: python run_shared_b.py shared-test')
    p=Path(argv[0])
    result=run(load(p/'evidence.json'),load(p/'anchors.json'),load(p/'oracle.json'))
    result['input_sha256']={name:hashlib.sha256((p/name).read_bytes()).hexdigest() for name in ('evidence.json','anchors.json','oracle.json')}
    print(json.dumps(result,indent=2))
    return int(not all(r['match'] for r in result['rows']))

if __name__=='__main__':
    raise SystemExit(main(sys.argv[1:]))
