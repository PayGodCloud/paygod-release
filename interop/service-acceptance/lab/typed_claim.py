"""Research-only single-signature DSSE subset; recipient supplies trusted key.
Inner SAC signature and authority checks remain mandatory. No payment authority.
"""
import base64
import json
from cryptography.exceptions import InvalidSignature
from sac import encode
from role_policy import assess_roles

TYPE='https://example.invalid/sac-lab/signed-claim/v1'
MAX_PAYLOAD=65536

def pae(t, body):
    t=t.encode('utf-8')
    return b'DSSEv1 '+str(len(t)).encode('ascii')+b' '+t+b' '+str(len(body)).encode('ascii')+b' '+body

def assess_envelope(envelope, transport_key, context, snapshot, root, snapshot_pin, artifacts, now, policy, policy_pin, executor):
    invalid=dict(envelope='INVALID',acceptance='UNKNOWN',role_policy='NOT_EVALUATED',progression='WITHHOLD',payment_authority=False,settlement_execution=False)
    try:
        if type(envelope) is not dict or set(envelope)!={'payloadType','payload','signatures'} or envelope['payloadType']!=TYPE:
            return invalid
        signatures=envelope['signatures']
        if type(signatures) is not list or len(signatures)!=1 or type(signatures[0]) is not dict or set(signatures[0])!={'sig'}:
            return invalid
        if type(envelope['payload']) is not str or len(envelope['payload'])>4*((MAX_PAYLOAD+2)//3):
            return invalid
        sig=signatures[0]['sig']
        if type(sig) is not str or len(sig)!=88:
            return invalid
        body=base64.b64decode(envelope['payload'],validate=True)
        if len(body)>MAX_PAYLOAD:
            return invalid
        transport_key.verify(base64.b64decode(sig,validate=True),pae(TYPE,body))
        claim=json.loads(body)
        if type(claim) is not dict or set(claim)!={'body','signature'} or encode(claim)!=body:
            return invalid
    except (InvalidSignature,ValueError,TypeError,KeyError,AttributeError,RecursionError):
        return invalid
    return dict(envelope='VERIFIED',**assess_roles([claim],context,snapshot,root,snapshot_pin,artifacts,now,policy,policy_pin,executor))
