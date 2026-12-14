import base64
import copy
import unittest
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
from portable_fixture import generate
from typed_claim import assess_envelope

def evaluate(e,a):
    return assess_envelope(e['envelope'],Ed25519PublicKey.from_public_bytes(bytes.fromhex(a['transport'])),a['context'],e['snapshot'],Ed25519PublicKey.from_public_bytes(bytes.fromhex(a['root'])),a['snapshot_pin'],{k:base64.b64decode(v,validate=True) for k,v in e['artifacts'].items()},a['now'],e['policy'],a['policy_pin'],a['executor'])

class PortableFixture(unittest.TestCase):
    def setUp(self):
        self.e,self.a=generate()
    def test_deterministic(self):
        self.assertEqual(generate(),(self.e,self.a))
    def test_valid(self):
        r=evaluate(self.e,self.a)
        self.assertEqual((r['envelope'],r['acceptance'],r['progression']),('VERIFIED','ACCEPTED','ELIGIBLE_FOR_ASSESSMENT'))
        self.assertIs(r['payment_authority'],False)
        self.assertIs(r['settlement_execution'],False)
    def test_wrong_revision(self):
        a=copy.deepcopy(self.a)
        a['context']['agreement_revision']='B'
        self.assertEqual(evaluate(self.e,a)['acceptance'],'CONTEXT_MISMATCH')
    def test_wrong_snapshot_pin(self):
        self.assertEqual(evaluate(self.e,dict(self.a,snapshot_pin='0'*64))['acceptance'],'SNAPSHOT_MISMATCH')
    def test_wrong_policy_pin(self):
        self.assertEqual(evaluate(self.e,dict(self.a,policy_pin='0'*64))['progression'],'WITHHOLD')
    def test_expired(self):
        self.assertEqual(evaluate(self.e,dict(self.a,now=25))['acceptance'],'SNAPSHOT_INACTIVE')
