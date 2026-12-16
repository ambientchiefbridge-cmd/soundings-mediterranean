"""Render measured relief, retain selected ICGC JPEGs and package an offline copy."""

import base64
import hashlib
import json
import sys
from pathlib import Path

import cv2
import numpy as np
from replay import ROOT, load, manifest

cache = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "scratch" / "seabed"
out = ROOT / "docs" / "seabed"
out.mkdir(exist_ok=True)


def source(key):
    p = cache / key
    if not p.exists():
        from replay import fetch

        p.parent.mkdir(exist_ok=True, parents=True)
        p.write_bytes(fetch(manifest[key]["url"]))
    assert hashlib.sha256(p.read_bytes()).hexdigest() == manifest[key]["sha256"]
    return p


def relief(k, r):
    key = k[:4]
    file = "grids/" + key + "h.png"
    x, y = r["x"], r["y"]
    if min(x, y, 3000 - x, 3000 - y) < 160:
        file = k + "_extra.png"
        im = cv2.imread(str(source(file)), 0)
        x = y = len(im) // 2
    else:
        im = cv2.imread(str(source(file)), 0)
    a = im[y - 160 : y + 160, x - 160 : x + 160]
    assert a.shape == (320, 320)
    v = np.uint8(np.clip(133 + 4.8 * (a.astype(float) - 206), 0, 255))
    name = k + ".png"
    assert cv2.imwrite(str(out / name), v)
    return name


cases = [
    (
        "G404-01",
        "Mar Bella",
        "Two concrete platforms",
        "Diver match",
        "2025 2021 2009",
        "Two rectangular tops lie 53 m apart beyond the breakwater. A diving guide maps this pair in the same position. The guide gives 6–8 m, consistent with the adjoining bed. The model places both tops about 1.6 m below the height datum.",
        "Dive route, p. 28",
        "https://fecdas.cat/wp-content/uploads/2023/10/Itineraris-Platjes-de-Barcelona-Submarinisme-v10.pdf#page=28",
    ),
    (
        "G415-C1",
        "Maresme",
        "A groyne beneath the waves",
        "Historical match",
        "2025 1956 1945 1986 2009 2021",
        "Switch to 1956–57. A bright spur extends from the beach along the dark shape in 2025. The optical corner is on the sandy side, only 1.4 m outside a mapped artificial structure. A centre-point lookup alone misses the match.",
        "Compare in 1956–57",
        "1956",
    ),
    (
        "G604-01",
        "Begur",
        "An isolated spine",
        "Mapped rock",
        "2021 1986 2009 2025",
        "The detector fitted 23.7 m of narrow relief. The centre stands 2.41 m above the mean of the two samples 6 m away. The marine survey puts it inside a 290 m² rock polygon. The pale patch in older surf is weak dating evidence.",
        "Habitat survey",
        "hab",
    ),
    (
        "G201-15",
        "Torredembarra",
        "Where two lines cross",
        "Likely outfall",
        "2025 2021",
        "A slim raised line cuts across the shore-parallel rock ridge. The centre falls inside a long artificial strip. A municipal plan shows an outfall in this alignment. That plan is contextual evidence, without a surveyed tie to this exact pixel.",
        "Engineering plan, p. 26",
        "https://contractaciopublica.cat/portal-api/descarrega-document/302799451/6A3D85E4A97B3668038AA8BD100B9A86#page=26",
    ),
    (
        "G710-05",
        "El Port de la Selva",
        "Two of many small rises",
        "Inside a mapped artificial reef zone",
        "2025 2021",
        "Two rises 63 m apart sit on mapped seagrass and sand. Both also fall inside PSA1, a 1993 artificial reef zone listing 325 production modules. The amber boundary shows the zone, which extends east beyond the frame. Individual modules remain unverified.",
        "Planning record for PSA1",
        "https://sig.gencat.cat/ows/ORDENACIO_ESPAI_MARITIM/wms?service=WMS&version=1.1.1&request=GetFeatureInfo&layers=OEM_ESCULLSARTIFICIALS&styles=&srs=EPSG%3A25831&bbox=515293.0%2C4687715.0%2C516294.0%2C4688716.0&width=1001&height=1001&format=image%2Fpng&transparent=true&query_layers=OEM_ESCULLSARTIFICIALS&x=500&y=500&info_format=application%2Fjson&feature_count=10",
    ),
    (
        "G701-01",
        "Gulf of Roses",
        "A thin offshore line",
        "Unresolved",
        "2025 2021",
        "One 144 m fitted segment belongs to a much longer broken line following the shore. Its crest rises about 0.62 m over the near flanks. Survey joins, a bedform and recent equipment remain plausible. The aerial view shows little through the water.",
        "See 1.1 km context",
        "wide",
    ),
    (
        "G416-C1",
        "Maresme",
        "The straight rock shelf",
        "Mapped rock",
        "2025 2021 1986 1956",
        "Four optical corners follow a broken strip. Three fall on the same rock polygon and the fourth on sand. Flat triangular facets in the relief make this a poor place to infer masonry from a straight edge.",
        "Habitat survey",
        "hab",
    ),
    (
        "G104-01",
        "Cambrils",
        "The round head of a spur",
        "Historical match",
        "2025 1945 1956 1986 2009 2021",
        "The darker neck joins the round head to the beach. The spur is visible in the 1983–89 series and absent from the earlier beach views. The habitat inventory classifies the area as an erosion-control groyne.",
        "Compare in 1983–89",
        "1986",
    ),
    (
        "G507-01",
        "Sant Antoni de Calonge",
        "A submerged extension",
        "Mapped groyne",
        "2025 2021 2009 1986",
        "The highest detector score in the survey follows a submerged extension of the coastal works. A second arm lies east of the first. Both intersect mapped groynes. High relief alone strongly favours engineering.",
        "Local reporting",
        "https://www.3cat.cat/3catinfo/uns-espigons-submergits-evitaran-lerosio-de-la-platja-de-sant-antoni-de-calonge/noticia-amp/27435/",
    ),
    (
        "G704-01",
        "Roses",
        "A line of rings",
        "Likely aquaculture",
        "2025 2021 2009",
        "A string of circular pens in the photograph follows the raised band. The bottom map gives mud. Floating gear and the way soundings are filtered can complicate interpretation here. The shape supplies no evidence of antiquity.",
        "Local farm visit",
        "https://www.viladeroses.cat/roses-descobreix-des-del-mar-una-activitat-que-te-a-la-vista-la-cria-de-llobarros-i-orades/",
    ),
    (
        "G017-C1",
        "Alfacs Bay",
        "A floating grid",
        "Likely aquaculture",
        "2025 2021 2009",
        "The optical screen picked out a near-perfect corner. Look for the repeating grid on the water and similar arrays nearby. The habitat survey describes mud below. A surface installation can pass a test for rectangularity.",
        "Habitat survey",
        "hab",
    ),
    (
        "G107-01",
        "Costa Daurada",
        "A ridge among parallels",
        "Unresolved",
        "2025 2021",
        "The 80 m fit lies in a Posidonia meadow and in SJN1, a 3,323 ha protection zone listing 450 reef modules. That broad boundary cannot identify a particular streak. Natural relief and survey effects are plausible.",
        "Planning record for SJN1",
        "https://sig.gencat.cat/ows/ORDENACIO_ESPAI_MARITIM/wms?service=WMS&version=1.1.1&request=GetFeatureInfo&layers=OEM_ESCULLSARTIFICIALS&styles=&srs=EPSG%3A25831&bbox=328469.0%2C4541680.0%2C329470.0%2C4542681.0&width=1001&height=1001&format=image%2Fpng&transparent=true&query_layers=OEM_ESCULLSARTIFICIALS&x=500&y=500&info_format=application%2Fjson&feature_count=10",
    ),
]


