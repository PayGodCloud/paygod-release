"""Separate scope experiment: recipient pins must arrive independently of submitted evidence.
Public test keys only. Exact fixture pins are not a production delegation or replay mechanism.
"""
import json
from pathlib import Path
import sys
from amep_join import fixture, expected_link, join, key, sha
from sac import encode

def pins(a, link_body, bridge_key):
    return dict(anchors_sha256=sha(encode(a)),link_body_sha256=sha(encode(link_body)),
                bridge_public_sha256=sha(bridge_key.public_bytes_raw()))

def scoped_join(packet, keys, state, e, a, link, bridge_key, recipient_pins, canon, evaluate, verdict):
    # Recipient pins are configured separately, not taken from the bundle.
    native=join(packet,keys,state,e,a,link,bridge_key,canon,evaluate,verdict)
    match=pins(a,link['body'],bridge_key)==recipient_pins
    return dict(native_join=native,recipient_scope_matches=match,
                progression=native['progression'] if match else 'WITHHOLD',
                reason=native['reason'] if match else 'RECIPIENT_SCOPE_MISMATCH',
                payment_authority=False,settlement_execution=False)

def main():
    if len(sys.argv)!=2:
        raise SystemExit('usage: python amep_recipient_scope.py upstream-amep')
    upstream=Path(sys.argv[1]).resolve()
    sys.path.insert(0,str(upstream/'packages/python/src'))
    from amep_protocol.core import canon, evaluate, verdict
    vector=json.loads((upstream/'vectors/positive/valid-preserved-flow.json').read_bytes())
    packet=vector['packet']
    keys=json.loads((upstream/'vectors/keys.json').read_bytes())
    effect=packet['effects'][0]
    receipt=canon(effect)
    bridge=key(5)
    def signed(a):
        body=expected_link(canon(packet),canon(keys),effect,a['context'])
        return dict(body=body,signature=bridge.sign(encode(body)).hex())
    e0,a0=fixture(receipt)
    l0=signed(a0)
    # This reference is constructed from the original fixture before mutations.
    # It simulates recipient provisioning, not independently sourced trust.
    original=pins(a0,l0['body'],bridge.public_key())
    e1,a1=fixture(receipt,output=b'other delivered file')
    l1=signed(a1)
    e2,a2=fixture(receipt,agreement=b'other agreement B',revision='B')
    l2=signed(a2)
    variants=[
        ('SCOPE-001',e0,a0,l0,original,'ELIGIBLE_FOR_ASSESSMENT'),
        ('SCOPE-002',e1,a1,l1,original,'WITHHOLD'),
        ('SCOPE-003',e2,a2,l2,original,'WITHHOLD'),
        # Control: if the recipient independently authorizes the new scope,
        # it is not rejected by this scope check. Same effect may be reused;
        # a durable consumption check is absent.
        ('SCOPE-004',e2,a2,l2,pins(a2,l2['body'],bridge.public_key()),'ELIGIBLE_FOR_ASSESSMENT'),
    ]
    rows=[]
    for cid,e,a,link,recipient,want in variants:
        r=scoped_join(packet,keys,vector.get('state'),e,a,link,bridge.public_key(),recipient,canon,evaluate,verdict)
        match=r['native_join']['progression']=='ELIGIBLE_FOR_ASSESSMENT' and r['progression']==want and r['payment_authority'] is False and r['settlement_execution'] is False
        rows.append(dict(id=cid,recipient_pins=recipient,**r,match=match))
    print(json.dumps(dict(scope='exact synthetic recipient scope; original join accepts all re-signed internally consistent inputs; no proof of independent trust or consumption',rows=rows),indent=2))
    return int(not all(r['match'] for r in rows))

if __name__=='__main__':
    raise SystemExit(main())
