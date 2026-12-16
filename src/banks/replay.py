"""Replay the published data. Range downloads are opt-in. No filenames are taken from the network."""

from pathlib import Path
import csv, hashlib, lzma, re, zlib, requests, argparse

base = Path(__file__).resolve().parents[2] / "data/banks"


def rows(name):
    with (base / (name + ".csv")).open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def decoder(codec, props):
    b = bytes.fromhex(props)
    if codec == "lzma1":
        q = b[0]
        spec = dict(
            id=lzma.FILTER_LZMA1,
            lc=q % 9,
            lp=(q // 9) % 5,
            pb=q // 45,
            dict_size=int.from_bytes(b[1:], "little"),
        )
    else:
        assert codec == "lzma2" and b[0] <= 30
        spec = dict(
            id=lzma.FILTER_LZMA2, dict_size=(2 + (b[0] & 1)) << (11 + b[0] // 2)
        )
    return lzma.LZMADecompressor(format=lzma.FORMAT_RAW, filters=[spec])


def restore(dest, network=False):
    dest.mkdir(exist_ok=True, parents=True)
    packages = {r["archive"]: r["url"] for r in rows("packages")}
    for r in rows("members"):
        name = r["name"]
        key = r["archive"]
        assert re.fullmatch(r"[\w.-]+\.(asc|xyz|txt)", name) and re.fullmatch(
            r"[a-z0-9]+-\d{4}_\d{4}", key
        )
        f = dest / name
        if f.exists():
            if digest(f) != r["sha256"]:
                raise ValueError("different local file " + name)
            continue
        start, end, skip, length, crc = [
            int(r[t]) for t in ("start", "end_exclusive", "skip", "length", "crc32")
        ]
        block = dest / f"{key}-{start}-{end}.bin"
        if not block.exists():
            if not network:
                raise FileNotFoundError(
                    str(block) + " missing. Pass --download to fetch Shom data."
                )
            url = packages[key]
            assert (
                url.startswith("https://services.data.shom.fr/INSPIRE/telechargement/")
                and 0 < end - start < 30000000
            )
            with requests.get(
                url,
                headers={"Range": f"bytes={start}-{end - 1}"},
                stream=True,
                timeout=90,
            ) as resp:
                if resp.status_code != 206 or not resp.headers.get(
                    "Content-Range", ""
                ).startswith(f"bytes {start}-{end - 1}/"):
                    raise IOError("Range unsupported")
                data = resp.content
                if len(data) != end - start:
                    raise IOError("truncated range")
                block.write_bytes(data)
        raw = decoder(r["codec"], r["properties"]).decompress(
            block.read_bytes(), max_length=skip + length
        )[skip:]
        if (
            len(raw) != length
            or zlib.crc32(raw) != crc
            or hashlib.sha256(raw).hexdigest() != r["sha256"]
        ):
            raise ValueError(name)
        f.write_bytes(raw)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("cache", type=Path)
    ap.add_argument("--download", action="store_true")
    a = ap.parse_args()
    restore(a.cache, a.download)
    print("Checked", len(rows("members")), "members")
