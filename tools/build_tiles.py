#!/usr/bin/env python3
# Copyright (C) 2026 Bayazid B. Halim
# SPDX-License-Identifier: GPL-3.0-or-later
"""
Build the basemap tiles (run by GitHub Actions, see .github/workflows/build-tiles.yml).

  python tools/build_tiles.py satellite         Sentinel-2 cloudless 2024 (EOX) tiles, levels 2-3
  python tools/build_tiles.py vector FILE.pbf   OpenStreetMap road tiles, levels 1-4, plus assets/rail.json
  python tools/build_tiles.py index             write assets/tiles.json

Satellite level 1 is a single full image; level 4 is streamed live from Esri and never stored here.
The most detailed level is only built around the transit lines (tools/corridor.json).
"""
import json, math, os, sys, time, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from shapely import STRtree, make_valid, transform, wkb
from shapely.geometry import LineString, MultiLineString, Point, box
from shapely.ops import linemerge, polygonize, unary_union

LON0, LAT0, LON1, LAT1 = 105.85, -5.8, 107.55, -7.1  # top-left, bottom-right; must match the HTML
W, H = 2200, 1682
SCALE = 50  # map units x 50 = integers (~1.7 m)
M = 1 / 85.4  # map units per metre
SAT = {2: (8, 6), 3: (18, 14)}
VEC = {1: (1, 1), 2: (4, 3), 3: (12, 9), 4: (48, 36)}
WMS = os.environ.get("WMS_URL", "https://tiles.maps.eox.at/wms")
L1 = "assets/sentinel2-2024_105.85_-7.10_107.55_-5.80.jpg"
X = lambda lon: (lon - LON0) / (LON1 - LON0) * W
Y = lambda lat: (lat - LAT0) / (LAT1 - LAT0) * H


def corridor(km):
    with open(os.path.join(os.path.dirname(__file__), "corridor.json")) as f:
        lines = json.load(f)
    return unary_union([LineString([(X(a), Y(b)) for a, b in p]).buffer(km * 1000 * M) for p in lines if len(p) > 1])


def cells(c, r, area=None):
    for y in range(r):
        for x in range(c):
            b = box(x * W / c, y * H / r, (x + 1) * W / c, (y + 1) * H / r)
            if area is None or area.intersects(b):
                yield x, y, b


# ---------- satellite ----------
def fetch(q, dest):
    if os.path.exists(dest):
        return
    err = None
    for i in range(5):
        try:
            req = urllib.request.Request(WMS + "?" + urllib.parse.urlencode(q), headers={"User-Agent": "peta-integrasi-jabodetabek"})
            with urllib.request.urlopen(req, timeout=120) as r:
                d = r.read()
            if d[:3] == b"\xff\xd8\xff" and d[-2:] == b"\xff\xd9":
                os.makedirs(os.path.dirname(dest), exist_ok=True)
                with open(dest, "wb") as f:
                    f.write(d)
                return
            err = d[:200]
        except Exception as e:  # noqa
            err = e
        time.sleep(3 * (i + 1))
    raise RuntimeError(f"{dest}: {err}")


def satellite():
    def q(x0, y0, x1, y1, w, h):
        lon = lambda x: LON0 + x / W * (LON1 - LON0)
        lat = lambda y: LAT0 + y / H * (LAT1 - LAT0)
        return dict(service="WMS", version="1.1.1", request="GetMap", layers="s2cloudless-2024", styles="", srs="EPSG:4326",
                    bbox="%.6f,%.6f,%.6f,%.6f" % (lon(x0), lat(y1), lon(x1), lat(y0)), width=w, height=h, format="image/jpeg")
    jobs = [(q(0, 0, W, H, 3200, 2447), L1)]
    for lv, (c, r) in SAT.items():
        for x, y, b in cells(c, r, corridor(12) if lv == 3 else None):
            jobs.append((q(*b.bounds, 1024, 1024), f"assets/s/{lv}/{x}_{y}.jpg"))
    print("Satellite:", len(jobs), "files", flush=True)
    with ThreadPoolExecutor(3) as ex:
        list(ex.map(lambda k: fetch(*k), jobs))


