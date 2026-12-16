"""Build the northern Croatia viewer from the verified comparison tables."""

from pathlib import Path
import csv, json, sys, base64

root = Path(__file__).resolve().parents[2]
d = root / "data/crossings"


def rows(k, folder=d):
    with (folder / (k + ".csv")).open(encoding="utf8", newline="") as f:
        return list(csv.DictReader(f))


def lookup(k):
    return {r["id"]: r for r in rows(k)}


url = "https://github.com/ambientchiefbridge-cmd/soundings-mediterranean/blob/main/CROSSINGS.md"
notes = {
    "K045-L05": (
        "Rosohatica · Pokrivenik",
        "Coverage gap",
        "The same dark edge wins in all four photo products. Two nearby hydrographic records stop short. The map below shows the nearest points on their reported footprints. An occupation date for Badanj Cave cannot date the seabed here.",
        "https://geoadriatic.hhi.hr/en/",
    ),
    "Q014-L15": (
        "Košljun · Krk",
        "Known archaeology",
        "The guide follows a short curved feature near the island. Look south for a separate, broad submerged crossing to Prniba. A bone associated with that crossing was dated to 731–399 BCE, after the cutoff. The curve has no such date.",
        "https://seadria.hr/en/bastina/prapovijesni-nasip-kosljun-prniba-uvala-trojna",
    ),
    "Q037-L02": (
        "Školjić · Privlački gaz",
        "Saltworks district",
        "A dark strip connects with other straight partitions. Published archaeology documents saltworks and roads here. The survey plan provides a strong later explanation. Individual walls remain undated.",
        "https://hrcak.srce.hr/en/file/335393#page=42",
    ),
    "Q063-L02": (
        "Podkujni · Unije",
        "Survey overlap",
        "A 2017 hydrographic survey footprint intersects the bright line. This is a coverage record. Its actual soundings were unavailable. A band of sand in the cove is plausible.",
        "https://geoadriatic.hhi.hr/en/",
    ),
    "Q048-L08": (
        "Trnovica · Vinjerac",
        "Near camera station",
        "Contrast is weak. The 2014–16 product favours another direction. A biological sample gives local depth context without identifying the line.",
        "",
    ),
    "Q020-L01": (
        "Zapuntel sector · Molat",
        "Undated projection",
        "A persistent pale tongue extends offshore. The dark sides and irregular tip are compatible with changes in rock, sand or vegetation. No verified wall fabric.",
        "",
    ),
    "Q015-L11": (
        "Škarda",
        "Undated edge",
        "All five products favour the narrow dark feature. It follows a change in substrate in a cove with mapped algae. There is no dated material.",
        "",
    ),
    "Q006-L01": (
        "Molat",
        "Variable visibility",
        "A light strip extends out from a pocket beach. The 2011 frame has heavy surface glare. Several other directions are competitive across products.",
        "",
    ),
    "Q012-L02": (
        "Banjol · Rab",
        "Failed persistence",
        "A dark bend that is strong in 2024 reverses contrast in the earlier imagery.",
        "",
    ),
    "Q025-L01": (
        "Istria · Aquaculture",
        "False positive",
        "Circular pens and a line of equipment explain the 2024 response. Compare the earlier empty water.",
        "",
    ),
    "Q058-L02": (
        "Kvarner · Boat wake",
        "False positive",
        "The 2024 line follows a boat wake. In the other images its contrast disappears.",
        "",
    ),
    "Q050-L01": (
        "Kruščica reservoir",
        "Inland control",
        "The land-cover mask also accepts inland water. This detection is outside the marine search and has been excluded from the interpretation.",
        "",
    ),
}
order = [
    "Q043-R03",
    "Q010-L01",
    "Q015-L02",
    "Q038-R09",
    "Q048-R02",
    "Q062-R01",
    "Q063-R01",
    "Q077-R08",
    "Q078-R02",
]
for k in order:
    notes[k] = (
        k.split("-")[0] + " · Northern survey",
        "Exploratory mark",
        "This geometric fit has no established archaeological identity. Compare the surrounding seabed in full-frame view.",
        "",
    )


