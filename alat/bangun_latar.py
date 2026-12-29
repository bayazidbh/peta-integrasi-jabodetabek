#!/usr/bin/env python3
"""
Bangun ubin latar peta (dijalankan oleh GitHub Actions, lihat .github/workflows/citra-satelit.yml).

  python alat/bangun_latar.py satelit           ubin Sentinel-2 cloudless 2024 (EOX), level 2-3
  python alat/bangun_latar.py vektor FILE.pbf   ubin jalan OpenStreetMap, level 1-4
  python alat/bangun_latar.py indeks            tulis assets/latar.json

Satelit level 1 = satu gambar utuh, level 4 = Esri langsung (tidak disimpan di repo).
Level paling rinci hanya dibuat di sekitar jalur transportasi (alat/koridor.json).
"""
import json, math, os, sys, time, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from shapely import STRtree, make_valid, transform, wkb
from shapely.geometry import LineString, MultiLineString, Point, box
from shapely.ops import linemerge, polygonize, unary_union

LON0, LAT0, LON1, LAT1 = 105.85, -5.8, 107.55, -7.1  # kiri-atas, kanan-bawah; sama dengan HTML
W, H = 2200, 1682
SKALA = 50  # satuan peta x 50 = bilangan bulat (~1,7 m)
M = 1 / 85.4  # satuan peta per meter
SAT = {2: (8, 6), 3: (18, 14)}
VEK = {1: (1, 1), 2: (4, 3), 3: (12, 9), 4: (48, 36)}
WMS = os.environ.get("WMS_URL", "https://tiles.maps.eox.at/wms")
L1 = "assets/satelit-sentinel2-2024_105.85_-7.10_107.55_-5.80.jpg"
X = lambda lon: (lon - LON0) / (LON1 - LON0) * W
Y = lambda lat: (lat - LAT0) / (LAT1 - LAT0) * H


def koridor(km):
    with open(os.path.join(os.path.dirname(__file__), "koridor.json")) as f:
        jalur = json.load(f)
    return unary_union([LineString([(X(a), Y(b)) for a, b in p]).buffer(km * 1000 * M) for p in jalur if len(p) > 1])


def petak(c, r, area=None):
    for y in range(r):
        for x in range(c):
            b = box(x * W / c, y * H / r, (x + 1) * W / c, (y + 1) * H / r)
            if area is None or area.intersects(b):
                yield x, y, b


# ---------- satelit ----------
def ambil(q, tujuan):
    if os.path.exists(tujuan):
        return
    err = None
    for i in range(5):
        try:
            req = urllib.request.Request(WMS + "?" + urllib.parse.urlencode(q), headers={"User-Agent": "peta-integrasi-jabodetabek"})
            with urllib.request.urlopen(req, timeout=120) as r:
                d = r.read()
            if d[:3] == b"\xff\xd8\xff" and d[-2:] == b"\xff\xd9":
                os.makedirs(os.path.dirname(tujuan), exist_ok=True)
                with open(tujuan, "wb") as f:
                    f.write(d)
                return
            err = d[:200]
        except Exception as e:  # noqa
            err = e
        time.sleep(3 * (i + 1))
    raise RuntimeError(f"{tujuan}: {err}")


def satelit():
    def q(x0, y0, x1, y1, w, h):
        lon = lambda x: LON0 + x / W * (LON1 - LON0)
        lat = lambda y: LAT0 + y / H * (LAT1 - LAT0)
        return dict(service="WMS", version="1.1.1", request="GetMap", layers="s2cloudless-2024", styles="", srs="EPSG:4326",
                    bbox="%.6f,%.6f,%.6f,%.6f" % (lon(x0), lat(y1), lon(x1), lat(y0)), width=w, height=h, format="image/jpeg")
    kerja = [(q(0, 0, W, H, 3200, 2447), L1)]
    for lv, (c, r) in SAT.items():
        for x, y, b in petak(c, r, koridor(12) if lv == 3 else None):
            kerja.append((q(*b.bounds, 1024, 1024), f"assets/s/{lv}/{x}_{y}.jpg"))
    print("Satelit:", len(kerja), "berkas", flush=True)
    with ThreadPoolExecutor(3) as ex:
        list(ex.map(lambda k: ambil(*k), kerja))


