import unittest
import tempfile
import json
from pathlib import Path
from generate import generate

class DiscoveryTests(unittest.TestCase):
    def test_draft_excluded(self):
        with tempfile.TemporaryDirectory() as d:
            out=Path(d)
            generate({"schema_version":"0.1","entries":[{"id":"draft-note","status":"draft"}]},out)
            self.assertEqual(json.loads((out/"research/index.json").read_text())["entries"],[])
            self.assertNotIn("draft-note",(out/"sitemap.xml").read_text())
            self.assertNotIn("draft-note",(out/"research/feed.xml").read_text())
    def test_unreviewed_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError):
                generate({"schema_version":"0.1","entries":[{"id":"note","status":"reviewed"}]},Path(d))
    def test_path_traversal_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError):
                generate({"schema_version":"0.1","entries":[{"id":"../note","status":"draft"}]},Path(d))
    def test_duplicate_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            e={"id":"note","status":"draft"}
            with self.assertRaises(ValueError):
                generate({"schema_version":"0.1","entries":[e,e]},Path(d))
