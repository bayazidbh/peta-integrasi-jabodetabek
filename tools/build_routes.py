#!/usr/bin/env python3
# Copyright (C) 2026 Bayazid B. Halim
# SPDX-License-Identifier: GPL-3.0-or-later
"""
Google Maps links for travelling between stations and stops by public transport. No API key is needed:
a link is made from two places in assets/stops/google-maps.txt (https://developers.google.com/maps/documentation/urls).

  python tools/build_routes.py                                write assets/routes/{mode}/{line}.txt and its README
  python tools/build_routes.py "krl cisauk" "brt glodok"      print the link between two places
"""
import collections, glob, json, math, os, re, shutil, sys
from urllib.parse import quote

import build_stops
from export_schedule import RAIL

LABEL = {"KRL": "Stasiun ", "MRT": "Stasiun MRT ", "LRT": "Stasiun LRT ", "BRT": "Halte "}
key = build_stops.key


def load_places():
    """[{mode, name, lat, lon, id, city}] from google-maps.txt; the city comes from the station database."""
    info, out = build_stops.table(), []
    for line in open("assets/stops/google-maps.txt", encoding="utf-8"):
        c = [x.strip() for x in line.split("|")]
        if len(c) == 4 and c[0] in LABEL:
            lat, lon = map(float, c[2].split(","))
            row = info.get(c[0].lower() + key(c[1]), [])
            out.append(dict(mode=c[0], name=c[1], lat=lat, lon=lon, id=c[3], city=row[2].split(",")[0] if len(row) > 2 else ""))
    return out


def place(p):
    """How Google Maps is told about a place: (text, place ID)."""
    if p["id"] or p["mode"] != "BRT":
        return LABEL[p["mode"]] + p["name"] + (", " + p["city"] if p["city"] else ""), p["id"]
    return "%.5f,%.5f" % (p["lat"], p["lon"]), ""  # the name of a stop alone is often not unique


def link(a, b, mode="transit"):
    url = "https://www.google.com/maps/dir/?api=1"
    for field, p in (("origin", a), ("destination", b)):
        text, pid = place(p)
        url += "&%s=%s" % (field, quote(text, safe="")) + ("&%s_place_id=%s" % (field, pid) if pid else "")
    return url + "&travelmode=" + mode


def meters(a, lat, lon):
    return math.hypot((a["lat"] - lat) * 111320, (a["lon"] - lon) * 110600)


def lines(d, html):
    """(folder, file name, title, codes) in the same order and with the same names as assets/schedule."""
    out = [(r[0], r[1], r[2], r[3]) for r in RAIL]
    for path in sorted(glob.glob("assets/schedule/brt/*.txt")):
        head = open(path, encoding="utf-8").readline().strip()
        for code in {d["pt"][f[0]][0] for f in d["fq"]}:
            title = re.search(r"bl\('%s','\w+','\w+','([^']+)'" % code, html)[1].replace("\u2013", " - ")
            if title.upper() == head:
                out.append(("brt", os.path.basename(path)[:-4], title, [code]))
    return out