# ---------- vektor ----------
KELAS = {"motorway": "a", "motorway_link": "a", "trunk": "b", "trunk_link": "b", "primary": "c", "primary_link": "c",
         "secondary": "d", "secondary_link": "d", "tertiary": "e", "tertiary_link": "e",
         "residential": "f", "unclassified": "f", "living_street": "f"}
MULAI = {"a": 1, "b": 1, "c": 2, "d": 2, "e": 3, "f": 4, "rel": 2, "sungai": 3}  # level pertama tiap kelas
TEMPAT = {"city": 0, "town": 1, "suburb": 2, "village": 3, "neighbourhood": 4}
AIR_MIN = {1: 1.5e6, 2: 2e5, 3: 2e4, 4: 2e3}  # luas minimum (m2)
HIJAU_MIN = {3: 4e4, 4: 4e3}
TOL = {1: 50, 2: 15, 3: 6, 4: 2.5}  # penyederhanaan (m)


def baca(pbf):
    import osmium
    fab = osmium.geom.WKBFactory()
    garis, pantai, air, hijau, tempat = {k: [] for k in MULAI}, [], [], [], []
    xy = lambda n: (X(n.lon), Y(n.lat))
    for o in osmium.FileProcessor(pbf).with_locations().with_areas():
        t = o.tags
        if o.is_node():
            if t.get("place") in TEMPAT and t.get("name"):
                tempat.append((t["name"], *xy(o.location), TEMPAT[t["place"]]))
        elif o.is_way():
            k = KELAS.get(t.get("highway")) or ("rel" if t.get("railway") in ("rail", "light_rail", "subway") and not t.get("service") else None) \
                or ("sungai" if t.get("waterway") in ("river", "canal") else None)
            cst = t.get("natural") == "coastline"
            if not k and not cst:
                continue
            p = [xy(n) for n in o.nodes if n.location.valid()]
            if len(p) > 1:
                (pantai if cst else garis[k]).append(LineString(p))
        elif o.is_area():
            a = t.get("natural") == "water" or t.get("landuse") in ("reservoir", "basin") or t.get("waterway") == "riverbank"
            g = t.get("leisure") in ("park", "golf_course", "nature_reserve") or t.get("landuse") in ("forest", "cemetery") or t.get("natural") == "wood"
            if not a and not g:
                continue
            try:
                geo = wkb.loads(fab.create_multipolygon(o), hex=True)
            except RuntimeError:
                continue
            geo = transform(geo, lambda c: np.column_stack([X(c[:, 0]), Y(c[:, 1])]))
            (air if a else hijau).append(geo)
    print({k: len(v) for k, v in garis.items()}, "pantai", len(pantai), "air", len(air), "hijau", len(hijau), "tempat", len(tempat), flush=True)
    return garis, pantai, air, hijau, tempat


def daratan(pantai):
    """Poligon darat dari garis pantai OSM (darat ada di kiri arah garis; sumbu y peta terbalik)."""
    peta = box(0, 0, W, H)
    if not pantai:
        return peta
    potong = [g for p in pantai for g in getattr(p.intersection(peta), "geoms", [p.intersection(peta)]) if g.geom_type == "LineString" and g.length]
    muka = list(polygonize(unary_union(potong + [peta.exterior])))
    pohon = STRtree(muka)
    suara = [0.0] * len(muka)
    for g in pantai:  # garis asli, karena arahnya pasti terjaga
        c = g.coords
        for (x0, y0), (x1, y1) in zip(c, c[1:]):
            d = math.hypot(x1 - x0, y1 - y0)
            if d < 1e-9:
                continue
            nx, ny, e = (y1 - y0) / d, -(x1 - x0) / d, .002
            for s in (1, -1):
                pt = Point((x0 + x1) / 2 + s * nx * e, (y0 + y1) / 2 + s * ny * e)
                for i in pohon.query(pt, "within"):
                    suara[i] += s * d
    return unary_union([m for m, s in zip(muka, suara) if s > 0])


def jalur_svg(g, tutup):
    out = []
    for c in ([g.coords] if not tutup else [r.coords for r in [g.exterior, *g.interiors]]):
        p = [(round(x * SKALA), round(y * SKALA)) for x, y in c]
        q = [p[0]] + [b for a, b in zip(p, p[1:]) if a != b]
        if len(q) < (4 if tutup else 2):
            continue
        s = "M%d %dl" % q[0] + " ".join("%d %d" % (b[0] - a[0], b[1] - a[1]) for a, b in zip(q, q[1:]))
        out.append(s.replace(" -", "-") + ("z" if tutup else ""))
    return "".join(out)


