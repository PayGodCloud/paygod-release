"""Research guard, not historical proof or a release authority."""
import hashlib
from sac import encode

def assess_continuation(previous, expected_previous_digest, current_policy_digest):
    out=dict(historical_acceptance='UNKNOWN',continuation='WITHHOLD',payment_authority=False,settlement_execution=False)
    try:
        if type(previous) is not dict or set(previous)!={'assessment','policy_digest'}:
            return out
        if hashlib.sha256(encode(previous)).hexdigest()!=expected_previous_digest:
            return out
        for digest in (previous['policy_digest'],current_policy_digest):
            if type(digest) is not str or len(digest)!=64 or any(c not in '0123456789abcdef' for c in digest):
                return out
        a=previous['assessment']
        if type(a) is not dict or set(a)!={'acceptance','role_policy','progression','payment_authority','settlement_execution'}:
            return out
        if a['payment_authority'] is not False or a['settlement_execution'] is not False:
            return out
        if a['acceptance'] not in ('ACCEPTED','REJECTED','UNKNOWN'):
            return out
        out['historical_acceptance']=a['acceptance']
        if a['acceptance']!='ACCEPTED' or a['role_policy']!='SATISFIED' or a['progression']!='ELIGIBLE_FOR_ASSESSMENT':
            return out
        out['continuation']='REASSESS' if previous['policy_digest']!=current_policy_digest else 'CURRENT_EVALUATION_REQUIRED'
    except (ValueError,TypeError,KeyError,AttributeError):
        pass
    return out
