#!/usr/bin/env python3
# Copyright (C) 2026 Bayazid B. Halim
# SPDX-License-Identifier: GPL-3.0-or-later
"""
Copy the station database (assets/stops/database/{mode}/*.txt) and the Google place IDs (assets/stops/google-maps.txt)
into the latest map, so it also works offline.

  python tools/build_stops.py
"""
import glob, json, os, re, unicodedata

FIELDS = ["Kode", "Kota", "Alamat", "Ketinggian", "Operator", "Dibuka", "Wikipedia", "Gambar", "Kredit gambar", "Lisensi gambar", "Halaman gambar", "Nama lain", "Nama lama", "Gambar online"]
key = lambda name: re.sub(r"[^a-z0-9]", "", name.lower())


def read(path):
    """One database file as a dict; the text after 'Ringkasan:' is kept as a single paragraph."""
    head, _, text = open(path, encoding="utf-8").read().partition("\nRingkasan:")
    d = {}
    for line in head.splitlines():
        k, _, v = line.partition(":")
        if v.strip():
            d[k.strip()] = v.strip()
    d["Ringkasan"] = " ".join(text.split())
    return d


def table(root="."):
    """{mode + name: [summary, code, city, address, ...]} with empty values at the end left out."""
    out = {}
    for path in sorted(glob.glob(os.path.join(root, "assets/stops/database/*/*.txt"))):
        d, mode = read(path), os.path.basename(os.path.dirname(path))
        row = [d["Ringkasan"]] + [d.get(f, "") for f in FIELDS]
        while row and not row[-1]:
            row.pop()
        out[mode + key(d["Nama"])] = row
    return out


def places(root="."):
    """{mode + name: [[lat, lon, Google place ID], ...]} from google-maps.txt; stops without an ID are left out."""
    out = {}
    for line in open(os.path.join(root, "assets/stops/google-maps.txt"), encoding="utf-8"):
        c = [x.strip() for x in line.split("|")]
        if len(c) == 4 and c[3].startswith("ChIJ"):
            la, lo = map(float, c[2].split(","))
            out.setdefault(c[0].lower() + key(c[1]), []).append([la, lo, c[3]])
    return out


if __name__ == "__main__":
    page = sorted(glob.glob("peta-kereta-jabodetabek-v.*.html"))[-1]
    html = open(page, encoding="utf-8").read()
    data = json.dumps(table(), ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    new, n = re.subn(r"(?m)^const STN=.*$", lambda _: "const STN=" + data + ";", html)
    ids = json.dumps(places(), separators=(",", ":"))
    new, m = re.subn(r"(?m)^const GID=.*$", lambda _: "const GID=" + ids + ";", new)
    assert n == 1 and m == 1, "STN or GID not found in " + page
    open(page, "w", encoding="utf-8").write(new)
    print(page, len(table()), "stations")
