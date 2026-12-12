"""Public deterministic TEST keys only. Never use for real identities or payments."""
import base64
import hashlib
import json
import sys
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from sac import encode
from typed_claim import TYPE, pae

def digest(x):
    return hashlib.sha256(encode(x)).hexdigest()

def b64(x):
    return base64.b64encode(x).decode('ascii')

def generate():
    root, buyer, transport=(Ed25519PrivateKey.from_private_bytes(bytes([i])*32) for i in (1,2,3))
    files={'agreement':b'agreement A','receipt':b'execution t1','output':b'delivery t1'}
    context=dict(schema='sac-lab-v1',agreement_revision='A',transaction='t1',acceptor='buyer',**{k+'_digest':hashlib.sha256(v).hexdigest() for k,v in files.items()})
    grant=dict(public=buyer.public_key().public_bytes_raw().hex(),acceptor='buyer',agreement_digest=context['agreement_digest'],transaction='t1',valid_from=10,valid_until=30,revoked_at=None)
    body=dict(schema='sac-grants-v1',as_of=12,expires=25,grants={'buyer-key':grant})
    snapshot=dict(body=body,signature=root.sign(encode(body)).hex())
    body=dict(context,kid='buyer-key',outcome='ACCEPTED')
    payload=encode(dict(body=body,signature=buyer.sign(encode(body)).hex()))
    envelope=dict(payloadType=TYPE,payload=b64(payload),signatures=[dict(sig=b64(transport.sign(pae(TYPE,payload))))])
    policy=dict(schema='sac-role-policy-v1',require_distinct_actor=True)
    evidence=dict(schema='sac-portable-test-v1',artifacts={k:b64(v) for k,v in files.items()},snapshot=snapshot,envelope=envelope,policy=policy)
    anchors=dict(schema='sac-recipient-test-v1',context=context,root=root.public_key().public_bytes_raw().hex(),transport=transport.public_key().public_bytes_raw().hex(),snapshot_pin=digest(snapshot),policy_pin=digest(policy),now=15,executor='seller')
    return evidence,anchors

if __name__=='__main__':
    if len(sys.argv)!=2 or sys.argv[1] not in ('evidence','anchors'):
        raise SystemExit('usage: python portable_fixture.py evidence|anchors')
    evidence,anchors=generate()
    sys.stdout.buffer.write(encode(evidence if sys.argv[1]=='evidence' else anchors)+b'\n')