# ---------- vector ----------
ROADS = {"motorway": "a", "motorway_link": "a", "trunk": "b", "trunk_link": "b", "primary": "c", "primary_link": "c",
         "secondary": "d", "secondary_link": "d", "tertiary": "e", "tertiary_link": "e",
         "residential": "f", "unclassified": "f", "living_street": "f"}
FROM = {"a": 1, "b": 1, "c": 2, "d": 2, "e": 3, "f": 4, "rail": 2, "river": 3}  # first level of each class
RAILS = ("rail", "light_rail", "subway")
PLACES = {"city": 0, "town": 1, "suburb": 2, "village": 3, "neighbourhood": 4}
WATER_MIN = {1: 1.5e6, 2: 2e5, 3: 2e4, 4: 2e3}  # minimum area (m2)
GREEN_MIN = {3: 4e4, 4: 4e3}
TOL = {1: 50, 2: 15, 3: 6, 4: 2.5}  # simplification (m)


def read(pbf):
    import osmium
    fab = osmium.geom.WKBFactory()
    lines, coast, water, green, places = {k: [] for k in FROM}, [], [], [], []
    tracks, stations = [], []
    xy = lambda n: (X(n.lon), Y(n.lat))
    for o in osmium.FileProcessor(pbf).with_locations().with_areas():
        t = o.tags
        if o.is_node():
            if t.get("place") in PLACES and t.get("name"):
                places.append((t["name"], *xy(o.location), PLACES[t["place"]]))
            if t.get("railway") in ("station", "halt") and t.get("name"):
                stations.append([t["name"], round(o.location.lon, 5), round(o.location.lat, 5), t.get("station") or t["railway"]])
        elif o.is_way():
            rail = t.get("railway") in RAILS
            if rail and t.get("service") not in ("yard", "spur", "siding"):
                p = [[round(n.lon, 5), round(n.lat, 5)] for n in o.nodes if n.location.valid()]
                if len(p) > 1:
                    tracks.append([RAILS.index(t["railway"]), p])
            k = ROADS.get(t.get("highway")) or ("rail" if rail and not t.get("service") else None) \
                or ("river" if t.get("waterway") in ("river", "canal") else None)
            cst = t.get("natural") == "coastline"
            if not k and not cst:
                continue
            p = [xy(n) for n in o.nodes if n.location.valid()]
            if len(p) > 1:
                (coast if cst else lines[k]).append(LineString(p))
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
            (water if a else green).append(geo)
    print({k: len(v) for k, v in lines.items()}, "coast", len(coast), "water", len(water), "green", len(green),
          "places", len(places), "tracks", len(tracks), "stations", len(stations), flush=True)
    os.makedirs("assets", exist_ok=True)
    with open("assets/rail.json", "w", encoding="utf-8") as f:
        json.dump({"tracks": tracks, "stations": stations}, f, separators=(",", ":"), ensure_ascii=False)
    return lines, coast, water, green, places


def land_from(coast):
    """Land polygons from OSM coastlines (land is on the left of the way; the map y axis is flipped)."""
    full = box(0, 0, W, H)
    if not coast:
        return full
    cut = [g for p in coast for g in parts(p.intersection(full), "LineString") if g.length]
    faces = list(polygonize(unary_union(cut + [full.exterior])))
    tree = STRtree(faces)
    votes = [0.0] * len(faces)
    for g in coast:  # original ways, whose direction is guaranteed
        c = g.coords
        for (x0, y0), (x1, y1) in zip(c, c[1:]):
            d = math.hypot(x1 - x0, y1 - y0)
            if d < 1e-9:
                continue
            nx, ny, e = (y1 - y0) / d, -(x1 - x0) / d, .002
            for s in (1, -1):
                pt = Point((x0 + x1) / 2 + s * nx * e, (y0 + y1) / 2 + s * ny * e)
                for i in tree.query(pt, "within"):
                    votes[i] += s * d
    return unary_union([m for m, s in zip(faces, votes) if s > 0])


