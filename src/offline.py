"""Bundle the standalone atlas. The Cyprus game remains a separate page."""

from pathlib import Path
import json, base64, sys

d = Path(__file__).resolve().parents[1] / "docs"
read = lambda name: (d / name).read_text(encoding="utf-8-sig")
html = read("index.html").replace(
    'href="hunt.html"',
    'href="https://ambientchiefbridge-cmd.github.io/soundings-mediterranean/hunt.html"',
)
html = html.replace(
    'href="archive.html"',
    'href="https://ambientchiefbridge-cmd.github.io/soundings-mediterranean/archive.html"',
)
imgs = {
    p.stem: base64.b64encode(p.read_bytes()).decode("ascii")
    for p in sorted((d / "tiles").glob("*.webp"))
}
more = {
    p.stem: base64.b64encode(p.read_bytes()).decode("ascii")
    for p in sorted((d / "time").glob("*.webp"))
}
for name in ["data.js", "notes.js", "atlas.js"]:
    s = read(name)
    if name == "atlas.js":
        s = (
            "const moreImages="
            + json.dumps(more, separators=(",", ":"))
            + ";\n"
            + s.replace(
                'const moreSrc=id=>"time/"+id+".webp";',
                'const moreSrc=id=>"data:image/webp;base64,"+moreImages[id];',
            )
        )
        assert "moreImages[id]" in s
        s = (
            "const images="
            + json.dumps(imgs, separators=(",", ":"))
            + ";\n"
            + s.replace(
                'const src=id=>"tiles/"+id+".webp";',
                'const src=id=>"data:image/webp;base64,"+images[id];',
            )
        )
        assert "data:image/webp;base64," in s
    assert "</script" not in s.lower()
    html = html.replace(
        '<script src="' + name + '"></script>', "<script>" + s + "</script>"
    )
Path(sys.argv[1] if len(sys.argv) > 1 else "Soundings-Atlas.html").write_text(
    html, encoding="utf8"
)
