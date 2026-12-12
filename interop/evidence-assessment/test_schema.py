import copy
import json
import unittest
from pathlib import Path
from jsonschema import Draft202012Validator

SCHEMA = json.loads(Path(__file__).with_name("schema.json").read_text())
BASE = dict(schema_version="0.1", evidence_sha256="a"*64,
    verifier=dict(name="synthetic",version="1",distribution_sha256=None),
    native_verdict=dict(value="PASS",exit_code=0,source_ref="synthetic:test"),
    provenance="LOCAL_EXECUTION", authority="NONE",
    settlement="NOT_EVALUATED", release="WITHHELD_NOT_RUN")
for field in ("integrity","issuer_authenticity","context_binding","acceptance","replay"):
    BASE[field] = dict(status="NOT_EVALUATED",source_ref=None)

class ContractTests(unittest.TestCase):
    def setUp(self):
        self.validator = Draft202012Validator(SCHEMA)
        self.record = copy.deepcopy(BASE)

    def test_schema(self):
        Draft202012Validator.check_schema(SCHEMA)

    def test_valid(self):
        self.validator.validate(self.record)

    def test_invalid_digest(self):
        for value in ("a"*63,"A"*64,"g"*64,"a"*64+"\n"):
            with self.subTest(value=value):
                self.record["evidence_sha256"] = value
                self.assertFalse(self.validator.is_valid(self.record))

    def test_authority_boundaries(self):
        for field,value in (("authority","PAYMENT"),("settlement","EXECUTED"),("release","RELEASED")):
            with self.subTest(field=field):
                r = copy.deepcopy(BASE)
                r[field] = value
                self.assertFalse(self.validator.is_valid(r))

    def test_missing_fields(self):
        for field in BASE:
            with self.subTest(field=field):
                r = copy.deepcopy(BASE)
                del r[field]
                self.assertFalse(self.validator.is_valid(r))

    def test_unknown_field(self):
        self.record["payment_authority"] = True
        self.assertFalse(self.validator.is_valid(self.record))

    def test_native_source(self):
        self.record["native_verdict"]["source_ref"] = ""
        self.assertFalse(self.validator.is_valid(self.record))

    def test_reported_not_local(self):
        self.record["provenance"] = "UPSTREAM_REPORTED_NOT_RERUN"
        self.assertFalse(self.validator.is_valid(self.record))
        self.record["native_verdict"]["exit_code"] = None
        self.validator.validate(self.record)

    def test_assessment_reference(self):
        self.record["acceptance"]["status"] = "PASS"
        self.assertFalse(self.validator.is_valid(self.record))
        self.record["acceptance"]["source_ref"] = "synthetic:claim"
        self.validator.validate(self.record)

    def test_not_evaluated_reference(self):
        self.record["integrity"]["source_ref"] = "synthetic:claim"
        self.assertFalse(self.validator.is_valid(self.record))

if __name__ == "__main__":
    unittest.main()
