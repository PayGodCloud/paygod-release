"""Negative boundary experiment only; a packet digest is NOT an effect receipt.
All SAC keys and commercial assertions are synthetic. No positive interoperability claim.
"""
import base64
import hashlib
import json
from pathlib import Path
import sys
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from portable_fixture import generate, b64
from sac import encode
from typed_claim import TYPE, pae
from verify_portable import evaluate as evaluate_sac

CASES = (
    ('positive/deny-honoured-on-fail-closed-host--no-effect.json','preserved','-','NO_EFFECT_RECEIPT'),
    ('must-reject/missing-effect-receipt.json','unresolved','I7','UPSTREAM_UNRESOLVED'),
    ('must-reject/payment-over-the-per-call-limit-without-approval.json','violated','I2','UPSTREAM_VIOLATED'),
)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def synthetic_acceptance(packet_bytes):
    e,a=generate()
    # Deliberately place an AMEP packet in the SAC receipt slot. A signed
    # claim about these bytes does not establish that they are a receipt.
    e['artifacts']['receipt']=b64(packet_bytes)
    a['context']['receipt_digest']=sha(packet_bytes)
    buyer=Ed25519PrivateKey.from_private_bytes(bytes([2])*32)
    transport=Ed25519PrivateKey.from_private_bytes(bytes([3])*32)
    body=dict(a['context'],kid='buyer-key',outcome='ACCEPTED')
    payload=encode(dict(body=body,signature=buyer.sign(encode(body)).hex()))
    e['envelope']=dict(payloadType=TYPE,payload=b64(payload),signatures=[dict(sig=b64(transport.sign(pae(TYPE,payload))))])
    return evaluate_sac(e,a),a['context']['receipt_digest']

def main():
    if len(sys.argv)!=2:
        raise SystemExit('usage: python amep_boundary.py /path/to/pinned/amep')
    upstream=Path(sys.argv[1]).resolve()
    sys.path.insert(0,str(upstream/'packages/python/src'))
    from amep_protocol.core import evaluate, verdict
    keys_raw=(upstream/'vectors/keys.json').read_bytes()
    keys=json.loads(keys_raw)
    rows=[]
    for name,want_out,want_inv,want_reason in CASES:
        raw=(upstream/'vectors'/name).read_bytes()
        vector=json.loads(raw)
        packet=vector['packet']
        native=verdict(evaluate(packet,keys,state=vector.get('state')))
        packet_bytes=encode(packet)
        sac,receipt_digest=synthetic_acceptance(packet_bytes)
        # This guard is intentionally scoped to the selected negative cases.
        # A preserved result with effects would still need an independently
        # established binding to a specific effect and delivered artifact.
        if native.outcome=='violated':
            reason='UPSTREAM_VIOLATED'
        elif native.outcome=='unresolved':
            reason='UPSTREAM_UNRESOLVED'
        elif native.outcome=='preserved' and not packet.get('effects'):
            reason='NO_EFFECT_RECEIPT'
        else:
            reason='UNPROVEN_EFFECT_BINDING'
        match=(native.outcome,native.invariant,reason)==(want_out,want_inv,want_reason)
        match=match and vector['expect']['outcome']==want_out and vector['expect']['invariant']==want_inv
        match=match and sac['acceptance']=='ACCEPTED' and sac['progression']=='ELIGIBLE_FOR_ASSESSMENT' and sac['payment_authority'] is False and sac['settlement_execution'] is False
        rows.append(dict(vector=name,vector_sha256=sha(raw),synthetic_packet_encoding_sha256=sha(packet_bytes),receipt_slot_digest=receipt_digest,native_amep=dict(outcome=native.outcome,invariant=native.invariant),supplied_effect_count=len(packet.get('effects',[])),native_sac=sac,composition=dict(progression='WITHHOLD',reason=reason,payment_authority=False,settlement_execution=False),match=match))
    print(json.dumps(dict(scope='negative boundary experiment; no valid AMEP effect-to-SAC binding established',keyset_file_sha256=sha(keys_raw),rows=rows),indent=2))
    return int(not all(r['match'] for r in rows))

if __name__=='__main__':
    raise SystemExit(main())
