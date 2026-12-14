"""Synthetic comparison inputs only; all private keys here are PUBLIC test keys.
No external verifier results. Keep evidence and recipient anchors separate.
"""
import base64
import copy
import sys
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from portable_fixture import generate, digest, b64
from sac import encode
from typed_claim import pae

def vectors():
    evidence, anchors = {}, {}
    def add(case, phase, e, a):
        evidence.setdefault(case,{})[phase]=copy.deepcopy(e)
        anchors.setdefault(case,{})[phase]=copy.deepcopy(a)
    for i in range(1,9):
        case=f'STD-{i:03d}'
        e,a=generate()
        if i==2:
            typ='https://example.invalid/sac-lab/other/v1'
            body=base64.b64decode(e['envelope']['payload'],validate=True)
            key=Ed25519PrivateKey.from_private_bytes(bytes([3])*32)
            e['envelope']['payloadType']=typ
            e['envelope']['signatures']=[dict(sig=b64(key.sign(pae(typ,body))))]
        elif i==3:
            body=base64.b64decode(e['envelope']['payload'],validate=True)
            key=Ed25519PrivateKey.from_private_bytes(bytes([4])*32)
            e['envelope']['signatures']=[dict(sig=b64(key.sign(pae(e['envelope']['payloadType'],body))))]
        elif i==4:
            e['artifacts']['output']=b64(b'substituted delivery')
        elif i==5:
            old=copy.deepcopy(e)
            old['policy']['require_distinct_actor']=False
            old_a=dict(a,policy_pin=digest(old['policy']))
            add(case,'prior',old,old_a)
            a['now']=21
        elif i==6:
            # Explicit absence, not a malformed envelope. Adapter must handle separately.
            e['envelope']=None
        elif i==7:
            add(case,'prior',e,a)
            body=copy.deepcopy(e['snapshot']['body'])
            body.update(as_of=20,expires=28)
            body['grants']['buyer-key']['revoked_at']=19
            root=Ed25519PrivateKey.from_private_bytes(bytes([1])*32)
            e['snapshot']=dict(body=body,signature=root.sign(encode(body)).hex())
            a.update(now=21,snapshot_pin=digest(e['snapshot']))
        elif i==8:
            add(case,'prior',e,a)
            a['now']=21
        add(case,'current',e,a)
    return (dict(schema='sac-shared-evidence-test-v1',cases=evidence),dict(schema='sac-shared-anchors-test-v1',cases=anchors))

if __name__=='__main__':
    if len(sys.argv)!=2 or sys.argv[1] not in ('evidence','anchors'):
        raise SystemExit('usage: python shared_vectors.py evidence|anchors')
    e,a=vectors()
    sys.stdout.buffer.write(encode(e if sys.argv[1]=='evidence' else a)+b'\n')
