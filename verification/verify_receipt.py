"""Verify receipt bytes against an explicitly supplied SHA-256 commitment."""
import argparse
import hashlib
import hmac
import json
import re
from pathlib import Path

def verify(raw, expected):
    if not re.fullmatch(r"[0-9a-f]{64}", expected):
        raise ValueError("Expected lowercase SHA-256 hex digest")
    actual = hashlib.sha256(raw).hexdigest()
    return {"integrity": "verified" if hmac.compare_digest(actual, expected) else "failed",
            "receipt_sha256": actual, "issuer_authenticity": "not_verified",
            "settlement": "NOT_EVALUATED", "replay": "not_performed"}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("receipt", type=Path)
    p.add_argument("--expected-sha256", required=True)
    args = p.parse_args()
    try:
        result = verify(args.receipt.read_bytes(), args.expected_sha256)
    except (OSError, ValueError) as exc:
        p.exit(2, str(exc) + "\n")
    print(json.dumps(result, sort_keys=True))
    return 0 if result["integrity"] == "verified" else 1

if __name__ == "__main__":
    raise SystemExit(main())
