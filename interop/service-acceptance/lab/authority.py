from dataclasses import dataclass
from artifacts import assess_artifacts
from sac import encode
from cryptography.exceptions import InvalidSignature
@dataclass(frozen=True)
class Grant:
    key: object
    acceptor: str
    agreement_digest: str
    transaction: str
    valid_from: int
    valid_until: int
    revoked_at: int | None = None

def assess_authority(claims, context, grants, artifacts, now):
    if not claims: return 'UNKNOWN'
    if type(now) is not int: return 'INVALID_TIME'
    outcomes=set()
    for claim in claims:
        try:
            body=claim['body']; grant=grants.get(body['kid'])
            if grant is None: return 'AUTHORITY_UNKNOWN'
            if any(getattr(grant,k)!=context[k] for k in ('acceptor','agreement_digest','transaction')): return 'AUTHORITY_SCOPE_MISMATCH'
            if not grant.valid_from <= now < grant.valid_until or (grant.revoked_at is not None and now>=grant.revoked_at): return 'AUTHORITY_INACTIVE'
            result=assess_artifacts([claim],dict(context,kid=body['kid']),grant.key,artifacts)
            if result not in ('ACCEPTED','REJECTED'): return result
            outcomes.add(result)
        except (KeyError,TypeError,AttributeError,ValueError): return 'INVALID_CLAIM'
    return 'CONFLICT' if len(outcomes)>1 else outcomes.pop()
