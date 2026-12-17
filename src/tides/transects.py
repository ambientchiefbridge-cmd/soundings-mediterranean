"""Read green-band digital numbers across fixed transects in three bays."""

import csv
import hashlib
import sys
from pathlib import Path

import cv2 as cv
import numpy as np
from images import rows


def write(folder, name, columns, records):
    with (folder / (name + ".csv")).open("w", newline="", encoding="utf8") as f:
        w = csv.writer(f)
        w.writerow(columns.split())
        w.writerows(records)


def extract(im, x, y):
    return cv.remap(im, x.astype(np.float32), y.astype(np.float32), cv.INTER_LINEAR)


def pair(img, shift, angle, u):
    # SE along the corridor, positive offsets towards SW
    scale = len(img) / 192
    theta = np.radians(angle)
    d = np.arange(-20, 20.1, 0.5)[:, None]
    x = (len(img) - 1) / 2 + scale * (-shift + np.cos(theta) * u - np.sin(theta) * d)
    y = (len(img) - 1) / 2 + scale * (shift + np.sin(theta) * u + np.cos(theta) * d)
    assert min(x.min(), y.min(), len(img) - x.max(), len(img) - y.max()) > 0
    m = extract(img, x, y)
    profile = np.median(m, axis=1)
    lo, hi = np.array(
        [np.median(m[abs(d[:, 0] - pos) <= 1], axis=0) for pos in (-6, 6)]
    )
    west, centre, east = [
        np.median(m[abs(d[:, 0] - pos) <= 1], axis=0) for pos in (16, 0, -16)
    ]
    both = np.minimum(np.minimum(east, centre) - lo, np.minimum(west, centre) - hi)
    return profile, round(float(np.median(both)), 2), int((both > 0).sum())


def sardinia(cache, out):
    rr = []
    p = []
    sens = []
    for r in rows("offset"):
        e = r["layer"]
        im = cv.imread(str(cache / f"X-{e}.jpg"))[:, :, 1].astype(np.float32)
        im = cv.GaussianBlur(im, (0, 0), 0.55 * len(im) / 192)
        u = np.arange(-22, 23)
        score = []
        for i in range(12):
            prof, med, k = pair(im, 45, 63.5 + i * 15, u)
            score.append(med)
            if i == 0:
                vals = prof
                good = k
        rr.append(
            [e, score[0], good, 1 + sum(s >= score[0] for s in score[1:]), *score[1:]]
        )
        p.extend(
            [e, d, round(float(v), 3)] for d, v in zip(np.arange(-20, 20.1, 0.5), vals)
        )
        for deg in (58.5, 61, 63.5, 66, 68.5):
            for length in (15, 22, 30):
                _, med, k = pair(im, 45, deg, np.arange(-length, length + 1))
                sens.append([e, deg, length, med, k, 2 * length + 1])
    write(
        out,
        "double",
        "series contrast positive45 rank "
        + " ".join("rotate" + str(i * 15) for i in range(1, 12)),
        rr,
    )
    write(out, "profile", "series metres_SW green", p)
    write(out, "sensitivity", "series degrees halfspan contrast positive samples", sens)


def france(cache, out):
    manifest = []
    summ = []
    for k, x, y, epochs in [
        ("B", 1217573, 6198076, [2002, 2007, 2011, 2016, 2019, 2021, 2024]),
        ("C", 1052489, 6300760, [2004, 2009, 2012, 2014, 2017, 2020, 2023]),
    ]:
        for year in epochs:
            f = cache / f"{k}-{year}.jpg"
            url = f"https://data.geopf.fr/wms-r/wms?SERVICE=WMS&REQUEST=GetMap&VERSION=1.3.0&LAYERS=ORTHOIMAGERY.ORTHOPHOTOS{year}&STYLES=&CRS=EPSG%3A2154&BBOX={x - 100}%2C{y - 100}%2C{x + 100}%2C{y + 100}&WIDTH=1000&HEIGHT=1000&FORMAT=image%2Fjpeg"
            manifest.append(
                [k, year, x, y, hashlib.sha256(f.read_bytes()).hexdigest(), url]
            )
            im = cv.GaussianBlur(
                cv.imread(str(f))[:, :, 1].astype(np.float32), (0, 0), 4
            )
            if k == "B":
                t = np.radians(np.arange(36) * 10)
                v = [
                    extract(
                        im, 499.5 + 5 * d * np.cos(t), 499.5 - 5 * d * np.sin(t)
                    ).ravel()
                    for d in (2, 8, 12)
                ]
            else:
                t = np.radians(200)
                u = np.arange(34, 55)
                v = [
                    extract(
                        im,
                        499.5 + 5 * (1052530 - x + u * np.cos(t) - d * np.sin(t)),
                        499.5 - 5 * (6300775 - y + u * np.sin(t) + d * np.cos(t)),
                    ).ravel()
                    for d in (-7, 0, 7)
                ]
            dark = np.minimum(v[0], v[2]) - v[1]
            bright = v[1] - np.maximum(v[0], v[2])
            summ.append(
                [
                    k,
                    year,
                    *[round(float(np.median(z)), 2) for z in (*v, dark, bright)],
                    int((dark > 0).sum()),
                    int((bright > 0).sum()),
                    len(dark),
                ]
            )
    write(out, "france", "id year X Y sha256 url", manifest)
    write(
        out,
        "french_profiles",
        "id year first axis last dark bright darker brighter samples",
        summ,
    )


if __name__ == "__main__":
    folder, out = map(Path, sys.argv[1:3])
    sardinia(folder / "sard", out)
    france(folder, out)
