"""Synthetic sidecar policy experiment; not AP2 verification or PayGod Kernel."""
import hashlib
import json
import unittest

def digest(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, separators=(",", ":")).encode()).hexdigest()

def evaluate(claims, expected, used):
    if not claims:
        return "MISSING_ACCEPTANCE"
    if any(digest(c["body"]) != c["commitment"] for c in claims):
        return "INTEGRITY_FAILURE"
    if any(c["body"]["agreement"] != expected for c in claims):
        return "AGREEMENT_MISMATCH"
    if len({c["body"]["decision"] for c in claims}) != 1:
        return "CONFLICT"
    if any(c["body"]["id"] in used for c in claims):
        return "REUSE"
    return "AUTHENTICITY_UNVERIFIED"

def claim(agreement="agreement-v1", decision="accept"):
    body = {"agreement": agreement, "decision": decision, "id": "synthetic-1"}
    return {"body": body, "commitment": digest(body)}

def report(claims, used=()):
    return {"acceptance": evaluate(claims, "agreement-v1", used),
            "authority": "NONE", "settlement": "NOT_EVALUATED"}

class Cases(unittest.TestCase):
    def test_001_missing(self):
        self.assertEqual(report([])["acceptance"], "MISSING_ACCEPTANCE")
    def test_002_matching(self):
        self.assertEqual(report([claim()])["acceptance"], "AUTHENTICITY_UNVERIFIED")
    def test_003_wrong_agreement(self):
        self.assertEqual(report([claim("agreement-v2")])["acceptance"], "AGREEMENT_MISMATCH")
    def test_004_tamper(self):
        c = claim()
        c["body"]["decision"] = "reject"
        self.assertEqual(report([c])["acceptance"], "INTEGRITY_FAILURE")
    def test_005_conflict(self):
        self.assertEqual(report([claim(), claim(decision="reject")])["acceptance"], "CONFLICT")
    def test_006_reuse(self):
        self.assertEqual(report([claim()], {"synthetic-1"})["acceptance"], "REUSE")
    def test_007_no_settlement(self):
        self.assertEqual(report([claim()])["settlement"], "NOT_EVALUATED")
    def test_008_no_authority(self):
        self.assertEqual(report([claim()])["authority"], "NONE")

if __name__ == "__main__":
    unittest.main(verbosity=2)
