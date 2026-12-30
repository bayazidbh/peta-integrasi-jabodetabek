#!/usr/bin/env python3
# Copyright (C) 2026 Bayazid B. Halim
# SPDX-License-Identifier: GPL-3.0-or-later
"""
Write the timetable embedded in the latest map to assets/schedule/{mode}/{code-and-route}.txt.

  python tools/export_schedule.py
"""
import collections, glob, json, os, re, shutil

PER_BLOCK = 10  # trains per block, so lines stay narrow enough for a phone or a printout
GAPEKA = "GAPEKA 2026 (KP-DJKA 116/2026), berlaku 1 Desember 2026"
RAIL = [  # folder, file name, title, timetable codes, source, note
    ("krl", "B-bogor-nambo-jakarta-kota", "KRL Lin Bogor", ["BGR"], GAPEKA, "KRL tidak berhenti di Gambir dan Gunung Putri."),
    ("krl", "C-cikarang-lingkar-jakarta", "KRL Lin Cikarang", ["CKR"], GAPEKA, "Stasiun Karet sudah tutup. Gunakan BNI City."),
    ("krl", "R-rangkasbitung-tanah-abang", "KRL Lin Rangkasbitung", ["RKS"], GAPEKA, ""),
    ("krl", "T-tangerang-duri", "KRL Lin Tangerang", ["TNG"], GAPEKA, ""),
    ("krl", "TP-tanjung-priok-jakarta-kota", "KRL Lin Tanjung Priok", ["TPK"], GAPEKA, ""),
    ("krl", "BST-bandara-soekarno-hatta-manggarai-bogor", "KA Bandara (Commuter Line Basoetta)", ["BST"], GAPEKA, ""),
    ("krl", "MRK-merak-rangkasbitung", "Commuter Line Merak", ["MER"], GAPEKA, ""),
    ("krl", "WLH-walahar-cikarang-purwakarta", "Commuter Line Walahar", ["WAL"], GAPEKA, ""),
    ("krl", "JTL-jatiluhur-cikarang-cikampek", "Commuter Line Jatiluhur", ["JTL"], GAPEKA, "KA 381 tidak berhenti di Dawuan, Kosambi, dan Klari."),
    ("krl", "PGR-pangrango-bogor-sukabumi", "KA Pangrango", ["PGR"], GAPEKA, "KA 268 dan 269 juga berhenti di Ciomas. Jamnya belum dipublikasikan."),
    ("mrt", "M-lebak-bulus-bundaran-hi", "MRT Jakarta", ["MRT"], "Papan jadwal operator, 6 September 2026", "Nomor adalah urutan keberangkatan, bukan nomor resmi."),
    ("lrt", "BK-jati-mulya-dukuh-atas", "LRT Jabodebek Lin Bekasi", ["LRTB"], "GTFS LRT Jabodebek, cocok dengan papan jadwal operator 6 September 2026", "Nomor adalah urutan keberangkatan, bukan nomor resmi."),
    ("lrt", "CB-harjamukti-dukuh-atas", "LRT Jabodebek Lin Cibubur", ["LRTC"], "GTFS LRT Jabodebek, cocok dengan papan jadwal operator 6 September 2026", "Nomor adalah urutan keberangkatan, bukan nomor resmi."),
    ("lrt", "S-pegangsaan-dua-manggarai", "LRT Jakarta", ["LRTJ"], "ModaHub, November 2026", "Jam di Matraman dan Proklamasi adalah perkiraan. Mulai 1 Januari 2027 jam layanan menjadi 05.00-00.20,\nsehingga jadwal ini perlu diperbarui. Nomor adalah urutan keberangkatan, bukan nomor resmi."),
]
hm = lambda t: "%02d.%02d" % (t // 60 % 24, t % 60)


def merge(patterns):
    """Group stop patterns that run in the same direction and merge each group into one station list."""
    groups = []
    for stops in sorted(patterns, key=len, reverse=True):
        for g in groups:
            seq = g["seq"]
            common = [s for s in stops if s in seq]
            if len(common) < 2 or [s for s in seq if s in common] != common:
                continue
            at = 0
            for s in stops:
                if s in seq:
                    at = seq.index(s) + 1
                else:
                    seq.insert(at, s)
                    at += 1
            g["pats"].append(stops)
            break
        else:
            groups.append({"seq": list(stops), "pats": [stops]})
    return groups


def block_tables(rows, seq, mark):
    out, wide = [], max(len(s) for s in seq) + 2
    for i in range(0, len(rows), PER_BLOCK):
        part = rows[i:i + PER_BLOCK]
        used = [s for s in seq if any(s in r["t"] for r in part)]
        out.append("No.".ljust(wide) + "".join(r["no"].rjust(7) for r in part))
        if mark and any(r["day"] for r in part):
            out.append("Hari".ljust(wide) + "".join(r["day"].rjust(7) for r in part))
        out.append("-" * (wide + 7 * len(part)))
        out += [s.ljust(wide) + "".join((hm(r["t"][s]) if s in r["t"] else "-").rjust(7) for r in part) for s in used]
        out.append("")
    return out


def rail_file(d, title, codes, source, note):
    name = lambda i: d["st"][i][0]
    trips = []
    for p, start, days, no in d["tr"]:
        code, stops, arr, dep = d["pt"][p]
        if code in codes:
            names = [name(s) for s in stops]
            t = {n: start + (dep[k] if k < len(names) - 1 else arr[k]) for k, n in enumerate(names)}
            trips.append({"no": no, "stops": tuple(names), "days": days, "start": start, "t": t})
    weekday, weekend = sum(1 for t in trips if t["days"] & 1), sum(1 for t in trips if t["days"] & 4)
    out = [title.upper(), "=" * len(title), "", "Sumber      : " + source,
           "Perjalanan  : %d per hari kerja, %d per Sabtu, Minggu, dan hari libur" % (weekday, weekend), "Jam         : WIB, waktu berangkat; di stasiun terakhir waktu tiba"]
    out += ["Catatan     : " + note.replace("\n", "\n" + " " * 14)] if note else []
    split = not any(t["days"] == 7 for t in trips)  # separate weekday and weekend timetables
    if not split and weekday != weekend:
        out.append("Hari        : L = hanya Sabtu, Minggu, dan hari libur; kosong = setiap hari")
    groups = merge({t["stops"] for t in trips})
    dirs = []
    for g in groups:
        T = [t for t in trips if t["stops"] in g["pats"]]
        def ends(k):  # main terminals, farthest first
            c = collections.Counter(t["stops"][k] for t in T)
            main = [n for n in c if c[n] >= .1 * len(T)] or [c.most_common(1)[0][0]]
            return " / ".join(sorted(main, key=g["seq"].index, reverse=k < 0)[:3])
        dirs.append((T, g["seq"], "Arah %s, dari %s" % (ends(-1), ends(0))))
    dirs.sort(key=lambda x: -len(x[0]))
    out += ["", "RINGKASAN", ""]
    for n, (T, seq, label) in enumerate(dirs, 1):
        out.append("%d. %s" % (n, label))
        out.append("   Berangkat pertama %s, terakhir %s. %d perjalanan." % (hm(min(t["start"] for t in T)), hm(max(t["start"] for t in T)), len(T)))
    for n, (T, seq, label) in enumerate(dirs, 1):
        for days, tag in ((1, "Hari kerja"), (6, "Sabtu, Minggu, dan hari libur")) if split else ((7, "Setiap hari"),):
            rows = sorted((t for t in T if t["days"] & days), key=lambda t: t["start"])
            if not rows:
                continue
            head = "%d. %s (%s)" % (n, label.upper(), tag)
            out += ["", "", head, "=" * len(head), ""]
            out += block_tables([{"no": r["no"].split("/")[0], "t": r["t"], "day": "L" if r["days"] == 6 else "K" if r["days"] == 1 else ""} for r in rows], seq, not split)
    return "\n".join(out).rstrip() + "\n"


def bus_file(d, title, code):
    DAY = {7: "Setiap hari", 1: "Hari kerja", 6: "Sabtu, Minggu, dan hari libur", 4: "Minggu dan hari libur", 3: "Senin sampai Sabtu", 2: "Sabtu"}
    out = [title.upper(), "=" * len(title), "", "Sumber      : GTFS Transjakarta, Desember 2026",
           "Jam         : WIB. Semua jam adalah PERKIRAAN dari selang waktu antarbus, bukan jadwal pasti.", ""]
    var = [(d["pt"][p], w, h) for p, w, h in d["fq"] if d["pt"][p][0] == code]
    var.sort(key=lambda v: (min(x[0] for x in v[1]), v[2]))
    out += ["VARIAN RUTE", ""]
    for n, (p, w, h) in enumerate(var, 1):
        out.append("%d. %s ke %s (%s)" % (n, d["st"][p[1][0]][0], d["st"][p[1][-1]][0], h))
        for a, b, gap, days in sorted(w):
            out.append("   %s, %s-%s, tiap sekitar %d menit" % (DAY.get(days, "Hari tertentu"), hm(a), "24.00" if b >= 1439 else hm(b), gap))
    for n, (p, w, h) in enumerate(var, 1):
        head = "%d. KE %s" % (n, h.upper())
        out += ["", "", head, "=" * len(head), "", "Halte dan waktu tempuh dari halte pertama:"]
        out += ["  %3d mnt  %s" % (p[3][k] if k < len(p[1]) - 1 else p[2][k], d["st"][s][0]) for k, s in enumerate(p[1])]
        for a, b, gap, days in sorted(w):
            hours = collections.defaultdict(list)
            for t in range(a, b + 1, gap):
                hours[t // 60].append("%02d" % (t % 60))
            out += ["", "Perkiraan berangkat dari %s, %s:" % (d["st"][p[1][0]][0], DAY.get(days, "hari tertentu").lower())]
            out += ["  %02d | %s" % (H % 24, " ".join(m)) for H, m in sorted(hours.items())]
    return "\n".join(out).rstrip() + "\n"


def main():
    src = max(glob.glob("peta-kereta-jabodetabek-v.*.html"))
    html = open(src, encoding="utf-8").read()
    d = json.JSONDecoder().raw_decode(html[html.index("const SCH=") + 10:])[0]
    shutil.rmtree("assets/schedule", ignore_errors=True)
    index = collections.defaultdict(list)

    def save(folder, name, title, text):
        os.makedirs("assets/schedule/" + folder, exist_ok=True)
        with open("assets/schedule/%s/%s.txt" % (folder, name), "w", encoding="utf-8") as f:
            f.write(text)
        index[folder].append((name, title))

    done = set()
    for folder, name, title, codes, source, note in RAIL:
        save(folder, name, title, rail_file(d, title, codes, source, note))
        done |= set(codes)
    missing = {d["pt"][t[0]][0] for t in d["tr"]} - done
    assert not missing, missing
    slug = lambda s: re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")
    buses = []
    for code in {d["pt"][f[0]][0] for f in d["fq"]}:
        title = re.search(r"bl\('%s','\w+','\w+','([^']+)'" % code, html)[1]
        no, route = re.sub(r"^(BRT|TransJabodetabek) ", "", title).split(": ", 1)
        num = re.match(r"(\d*)(.*)", no)
        buses.append(((title.startswith("Trans"), num[1] == "", int(num[1] or 0), num[2]), (num[1].zfill(2) if num[1] else "") + num[2] + "-" + slug(route.replace("\u2013", " ")), title, code))
    for _, name, title, code in sorted(buses):
        save("brt", name, title.replace("\u2013", " - "), bus_file(d, title.replace("\u2013", " - "), code))
    with open("assets/schedule/README.md", "w", encoding="utf-8") as f:
        f.write("# Jadwal\n\nJadwal yang sama dengan yang ada di peta, dalam bentuk teks. Dibuat otomatis oleh `tools/export_schedule.py`.\nBukan data real-time; periksa aplikasi operator sebelum berangkat.\n")
        for folder, label in (("krl", "KRL dan KA lokal"), ("mrt", "MRT"), ("lrt", "LRT"), ("brt", "BRT dan TransJabodetabek (jam perkiraan)")):
            f.write("\n## %s\n\n" % label + "".join("- [%s](%s/%s.txt)\n" % (t, folder, n) for n, t in index[folder]))
    print({k: len(v) for k, v in index.items()})


if __name__ == "__main__":
    main()
