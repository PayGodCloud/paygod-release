import json
from cryptography.exceptions import InvalidSignature

def encode(x):
    return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=True,allow_nan=False).encode()

def assess(claims, context, acceptor_key):
    if not claims: return 'UNKNOWN'
    outcomes=set()
    for claim in claims:
        try:
            body=claim['body']
            if set(body)!=set(context)|{'outcome'} or any(body[k]!=v for k,v in context.items()): return 'CONTEXT_MISMATCH'
            if body['outcome'] not in ('ACCEPTED','REJECTED'): return 'INVALID_CLAIM'
            acceptor_key.verify(bytes.fromhex(claim['signature']),encode(body))
            outcomes.add(body['outcome'])
        except (InvalidSignature,ValueError,TypeError,KeyError,AttributeError): return 'INVALID_CLAIM'
    return 'CONFLICT' if len(outcomes)>1 else outcomes.pop()
