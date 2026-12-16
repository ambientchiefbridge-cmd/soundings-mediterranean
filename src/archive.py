"""Compare four manually digitized Calp traces against neighbouring strips."""

from pathlib import Path
import cv2
import csv, hashlib, json, sys, io
import numpy as np

# Pixels in the national AMS image from the 350 m square, (x, y) from top left.
lines = np.array(
    [
        [[745, 527], [697, 691]],
        [[605, 730], [680, 765]],
        [[585, 803], [682, 831]],
        [[694, 761], [685, 825]],
    ],
    float,
)


def test(path, flank=5, radius=8):
    image = cv2.imread(str(path), cv2.IMREAD_GRAYSCALE)
    assert image.shape == (1400, 1400)
    # Smooth by 0.75 m to reduce grain, then sample at approximately 1 m intervals.
    im = cv2.GaussianBlur(image.astype("float32"), (0, 0), 3)
    shifts = np.array(
        [
            (x, y)
            for y in range(-radius, radius + 1)
            for x in range(-radius, radius + 1)
            if x * x + y * y <= radius**2
        ]
    )
    rows = []
    for a, b in lines:
        vec = b - a
        size = np.linalg.norm(vec)
        normal = np.array([-vec[1], vec[0]]) / size
        pts = np.linspace(a, b, round(size / 4) + 1)[1:-1]
        coords = pts[None, :, :] + 4 * shifts[:, None, :]

        def sample(dist):
            return cv2.remap(
                im, np.float32(coords + normal * dist * 4), None, cv2.INTER_LINEAR
            )

        # Positive if BOTH parallel flanks are brighter than the trace.
        rows.append(
            np.median(np.minimum(sample(-flank), sample(flank)) - sample(0), axis=1)
        )
    S = np.array(rows).T
    fixed = S[np.all(shifts == 0, axis=1)][0]
    best = np.argmax(S.min(axis=1))
    return [
        path.stem[3:],
        *[round(float(v), 2) for v in fixed],
        round(float(fixed.min()), 2),
        *shifts[best].tolist(),
        round(float(S[best].min()), 2),
        int((S.min(axis=1) > 3).sum()),
    ]


ROOT = Path(__file__).resolve().parents[1]
D = ROOT / "data"
P = ROOT / "docs" / "plates"


def load(name):
    with (D / name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def sensitivity():
    # Secondary parameter choices, after inspecting the original photographs.
    dest = io.StringIO()
    writer = csv.writer(dest, lineterminator="\n")
    writer.writerow(["layer", "flank_m", "radius_m", "min_best", "passing_offsets"])
    for p in sorted(P.glob("C1_*.jpg")):
        for flank in (3, 5, 7):
            for radius in (8, 15):
                v = test(p, flank, radius)
                writer.writerow([v[0], flank, radius, *v[-2:]])
    output = D / "calp-sensitivity.csv"
    if "--write" in sys.argv:
        output.write_bytes(dest.getvalue().encode())
    assert output.read_text() == dest.getvalue()


def check():
    inventory = load("archive.csv")
    coverage = load("corona-coverage.csv")
    assert len(coverage) == 1161 and sum(int(r["frames"]) > 0 for r in coverage) == 251
    assert len(load("finer-review.csv")) == 26
    films = [r for r in inventory if r["provider"] == "CAST"]
    assert (
        len(films) == 87
        and len(set(r["layer"] for r in films)) == 35
        and len(set(r["id"] for r in films)) == 37
    )
    assert sum(not r["file"] for r in films) == 4
    plates = json.loads(
        (P.parent / "plates.js")
        .read_text(encoding="utf8")
        .split("=", 1)[1]
        .strip()
        .rstrip(";")
    )
    assert len(plates) == 51 and np.array_equal(plates["C1"]["lines"], lines)
    files = {r["file"] for r in inventory if r["file"]}
    assert (
        files
        == {r["file"] for v in plates.values() for r in v["plates"]}
        == {p.name for p in P.iterdir()}
    )
    assert len(files) == 167
    table = io.StringIO()
    writer = csv.writer(table, lineterminator="\n")
    writer.writerow(
        [
            "layer",
            "leg1",
            "leg2",
            "leg3",
            "leg4",
            "min_fixed",
            "dx_m_east",
            "dy_m_south",
            "min_best",
            "passing_offsets",
        ]
    )
    passed = []
    for r in inventory:
        if not r["file"]:
            assert r["provider"] == "CAST" and float(r["nonzero_pct"]) == 0
            continue
        path = P / r["file"]
        assert hashlib.sha256(path.read_bytes()).hexdigest() == r["sha256"], path
        im = cv2.imread(str(path), cv2.IMREAD_UNCHANGED)
        assert im.shape[:2] == (int(r["rows"]), int(r["cols"]))
        if r["provider"] == "CAST":
            assert im.ndim == 2 and round(float(np.mean(im != 0)) * 100, 2) == float(
                r["nonzero_pct"]
            )
        if r["id"] == "C1":
            assert r["bounds"] == "245310,4281560,245660,4281910"
            result = test(path)
            writer.writerow(result)
            if result[-1]:
                passed.append(result[0])
    assert sorted(passed) == ["AMS_1956-1957", "ICV1956AMSB"]
    out = D / "calp-lines.csv"
    if "--write" in sys.argv:
        out.write_bytes(table.getvalue().encode())
    assert out.read_text() == table.getvalue()
    print(
        len(files), "images verified. Calp repeated only on the two Series B products."
    )


def replay(key):
    # Optional independent read from the published source GeoTIFF. Uses HTTP ranges.
    import rasterio
    from rasterio.windows import Window

    r = next(
        r for r in load("archive.csv") if r["file"] == key and r["provider"] == "CAST"
    )
    win = Window(*map(int, r["col_row"].split(",")), int(r["cols"]), int(r["rows"]))
    with rasterio.Env(
        GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR",
        CPL_VSIL_CURL_ALLOWED_EXTENSIONS=".tif",
        GDAL_HTTP_TIMEOUT="40",
        GDAL_HTTP_MULTIRANGE="SERIAL",
    ):
        with rasterio.open(r["source"]) as ds:
            assert ds.crs.to_string() == r["crs"]
            assert np.allclose(
                list(ds.window_transform(win))[:6],
                list(map(float, r["affine"].split(","))),
                rtol=0,
                atol=1e-10,
            )
            assert np.array_equal(ds.read(1, window=win), cv2.imread(str(P / key), 0))
    print(key, "matches the source raster")


if __name__ == "__main__":
    check()
    sensitivity()
    if "--replay" in sys.argv:
        for key in sys.argv[sys.argv.index("--replay") + 1 :]:
            replay(key)
