"""Read upstream reported verdict; never re-label it as locally verified."""
import hashlib
import json
import sys
from pathlib import Path
from fixture_binding import run

VERDICT_BLOB = "b72da807385304cb8c5732aff9f3e8a98a04fefb"

def join(fixture, verdict_bytes):
    blob = hashlib.sha1(b"blob " + str(len(verdict_bytes)).encode() + b"\0" + verdict_bytes).hexdigest()
    if blob != VERDICT_BLOB:
        raise ValueError("Verdict source mismatch")
    result = run(fixture)
    ctx = result["context"]
    family = json.loads(verdict_bytes)["families"]["sdk-checkout"]
    if family["fixture_sha256"] != ctx["source_sha256"]:
        raise ValueError("Fixture mismatch")
    row = family["vectors"][ctx["bundle"]]["payments"][ctx["payment_index"]]
    if row["payment"] != ctx["payment_index"] + 1 or row["transaction_id"] != ctx["transaction_id"]:
        raise ValueError("Join identity mismatch")
    return {"context":ctx,"amep_reported":row,
            "amep_verdict_provenance":"UPSTREAM_REPORTED_NOT_RERUN",
            "verdict_sha256":hashlib.sha256(verdict_bytes).hexdigest(),
            "paygod_synthetic_cases":result["cases"],
            "authority":"NONE","settlement":"NOT_EVALUATED"}

if __name__ == "__main__":
    print(json.dumps(join(Path(sys.argv[1]).read_bytes(),Path(sys.argv[2]).read_bytes()),indent=2,sort_keys=True))