def svg_path(g, closed):
    out = []
    for c in ([g.coords] if not closed else [r.coords for r in [g.exterior, *g.interiors]]):
        p = [(round(x * SCALE), round(y * SCALE)) for x, y in c]
        q = [p[0]] + [b for a, b in zip(p, p[1:]) if a != b]
        if len(q) < (4 if closed else 2):
            continue
        s = "M%d %dl" % q[0] + " ".join("%d %d" % (b[0] - a[0], b[1] - a[1]) for a, b in zip(q, q[1:]))
        out.append(s.replace(" -", "-") + ("z" if closed else ""))
    return "".join(out)


def parts(g, kind):
    if g.is_empty:
        return []
    return [x for x in getattr(g, "geoms", [g]) if x.geom_type == kind]


def vector(pbf):
    lines, coast, water, green, places = read(pbf)
    if not lines["a"] or not coast:
        sys.exit("Incomplete OSM data (no motorways or no coastline).")
    land = land_from(coast)
    share = land.area / (W * H)
    print("Land share: %.0f%%" % (share * 100), flush=True)
    if not .4 < share < .95:
        sys.exit("Implausible land share; the coastline is probably broken.")
    lines = {k: parts(linemerge(MultiLineString(v)), "LineString") if v else [] for k, v in lines.items()}
    m2 = M * M
    for lv, (c, r) in VEC.items():
        tol = TOL[lv] * M
        simp = lambda gs: [g for g in (x.simplify(tol) for x in gs) if not g.is_empty]
        poly = {"land": [make_valid(g) for g in simp(parts(land, "Polygon"))]}
        poly["water"] = [make_valid(g) for g in simp(a for a in water if a.area > WATER_MIN[lv] * m2)]
        if lv in GREEN_MIN:
            poly["green"] = [make_valid(g) for g in simp(a for a in green if a.area > GREEN_MIN[lv] * m2)]
        line = {k: simp(v) for k, v in lines.items() if lv >= FROM[k]}
        trees = {k: (STRtree(v), v) for k, v in {**poly, **line}.items() if v}
        n = 0
        for x, y, b in cells(c, r, corridor(5) if lv == 4 else None):
            t = {}
            for k, (tr, gs) in trees.items():
                closed = k in poly
                s = "".join(svg_path(h, closed) for i in sorted(tr.query(b, "intersects")) for u in getattr(gs[i], "geoms", [gs[i]])
                            for h in parts(u.intersection(b), "Polygon" if closed else "LineString"))
                if s:
                    t[k] = s
            x0, y0, x1, y1 = b.bounds
            p = sorted([q for q in places if x0 <= q[1] < x1 and y0 <= q[2] < y1 and q[3] <= lv], key=lambda q: q[3])
            if p:
                t["p"] = [[a, round(u, 2), round(v, 2), k] for a, u, v, k in p]
            os.makedirs(f"assets/v/{lv}", exist_ok=True)
            with open(f"assets/v/{lv}/{x}_{y}.json", "w", encoding="utf-8") as f:
                json.dump(t, f, separators=(",", ":"), ensure_ascii=False)
            n += 1
        print("Vector level", lv, n, "tiles", flush=True)


def index():
    idx = {"v": time.strftime("%Y%m%d%H%M%S", time.gmtime(time.time() + 7 * 3600)), "sat": {}, "vec": {}}
    for key, grid, root, ext in (("sat", SAT, "s", ".jpg"), ("vec", VEC, "v", ".json")):
        for lv, (c, r) in grid.items():
            d = f"assets/{root}/{lv}"
            if not os.path.isdir(d):
                continue
            nm = sorted(f for f in os.listdir(d) if f.endswith(ext))
            if nm:
                idx[key][lv] = {"c": c, "r": r, "t": [f[:-len(ext)] for f in nm], "b": sum(os.path.getsize(f"{d}/{f}") for f in nm)}
    if os.path.exists(L1):
        idx["l1"] = os.path.getsize(L1)
    with open("assets/tiles.json", "w") as f:
        json.dump(idx, f, separators=(",", ":"))
    for k in ("sat", "vec"):
        print(k, {lv: (len(i["t"]), "%.1f MB" % (i["b"] / 1e6)) for lv, i in idx[k].items()})


if __name__ == "__main__":
    a = sys.argv[1:] or ["-"]
    {"satellite": satellite, "vector": lambda: vector(a[1]), "index": index}.get(a[0], lambda: sys.exit(__doc__))()
