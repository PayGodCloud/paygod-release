from authority import Grant, assess_authority
from sac import encode
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
from cryptography.exceptions import InvalidSignature
import hashlib

def assess_signed(claims, context, snapshot, root, expected_digest, artifacts, now):
    if type(now) is not int or now < 0: return 'INVALID_TIME'
    try:
        if hashlib.sha256(encode(snapshot)).hexdigest()!=expected_digest: return 'SNAPSHOT_MISMATCH'
        b=snapshot['body']; root.verify(bytes.fromhex(snapshot['signature']),encode(b))
        if set(b)!={'schema','as_of','expires','grants'} or b['schema']!='sac-grants-v1': return 'INVALID_SNAPSHOT'
        if any(type(b[k]) is not int for k in ('as_of','expires')) or not 0<=b['as_of']<=now<b['expires']: return 'SNAPSHOT_INACTIVE'
        grants={}
        for kid,g in b['grants'].items():
            if set(g)!={'public','acceptor','agreement_digest','transaction','valid_from','valid_until','revoked_at'}: return 'INVALID_SNAPSHOT'
            if any(type(g[k]) is not int for k in ('valid_from','valid_until')) or not 0<=g['valid_from']<g['valid_until']: return 'INVALID_SNAPSHOT'
            if g['revoked_at'] is not None and (type(g['revoked_at']) is not int or g['revoked_at']<0): return 'INVALID_SNAPSHOT'
            grants[kid]=Grant(Ed25519PublicKey.from_public_bytes(bytes.fromhex(g['public'])),g['acceptor'],g['agreement_digest'],g['transaction'],g['valid_from'],g['valid_until'],g['revoked_at'])
        return assess_authority(claims,context,grants,artifacts,now)
    except (InvalidSignature,ValueError,TypeError,KeyError,AttributeError): return 'INVALID_SNAPSHOT'
