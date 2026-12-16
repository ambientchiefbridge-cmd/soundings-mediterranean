"""Fetch selected public Shom range blocks and reconstruct source files securely.
No archive entries are executed. Run with --terrain or --points to opt into downloads.
"""

import hashlib, re, lzma, zlib, requests, argparse
from pathlib import Path
import numpy as np
from check import rows, digest, coord
from scan import run

packages = {r["package"]: r for r in rows("packages")}


def block(cache, k, a, b):
    path = cache / f"{k}-{a}-{b}.bin"
    if not path.exists():
        with requests.get(
            packages[k]["url"],
            headers={"Range": f"bytes={a}-{b - 1}"},
            stream=True,
            timeout=120,
        ) as r:
            if r.status_code != 206 or not r.headers["Content-Range"].startswith(
                f"bytes {a}-{b - 1}/"
            ):
                raise IOError("Range unavailable")
            body = r.content
            if len(body) != b - a:
                raise IOError("Incomplete response")
            path.write_bytes(body)
    return path.read_bytes()


def decoder():
    return lzma.LZMADecompressor(
        format=lzma.FORMAT_RAW, filters=[dict(id=lzma.FILTER_LZMA2, dict_size=1 << 25)]
    )


def extract(cache, row):
    f = cache / Path(row["file"]).name
    a, b, skip, length, crc = [
        int(row[k]) for k in ("start", "end", "skip", "length", "crc32")
    ]
    dec = decoder()
    verify = 0
    chunk = (3 << 20) if f.suffix == ".xyz" else b - a
    with f.with_suffix(".partial").open("wb") as dst:
        for j in range(a, b, chunk):
            data = dec.decompress(block(cache, row["package"], j, min(b, j + chunk)))
            n = min(len(data), skip)
            data = data[n : n + length]
            skip -= n
            length -= len(data)
            verify = zlib.crc32(data, verify)
            dst.write(data)
    if length or verify != crc:
        raise ValueError(f.name)
    f.with_suffix(".partial").replace(f)
    return f


def interval(cache, r):
    # Sample LZMA2 dictionary resets inside a large XYZ member. Hash the
    # compressed ranges since no full-member checksum applies to these samples.
    s = block(cache, r["package"], int(r["start"]), int(r["end"]))
    assert hashlib.sha256(s).hexdigest() == r["sha256"]
    for m in re.finditer(bytes.fromhex("5d00"), s):
        i = m.start() - 5
        if i < 0 or s[i] < 224:
            continue
        try:
            raw = decoder().decompress(s[i:], max_length=32 << 20)
        except lzma.LZMAError:
            continue
        raw = raw[raw.find(b"\n") + 1 : raw.rfind(b"\n")]
        if not raw.startswith(b"1") or len(raw) < 2000:
            continue
        try:
            data = np.fromstring(raw.decode("ascii"), sep=" ").reshape(-1, 7)
            if data[0, 1] < 6000000 or data[-1, 1] > 6300000:
                continue
            return data
        except (IndexError, ValueError):
            continue
    raise ValueError("Unable to resolve LZMA2 interval")


def chunks(f):
    with f.open("rb") as reader:
        while buf := reader.read(8 << 20):
            yield np.fromstring(
                (buf + reader.readline()).decode("ascii"), sep=" "
            ).reshape(-1, 7)


def points(cache):
    fits = {r["id"]: r for r in rows("ridges")}
    selection = rows("points")
    for row in rows("members"):
        if not row["file"].endswith(".xyz"):
            continue
        tile = row["file"][14:23]
        ids = sorted(set(v["id"] for v in selection if v["id"].startswith(tile)))
        found = {i: [] for i in ids}
        source = (
            (interval(cache, r) for r in rows("strips"))
            if tile == "1224_6048"
            else chunks(extract(cache, row))
        )
        for p in source:
            for i in ids:
                c, u = coord(fits[i])
                v = np.array([-u[1], u[0]])
                a = p[
                    (abs(p[:, 0] - c[0]) < 45)
                    & (abs(p[:, 1] - c[1]) < 45)
                    & (p[:, 3] == 40)
                ]
                xy = a[:, :2] - c
                found[i].extend(
                    a[
                        (abs(xy @ u) < 0.45 * float(fits[i]["length"]))
                        & (abs(xy @ v) < 6)
                    ]
                )
        for i in ids:
            ref = np.array(
                [
                    [
                        float(r[k])
                        for k in ("X", "Y", "z", "class", "gps", "intensity", "sensor")
                    ]
                    for r in selection
                    if r["id"] == i
                ]
            )
            assert np.array_equal(found[i], ref), i
            print(i, "matched", len(ref))


def terrain(cache):
    expected = {r["file"]: r["sha256"] for r in rows("grids")}
    for row in rows("members"):
        if row["file"] in expected:
            f = extract(cache, row)
            assert digest(f) == expected[f.name], f
    run(cache, cache)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, default=Path("scratch/relief"))
    for action in [terrain, points]:
        parser.add_argument("--" + action.__name__, action="store_true")
    args = parser.parse_args()
    args.cache.mkdir(exist_ok=True, parents=True)
    if args.terrain:
        terrain(args.cache)
    if args.points:
        points(args.cache)
    if not (args.terrain or args.points):
        parser.print_help()
