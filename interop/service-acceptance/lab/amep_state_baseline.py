"""Execute AMEP's own stateful sequence runner on its committed fixtures.
No SAC state or commercial consumption semantics are inferred.
"""
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

def main():
    if len(sys.argv)!=2:
        raise SystemExit('usage: python amep_state_baseline.py upstream-amep')
    upstream=Path(sys.argv[1]).resolve()
    source=upstream/'verifier/python/amep_verifier.py'
    spec=importlib.util.spec_from_file_location('upstream_amep_verifier',source)
    module=importlib.util.module_from_spec(spec)
    sys.modules[spec.name]=module
    spec.loader.exec_module(module)
    raw=(upstream/'vectors/sequences/operation-state.json').read_bytes()
    corpus=json.loads(raw)
    sequences=corpus['sequences']
    if len(sequences)!=7 or sum(len(s['steps']) for s in sequences)!=20:
        raise ValueError('pinned sequence coverage changed')
    rows=[]
    for seq in sequences:
        failures=module.run_sequence(seq,corpus['keys'])
        rows.append(dict(name=seq['name'],steps=len(seq['steps']),native_failures=failures,match=not failures))
    print(json.dumps(dict(scope='upstream AMEP cross-packet state baseline; not SAC commercial consumption or production atomicity',source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),sequence_file_sha256=hashlib.sha256(raw).hexdigest(),sequence_count=len(rows),step_count=sum(r['steps'] for r in rows),rows=rows,payment_authority=False,settlement_execution=False),indent=2))
    return int(not all(r['match'] for r in rows))

if __name__=='__main__':
    raise SystemExit(main())
