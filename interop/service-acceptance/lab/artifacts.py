import hashlib
from sac import assess

def assess_artifacts(claims, context, key, artifacts):
    for name in ('agreement','receipt','output'):
        data=artifacts.get(name)
        if data is None: return 'ARTIFACT_MISSING'
        if not isinstance(data,bytes): return 'ARTIFACT_INVALID'
        if hashlib.sha256(data).hexdigest()!=context.get(name+'_digest'):
            return 'ARTIFACT_MISMATCH'
    return assess(claims,context,key)
