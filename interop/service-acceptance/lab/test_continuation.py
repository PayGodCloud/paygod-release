import hashlib
import unittest
from sac import encode
from continuation import assess_continuation

class Continuation(unittest.TestCase):
    def setUp(self):
        self.previous=dict(policy_digest='a'*64,assessment=dict(acceptance='ACCEPTED',role_policy='SATISFIED',progression='ELIGIBLE_FOR_ASSESSMENT',payment_authority=False,settlement_execution=False))
    def check(self,current='a'*64,pin=None):
        return assess_continuation(self.previous,hashlib.sha256(encode(self.previous)).hexdigest() if pin is None else pin,current)
    def test_changed_policy(self):
        r=self.check('b'*64)
        self.assertEqual((r['historical_acceptance'],r['continuation']),('ACCEPTED','REASSESS'))
    def test_same_policy_not_authority(self):
        self.assertEqual(self.check()['continuation'],'CURRENT_EVALUATION_REQUIRED')
    def test_wrong_pin(self):
        self.assertEqual(self.check(pin='0'*64)['historical_acceptance'],'UNKNOWN')
    def test_rejected(self):
        self.previous['assessment']['acceptance']='REJECTED'
        self.assertEqual(self.check()['continuation'],'WITHHOLD')
    def test_role_violation(self):
        self.previous['assessment']['role_policy']='VIOLATED'
        self.assertEqual(self.check()['continuation'],'WITHHOLD')
    def test_invalid_digest(self):
        self.assertEqual(self.check('invalid')['continuation'],'WITHHOLD')
    def test_authority_injection(self):
        self.previous['assessment']['payment_authority']=True
        r=self.check()
        self.assertEqual(r['continuation'],'WITHHOLD')
        self.assertIs(r['payment_authority'],False)
        self.assertIs(r['settlement_execution'],False)
