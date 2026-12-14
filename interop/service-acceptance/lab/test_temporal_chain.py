import hashlib
import unittest
import test_adversarial
from sac import encode
from role_policy import assess_roles

def digest(x):
    return hashlib.sha256(encode(x)).hexdigest()

class TemporalChain(unittest.TestCase):
    def test_revocation_after_prior_assessment(self):
        f=test_adversarial.Adversarial()
        f.setUp()
        claim=f.claim(f.buyer)
        policy=dict(schema='sac-role-policy-v1',require_distinct_actor=True)
        old=f.snapshot()
        new_body=dict(old['body'],as_of=20,expires=28,grants={'buyer-key':dict(f.grant,revoked_at=19)})
        new=dict(body=new_body,signature=f.root.sign(encode(new_body)).hex())
        def evaluate(snapshot,pin,now):
            return assess_roles([claim],f.ctx,snapshot,f.root.public_key(),pin,f.files,now,policy,digest(policy),'seller')
        prior=evaluate(old,digest(old),15)
        current=evaluate(new,digest(new),21)
        rollback=evaluate(old,digest(new),21)
        self.assertEqual((prior['acceptance'],prior['progression']),('ACCEPTED','ELIGIBLE_FOR_ASSESSMENT'))
        self.assertEqual((current['acceptance'],current['progression']),('AUTHORITY_INACTIVE','WITHHOLD'))
        self.assertEqual((rollback['acceptance'],rollback['progression']),('SNAPSHOT_MISMATCH','WITHHOLD'))
        self.assertEqual(evaluate(old,digest(old),15),prior)
        for result in (prior,current,rollback):
            self.assertIs(result['payment_authority'],False)
            self.assertIs(result['settlement_execution'],False)
