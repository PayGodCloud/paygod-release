from pathlib import Path
import shutil
import json
import re
import sys

ROOT = Path(__file__).resolve().parent
FILES = ("index.html", "integrations.html", "developers.html", "research.html", "verify.html", "architecture.html", "capabilities.json", "llms.txt")

def build():
    # Read canonical llms.txt without modifying the source tree.
    for name in FILES:
        if not ((ROOT.parent if name == "llms.txt" else ROOT) / name).is_file():
            raise ValueError("Missing file: " + name)
    for name in FILES:
        if name.endswith(".html"):
            for href in re.findall(r'href="([^"]+)"', (ROOT / name).read_text(encoding="utf-8")):
                path = href.split("#", 1)[0]
                if path and path != "./" and not path.startswith("https://") and path not in (*FILES, 'research/index.json', 'research/feed.xml', 'sitemap.xml', 'research/execution-is-not-acceptance.html'):
                    raise ValueError("Unexpected local link: " + path)
    scope = json.loads((ROOT / "capabilities.json").read_text(encoding="utf-8"))
    if scope.get("authority") != "NONE" or scope.get("settlement") != "NOT_EVALUATED" or scope.get("integration_status") != "CANDIDATES_ONLY":
        raise ValueError("Unsafe capability scope")
    registry = json.loads((ROOT.parent / "CAPABILITIES.json").read_text(encoding="utf-8"))
    if registry["site_scope"] != scope:
        raise ValueError("Site scope differs from canonical registry")
    out = ROOT / "dist"
    out.mkdir(exist_ok=True)
    if any(p.name not in (*FILES, "research", "sitemap.xml", "robots.txt") for p in out.iterdir()):
        raise ValueError("Unexpected existing build output")
    for name in FILES:
        shutil.copyfile((ROOT.parent if name == "llms.txt" else ROOT) / name, out / name)
    # Rebuild generated discovery outputs, never carry stale article pages.
    if (out / "research").exists():
        shutil.rmtree(out / "research")
    sys.path.insert(0, str(ROOT.parent / "research"))
    from generate import generate
    generate(json.loads((ROOT.parent / "research/catalog.json").read_text(encoding="utf-8")), out)
    for name in FILES:
        if name.endswith(".html"):
            for href in re.findall(r\'href="([^"]+)"\', (out / name).read_text(encoding="utf-8")):
                path = href.split("#", 1)[0]
                if path and path != "./" and not path.startswith("https://") and not (out / path).is_file():
                    raise ValueError("Missing generated link: " + path)
    print("STATIC_SITE_BUILD_OK", len(FILES))

if __name__ == "__main__":
    build()
