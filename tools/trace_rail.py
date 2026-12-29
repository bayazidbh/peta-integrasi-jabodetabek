#!/usr/bin/env python3
# Copyright (C) 2026 Bayazid B. Halim
# SPDX-License-Identifier: GPL-3.0-or-later
"""
Trace the map's rail lines along real OSM tracks.

  python tools/trace_rail.py LINES.json OUT.json

LINES.json: {line_id: {"kinds": [0 rail, 1 light_rail, 2 subway], "paths": [[[name, lat, lon], ...]], "approx": bool}}
OUT.json:   {line_id: {"geo": [[[lat, lon], ...] per path], "st": {name: [lat, lon]}}}
Station pairs without a plausible track stay straight.
"""
import heapq, json, math, re, sys
from collections import defaultdict

KX, KY = 110.6e3 * math.cos(math.radians(6.4)), 110.6e3
ALIAS = {"soekarnohatta": "bandarasoekarnohatta"}  # map name -> OSM name
norm = lambda s: re.sub(r"[^a-z0-9]", "", re.sub(r"^(stasiun|halte)\s+", "", s.lower()))
xy = lambda lon, lat: (lon * KX, lat * KY)
dist = lambda a, b: math.hypot(a[0] - b[0], a[1] - b[1])


class Graph:
    """Track graph with ~25 m vertices; nearby parallel tracks are linked at a penalty (stands in for crossovers)."""

    def __init__(self, tracks, kinds):
        self.p, self.e, idx = [], defaultdict(list), {}
        def node(q, key=None):
            if key is not None and key in idx:
                return idx[key]
            self.p.append(q)
            if key is not None:
                idx[key] = len(self.p) - 1
            return len(self.p) - 1
        for kind, line in tracks:
            if kind not in kinds:
                continue
            prev = None
            for c in line:
                n = node(xy(*c), tuple(c))
                if prev is not None and prev != n:
                    a, b = self.p[prev], self.p[n]
                    k = max(1, int(dist(a, b) // 25))
                    last = prev
                    for i in range(1, k + 1):
                        m = n if i == k else node((a[0] + (b[0] - a[0]) * i / k, a[1] + (b[1] - a[1]) * i / k))
                        w = dist(self.p[last], self.p[m])
                        self.e[last].append((m, w)); self.e[m].append((last, w))
                        last = m
                prev = n
        self.cell = defaultdict(list)
        for i, q in enumerate(self.p):
            self.cell[int(q[0] // 100), int(q[1] // 100)].append(i)
        for i, q in enumerate(self.p):
            for j in self.near(q, 20):
                if j > i:
                    w = 60 + 3 * dist(q, self.p[j])
                    self.e[i].append((j, w)); self.e[j].append((i, w))

    def near(self, q, r):
        c, k = (int(q[0] // 100), int(q[1] // 100)), int(r // 100) + 1
        return [i for x in range(c[0] - k, c[0] + k + 1) for y in range(c[1] - k, c[1] + k + 1) for i in self.cell.get((x, y), ()) if dist(self.p[i], q) <= r]

    def route(self, a, b, limit):
        src = {i: 2 * dist(self.p[i], a) for i in self.near(a, 250)}
        dst = {i: 2 * dist(self.p[i], b) for i in self.near(b, 250)}
        if not src or not dst:
            return None
        d, prev, q, best, end = dict(src), {}, [(w, i) for i, w in src.items()], limit, None
        heapq.heapify(q)
        while q:
            w, i = heapq.heappop(q)
            if w > d[i]:
                continue
            if w >= best:
                break
            if i in dst and w + dst[i] < best:
                best, end = w + dst[i], i
            for j, c in self.e[i]:
                if w + c < d.get(j, 1e18):
                    d[j] = w + c; prev[j] = i
                    heapq.heappush(q, (w + c, j))
        if end is None:
            return None
        out = [end]
        while out[-1] in prev:
            out.append(prev[out[-1]])
        return [self.p[i] for i in reversed(out)]


def simplify(p, tol):
    if len(p) < 3:
        return p
    (x1, y1), (x2, y2) = p[0], p[-1]
    dx, dy = x2 - x1, y2 - y1
    L = math.hypot(dx, dy)
    d = [abs(dy * (x - x1) - dx * (y - y1)) / L if L else math.hypot(x - x1, y - y1) for x, y in p[1:-1]]
    i = max(range(len(d)), key=d.__getitem__)
    return [p[0], p[-1]] if d[i] <= tol else simplify(p[:i + 2], tol)[:-1] + simplify(p[i + 1:], tol)


def main(src, dest):
    sys.setrecursionlimit(20000)
    rail = json.load(open("assets/rail.json", encoding="utf-8"))
    osm = defaultdict(list)
    for name, lon, lat, _ in rail["stations"]:
        osm[norm(name)].append(xy(lon, lat))
    graphs, out = {}, {}
    for lid, L in json.load(open(src, encoding="utf-8")).items():
        kinds = tuple(L["kinds"])
        g = graphs.get(kinds) or graphs.setdefault(kinds, Graph(rail["tracks"], kinds))
        geo, st, miss, n = [], {}, [], 0
        for path in L["paths"]:
            pts = []
            for name, lat, lon in path:
                q = xy(lon, lat)
                if name == "~":
                    continue
                far = not g.near(q, 250)
                if L["approx"] or far:  # approximate stop: use the OSM station of the same name
                    k = norm(name)
                    c = [o for o in osm.get(ALIAS.get(k, k), []) if dist(o, q) < 12000]
                    if c:
                        q = min(c, key=lambda o: dist(o, q))
                        st[name] = [round(q[1] / KY, 5), round(q[0] / KX, 5)]
                    else:
                        print("  no OSM station:", lid, name)
                        if far and kinds == (0,):  # route past it
                            continue
                pts.append((name, q))
            line = [pts[0][1]]
            for (na, a), (nb, b) in zip(pts, pts[1:]):
                s = dist(a, b); n += 1
                r = g.route(a, b, 1200 + s * 1.8) or g.route(a, b, 1200 + s * 3.5)  # second try allows long detours
                if r:
                    line += r
                else:
                    miss.append(na + "-" + nb)
                    line.append(b)
            for name, q in pts:  # put the stop on the track
                c = min(line[1:], key=lambda o: dist(o, q), default=q)
                if dist(c, q) <= 300:
                    st[name] = [round(c[1] / KY, 5), round(c[0] / KX, 5)]
            geo.append([[round(y / KY, 5), round(x / KX, 5)] for x, y in simplify(line[1:] if len(line) > 2 else line, 4)])
        out[lid] = {"geo": geo, "st": st}
        print(lid, "segments", n, "straight", miss, "points", sum(map(len, geo)), flush=True)
    json.dump(out, open(dest, "w"), separators=(",", ":"))


if __name__ == "__main__":
    main(*sys.argv[1:3])
