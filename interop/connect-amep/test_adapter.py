import base64
import copy
import hashlib
import json
import os
from pathlib import Path
import unittest
from adapter import capture, verify_capture, sha, MAX_BYTES

RAW=b'{"packet":{"invocations":[{"id":"i-1"}],"effects":[{"id":"e-1","invocation":"i-1"}]},"expect":{"outcome":"preserved"}}'

class CaptureTests(unittest.TestCase):
    def test_lossless(self):
        b=capture(RAW)
        self.assertEqual(base64.b64decode(b["source_base64"]),RAW)
        self.assertEqual(verify_capture(b,sha(RAW))["integrity"],"MATCHED")
    def test_expectation_not_verdict(self):
        b=capture(RAW)
        self.assertEqual(b["native_verdict"],"NOT_EVALUATED")
        self.assertEqual(b["issuer_authenticity"],"NOT_VERIFIED")
        self.assertEqual(b["acceptance"],"UNKNOWN")
        self.assertIs(b["payment_authority"],False)
        self.assertIs(b["settlement_execution"],False)
    def test_rehashed_substitution(self):
        changed=capture(RAW.replace(b'e-1',b'e-2'))
        self.assertEqual(verify_capture(changed,sha(RAW))["integrity"],"RECIPIENT_PIN_MISMATCH")
        self.assertEqual(verify_capture(changed,changed["source_sha256"])["integrity"],"MATCHED")
    def test_projection_tamper(self):
        b=capture(RAW)
        b["projection"]["effect_ids"]=["fabricated"]
        self.assertEqual(verify_capture(b,sha(RAW))["integrity"],"CAPTURE_MISMATCH")
    def test_authority_tamper(self):
        for value in (True,0):
            b=capture(RAW)
            b["payment_authority"]=value
            self.assertEqual(verify_capture(b,sha(RAW))["integrity"],"CAPTURE_MISMATCH")
    def test_missing_pin(self):
        for pin in (None,"","z"*64):
            self.assertEqual(verify_capture(capture(RAW),pin)["integrity"],"MISSING_OR_INVALID_RECIPIENT_PIN")
    def test_duplicate(self):
        with self.assertRaises(ValueError):
            capture(b'{"packet":{},"packet":{}}')
    def test_duplicate_id(self):
        with self.assertRaises(ValueError):
            capture(RAW.replace(b'{"id":"i-1"}',b'{"id":"i-1"},{"id":"i-1"}'))
    def test_unresolved_reference_is_not_native_failure(self):
        b=capture(RAW.replace(b'"invocation":"i-1"',b'"invocation":"other"'))
        self.assertIs(b["projection"]["claimed_links"][0]["reference_present"],False)
        self.assertEqual(b["native_verdict"],"NOT_EVALUATED")
    def test_missing_effect_not_rejected(self):
        b=capture(b'{"packet":{"invocations":[],"effects":[]}}')
        self.assertEqual(b["acceptance"],"UNKNOWN")
    def test_invalid_base64(self):
        b=capture(RAW);b["source_base64"]="!"
        self.assertEqual(verify_capture(b,sha(RAW))["integrity"],"INVALID_CAPTURE")
    def test_size(self):
        with self.assertRaises(ValueError):
            capture(b"x"*(MAX_BYTES+1))
    def test_upstream_pinned_vector(self):
        root=os.environ.get("AMEP_SOURCE")
        if not root:
            self.skipTest("requires pinned upstream checkout")
        raw=(Path(root)/"vectors/positive/valid-preserved-flow.json").read_bytes()
        blob=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
        self.assertEqual(blob,"4ec1123d51a8e27be34b6c41577c2cce8f201319")
        b=capture(raw)
        self.assertEqual(b["projection"]["effect_ids"],["e-1"])
        self.assertEqual(b["projection"]["invocation_ids"],["i-1"])
        self.assertEqual(verify_capture(b,sha(raw))["integrity"],"MATCHED")
        print("PINNED_AMEP_SOURCE_SHA256",sha(raw))

if __name__=="__main__":
    unittest.main()
