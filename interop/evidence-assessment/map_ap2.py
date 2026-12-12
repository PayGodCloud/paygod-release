"""Map one pinned crosswalk; caller must supply trusted crosswalk output."""
import json
import sys
from pathlib import Path
from jsonschema import Draft202012Validator

SCHEMA = json.loads(Path(__file__).with_name("schema.json").read_text())
FIXTURE = "70626262730fd4e057fb49aa5a404268f8e8192d6b1d3b0f460d3eb5c4a63a05"
TX = "IEFD2AWz78SAp5E4ZMpoubz5hSVJLHuCrOCQwRsvOWE"
SOURCES = (
    ("amep","AMEP","outcome","preserved","verdict_sha256","1beca05c63c0f025994dccb5ca1cc391e7893719a891d4f84b826c679e8fce69"),
    ("apaf","APAF-1","verdict","approved","apaf_verdict_sha256","7ba1c732e11a9e6de0f9c60807c782fd383fd8806b8d761efea6fde7005e1692"),
    ("ccs","CCS","ccs","verified","ccs_verdict_sha256","3e23c6f028f5541a0c6d177d46bd9f07e9cd438ee97b293a752fe67640138eb7"),
)

def map_crosswalk(data, source_ref):
    ctx = data["context"]
    if (ctx["source_sha256"],ctx["bundle"],ctx["payment_index"],ctx["transaction_id"]) != (FIXTURE,"sdk-within",0,TX) or type(ctx["payment_index"]) is not int:
        raise ValueError("Outside pinned transaction scope")
    if (data["authority"],data["settlement"],data["aer1_status"]) != ("NONE","NOT_EVALUATED","NOT_JOINED_SOURCE_SCOPE_MISMATCH"):
        raise ValueError("Unexpected crosswalk scope")
    records = []
    for key,name,field,expected,digest_key,digest in SOURCES:
        row = data[key+"_reported"]
        index = "chain" if key == "ccs" else "payment"
        if (data[digest_key] != digest or data[key+"_verdict_provenance"] != "UPSTREAM_REPORTED_NOT_RERUN"
            or row["transaction_id"] != TX or row[field] != expected
            or type(row[index]) is not int or row[index] != (0 if key == "ccs" else 1)):
            raise ValueError("Unexpected reported observation: "+key)
        if key == "ccs" and row["bundle"] != "sdk-within":
            raise ValueError("CCS bundle mismatch")
        record = dict(schema_version="0.1",evidence_sha256=FIXTURE,
            verifier=dict(name=name,version=None,distribution_sha256=None),
            native_verdict=dict(value=row[field],exit_code=None,source_ref=source_ref+"; column="+key+"; source_sha256="+digest),
            provenance="UPSTREAM_REPORTED_NOT_RERUN",authority="NONE",
            settlement="NOT_EVALUATED",release="WITHHELD_NOT_RUN")
        for dimension in ("integrity","issuer_authenticity","context_binding","acceptance","replay"):
            record[dimension] = dict(status="NOT_EVALUATED",source_ref=None)
        Draft202012Validator(SCHEMA).validate(record)
        records.append(record)
    return records

if __name__ == "__main__":
    print(json.dumps(map_crosswalk(json.loads(Path(sys.argv[1]).read_text()),sys.argv[2]),indent=2))
