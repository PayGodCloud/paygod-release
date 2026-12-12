"""Research mapping, not an authenticity or acceptance evaluator."""
import json
import sys
from pathlib import Path
from jsonschema import Draft202012Validator

FIXTURE = "c28e45d6d5ee4e532a1f2191e72fe2bccb70fe9d3ee746f54958f2e3e363dd6f"
WHEEL = "4da210ccf390e93d99b79c033b90f665c8c339e258389a3a97c227dc45e057a1"
SCHEMA = json.loads(Path(__file__).with_name("schema.json").read_text())

def map_observation(observation, source_ref):
    expected = dict(receipt_sha256=FIXTURE, issuer_authenticity="NOT_EVALUATED",
                    agreement_binding="NOT_EVALUATED", acceptance="MISSING_ACCEPTANCE",
                    authority="NONE", settlement="NOT_EVALUATED", release="WITHHELD_NOT_RUN")
    for key, value in expected.items():
        if observation.get(key) != value:
            raise ValueError("Unexpected adapter scope: " + key)
    code = observation["native_exit"]
    if type(code) is not int:
        raise ValueError("Invalid exit code")
    status = "PASS" if code == 0 else "REJECTED" if code == 1 else "ERROR"
    if observation["native_status"] != status:
        raise ValueError("Inconsistent native verdict")
    record = dict(schema_version="0.1", evidence_sha256=FIXTURE,
        verifier=dict(name="aer1-verify",version="0.2.22",distribution_sha256=WHEEL),
        native_verdict=dict(value=status,exit_code=code,source_ref=source_ref),
        provenance="LOCAL_EXECUTION",authority="NONE",settlement="NOT_EVALUATED",
        release="WITHHELD_NOT_RUN")
    for key in ("integrity","issuer_authenticity","context_binding","acceptance","replay"):
        record[key] = dict(status="NOT_EVALUATED",source_ref=None)
    # Adapter acceptance is a fixed research boundary, not a separate evaluation.
    Draft202012Validator(SCHEMA).validate(record)
    return record

if __name__ == "__main__":
    print(json.dumps(map_observation(json.loads(Path(sys.argv[1]).read_text()),sys.argv[2]),indent=2))
