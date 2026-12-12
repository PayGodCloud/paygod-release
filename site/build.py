from pathlib import Path
import shutil
import json
import re

ROOT = Path(__file__).resolve().parent
FILES = ("index.html", "integrations.html", "developers.html", "research.html", "verify.html", "architecture.html", "capabilities.json", "llms.txt")

def build():
    shutil.copyfile(ROOT.parent / "llms.txt", ROOT / "llms.txt")
    for name in FILES:
        if not (ROOT / name).is_file():
            raise ValueError("Missing file: " + name)
    for name in FILES:
        if name.endswith(".html"):
            for href in re.findall(r'href="([^"]+)"', (ROOT / name).read_text(encoding="utf-8")):
                path = href.split("#", 1)[0]
                if path and path != "./" and not path.startswith("https://") and path not in FILES:
                    raise ValueError("Unexpected local link: " + path)
    scope = json.loads((ROOT / "capabilities.json").read_text(encoding="utf-8"))
    if scope.get("authority") != "NONE" or scope.get("settlement") != "NOT_EVALUATED" or scope.get("integration_status") != "CANDIDATES_ONLY":
        raise ValueError("Unsafe capability scope")
    registry = json.loads((ROOT.parent / "CAPABILITIES.json").read_text(encoding="utf-8"))
    if registry["site_scope"] != scope:
        raise ValueError("Site scope differs from canonical registry")
    out = ROOT / "dist"
    out.mkdir(exist_ok=True)
    if any(p.name not in FILES for p in out.iterdir()):
        raise ValueError("Unexpected existing build output")
    for name in FILES:
        shutil.copyfile(ROOT / name, out / name)
    print("STATIC_SITE_BUILD_OK", len(FILES))

if __name__ == "__main__":
    build()
