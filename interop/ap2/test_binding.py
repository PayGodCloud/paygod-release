import unittest
from binding import FIELDS, evaluate
from reproduce import digest

CTX = dict(source_sha256="70626262730fd4e057fb49aa5a404268f8e8192d6b1d3b0f460d3eb5c4a63a05",
           bundle="sdk-within", payment_index=0,
           transaction_id="synthetic-tx", agreement_id="synthetic-agreement",
           agreement_version="1", agreement_sha256="a"*64)

def claim(context=None, ident="a", decision="accept"):
    body = dict(CTX if context is None else context, id=ident, decision=decision)
    return {"body":body, "commitment":digest(body)}

class BindingTests(unittest.TestCase):
    def test_matching(self):
        self.assertEqual(evaluate([claim()], CTX), "AUTHENTICITY_UNVERIFIED")
    def test_missing(self):
        self.assertEqual(evaluate([], CTX), "MISSING_ACCEPTANCE")
    def test_each_context_field(self):
        for field in FIELDS:
            with self.subTest(field=field):
                changed = dict(CTX)
                changed[field] = 1 if field == "payment_index" else "different"
                self.assertEqual(evaluate([claim(changed)], CTX), "CONTEXT_MISMATCH")
    def test_tamper(self):
        c = claim()
        c["body"]["decision"] = "reject"
        self.assertEqual(evaluate([c], CTX), "INTEGRITY_FAILURE")
    def test_conflict(self):
        self.assertEqual(evaluate([claim(), claim(ident="b", decision="reject")], CTX), "CONFLICT")
    def test_duplicate(self):
        self.assertEqual(evaluate([claim(), claim()], CTX), "REUSE")
    def test_used(self):
        self.assertEqual(evaluate([claim()], CTX, {"a"}), "REUSE")
    def test_invalid(self):
        self.assertEqual(evaluate([{}], CTX), "INVALID_CLAIM")
    def test_invalid_context(self):
        self.assertEqual(evaluate([claim()], {}), "INVALID_CONTEXT")

if __name__ == "__main__":
    unittest.main(verbosity=2)
