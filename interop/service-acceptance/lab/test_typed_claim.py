import base64
import hashlib
import unittest
import test_adversarial
from sac import encode
from typed_claim import TYPE, pae, assess_envelope

def digest(x):
    return hashlib.sha256(encode(x)).hexdigest()

class TypedClaim(unittest.TestCase):
    def setUp(self):
        self.f=test_adversarial.Adversarial()
        self.f.setUp()
        self.p=dict(schema='sac-role-policy-v1',require_distinct_actor=True)
    def wrap(self, claim=None, typ=TYPE, key=None, raw=None):
        f=self.f
        body=encode(f.claim(f.buyer) if claim is None else claim) if raw is None else raw
        signer=f.buyer if key is None else key
        return dict(payloadType=typ,payload=base64.b64encode(body).decode(),signatures=[dict(sig=base64.b64encode(signer.sign(pae(typ,body))).decode())])
    def check(self, envelope, files=None, executor='seller'):
        f=self.f
        s=f.snapshot()
        return assess_envelope(envelope,f.buyer.public_key(),f.ctx,s,f.root.public_key(),digest(s),f.files if files is None else files,15,self.p,digest(self.p),executor)
    def test_valid(self):
        r=self.check(self.wrap())
        self.assertEqual((r['envelope'],r['acceptance'],r['progression']),('VERIFIED','ACCEPTED','ELIGIBLE_FOR_ASSESSMENT'))
        self.assertIs(r['payment_authority'],False)
        self.assertIs(r['settlement_execution'],False)
    def test_wrong_type_even_if_signed(self):
        self.assertEqual(self.check(self.wrap(typ='https://example.invalid/other'))['envelope'],'INVALID')
    def test_wrong_outer_key(self):
        self.assertEqual(self.check(self.wrap(key=self.f.executor))['envelope'],'INVALID')
    def test_wrong_inner_key(self):
        r=self.check(self.wrap(claim=self.f.claim(self.f.executor)))
        self.assertEqual((r['envelope'],r['acceptance'],r['progression']),('VERIFIED','INVALID_CLAIM','WITHHOLD'))
    def test_substituted_artifact(self):
        r=self.check(self.wrap(),dict(self.f.files,output=b'other'))
        self.assertEqual((r['envelope'],r['acceptance']),('VERIFIED','ARTIFACT_MISMATCH'))
    def test_same_actor(self):
        self.assertEqual(self.check(self.wrap(),executor='buyer')['progression'],'WITHHOLD')
    def test_noncanonical_payload(self):
        self.assertEqual(self.check(self.wrap(raw=b'{"body":{},"body":{},"signature":""}'))['envelope'],'INVALID')
    def test_mutated_payload(self):
        e=self.wrap()
        e['payload']=base64.b64encode(b'{}').decode()
        self.assertEqual(self.check(e)['envelope'],'INVALID')
