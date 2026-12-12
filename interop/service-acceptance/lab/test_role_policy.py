import hashlib
import unittest
from test_adversarial import Adversarial
from role_policy import assess_roles
from sac import encode

class RolePolicy(unittest.TestCase):
    def setUp(self):
        self.fixture=Adversarial()
        self.fixture.setUp()
    def check(self, executor='seller', distinct=True, pin=None, claims=None):
        f=self.fixture
        s=f.snapshot()
        p=dict(schema='sac-role-policy-v1',require_distinct_actor=distinct)
        return assess_roles([f.claim(f.buyer)] if claims is None else claims,f.ctx,s,f.root.public_key(),hashlib.sha256(encode(s)).hexdigest(),f.files,15,p,hashlib.sha256(encode(p)).hexdigest() if pin is None else pin,executor)
    def test_distinct(self):
        self.assertEqual(self.check()['progression'],'ELIGIBLE_FOR_ASSESSMENT')
    def test_same_actor(self):
        r=self.check(executor='buyer')
        self.assertEqual((r['acceptance'],r['role_policy'],r['progression']),('ACCEPTED','VIOLATED','WITHHOLD'))
    def test_policy_allows_same_actor(self):
        self.assertEqual(self.check(executor='buyer',distinct=False)['role_policy'],'SATISFIED')
    def test_wrong_policy_pin(self):
        self.assertEqual(self.check(pin='0'*64)['role_policy'],'UNKNOWN')
    def test_missing_executor(self):
        self.assertEqual(self.check(executor=None)['progression'],'WITHHOLD')
    def test_missing_acceptance(self):
        self.assertEqual(self.check(claims=[])['role_policy'],'NOT_EVALUATED')
    def test_no_authority(self):
        r=self.check()
        self.assertIs(r['payment_authority'],False)
        self.assertIs(r['settlement_execution'],False)
