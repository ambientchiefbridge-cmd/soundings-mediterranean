"""Compare independently closed arcs with mainland orientation, and retain both search sets."""

import json
import math

import shapely as sh
from shapely.geometry import MultiLineString, box

from ..survey_tables import save
from ..wake.plan import proposals, root, shores

data = root / "data/sill"


def oriented(path):
    # Order open fragments round a single island. Close only for determining direction.
    lines = MultiLineString(
        [
            v
            for q in json.loads(path.read_bytes())["features"]
            for v in q["geometry"]["paths"]
        ]
    )
    pieces = sorted(
        (v for v in sh.line_merge(lines).geoms if v.length > 30000 and not v.is_closed),
        key=lambda v: -v.length,
    )
    chain = [(pieces.pop(0), False)]
    while pieces:
        line, rev = chain[-1]
        end = line.coords[0 if rev else -1]
        gap, j, flip = min(
            (math.dist(end, v.coords[-1 if r else 0]), i, r)
            for i, v in enumerate(pieces)
            for r in (False, True)
        )
        if gap > 150:
            raise ValueError("Coast fragments do not meet")
        chain.append((pieces.pop(j), flip))
    coords = [
        pt
        for line, rev in chain
        for pt in (list(line.coords)[::-1] if rev else line.coords)
    ]
    if math.dist(coords[0], coords[-1]) > 150:
        raise ValueError("Unclosed island")
    ccw = sh.Polygon(coords).exterior.is_ccw
    return [(line, bool(rev) ^ bool(ccw)) for line, rev in chain]


def run(folder, out):
    prev = [
        box(q["X"], q["Y"] - 10240, q["X"] + 10240, q["Y"])
        for q in json.loads((root / "data/windows.json").read_bytes())
        if q["zone"] == 31
    ]
    controls = {"Morell": (575300, 4434517), "Ferradura": (530096, 4377288)}
    selected = []
    counts = []
    path = folder / "Mallorca.json"
    chain = oriented(path)
    assert len(chain) == 4
    reverse = {round(line.length): rev for line, rev in chain}
    second = round(shores(path)[1].length)
    old = [(line, sh.Polygon(line.coords).exterior.is_ccw) for line in shores(path)]
    for f, k, coasts in [
        ("Mallorca", "A", old),
        ("Pitiuses", "B", None),
        ("Mallorca", "C", chain),
    ]:
        allp = sorted(
            proposals(folder / (f + ".json"), coasts=coasts),
            key=lambda d: (-d[-1], d[0], d[1]),
        )
        kept = []
        for r in allp:
            x, y = r[:2]
            if any(math.hypot(x - u, y - v) < 380 for u, v in kept):
                continue
            kept.append((x, y))
            b = box(x - 200, y - 200, x + 200, y + 200)
            gap = min(b.distance(q) for q in prev)
            name = next(
                (s for s, (u, v) in controls.items() if math.hypot(x - u, y - v) < 100),
                "",
            )
            if k == "C" and any((x, y) == tuple(q[1:3]) for q in selected):
                continue
            if gap >= 100 or name:
                selected.append([k + f"{len(kept):03}", *r, round(gap), name])
        counts.append(
            [
                k,
                f,
                len(allp),
                len(kept),
                sum(q[0].startswith(k) and not q[-1] for q in selected),
            ]
        )
    # Report the affected legacy choices without deleting them.
    assert reverse[second] != old[1][1]
    affected = {t[:2] for t in proposals(None, coasts=old[1:])}
    x, y = controls["Morell"]
    r = min(
        proposals(folder / "shore.json"), key=lambda v: math.hypot(v[0] - x, v[1] - y)
    )
    b = box(r[0] - 200, r[1] - 200, r[0] + 200, r[1] + 200)
    selected.append(["Morell", *r, round(min(b.distance(q) for q in prev)), "Morell"])
    for q in selected:
        q.append(int(q[0].startswith("A") and tuple(q[1:3]) in affected))
    save(
        out / "heads.csv",
        [
            "id",
            "X",
            "Y",
            "angle",
            "width",
            "area",
            "reach",
            "ratio",
            "gap",
            "control",
            "reversed",
        ],
        selected,
    )
    save(out / "counts.csv", ["set", "region", "proposed", "kept", "new"], counts)
