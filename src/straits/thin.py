"""Find short narrow lines with pale flanks. Use the same pose on two dates."""

from pairs import Path, csv, cv, load, np, save, sys


def thin(folder, r):
    key = r["id"]
    ims = load(folder, key)
    z = []
    ok = np.ones((1000, 1000), bool)
    for im in ims:
        b, g, red = cv.split(
            cv.resize(im, (1000, 1000), interpolation=cv.INTER_AREA).astype("int16")
        )
        ok &= (b - red >= 6) & (g - red >= 4) & (g > 20) & (red < 156)
        z.append(g.astype("uint8"))
    ok[460:540, 395:605] = False
    if not ok.any():
        return []
    stack = cv.merge(z + [ok.astype("uint8") * 255])
    layers = [
        cv.GaussianBlur(i[:, :, 1].astype("float32"), (7, 7), 0.32 / 0.4) for i in ims
    ]
    hits = []
    for angle in list(np.arange(36) * 5) + [63.5]:
        M = cv.getRotationMatrix2D((499.5, 499.5), float(angle), 1)
        M[:, 2] += 200
        inv = cv.invertAffineTransform(M)
        a, b, wet = cv.split(
            cv.blur(cv.warpAffine(stack, M, (1400, 1400)), (21, 1))[:, ::2]
        )

        def trough(z):
            return cv.subtract(cv.min(z[:-4], z[4:]), z[2:-2])

        s = cv.min(trough(a), trough(b))
        s[cv.erode(wet, np.ones((5, 1), "uint8"))[2:-2] < 241] = 0
        for _ in range(8):
            _, top, _, (u, v) = cv.minMaxLoc(s)
            if top < 5:
                break
            s[max(0, v - 12) : v + 13, max(0, u - 6) : u + 7] = 0
            x, y = inv @ np.array([2 * u, v + 2, 1])
            if not (20 < x < 980 and 20 < y < 980):
                continue
            t = np.radians(angle)
            p = np.arange(-8, 8.01, 0.25)
            d = np.array([-1.5, 0, 1.5])[:, None]
            col = (x * 2 + 0.5 + (p * np.cos(t) - d * np.sin(t)) / 0.4).astype(
                "float32"
            )
            row = (y * 2 + 0.5 + (p * np.sin(t) + d * np.cos(t)) / 0.4).astype(
                "float32"
            )
            vals = []
            for layer in layers:
                l, c, h = cv.remap(layer, col, row, cv.INTER_LINEAR)
                vals.append(np.minimum(l, h) - c)
            score = np.minimum(*vals)
            med = float(np.median(score))
            if med > 0:
                X = int(r["X"]) + (x - 499.5) * 0.8
                Y = int(r["Y"]) - (y - 499.5) * 0.8
                hits.append(
                    (
                        round(med, 2),
                        int((score > 0).sum()),
                        round(float(X), 2),
                        round(float(Y), 2),
                        float(angle),
                    )
                )
    out = []
    for m, n, x, y, a in sorted(hits, reverse=True):
        if any((x - q[1]) ** 2 + (y - q[2]) ** 2 < 12**2 for q in out):
            continue
        out.append([key + "_t" + str(len(out) + 1), x, y, a, m, n])
        if len(out) == 12:
            break
    return out


def run(old, new, out):
    rows = []
    for path, folder in [
        (Path(__file__).resolve().parents[2] / "data/tides", old),
        (out, new),
    ]:
        for r in csv.DictReader((path / "frames.csv").open()):
            v = thin(folder, r)
            print(r["id"], v[:1], flush=True)
            rows.extend(v)
    save(
        out / "thin.csv",
        ["id", "X", "Y", "angle", "joint_median", "positive_of_65"],
        rows,
    )


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:4]))
