"""Generate public research discovery files from reviewed catalog entries."""
import json
import re
import hashlib
from pathlib import Path
from datetime import date
from xml.etree.ElementTree import Element, SubElement, tostring
from html import escape

BASE = "https://paygod.net"
ROOT = Path(__file__).resolve().parent

def render_article(entry, target, source_root):
    source = source_root / (entry["id"] + ".md")
    raw = source.read_bytes()
    if hashlib.sha256(raw).hexdigest() != entry.get("source_sha256"):
        raise ValueError("Article source digest mismatch")
    body = raw.decode("utf-8")
    title = escape(entry["title"])
    metadata = {"@context":"https://schema.org","@type":"TechArticle","headline":entry["title"],"datePublished":entry["date"],"url":entry["url"],"publisher":{"@type":"Organization","name":"PayGodCloud"},"citation":entry["sources"],"creativeWorkStatus":entry["status"]}
    structured = json.dumps(metadata, ensure_ascii=True).replace("<", "\\u003c")
    links = "".join('<li><a href="'+escape(u,quote=True)+'">'+escape(u)+'</a></li>' for u in entry["sources"])
    limits = "".join("<li>"+escape(x)+"</li>" for x in entry["limitations"])
    html = '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'+title+'</title><link rel="canonical" href="'+escape(entry["url"],quote=True)+'"><script type="application/ld+json">'+structured+'</script></head><body><main><h1>'+title+'</h1><p>PayGodCloud technical note — '+escape(entry["date"])+' — '+escape(entry["status"])+'</p><pre style="white-space:pre-wrap">'+escape(body)+'</pre><h2>Sources</h2><ul>'+links+'</ul><h2>Limitations</h2><ul>'+limits+'</ul><p>Source SHA-256: '+entry["source_sha256"]+'</p><a href="/research.html">Research index</a></main></body></html>'
    (target / (entry["id"]+".html")).write_text(html,encoding="utf-8")

def generate(catalog, out, source_root=ROOT):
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
        if entry["status"] not in ("reviewed", "public_working_draft"):
            raise ValueError("Unknown editorial status")
        if not (entry.get("review_ref") if entry["status"] == "reviewed" else entry.get("publication_ref")) or not entry.get("sources") or not entry.get("limitations"):
            raise ValueError("Missing review or evidence metadata")
        date.fromisoformat(entry["date"])
        if entry["url"] != BASE + "/research/" + ident + ".html":
            raise ValueError("Unexpected canonical URL")
        if not isinstance(entry["sources"], list) or not all(isinstance(u,str) and u.startswith("https://") for u in entry["sources"]):
            raise ValueError("Invalid source URLs")
        if not isinstance(entry["limitations"],list) or not all(isinstance(x,str) and x.strip() for x in entry["limitations"]):
            raise ValueError("Invalid limitations")
        if not (source_root / (ident + ".md")).is_file():
            raise ValueError("Missing reviewed article source")
        if hashlib.sha256((source_root / (ident + ".md")).read_bytes()).hexdigest() != entry.get("source_sha256"):
            raise ValueError("Article source digest mismatch")
        entries.append(entry)
    target = out / "research"
    target.mkdir(parents=True, exist_ok=True)
    for entry in entries:
        render_article(entry, target, source_root)
    (target / "index.json").write_text(json.dumps({"schema_version":"0.1","entries":entries}, indent=2)+"\n", encoding="utf-8")
    rss = Element("rss", version="2.0")
    channel = SubElement(rss, "channel")
    for key, value in [("title","PayGod Research"),("link",BASE+"/research.html"),("description","Public technical notes and working drafts")]:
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
