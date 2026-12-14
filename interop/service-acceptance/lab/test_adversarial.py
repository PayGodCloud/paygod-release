import hashlib
import unittest
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from sac import encode
from signed_grants import assess_signed

class Adversarial(unittest.TestCase):
    def setUp(self):
        self.root=Ed25519PrivateKey.generate()
        self.buyer=Ed25519PrivateKey.generate()
        self.executor=Ed25519PrivateKey.generate()
        self.files={'agreement':b'A','receipt':b'execution','output':b'output'}
        self.ctx=dict(schema='sac-lab-v1',agreement_revision='A',transaction='t1',acceptor='buyer',**{k+'_digest':hashlib.sha256(v).hexdigest() for k,v in self.files.items()})
        self.grant=dict(public=self.buyer.public_key().public_bytes_raw().hex(),acceptor='buyer',agreement_digest=self.ctx['agreement_digest'],transaction='t1',valid_from=10,valid_until=30,revoked_at=None)
    def claim(self,key,outcome='ACCEPTED'):
        b=dict(self.ctx,kid='buyer-key',outcome=outcome)
        return dict(body=b,signature=key.sign(encode(b)).hex())
    def snapshot(self):
        b=dict(schema='sac-grants-v1',as_of=12,expires=25,grants={'buyer-key':self.grant})
        return dict(body=b,signature=self.root.sign(encode(b)).hex())
    def check(self,claims,snapshot=None,pin=None,now=15):
        s=self.snapshot() if snapshot is None else snapshot
        p=hashlib.sha256(encode(s)).hexdigest() if pin is None else pin
        return assess_signed(claims,self.ctx,s,self.root.public_key(),p,self.files,now)
    def test_executor_cannot_sign_as_buyer(self):
        self.assertEqual(self.check([self.claim(self.executor)]),'INVALID_CLAIM')
    def test_explicit_rejection(self):
        self.assertEqual(self.check([self.claim(self.buyer,'REJECTED')]),'REJECTED')
    def test_conflict_both_orders(self):
        a=self.claim(self.buyer); b=self.claim(self.buyer,'REJECTED')
        for claims in ([a,b],[b,a]):
            self.assertEqual(self.check(claims),'CONFLICT')
    def test_revoked_grant(self):
        self.grant['revoked_at']=14
        self.assertEqual(self.check([self.claim(self.buyer)]),'AUTHORITY_INACTIVE')
    def test_old_snapshot_against_new_pin(self):
        old=self.snapshot()
        self.grant=dict(self.grant,revoked_at=14)
        new=self.snapshot()
        self.assertEqual(self.check([self.claim(self.buyer)],old,hashlib.sha256(encode(new)).hexdigest()),'SNAPSHOT_MISMATCH')
    def test_expired_snapshot(self):
        self.assertEqual(self.check([self.claim(self.buyer)],now=25),'SNAPSHOT_INACTIVE')