def bagian(g, jenis):
    if g.is_empty:
        return []
    return [x for x in getattr(g, "geoms", [g]) if x.geom_type == jenis]


def vektor(pbf):
    garis, pantai, air, hijau, tempat = baca(pbf)
    if not garis["a"] or not pantai:
        sys.exit("Data OSM tidak lengkap (jalan tol atau garis pantai kosong).")
    darat = daratan(pantai)
    porsi = darat.area / (W * H)
    print("Porsi daratan: %.0f%%" % (porsi * 100), flush=True)
    if not .4 < porsi < .95:
        sys.exit("Porsi daratan tidak masuk akal; garis pantai kemungkinan terputus.")
    garis = {k: bagian(linemerge(MultiLineString(v)), "LineString") if v else [] for k, v in garis.items()}
    m2 = M * M
    for lv, (c, r) in VEK.items():
        tol = TOL[lv] * M
        sed = lambda gs: [g for g in (x.simplify(tol) for x in gs) if not g.is_empty]
        bid = {"darat": [make_valid(g) for g in sed(bagian(darat, "Polygon"))]}
        bid["air"] = [make_valid(g) for g in sed(a for a in air if a.area > AIR_MIN[lv] * m2)]
        if lv in HIJAU_MIN:
            bid["hijau"] = [make_valid(g) for g in sed(a for a in hijau if a.area > HIJAU_MIN[lv] * m2)]
        lin = {k: sed(v) for k, v in garis.items() if lv >= MULAI[k]}
        pohon = {k: (STRtree(v), v) for k, v in {**bid, **lin}.items() if v}
        n = 0
        for x, y, b in petak(c, r, koridor(5) if lv == 4 else None):
            t = {}
            for k, (tr, gs) in pohon.items():
                poli = k in bid
                s = "".join(jalur_svg(h, poli) for i in sorted(tr.query(b, "intersects")) for u in getattr(gs[i], "geoms", [gs[i]])
                            for h in bagian(u.intersection(b), "Polygon" if poli else "LineString"))
                if s:
                    t[k] = s
            x0, y0, x1, y1 = b.bounds
            p = sorted([q for q in tempat if x0 <= q[1] < x1 and y0 <= q[2] < y1 and q[3] <= lv], key=lambda q: q[3])
            if p:
                t["p"] = [[a, round(u, 2), round(v, 2), k] for a, u, v, k in p]
            os.makedirs(f"assets/v/{lv}", exist_ok=True)
            with open(f"assets/v/{lv}/{x}_{y}.json", "w", encoding="utf-8") as f:
                json.dump(t, f, separators=(",", ":"), ensure_ascii=False)
            n += 1
        print("Vektor level", lv, n, "ubin", flush=True)


def indeks():
    idx = {"v": time.strftime("%Y%m%d%H%M%S", time.gmtime(time.time() + 7 * 3600)), "s": {}, "v_": {}}
    for kunci, grid, akar, ext in (("s", SAT, "s", ".jpg"), ("v_", VEK, "v", ".json")):
        for lv, (c, r) in grid.items():
            d = f"assets/{akar}/{lv}"
            if not os.path.isdir(d):
                continue
            nm = sorted(f for f in os.listdir(d) if f.endswith(ext))
            if nm:
                idx[kunci][lv] = {"c": c, "r": r, "t": [f[:-len(ext)] for f in nm], "b": sum(os.path.getsize(f"{d}/{f}") for f in nm)}
    if os.path.exists(L1):
        idx["l1"] = os.path.getsize(L1)
    with open("assets/latar.json", "w") as f:
        json.dump(idx, f, separators=(",", ":"))
    for k in ("s", "v_"):
        print(k, {lv: (len(i["t"]), "%.1f MB" % (i["b"] / 1e6)) for lv, i in idx[k].items()})


if __name__ == "__main__":
    a = sys.argv[1:] or ["-"]
    {"satelit": satelit, "vektor": lambda: vektor(a[1]), "indeks": indeks}.get(a[0], lambda: sys.exit(__doc__))()
