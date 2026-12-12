import unittest
import tempfile
import json
import hashlib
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

    def test_reviewed_entry(self):
        with tempfile.TemporaryDirectory() as d:
            out=Path(d)
            entry={"id":"note","status":"reviewed","review_ref":"test-only","sources":["https://example.org/source"],"limitations":["Synthetic"],"date":"2026-12-12","url":"https://paygod.net/research/note.html","title":"A & B","summary":"Evidence < claim"}
            source=out/"note.md"
            raw=b"# Test fixture <script>"
            entry["source_sha256"]=hashlib.sha256(raw).hexdigest()
            catalog={"schema_version":"0.1","entries":[entry]}
            with self.assertRaises(ValueError):
                generate(catalog,out,out)
            source.write_bytes(b"wrong")
            with self.assertRaises(ValueError):
                generate(catalog,out,out)
            source.write_bytes(raw)
            generate(catalog,out,out)
            self.assertEqual(json.loads((out/"research/index.json").read_text())["entries"],[entry])
            from xml.etree import ElementTree
            self.assertEqual(ElementTree.parse(out/"research/feed.xml").findtext("channel/item/title"),"A & B")
            self.assertIn(entry["url"],(out/"sitemap.xml").read_text())
            self.assertIn("&lt;script&gt;",(out/"research/note.html").read_text())

    def test_public_working_draft_requires_permission(self):
        with tempfile.TemporaryDirectory() as d:
            out=Path(d)
            raw=b"Working draft, not peer reviewed."
            (out/"note.md").write_bytes(raw)
            e={"id":"note","status":"public_working_draft","sources":["https://example.org/source"],"limitations":["Not peer reviewed"],"date":"2026-12-12","url":"https://paygod.net/research/note.html","title":"Note","summary":"Draft","source_sha256":hashlib.sha256(raw).hexdigest()}
            catalog={"schema_version":"0.1","entries":[e]}
            with self.assertRaises(ValueError):
                generate(catalog,out,out)
            e["publication_ref"]="test-only authorization"
            generate(catalog,out,out)
            self.assertIn("public_working_draft",(out/"research/note.html").read_text())
            self.assertEqual(json.loads((out/"research/index.json").read_text())["entries"],[e])
