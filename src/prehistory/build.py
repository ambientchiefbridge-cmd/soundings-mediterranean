"""Build the online viewer or a self-contained copy from the public tables and JPEGs."""

from pathlib import Path
import json, csv, base64, sys

root = Path(__file__).resolve().parents[2]
src = Path(__file__).parent


def read(name):
    with (root / "data/prehistory" / (name + ".csv")).open(
        encoding="utf8", newline=""
    ) as f:
        return list(csv.DictReader(f))


notes = {
    "N": [
        "Neviđane · Pašman",
        "Known Neolithic site",
        "An animal bone from the settlement was dated to 4701–4535 BCE. The pale line follows 87 m of a much longer shoal. The date belongs to the site context. Individual stones remain undated.",
        "https://seadria.hr/en/bastina/potopljeno-neoliticko-naselje-vruljine-skoljic-nevidane",
    ],
    "cap": [
        "Soline · Korčula",
        "Known Neolithic site",
        "Excavators identified an artificial island and dated its ceramics to the fifth millennium BCE. The circle samples a tonal change. The seven sides of the island and the road cannot be inferred from it.",
        "https://hrcak.srce.hr/289952",
    ],
    "K067-L04": [
        "Šunj · Lopud",
        "Undated line",
        "A dark stripe wins all seven directional comparisons. The longer test below finds a 110 m run that fades before shore. Mixed seagrass and algae, exposed rock and modern infrastructure remain plausible. No diagnostic building plan is visible.",
        "https://www.hhi.hr/Portals/0/adam/HHI/OQof5SF1DEWFn-697MAtXg/PdfView/ozp200612.pdf#page=6",
    ],
    "K037-L02": [
        "Pakleni Islands · Hvar",
        "Undated line",
        "A pale corridor crosses mapped seagrass. A gap in the meadow could hold this shape for years. The regional underwater survey does not date this stripe.",
        "https://www.pomorskodobro.dalmacija.hr/u-fokusu/detalj/uz-potporu-sdz-obavljena-podvodna-arheoloska-istrazivanja-rekognosciranja-podmorja-paklinskih-otoka",
    ],
    "K045-L05": [
        "Pokrivenik · Hvar",
        "Prehistoric cave in the bay",
        "Four photo series favour this 85 m alignment. Late Neolithic ceramics from Badanj Cave place people in the bay. The cave deposits are disturbed and the submerged line could follow a natural seabed edge. Its age is unknown.",
        "https://hrcak.srce.hr/file/44416#page=4",
    ],
    "K021-11": [
        "Polače · Mljet",
        "Known harbour nearby",
        "A rounded patch appears in the bay. Divers have reported a natural ridge and possible late Roman harbour works here. The correspondence is uncertain. Shoreline filling interrupted excavation in a different part of the bay.",
        "https://seadria.hr/en/bastina/kasnoanticka-luka-polace",
    ],
    "K059-03": [
        "North coast · Brač",
        "Vegetation plausible",
        "Two smaller dark patches sit inside the search circle. The camera record nearby documented algae. Seagrass can grow in distinctive rings, and the geometry alone gives no age.",
        "https://wwwphp.obs-banyuls.fr/Viemilieu/index.php/volume-70-2020/70-issue-3-4/703-4-article-5/download.html#page=9",
    ],
    "K068-01": [
        "Koločep · Elaphiti Islands",
        "Vegetation plausible",
        "Irregular dark patches survive across the series. A drop camera recorded Posidonia nearby. The map and the camera give compatible habitat context. Neither resolves the target itself.",
        "https://ipt-bioatlas.bioportal.hr/resource?r=habitat_mapping_drop_down_camera_marine_species_observations",
    ],
    "K011-L09": [
        "Drače · Pelješac",
        "Undated line",
        "The direction is stable across four images. This coast has mapped sand and algae. The photographs alone cannot distinguish a strip of growth from structural material.",
        "",
    ],
    "N024-01": [
        "Makirina · Ivinj",
        "Later activity nearby",
        "A pale arm is conspicuous in 2024. A medieval fishpond was reported elsewhere in the bay. The exact relationship between the two is unresolved.",
        "https://www.jutarnji.hr/naslovnica/uvala-makirina-otkriven-ribnjak-iz-srednjeg-vijeka-3239597",
    ],
    "P": [
        "Babuljaš · Pakoštane",
        "Known archaeological area",
        "A pale 52 m stretch persists across the frames. Published reports describe a much longer timber structure in this area. The overlap and age of the photographed line are unresolved.",
        "https://www.index.hr/vijesti/clanak/kod-pakostana-na-morskom-dnu-otkrivena-prapovijesna-konstrukcija-duga-150-metara/2863060.aspx",
    ],
    "K053-L01": [
        "Vis · Open water",
        "False alarm",
        "The strongest single line in this comparison appears behind a boat in 2023. It disappears in the other products. Switch to the full frame to see the surrounding water.",
        "",
    ],
}


