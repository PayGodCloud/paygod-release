"""Generate public research discovery files from reviewed catalog entries."""
import json
import re
from pathlib import Path
from datetime import date
from xml.etree.ElementTree import Element, SubElement, tostring
from html import escape

BASE = "https://paygod.net"
ROOT = Path(__file__).resolve().parent

def generate(catalog, out):
    if catalog["schema_version"] != "0.1":
        raise ValueError("Unsupported catalog")
    entries = []
    seen = set()
    for entry in catalog["entries"]:
        ident = entry["id"]
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", ident) or ident in seen:
            raise ValueError("Invalid or duplicate ID")
        seen.add(ident)
        if entry["status"] == "draft":
            continue
        if entry["status"] != "reviewed":
            raise ValueError("Unknown editorial status")
        if not entry.get("review_ref") or not entry.get("sources") or not entry.get("limitations"):
            raise ValueError("Missing review or evidence metadata")
        date.fromisoformat(entry["date"])
        if entry["url"] != BASE + "/research/" + ident + ".html":
            raise ValueError("Unexpected canonical URL")
        if not (out / "research" / (ident + ".html")).is_file():
            raise ValueError("Missing reviewed article page")
        entries.append(entry)
    target = out / "research"
    target.mkdir(parents=True, exist_ok=True)
    (target / "index.json").write_text(json.dumps({"schema_version":"0.1","entries":entries}, indent=2)+"\n", encoding="utf-8")
    rss = Element("rss", version="2.0")
    channel = SubElement(rss, "channel")
    for key, value in [("title","PayGod Research"),("link",BASE+"/research.html"),("description","Reviewed technical research and evidence")]:
        SubElement(channel,key).text=value
    for entry in entries:
        item = SubElement(channel,"item")
        for key,value in [("title",entry["title"]),("link",entry["url"]),("guid",entry["url"]),("description",entry["summary"])]:
            SubElement(item,key).text=value
    (target/"feed.xml").write_bytes(tostring(rss,encoding="utf-8",xml_declaration=True))
    sitemap=Element("urlset",xmlns="http://www.sitemaps.org/schemas/sitemap/0.9")
    for url in [BASE+"/",BASE+"/research.html",BASE+"/integrations.html",BASE+"/developers.html",BASE+"/architecture.html",BASE+"/verify.html"]+[e["url"] for e in entries]:
        SubElement(SubElement(sitemap,"url"),"loc").text=url
    (out/"sitemap.xml").write_bytes(tostring(sitemap,encoding="utf-8",xml_declaration=True))
    (out/"robots.txt").write_text("User-agent: *\nAllow: /\nSitemap: "+BASE+"/sitemap.xml\n",encoding="utf-8")

if __name__ == "__main__":
    import sys
    generate(json.loads((ROOT/"catalog.json").read_text(encoding="utf-8")),Path(sys.argv[1]))
