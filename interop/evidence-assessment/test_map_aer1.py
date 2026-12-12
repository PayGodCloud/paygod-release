import unittest
from map_aer1 import map_observation, FIXTURE, WHEEL

BASE = dict(receipt_sha256=FIXTURE, native_exit=0, native_status="PASS",
    issuer_authenticity="NOT_EVALUATED", agreement_binding="NOT_EVALUATED",
    acceptance="MISSING_ACCEPTANCE", authority="NONE",
    settlement="NOT_EVALUATED", release="WITHHELD_NOT_RUN")

class MappingTests(unittest.TestCase):
    def test_native_outcomes(self):
        for code, status in ((0,"PASS"),(1,"REJECTED"),(2,"ERROR"),(-9,"ERROR")):
            with self.subTest(code=code):
                r = map_observation(dict(BASE,native_exit=code,native_status=status),"synthetic:test")
                self.assertEqual(r["native_verdict"]["value"],status)
                self.assertEqual(r["verifier"]["distribution_sha256"],WHEEL)
                self.assertEqual(r["authority"],"NONE")
                self.assertEqual(r["release"],"WITHHELD_NOT_RUN")
                for key in ("integrity","issuer_authenticity","context_binding","acceptance","replay"):
                    self.assertEqual(r[key],dict(status="NOT_EVALUATED",source_ref=None))

    def test_scope_changes(self):
        for key,value in (("receipt_sha256","0"*64),("issuer_authenticity","PASS"),
            ("agreement_binding","PASS"),("acceptance","PASS"),("authority","PAYMENT"),
            ("settlement","EXECUTED"),("release","RELEASED")):
            with self.subTest(key=key), self.assertRaises(ValueError):
                map_observation(dict(BASE,**{key:value}),"synthetic:test")

    def test_inconsistent_verdict(self):
        with self.assertRaises(ValueError):
            map_observation(dict(BASE,native_exit=1),"synthetic:test")

    def test_invalid_exit_type(self):
        for value in (True,"0",None,0.0):
            with self.subTest(value=value), self.assertRaises(ValueError):
                map_observation(dict(BASE,native_exit=value),"synthetic:test")

    def test_missing_scope_fields(self):
        for key in BASE:
            r = dict(BASE)
            del r[key]
            with self.subTest(key=key), self.assertRaises((ValueError,KeyError)):
                map_observation(r,"synthetic:test")
