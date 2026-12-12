"""Offline research CLI. Exit 0: eligible for assessment, 1: withheld, 2: invalid input.
Recipient must independently establish trust in anchors. No payment or settlement.
"""
import base64
import json
import sys
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
from typed_claim import assess_envelope
from role_policy import assess_roles

MAX_FILE=1024*1024
CONTEXT_FIELDS={'schema','agreement_revision','transaction','acceptor','agreement_digest','receipt_digest','output_digest'}

def unique(pairs):
    out={}
    for k,v in pairs:
        if k in out:
            raise ValueError('duplicate JSON key')
        out[k]=v
    return out

def invalid_constant(value):
    raise ValueError('nonfinite JSON constant')

def load(path):
    with open(path,'rb') as f:
        data=f.read(MAX_FILE+1)
    if len(data)>MAX_FILE:
        raise ValueError('file too large')
    return json.loads(data.decode('utf-8'),object_pairs_hook=unique,parse_constant=invalid_constant)

def hex64(s):
    return type(s) is str and len(s)==64 and all(c in '0123456789abcdef' for c in s)

def fields(obj, expected):
    if type(obj) is not dict or set(obj)!=expected:
        raise ValueError('invalid object fields')

def evaluate(e,a):
    fields(e,{'schema','artifacts','snapshot','envelope','policy'})
    fields(a,{'schema','context','root','transport','snapshot_pin','policy_pin','now','executor'})
    if e['schema']!='sac-portable-test-v1' or a['schema']!='sac-recipient-test-v1':
        raise ValueError('unsupported schema')
    fields(a['context'],CONTEXT_FIELDS)
    ctx=a['context']
    if ctx['schema']!='sac-lab-v1' or any(type(v) is not str or not v for v in ctx.values()):
        raise ValueError('invalid context')
    if not all(hex64(ctx[k]) for k in ('agreement_digest','receipt_digest','output_digest')):
        raise ValueError('invalid context digest')
    if not all(hex64(a[k]) for k in ('root','transport','snapshot_pin','policy_pin')):
        raise ValueError('invalid anchor')
    if type(a['now']) is not int or a['now']<0 or type(a['executor']) is not str or not a['executor']:
        raise ValueError('invalid time or executor')
    fields(e['artifacts'],{'agreement','receipt','output'})
    if any(type(v) is not str for v in e['artifacts'].values()):
        raise ValueError('invalid artifact encoding')
    files={k:base64.b64decode(v,validate=True) for k,v in e['artifacts'].items()}
    if e['envelope'] is None:
        # Explicit absence in supplied inputs, not proof of global nonexistence.
        result=assess_roles([],ctx,e['snapshot'],Ed25519PublicKey.from_public_bytes(bytes.fromhex(a['root'])),a['snapshot_pin'],files,a['now'],e['policy'],a['policy_pin'],a['executor'])
        return dict(envelope='ABSENT',**result)
    return assess_envelope(e['envelope'],Ed25519PublicKey.from_public_bytes(bytes.fromhex(a['transport'])),ctx,e['snapshot'],Ed25519PublicKey.from_public_bytes(bytes.fromhex(a['root'])),a['snapshot_pin'],files,a['now'],e['policy'],a['policy_pin'],a['executor'])

def main(argv):
    try:
        if len(argv)!=2:
            raise ValueError('expected evidence.json anchors.json')
        result=evaluate(load(argv[0]),load(argv[1]))
    except (OSError,ValueError,TypeError,KeyError,AttributeError,RecursionError,OverflowError):
        print(json.dumps(dict(status='INVALID_INPUT',progression='WITHHOLD',payment_authority=False,settlement_execution=False)))
        return 2
    print(json.dumps(result,sort_keys=True))
    return 0 if result['progression']=='ELIGIBLE_FOR_ASSESSMENT' else 1

if __name__=='__main__':
    raise SystemExit(main(sys.argv[1:]))
