"""Research comparison only; does not validate AP2 signatures."""
import hashlib
import json
import sys
from pathlib import Path
from check_upstream import inspect
from reproduce import claim, digest, report

def compare(raw):
    source = inspect(raw)
    c = claim()
    c["body"]["source_sha256"] = source["sha256"]
    c["body"]["bundle"] = source["bundle"]
    c["commitment"] = digest(c["body"])
    rows = [{"case": name, "source": source, **report(claims)}
            for name, claims in [("missing", []), ("matching_synthetic", [c])]]
    assert rows[0]["source"] == rows[1]["source"]
    assert rows[0]["acceptance"] == "MISSING_ACCEPTANCE"
    assert rows[1]["acceptance"] == "AUTHENTICITY_UNVERIFIED"
    return rows

if __name__ == "__main__":
    print(json.dumps(compare(Path(sys.argv[1]).read_bytes()), indent=2, sort_keys=True))
