import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from portable_fixture import generate
from sac import encode

class VerifyPortable(unittest.TestCase):
    def invoke(self, e=None, a=None, raw=None):
        evidence, anchors=generate()
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'evidence.json'
            q=Path(tmp)/'anchors.json'
            p.write_bytes(encode(evidence if e is None else e) if raw is None else raw)
            q.write_bytes(encode(anchors if a is None else a))
            r=subprocess.run([sys.executable,str(Path(__file__).with_name('verify_portable.py')),str(p),str(q)],capture_output=True,text=True,timeout=10)
            result=json.loads(r.stdout)
            self.assertIs(result['payment_authority'],False)
            self.assertIs(result['settlement_execution'],False)
            return r.returncode,result
    def test_eligible(self):
        code,r=self.invoke()
        self.assertEqual((code,r['progression']),(0,'ELIGIBLE_FOR_ASSESSMENT'))
    def test_wrong_revision(self):
        e,a=generate()
        a['context']['agreement_revision']='B'
        code,r=self.invoke(a=a)
        self.assertEqual((code,r['acceptance']),(1,'CONTEXT_MISMATCH'))
    def test_wrong_pin(self):
        e,a=generate()
        a['snapshot_pin']='0'*64
        code,r=self.invoke(a=a)
        self.assertEqual((code,r['acceptance']),(1,'SNAPSHOT_MISMATCH'))
    def test_duplicate(self):
        self.assertEqual(self.invoke(raw=b'{"schema":"a","schema":"b"}')[0],2)
    def test_nonfinite(self):
        self.assertEqual(self.invoke(raw=b'{"x":NaN}')[0],2)
    def test_oversize(self):
        self.assertEqual(self.invoke(raw=b' '*(1024*1024+1))[0],2)
    def test_boolean_time(self):
        e,a=generate()
        a['now']=True
        self.assertEqual(self.invoke(a=a)[0],2)
