import hashlib
import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import adapter

class SnapshotTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.path = Path(self.directory.name) / 'original.json'
        self.raw = json.dumps({'id':'synthetic','receipt_schema_version':'0.3'}).encode()
        self.path.write_bytes(self.raw)
        self.addCleanup(patch.stopall)
        patch.object(adapter, 'FIXTURE', hashlib.sha256(self.raw).hexdigest()).start()

    def test_original_changes_after_read(self):
        def run(args, **kwargs):
            self.path.write_bytes(b'changed')
            self.assertNotEqual(Path(args[1]), self.path)
            self.assertEqual(Path(args[1]).read_bytes(), self.raw)
            return subprocess.CompletedProcess(args, 0, 'synthetic', '')
        with patch.object(adapter.subprocess, 'run', side_effect=run):
            result = adapter.assess(self.path, '/mock')
        self.assertEqual(result['native_status'], 'PASS')
        self.assertEqual(result['release'], 'WITHHELD_NOT_RUN')

    def test_snapshot_mutation_rejected(self):
        def run(args, **kwargs):
            p = Path(args[1])
            p.chmod(0o600)
            p.write_bytes(b'changed')
            return subprocess.CompletedProcess(args, 0, '', '')
        with patch.object(adapter.subprocess, 'run', side_effect=run):
            with self.assertRaisesRegex(ValueError, 'Verification snapshot changed'):
                adapter.assess(self.path, '/mock')

    def test_exit_codes(self):
        for code, expected in [(0,'PASS'),(1,'REJECTED'),(2,'ERROR'),(-9,'ERROR')]:
            with self.subTest(code=code), patch.object(adapter.subprocess,'run',return_value=subprocess.CompletedProcess([],code,'','')):
                result = adapter.assess(self.path, '/mock')
                self.assertEqual(result['native_status'], expected)
                self.assertEqual(result['authority'], 'NONE')
                self.assertEqual(result['release'], 'WITHHELD_NOT_RUN')

    def test_timeout_propagates(self):
        with patch.object(adapter.subprocess,'run',side_effect=subprocess.TimeoutExpired('/mock',30)):
            with self.assertRaises(subprocess.TimeoutExpired):
                adapter.assess(self.path, '/mock')

    def test_missing_executable_propagates(self):
        with patch.object(adapter.subprocess,'run',side_effect=FileNotFoundError()):
            with self.assertRaises(FileNotFoundError):
                adapter.assess(self.path, '/mock')

if __name__ == '__main__':
    unittest.main()
