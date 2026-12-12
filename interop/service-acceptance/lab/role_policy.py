"""Research only: identities and policy pin must come from trusted recipient inputs."""
import hashlib
from sac import encode
from signed_grants import assess_signed

def assess_roles(claims, context, snapshot, root, snapshot_pin, artifacts, now, policy, policy_pin, executor):
    result = assess_signed(claims, context, snapshot, root, snapshot_pin, artifacts, now)
    out = dict(acceptance=result, role_policy='NOT_EVALUATED', progression='WITHHOLD', payment_authority=False, settlement_execution=False)
    if result != 'ACCEPTED':
        return out
    try:
        if set(policy) != {'schema','require_distinct_actor'} or policy['schema'] != 'sac-role-policy-v1' or type(policy['require_distinct_actor']) is not bool:
            raise ValueError()
        if hashlib.sha256(encode(policy)).hexdigest() != policy_pin:
            raise ValueError()
        if type(executor) is not str or not executor or type(context['acceptor']) is not str or not context['acceptor']:
            raise ValueError()
        out['role_policy'] = 'VIOLATED' if policy['require_distinct_actor'] and executor == context['acceptor'] else 'SATISFIED'
        if out['role_policy'] == 'SATISFIED':
            out['progression'] = 'ELIGIBLE_FOR_ASSESSMENT'
    except (ValueError, TypeError, KeyError, AttributeError):
        out['role_policy'] = 'UNKNOWN'
    return out
