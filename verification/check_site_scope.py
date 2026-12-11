"""Compare a saved website scope JSON with the canonical public registry."""
import json
import sys
from pathlib import Path

def main():
    if len(sys.argv) != 2:
        print("Usage: python verification/check_site_scope.py saved-site-scope.json")
        return 2
    try:
        registry = json.loads((Path(__file__).resolve().parents[1] / "CAPABILITIES.json").read_text(encoding="utf-8"))
        site = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
        if registry["site_scope"] != site:
            print("SCOPE_MISMATCH")
            return 1
        print("SCOPE_MATCH (consistency only; not authenticity)")
        return 0
    except (OSError, ValueError, KeyError, TypeError):
        print("INVALID_INPUT")
        return 2

if __name__ == "__main__":
    sys.exit(main())
