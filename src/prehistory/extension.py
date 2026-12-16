"""Test runs beyond the original ends of K067-L04 without rotating or shifting."""

from replay import records, photos, data, sha
import cv2, numpy as np, csv


def extend(row):
    im = cv2.imread(str(photos / row["file"]))
    im = cv2.GaussianBlur(
        cv2.resize(im, (1040, 1040), interpolation=cv2.INTER_AREA), (11, 11), 2
    ).astype("float32")
    theta = np.radians(112.83)
    a, b = np.cos(theta), np.sin(theta)

    def axis(d, f):
        x = np.rint((120 + d * a - f * b) * 2 - 0.5).astype(int)
        y = np.rint((150 + d * b + f * a) * 2 - 0.5).astype(int)
        return im[y, x]

    for start in range(-110, 140, 10):
        d = np.arange(start, start + 10, 0.5)

        def q(f):
            s = axis(d, f)
            return 0.32 * s[:, 0] + 0.68 * s[:, 1]

        contrast = np.minimum(q(-12.5), q(12.5)) - q(0)
        pix = axis(d, 0)
        yield [
            row["series"],
            start,
            start + 10,
            round(float(np.median(contrast)), 2),
            round(float((contrast > 0).mean()), 2),
            round(float(np.median(pix[:, 0] - pix[:, 2])), 1),
        ]


if __name__ == "__main__":
    with (data / "extension.csv").open("w", encoding="utf8", newline="") as f:
        wr = csv.writer(f, lineterminator="\n")
        wr.writerow(
            [
                "series",
                "start_m",
                "end_m",
                "contrast",
                "fraction_positive",
                "blue_minus_red",
            ]
        )
        for row in records("extension-images"):
            if sha((photos / row["file"]).read_bytes()) != row["sha256"]:
                raise ValueError(row["file"])
            wr.writerows(extend(row))
