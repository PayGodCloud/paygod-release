import copy
import unittest
from map_ap2 import map_crosswalk, FIXTURE, TX, SOURCES

def sample():
    d = dict(context=dict(source_sha256=FIXTURE,bundle="sdk-within",payment_index=0,transaction_id=TX),
             authority="NONE",settlement="NOT_EVALUATED",aer1_status="NOT_JOINED_SOURCE_SCOPE_MISMATCH")
    for key,name,field,value,digest_key,digest in SOURCES:
        d[digest_key] = digest
        d[key+"_verdict_provenance"] = "UPSTREAM_REPORTED_NOT_RERUN"
        d[key+"_reported"] = dict(transaction_id=TX, **{field:value})
        d[key+"_reported"].update({"chain":0,"bundle":"sdk-within"} if key=="ccs" else {"payment":1})
    return d

class AP2MappingTests(unittest.TestCase):
    def test_preserves_three_verdicts(self):
        records = map_crosswalk(sample(),"synthetic:test")
        self.assertEqual([r["native_verdict"]["value"] for r in records],["preserved","approved","verified"])
        for r in records:
            self.assertEqual(r["provenance"],"UPSTREAM_REPORTED_NOT_RERUN")
            self.assertIsNone(r["native_verdict"]["exit_code"])
            self.assertIsNone(r["verifier"]["distribution_sha256"])
            self.assertEqual(r["authority"],"NONE")
            self.assertEqual(r["release"],"WITHHELD_NOT_RUN")
            self.assertEqual(r["acceptance"]["status"],"NOT_EVALUATED")

    def test_context_mismatch(self):
        for field,value in (("source_sha256","0"*64),("bundle","other"),("payment_index",1),("payment_index",False),("transaction_id","other")):
            with self.subTest(field=field,value=value), self.assertRaises(ValueError):
                d=sample()
                d["context"][field]=value
                map_crosswalk(d,"synthetic:test")

    def test_source_mismatch(self):
        for key,name,field,value,digest_key,digest in SOURCES:
            for changed in (digest_key,key+"_verdict_provenance"):
                with self.subTest(changed=changed), self.assertRaises(ValueError):
                    d=sample()
                    d[changed]="invalid"
                    map_crosswalk(d,"synthetic:test")

    def test_row_mismatch(self):
        for key,name,field,value,digest_key,digest in SOURCES:
            for changed,bad in ((field,"PASS"),("transaction_id","other"),("chain" if key=="ccs" else "payment",2)):
                with self.subTest(key=key,changed=changed), self.assertRaises(ValueError):
                    d=sample()
                    d[key+"_reported"][changed]=bad
                    map_crosswalk(d,"synthetic:test")

    def test_scope_mismatch(self):
        for key,value in (("authority","PAYMENT"),("settlement","EXECUTED"),("aer1_status","JOINED")):
            with self.subTest(key=key), self.assertRaises(ValueError):
                d=sample()
                d[key]=value
                map_crosswalk(d,"synthetic:test")
