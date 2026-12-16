"""Package selected read-only terrain profiles and coextensive aerial photographs."""

from pathlib import Path
import json, sys, cv2 as cv, numpy as np, requests, hashlib
from replay import rows
from terrain import paint, mosaic

cases = [
    ("north", 6224350),
    ("south", 6223260),
    ("cassis", 6237555),
    ("giens", 6218834),
    ("agde4", 6241425),
    ("agde3", 6239598),
]


def run(folder, photos, dest):
    dest.mkdir(parents=True, exist_ok=True)
    frames = {}
    for name, Y in cases:
        layers = []
        for r in rows("photos"):
            if r["key"] != name:
                continue
            X, y, S = map(int, (r["X"], r["Y"], r["metres"]))
            if float(r["gray_sd"]) < 1:
                continue
            f = (
                photos
                / name
                / (r["layer"] + (".jpg" if r["layer"] == "now" else ".png"))
            )
            if not f.exists():
                f.parent.mkdir(exist_ok=True, parents=True)
                resp = requests.get(r["url"], timeout=100)
                resp.raise_for_status()
                if hashlib.sha256(resp.content).hexdigest() != r["sha256"]:
                    raise ValueError("WMS response changed for " + name)
                f.write_bytes(resp.content)
            assert hashlib.sha256(f.read_bytes()).hexdigest() == r["sha256"]
            raw = cv.imread(str(f))
            layers.append(r["layer"])
            assert cv.imwrite(
                str(dest / (name + "-" + r["layer"] + ".jpg")),
                cv.resize(raw, (960, 960), interpolation=cv.INTER_AREA),
                [cv.IMWRITE_JPEG_QUALITY, 91],
            )
        left, top = X - S // 2, y + S // 2
        z = mosaic(folder, left, top, S, S)
        assert cv.imwrite(
            str(dest / (name + ".jpg")), paint(z), [cv.IMWRITE_JPEG_QUALITY, 96]
        )
        # Northings at 1 metre intervals, 2 m between displayed grid columns. 32767 means missing.
        values = np.where(z[:, ::2] > -100, np.rint(z[:, ::2] * 100), 32767).astype(
            "<i2"
        )
        (dest / (name + ".bin")).write_bytes(values.tobytes())
        marks = []
        if name == "north":
            marks = [
                [float(r["X"]) - left, top - float(r["Y"]), str(i + 1)]
                for i, r in enumerate(
                    [
                        v
                        for v in rows("lows")
                        if int(v["threshold_cm_below_IGN69"]) == 515
                    ]
                )
            ]
        if name == "south":
            marks = [[954895 - left, top - 6223260, "A"]]
        if name in ["giens", "agde3", "agde4", "cassis"]:
            keys = {
                "giens": ["0957_6219-20150128-001"],
                "agde3": ["0739_6240-20151124-00" + str(i) for i in (1, 2, 3)],
                "agde4": ["0738_6242-20151124-015"],
                "cassis": ["0906_6238-20150128-001", "0906_6238-20150128-002"],
            }[name]
            for r in rows("ridges"):
                if r["id"] in keys:
                    marks.append(
                        [
                            float(r["X"]) - left,
                            top - float(r["Y"]),
                            str(keys.index(r["id"]) + 1),
                            float(r["angle"]),
                            float(r["length"]),
                        ]
                    )
        frames[name] = dict(
            size=S, west=left, north=top, row=top - Y, layers=layers, marks=marks
        )
    (dest / "frames.js").write_text(
        "const frames = " + json.dumps(frames, indent=1) + ";\n",
        encoding="utf8",
        newline="\n",
    )


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
