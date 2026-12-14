import hashlib
import json
import sys
from pathlib import Path
from crosswalk import join

APAF_BLOB = "0190be34eadc3247f2e0404ea2313b343de47d68"

def extend(fixture, amep, apaf):
    result = join(fixture, amep)
    blob = hashlib.sha1(b"blob " + str(len(apaf)).encode() + b"\0" + apaf).hexdigest()
    if blob != APAF_BLOB:
        raise ValueError("APAF source mismatch")
    data = json.loads(apaf)
    ctx = result["context"]
    if data["inputs"]["sdk_v2_fixture_sha256"] != ctx["source_sha256"]:
        raise ValueError("APAF fixture mismatch")
    row = data["families"]["sdk_v2"][ctx["bundle"]]["payments"][ctx["payment_index"]]
    if row["payment"] != ctx["payment_index"] + 1 or row["transaction_id"] != ctx["transaction_id"]:
        raise ValueError("APAF join identity mismatch")
    result["apaf_reported"] = row
    result["apaf_verdict_provenance"] = "UPSTREAM_REPORTED_NOT_RERUN"
    result["apaf_verdict_sha256"] = hashlib.sha256(apaf).hexdigest()
    return result

if __name__ == "__main__":
    print(json.dumps(extend(*(Path(p).read_bytes() for p in sys.argv[1:])),indent=2,sort_keys=True))
