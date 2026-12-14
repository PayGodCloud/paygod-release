"""Synthetic join experiment, not proof of real delivery or a native AMEP commercial predicate.
All keys are public test keys. Trust in the bridge signer is an explicit recipient assumption.
"""
import base64
import hashlib
import json
from pathlib import Path
import sys
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from portable_fixture import generate, b64, digest
from sac import encode
from typed_claim import TYPE, pae
from verify_portable import evaluate as evaluate_sac

def sha(b):
    return hashlib.sha256(b).hexdigest()

def key(i):
    return Ed25519PrivateKey.from_private_bytes(bytes([i])*32)

def fixture(receipt, output=b'synthetic delivered file', agreement=b'synthetic software agreement A', revision='A'):
    e,a=generate()
    files=dict(receipt=receipt,output=output,agreement=agreement)
    e['artifacts']={k:b64(v) for k,v in files.items()}
    a['context'].update(agreement_revision=revision,**{k+'_digest':sha(v) for k,v in files.items()})
    s=e['snapshot']['body']
    s['grants']['buyer-key']['agreement_digest']=a['context']['agreement_digest']
    e['snapshot']['signature']=key(1).sign(encode(s)).hex()
    a['snapshot_pin']=digest(e['snapshot'])
    body=dict(a['context'],kid='buyer-key',outcome='ACCEPTED')
    payload=encode(dict(body=body,signature=key(2).sign(encode(body)).hex()))
    e['envelope']=dict(payloadType=TYPE,payload=b64(payload),signatures=[dict(sig=b64(key(3).sign(pae(TYPE,payload))))])
    return e,a

def expected_link(packet_bytes, keyset_bytes, effect, ctx):
    return dict(schema='synthetic-effect-delivery-link-v1',packet_sha256=sha(packet_bytes),
                keyset_sha256=sha(keyset_bytes),effect_id=effect['id'],invocation_id=effect['invocation'],
                **{k:ctx[k] for k in ('transaction','agreement_revision','agreement_digest','receipt_digest','output_digest','acceptor')})

def join(packet, keys, state, e, a, link, link_key, canon, evaluate, verdict):
    native=verdict(evaluate(packet,keys,state=state))
    sac=evaluate_sac(e,a)
    result=dict(native_amep=dict(outcome=native.outcome,invariant=native.invariant),native_sac=sac,
                progression='WITHHOLD',reason='UNPROVEN_BINDING',payment_authority=False,settlement_execution=False)
    effects=packet.get('effects',[])
    if native.outcome!='preserved' or len(effects)!=1 or sac['progression']!='ELIGIBLE_FOR_ASSESSMENT':
        return result
    effect=effects[0]
    if effect.get('invocation') not in [i['id'] for i in packet.get('invocations',[])]:
        return result
    ctx=a['context']
    if sha(canon(effect))!=ctx['receipt_digest']:
        result['reason']='EFFECT_DIGEST_MISMATCH'
        return result
    try:
        link_key.verify(bytes.fromhex(link['signature']),encode(link['body']))
        if link['body']!=expected_link(canon(packet),canon(keys),effect,ctx):
            result['reason']='LINK_CONTEXT_MISMATCH'
            return result
    except (InvalidSignature,ValueError,KeyError,TypeError):
        result['reason']='INVALID_LINK_SIGNATURE'
        return result
    result.update(progression='ELIGIBLE_FOR_ASSESSMENT',reason='SYNTHETIC_BOUND_EFFECT')
    return result

def main():
    if len(sys.argv)!=2:
        raise SystemExit('usage: python amep_join.py upstream-amep')
    upstream=Path(sys.argv[1]).resolve()
    sys.path.insert(0,str(upstream/'packages/python/src'))
    from amep_protocol.core import canon, evaluate, verdict
    raw=(upstream/'vectors/positive/valid-preserved-flow.json').read_bytes()
    vector=json.loads(raw)
    packet=vector['packet']
    keys=json.loads((upstream/'vectors/keys.json').read_bytes())
    effect=packet['effects'][0]
    receipt=canon(effect)
    e,a=fixture(receipt)
    body=expected_link(canon(packet),canon(keys),effect,a['context'])
    link=dict(body=body,signature=key(5).sign(encode(body)).hex())
    variants=[
        ('JOIN-001',e,a,link,key(5).public_key(),'ELIGIBLE_FOR_ASSESSMENT','SYNTHETIC_BOUND_EFFECT'),
        ('JOIN-002',*fixture(canon(packet)),link,key(5).public_key(),'WITHHOLD','EFFECT_DIGEST_MISMATCH'),
        ('JOIN-003',*fixture(receipt,output=b'substituted delivery'),link,key(5).public_key(),'WITHHOLD','LINK_CONTEXT_MISMATCH'),
        ('JOIN-004',*fixture(receipt,agreement=b'synthetic software agreement B',revision='B'),link,key(5).public_key(),'WITHHOLD','LINK_CONTEXT_MISMATCH'),
        ('JOIN-005',e,a,link,key(6).public_key(),'WITHHOLD','INVALID_LINK_SIGNATURE'),
    ]
    rows=[]
    for cid,ev,an,ln,trust,want,reason in variants:
        r=join(packet,keys,vector.get('state'),ev,an,ln,trust,canon,evaluate,verdict)
        match=r['native_amep']['outcome']=='preserved' and r['native_sac']['acceptance']=='ACCEPTED' and r['native_sac']['progression']=='ELIGIBLE_FOR_ASSESSMENT' and (r['progression'],r['reason'])==(want,reason) and r['payment_authority'] is False and r['settlement_execution'] is False
        rows.append(dict(id=cid,**r,match=match))
    print(json.dumps(dict(scope='synthetic signed linkage with recipient-trusted bridge key; no actual delivery proof',vector_sha256=sha(raw),packet_canonical_sha256=sha(canon(packet)),effect_canonical_sha256=sha(receipt),keyset_canonical_sha256=sha(canon(keys)),rows=rows),indent=2))
    return int(not all(r['match'] for r in rows))

if __name__=='__main__':
    raise SystemExit(main())