def pack():
    prof = {
        r["id"]: {k: float(v) for k, v in r.items() if k != "id" and v}
        for r in read("profiles")
    }
    habitats = {r["id"]: r for r in read("habitat")}
    names = {r["id"]: r["region"] for r in read("marks")}
    field = {r["id"]: r for r in read("field") if r["method"] == "camera"}
    images = read("imagery")
    out = []
    for k in dict.fromkeys([*notes, *prof]):
        if k in notes:
            title, status, note, link = notes[k]
        else:
            title = names[k] + " sector"
            status = "Exploratory mark"
            note = "A geometric fit selected for comparison. The pattern has no established archaeological identity or date. Sector names describe search groups and may include adjacent islands."
            link = ""
        h = habitats[k]
        types = {
            "G.3.5.1.": "Posidonia",
            "G.3.9.": "sand",
            "G.3.6.1.": "algae",
            "G.3.9.3.4.": "Cymodocea",
            "G.3.9.4.1.": "Cymodocea",
            "G.4.2.": "deeper sand",
        }
        env = " / ".join(types[x] for x in h["mnks_kod"].split("/"))
        f = field[k]
        near = ""
        if float(f["distance_m"]) < 150:
            species = f["scientificName"].split()[0]
            near = f"Camera record {f['distance_m']} m away · {species} at {f['verbatimDepth'].replace(',', '.')} · ±{f['coordinateUncertaintyInMeters']} m position uncertainty."
        frames = [
            {j: r[j] for j in ["series", "file", "contrast", "positive", "surpassed"]}
            for r in images
            if r["id"] == k
        ]
        out.append(
            dict(
                id=k,
                title=title,
                status=status,
                note=note,
                link=link,
                env=env,
                scale=h["izvorno_m"],
                near=near,
                frames=frames,
                **prof[k],
            )
        )
    return out


if __name__ == "__main__":
    t = (src / "viewer.html").read_text(encoding="utf8")
    cases = pack()
    t = t.replace(
        "/*RUN*/[]",
        json.dumps(
            [
                [a["series"], int(a["start_m"]), float(a["contrast"])]
                for a in read("extension")
            ]
        ),
    )
    t = t.replace(
        "/*CASES*/[]", json.dumps(cases, ensure_ascii=False, separators=(",", ":"))
    )
    if len(sys.argv) > 1:
        embedded = {
            r["file"]: "data:image/jpeg;base64,"
            + base64.b64encode((root / "docs/early" / r["file"]).read_bytes()).decode()
            for r in read("imagery")
        }
        t = t.replace("/*PHOTOS*/null", json.dumps(embedded, separators=(",", ":")))
        path = Path(sys.argv[1])
    else:
        path = root / "docs/prehistory.html"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(t.encode())
    print(path, len(cases), path.stat().st_size)