def cases():
    a = lookup("profiles")
    h = lookup("habitat")
    hits = lookup("marks")
    prior = root / "data/prehistory"
    a["K045-L05"] = next(r for r in rows("profiles", prior) if r["id"] == "K045-L05")
    img = rows("imagery") + [r for r in rows("imagery", prior) if r["id"] == "K045-L05"]
    out = []
    for k, (name, status, note, link) in notes.items():
        p = {j: float(x) for j, x in a[k].items() if j != "id" and x}
        if k in h:
            b = h[k]
            hit = hits[k]
            codes = {
                "G.3.5.1.": "Posidonia",
                "G.3.9.": "sand",
                "G.3.6.1.": "algae",
                "G.3.9.3.4.": "Cymodocea",
                "G.3.9.4.1.": "Cymodocea",
                "G.4.2.": "deeper sand",
                "G.3.4.": "gravel",
            }
            env = (
                " / ".join(codes.get(c, c) for c in b["mnks_kod"].split("/"))
                or "Outside marine coverage"
            )
            scale = b["izvorno_m"] or "inland"
            near = (
                f"Camera record {hit['distance']} m away · {hit['taxon']} at {hit['depth']} · 30 m coordinate uncertainty."
                if float(hit["distance"]) < 150
                else ""
            )
            if k == "Q050-L01":
                near = "Excluded from coastal interpretation."
            if k == "Q063-L02":
                near = "GeoAdriatic reference OHI_2017_037."
        else:
            env = "algae"
            scale = "1:10000"
            near = "Nearest drop-camera record in this dataset is 660 m away."
        frames = [
            dict(
                series=r["series"],
                file=("early/" if k == "K045-L05" else "crossings/") + r["file"],
                contrast=r["contrast"],
                positive=r["positive"],
                surpassed=r["surpassed"],
            )
            for r in img
            if r["id"] == k
        ]
        out.append(
            dict(
                id=k,
                title=name,
                status=status,
                note=note,
                link=link,
                env=env,
                scale=scale,
                near=near,
                frames=frames,
                **p,
            )
        )
    return out


def build(dest=None):
    c = cases()
    t = (root / "src/prehistory/viewer.html").read_text(encoding="utf8")
    t = (
        t.replace("Before 1200 BCE", "Testing the crossings")
        .replace("106 search windows", "80 new windows")
        .replace("PREHISTORY.md", "CROSSINGS.md")
        .replace("data/prehistory", "data/crossings")
    )
    t = (
        t[: t.index("<p>Compare 42")]
        + "<p>Does a survey reach the Pokrivenik alignment? Check the mapped gap below, then browse 20 new comparisons. No new mark has a secure pre-1200 BCE date."
        + t[t.index("</p></div>", t.index("<p>Compare 42")) :]
    )
    t = (
        t[: t.index('<section id="transect"')]
        + (Path(__file__).parent / "gap.html").read_text(encoding="utf-8-sig")
        + t[t.index('<details id="results"') :]
    )
    t = t[: t.index("const chart=")] + t[t.index("const enabled=") :]
    t = (
        t.replace("hidden=c.id!=='K067-L04'", "hidden=c.id!=='K045-L05'")
        .replace("'early/'+r.file", "r.file")
        .replace("const run=/*RUN*/[];", "")
    )
    t = t.replace(
        "/*CASES*/[]", json.dumps(c, ensure_ascii=False, separators=(",", ":"))
    )
    t = t.replace("The 2022–23 DOF LiDAR series is a colour orthophoto. ", "")
    t = t.replace('crossings.html">Survey update', 'prehistory.html">Earlier study')
    if dest:

        def inline(f):
            return (
                "data:image/jpeg;base64,"
                + base64.b64encode((root / "docs" / f).read_bytes()).decode()
            )

        t = t.replace(
            'src="crossings/Hvar_2023.jpg"',
            'src="' + inline("crossings/Hvar_2023.jpg") + '"',
        )
        t = t.replace(
            "/*PHOTOS*/null",
            json.dumps({r["file"]: inline(r["file"]) for a in c for r in a["frames"]}),
        )
    else:
        dest = root / "docs/crossings.html"
    Path(dest).write_bytes(t.encode())


if __name__ == "__main__":
    build(sys.argv[1] if len(sys.argv) > 1 else None)
