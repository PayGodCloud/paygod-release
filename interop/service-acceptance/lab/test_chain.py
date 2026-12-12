import hashlib
import unittest
import test_adversarial
from sac import encode
from role_policy import assess_roles
from continuation import assess_continuation

def digest(value):
    return hashlib.sha256(encode(value)).hexdigest()

class Chain(unittest.TestCase):
    def setUp(self):
        self.f=test_adversarial.Adversarial()
        self.f.setUp()
    def evaluate(self, distinct=False, executor='buyer', claims=None):
        f=self.f
        p=dict(schema='sac-role-policy-v1',require_distinct_actor=distinct)
        s=f.snapshot()
        a=assess_roles([f.claim(f.buyer)] if claims is None else claims,f.ctx,s,f.root.public_key(),digest(s),f.files,15,p,digest(p),executor)
        return dict(assessment=a,policy_digest=digest(p))
    def test_policy_tightening(self):
        old=self.evaluate()
        new=self.evaluate(distinct=True)
        r=assess_continuation(old,digest(old),new['policy_digest'])
        self.assertEqual((r['historical_acceptance'],r['continuation']),('ACCEPTED','REASSESS'))
        self.assertEqual(new['assessment']['progression'],'WITHHOLD')
    def test_unchanged_policy(self):
        old=self.evaluate()
        self.assertEqual(assess_continuation(old,digest(old),old['policy_digest'])['continuation'],'CURRENT_EVALUATION_REQUIRED')
    def test_missing_acceptance(self):
        old=self.evaluate(claims=[])
        self.assertEqual(assess_continuation(old,digest(old),old['policy_digest'])['continuation'],'WITHHOLD')
    def test_tampered_assessment(self):
        old=self.evaluate(distinct=True)
        pin=digest(old)
        old['assessment']['progression']='ELIGIBLE_FOR_ASSESSMENT'
        self.assertEqual(assess_continuation(old,pin,old['policy_digest'])['historical_acceptance'],'UNKNOWN')
