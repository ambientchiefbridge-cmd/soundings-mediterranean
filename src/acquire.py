"""Download full-resolution 10 m COG blocks using HTTP byte ranges."""

import struct
import threading
import time
import zlib
from functools import lru_cache
from pathlib import Path

import numpy as np
import requests

local = threading.local()


def tags(t):
    off = struct.unpack_from("<I", t, 4)[0]
    n = struct.unpack_from("<H", t, off)[0]
    a = {}
    for i in range(n):
        j = off + 2 + i * 12
        k, ty, num, pos = struct.unpack_from("<HHII", t, j)
        if ty not in [3, 4]:
            continue
        value = struct.unpack_from(
            "<" + str(num) + {3: "H", 4: "I"}[ty],
            t,
            j + 8 if num * {3: 2, 4: 4}[ty] <= 4 else pos,
        )
        a[k] = value
    return a


def fetch(u, start, n):
    if not hasattr(local, "s"):
        local.s = requests.Session()
    r = local.s.get(u, headers={"Range": f"bytes={start}-{start + n - 1}"}, timeout=32)
    if r.status_code != 206 or len(r.content) != n:
        raise OSError((r.status_code, len(r.content), n))
    return r.content


@lru_cache(None)
def header(u):
    t = tags(fetch(u, 0, 16384))
    assert (t[259][0], t[317][0], t[322][0], t[323][0], t[258][0], t[277][0]) == (
        8,
        2,
        1024,
        1024,
        16,
        1,
    )
    return t


def raw(s, f, b):
    return Path("chips") / (s["key"] + "_" + f["id"] + "_" + b + ".bin")


def array(s, f, b):
    z = np.frombuffer(zlib.decompress(raw(s, f, b).read_bytes()), "<u2").reshape(
        1024, 1024
    )
    return np.cumsum(z, axis=1, dtype=np.uint16)


def get(job):
    s, f, b = job
    p = raw(s, f, b)
    if p.exists():
        return True
    u = f["url"] + "/" + b + ".tif"
    for trial in range(3):
        try:
            t = header(u)
            i = s["iy"] * 11 + s["ix"]
            a = fetch(u, t[324][i], t[325][i])
            assert len(zlib.decompress(a)) == 2097152
            p.write_bytes(a)
            return True
        except Exception as e:
            if trial == 2:
                print("error", p, repr(e), flush=True)
            time.sleep(trial + 1)
    return False