def build():
    records = []
    for k, place, title, status, dates, text, link, href in cases:
        data = [a for a in load("profiles") if a["id"] == k]
        pts = [
            dict(
                x=int(a["x"]),
                y=int(a["y"]),
                e=float(a["elevation_m"]),
                d=int(a["offset_m"]),
            )
            for a in data
        ]
        assert len(pts) == 7 and pts[3]["d"] == 0
        record = dict(
            k=k,
            place=place,
            title=title,
            status=status,
            text=text,
            link=link,
            href=href,
            profile=pts,
            bed=relief(k, pts[3]),
            photos=[],
        )
        for date in dates.split():
            key = f"focus/{k}_{date}.jpeg"
            name = Path(key).name
            (out / name).write_bytes(source(key).read_bytes())
            record["photos"].append(
                dict(label=manifest[key]["label"], name=name, year=date)
            )
        if href == "wide":
            a = cv2.imread(str(source(k + "_extra.png")), 0)
            assert cv2.imwrite(
                str(out / (k + "-wide.png")),
                np.uint8(np.clip(133 + 4.8 * (a.astype(float) - 206), 0, 255)),
            )
        records.append(record)
    return records


def package(path):
    html = (ROOT / "docs" / "seabed.html").read_text(encoding="utf8")
    payload = {}
    for p in sorted(out.glob("*")):
        if p.suffix in [".png", ".jpeg"]:
            payload[p.name] = (
                "data:image/"
                + p.suffix[1:]
                + ";base64,"
                + base64.b64encode(p.read_bytes()).decode()
            )
    content = html.replace(
        "const embedded=null;", "const embedded=" + json.dumps(payload) + ";"
    )
    assert content != html
    path.write_text(content, encoding="utf8")


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[2] == "--pack":
        package(Path(sys.argv[3]))
    else:
        records = build()
        template = Path(__file__).with_name("viewer.html").read_text(encoding="utf8")
        (ROOT / "docs" / "seabed.html").write_text(
            template.replace(
                "/*RECORDS*/[]", json.dumps(records, ensure_ascii=False, indent=1)
            ),
            encoding="utf8",
            newline="\n",
        )
