"""Inspect locally supplied upstream bytes without redistributing fixtures."""
import argparse
import hashlib
import json
from pathlib import Path

BLOB = "07e88ea40d7e26dda28518fe2594e9a6021e04cb"

def inspect(raw):
    actual = hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
    if actual != BLOB:
        raise ValueError("Upstream Git blob mismatch")
    bundle = json.loads(raw)["bundles"]["sdk-within"]
    return {"git_blob": actual, "sha256": hashlib.sha256(raw).hexdigest(),
            "bundle": "sdk-within", "bundle_fields": sorted(bundle),
            "upstream_verdict": "NOT_EVALUATED",
            "authority": "NONE", "settlement": "NOT_EVALUATED"}

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("fixture", type=Path)
    args = parser.parse_args()
    print(json.dumps(inspect(args.fixture.read_bytes()), sort_keys=True, indent=2))
