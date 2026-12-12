import unittest
from shared_vectors import vectors
from verify_portable import evaluate

class SharedVectors(unittest.TestCase):
    def setUp(self):
        self.e,self.a=vectors()
    def get(self,case,phase='current'):
        return self.e['cases'][case][phase],self.a['cases'][case][phase]
    def check(self,case,phase='current'):
        r=evaluate(*self.get(case,phase))
        self.assertIs(r['payment_authority'],False)
        self.assertIs(r['settlement_execution'],False)
        return r
    def test_determinism_and_coverage(self):
        self.assertEqual(vectors(),(self.e,self.a))
        self.assertEqual(set(self.e['cases']),{f'STD-{i:03d}' for i in range(1,9)})
        self.assertEqual(set(self.e['cases']),set(self.a['cases']))
    def test_valid(self):
        self.assertEqual(self.check('STD-001')['progression'],'ELIGIBLE_FOR_ASSESSMENT')
    def test_wrong_type_and_signer(self):
        for case in ('STD-002','STD-003'):
            with self.subTest(case=case):
                r=self.check(case)
                self.assertEqual((r['envelope'],r['progression']),('INVALID','WITHHOLD'))
    def test_substituted_output(self):
        self.assertEqual(self.check('STD-004')['acceptance'],'ARTIFACT_MISMATCH')
    def test_policy_change(self):
        e0,a0=self.get('STD-005','prior')
        e1,a1=self.get('STD-005')
        self.assertEqual(e0['envelope'],e1['envelope'])
        self.assertNotEqual(a0['policy_pin'],a1['policy_pin'])
        self.assertLess(a0['now'],a1['now'])
        self.assertEqual(self.check('STD-005','prior')['acceptance'],'ACCEPTED')
        self.assertEqual(self.check('STD-005')['acceptance'],'ACCEPTED')
    def test_absence_representation(self):
        e,a=self.get('STD-006')
        self.assertIsNone(e['envelope'])
        # The current portable verifier treats null as invalid; missing-claim
        # semantics require a separate adapter, not a successful validation.
        self.assertEqual(self.check('STD-006')['progression'],'WITHHOLD')
    def test_revocation(self):
        e0,a0=self.get('STD-007','prior')
        e1,a1=self.get('STD-007')
        self.assertEqual(e0['envelope'],e1['envelope'])
        self.assertLess(a0['now'],a1['now'])
        self.assertNotEqual(a0['snapshot_pin'],a1['snapshot_pin'])
        self.assertEqual(self.check('STD-007','prior')['acceptance'],'ACCEPTED')
        self.assertEqual(self.check('STD-007')['acceptance'],'AUTHORITY_INACTIVE')
    def test_historical_replay_inputs(self):
        e0,a0=self.get('STD-008','prior')
        e1,a1=self.get('STD-008')
        self.assertEqual(e0,e1)
        self.assertLess(a0['now'],a1['now'])
        self.assertEqual(self.check('STD-008','prior')['acceptance'],'ACCEPTED')
        self.assertEqual(self.check('STD-008')['acceptance'],'ACCEPTED')
        # This is a time-shift check, not proof of single-use consumption.
