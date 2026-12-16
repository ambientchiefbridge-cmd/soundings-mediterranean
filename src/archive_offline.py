"""Package the photo viewer for use without a server. References remain online."""

import base64
import json
import sys
from pathlib import Path

docs = Path(__file__).resolve().parents[1] / "docs"
read = lambda n: (docs / n).read_text(encoding="utf-8-sig")
data = read("plates.js")
plates = json.loads(data.split("=", 1)[1].strip().rstrip(";"))
html = read("archive.html")
base = "https://ambientchiefbridge-cmd.github.io/soundings-mediterranean/"
for name in ["index.html", "imagery.html"]:
    html = html.replace('href="' + name + '"', 'href="' + base + name + '"')
images = {}
for key, place in plates.items():
    paths = ["plates/" + f["file"] for f in place["plates"]]
    if place.get("atlas") == key:
        paths.append("tiles/" + key + ".webp")
    for name in paths:
        mime = Path(name).suffix[1:].replace("jpg", "jpeg")
        images[name] = (
            "data:image/"
            + mime
            + ";base64,"
            + base64.b64encode((docs / name).read_bytes()).decode()
        )
assert "</script" not in data.lower()
html = html.replace(
    '<script src="plates.js"></script>', "<script>" + data + "</script>"
)
html = html.replace(
    "const fileURL=path=>path;",
    "const files="
    + json.dumps(images, separators=(",", ":"))
    + ";const fileURL=path=>files[path];",
)
out = Path(sys.argv[1] if len(sys.argv) > 1 else "Soundings-Archive.html")
out.parent.mkdir(exist_ok=True, parents=True)
out.write_bytes(html.encode("utf-8"))
print(len(images), "embedded images in", out)