def main():
    html = open(max(glob.glob("peta-kereta-jabodetabek-v.*.html")), encoding="utf-8").read()
    d = json.JSONDecoder().raw_decode(html[html.index("const SCH=") + 10:])[0]
    places, by = load_places(), collections.defaultdict(list)
    for p in places:
        by[p["mode"], key(p["name"])].append(p)
    weight = collections.Counter()  # how often each stop pattern runs
    for t in d["tr"]:
        weight[t[0]] += 1
    for f in d["fq"]:
        weight[f[0]] += sum((b - a) / gap for a, b, gap, _ in f[1])

    def find(i, mode):
        name, lat, lon = d["st"][i][:3]
        c = sorted(by[mode, key(name)], key=lambda p: meters(p, lat, lon))
        # station names are unique within a mode; stop names are not, so those must also be close by
        assert c and (len(c) == 1 if mode != "BRT" else meters(c[0], lat, lon) < 500), (mode, name, lat, lon)
        return c[0]

    for folder in ("krl", "mrt", "lrt", "brt"):  # uji-coba.md is written by hand
        shutil.rmtree("assets/routes/" + folder, ignore_errors=True)
    index, total, used = collections.defaultdict(list), 0, set()
    for folder, name, title, codes in lines(d, html):
        best, count = {}, collections.Counter()  # (from, to) -> minutes
        for n, p in enumerate(d["pt"]):
            if p[0] not in codes or not weight[n]:
                continue
            S = [find(i, folder.upper()) for i in p[1]]
            far = max(S, key=lambda q: meters(q, S[0]["lat"], S[0]["lon"]))
            if meters(S[-1], S[0]["lat"], S[0]["lon"]) < .25 * meters(far, S[0]["lat"], S[0]["lon"]):  # there and back in one trip
                count[id(S[0]), id(far)] += weight[n] * len(S)
                count[id(far), id(S[0])] += weight[n] * len(S)
            else:
                count[id(S[0]), id(S[-1])] += weight[n] * len(S)
            for i in range(len(S)):
                for j in range(i + 1, len(S)):
                    if S[i] is not S[j]:
                        k, m = (id(S[i]), id(S[j])), p[2][j] - p[3][i]
                        best[k] = max(1, min(best.get(k, 1e9), m))
        P = {id(p): p for p in places}
        # terminals: ends of the patterns that carry the service, both ways
        ends = [k for k, v in count.most_common() if k[0] != k[1] and v >= .12 * max(count.values())]
        goals = list(dict.fromkeys([k[1] for k in ends] + [k[0] for k in ends if any(q[1] == k[0] for q in best)]))[:4]
        out = [title.upper(), "=" * len(title), "", "Dari tiap %s ke ujung jalurnya, dengan transportasi umum." % ("halte" if folder == "brt" else "stasiun"),
               "Format: asal | tujuan | menit menurut jadwal kita | tautan Google Maps", ""]
        for g in goals:
            rows = sorted(((m, a) for (a, b), m in best.items() if b == g), key=lambda x: -x[0])
            out += ["KE " + P[g]["name"].upper(), ""]
            for m, a in rows:
                out.append("%s | %s | %d | %s" % (P[a]["name"], P[g]["name"], m, link(P[a], P[g])))
                total += 1
                used |= {a, g}
            out.append("")
        missing = {x for k in best for x in k} - {a for (a, b) in best if b in goals} - set(goals)
        if missing:  # stops that never reach a terminal listed above: link them to the farthest stop of their own trip
            out += ["LAINNYA", ""]
            for a in sorted(missing, key=lambda x: P[x]["name"]):
                m, b = max([(m, b) for (x, b), m in best.items() if x == a] or [(m, b) for (b, x), m in best.items() if x == a])
                a, b = (a, b) if (a, b) in best else (b, a)
                out.append("%s | %s | %d | %s" % (P[a]["name"], P[b]["name"], m, link(P[a], P[b])))
                total += 1
                used |= {a, b}
            out.append("")
        os.makedirs("assets/routes/" + folder, exist_ok=True)
        with open("assets/routes/%s/%s.txt" % (folder, name), "w", encoding="utf-8") as f:
            f.write("\n".join(out).rstrip() + "\n")
        a, b = max(ends, key=lambda k: (((k[1], k[0]) in best), best.get(k, 0)))  # the longest one that also runs back
        index[folder].append((title, name, P[a], P[b], best[a, b], best.get((b, a))))
    with open("assets/routes/README.md", "w", encoding="utf-8") as f:
        f.write(INTRO % (total, len(used)))
        for folder, label in (("krl", "KRL dan KA lokal"), ("mrt", "MRT"), ("lrt", "LRT"), ("brt", "BRT dan TransJabodetabek")):
            f.write("\n### %s\n\n| Jalur | Berangkat | Balik |\n|---|---|---|\n" % label)
            for title, name, a, b, m, n in index[folder]:
                f.write("| [%s](%s/%s.txt) | [%s → %s](%s), %d mnt | %s |\n" % (title, folder, name, a["name"], b["name"], link(a, b), m,
                        "[%s → %s](%s), %d mnt" % (b["name"], a["name"], link(b, a), n) if n is not None else "-"))
    left = [p["mode"] + " " + p["name"] for p in places if id(p) not in used]
    if left:
        print("not covered:", left)
    print(total, "links,", len(used), "of", len(places), "places,", {k: len(v) for k, v in index.items()})


INTRO = """# Rute di Google Maps

Tautan arah perjalanan antar stasiun dan halte, moda transportasi umum. Dibuat otomatis oleh `tools/build_routes.py`,
tanpa API key. Masih tahap uji: belum dipakai di peta.

- Satu file per jalur, berisi tautan dari tiap stasiun atau halte ke ujung jalurnya. Totalnya %d tautan dan mencakup %d tempat.
- Untuk mulai mencoba, buka [daftar uji coba](uji-coba.md).
- Tautan antara dua tempat lain bisa dibuat dengan `python tools/build_routes.py "krl cisauk" "brt glodok"`.

Yang perlu diketahui:

- Ciomas belum punya tautan, karena jam keretanya belum dipublikasikan.
- Google Maps memilih rute dan jamnya sendiri. Angka menit di sini berasal dari jadwal kita, jadi hanya pembanding.
- Kalau dibuka saat layanan sudah tutup, Google bisa menampilkan rute lain atau keberangkatan berikutnya.
- Stasiun ditulis dengan nama lengkap dan kotanya. Halte tanpa Google Place ID memakai koordinat, karena namanya sering tidak unik.

## Ujung ke ujung tiap jalur
"""


def ask(text, places):
    mode, _, name = text.strip().partition(" ")
    if mode.upper() not in LABEL:
        mode, name = "", text
    c = [p for p in places if (not mode or p["mode"] == mode.upper()) and key(name) in key(p["name"])]
    c.sort(key=lambda p: (key(p["name"]) != key(name), len(p["name"])))
    if not c:
        sys.exit("Tidak ada tempat bernama " + text)
    return c[0]


if __name__ == "__main__":
    if len(sys.argv) == 3:
        L = load_places()
        a, b = (ask(x, L) for x in sys.argv[1:])
        print("%s %s → %s %s\n%s" % (a["mode"], a["name"], b["mode"], b["name"], link(a, b)))
    else:
        main()
