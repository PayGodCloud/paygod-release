import hashlib
import json
import sys
from pathlib import Path
from crosswalk_apaf import extend

CCS_BLOB = "403e9e778524115b84d591cb749cb54646d57827"

def join_ccs(fixture, amep, apaf, ccs):
    result = extend(fixture, amep, apaf)
    blob = hashlib.sha1(b"blob " + str(len(ccs)).encode() + b"\0" + ccs).hexdigest()
    if blob != CCS_BLOB:
        raise ValueError("CCS source mismatch")
    data = json.loads(ccs)
    ctx = result["context"]
    family = "sdk-bundles-v2.json"
    if data["inputs"][family]["sha256"] != ctx["source_sha256"]:
        raise ValueError("CCS fixture mismatch")
    rows = [r for r in data["rows"][family] if r["bundle"] == ctx["bundle"]
            and r["transaction_id"] == ctx["transaction_id"] and r["chain"] == 0]
    if len(rows) != 1 or ctx["payment_index"] != 0:
        raise ValueError("CCS join ambiguous or outside selected single-payment case")
    result["ccs_reported"] = rows[0]
    result["ccs_verdict_provenance"] = "UPSTREAM_REPORTED_NOT_RERUN"
    result["ccs_verdict_sha256"] = hashlib.sha256(ccs).hexdigest()
    result["aer1_status"] = "NOT_JOINED_SOURCE_SCOPE_MISMATCH"
    return result

if __name__ == "__main__":
    print(json.dumps(join_ccs(*(Path(p).read_bytes() for p in sys.argv[1:])),indent=2,sort_keys=True))
