"""Small CSV helpers for reproducible UTF-8 tables."""

import csv


def save(path, columns, records):
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file, lineterminator=chr(10))
        writer.writerow(columns)
        writer.writerows(records)


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))
