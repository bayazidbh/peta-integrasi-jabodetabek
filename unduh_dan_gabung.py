#!/usr/bin/env python3
"""
Unduh citra satelit Sentinel-2 cloudless 2024 (EOX, CC BY-NC-SA 4.0) ke assets/,
lalu buat satu file HTML offline dengan citra tertanam. Hanya butuh Python 3.

  python unduh_dan_gabung.py                 unduh lalu gabungkan
  python unduh_dan_gabung.py --hanya-unduh   unduh saja (dipakai GitHub Actions)
  python unduh_dan_gabung.py --skip-download gabungkan dengan citra yang sudah ada
"""
import argparse, base64, os, re, sys, urllib.parse, urllib.request

BBOX = "105.85,-7.10,107.55,-5.80"  # harus sama dengan batas peta di HTML
SIZE = (3200, 2447)
WMS = os.environ.get("WMS_URL", "https://tiles.maps.eox.at/wms")
LAYERS = ["s2cloudless-2024", "s2cloudless-2024_3857"]
ASSET = "assets/satelit-sentinel2-2024_%s.jpg" % BBOX.replace(",", "_")


def download():
    for layer in LAYERS:
        q = dict(service="WMS", version="1.1.1", request="GetMap", layers=layer, styles="",
                 srs="EPSG:4326", bbox=BBOX, width=SIZE[0], height=SIZE[1], format="image/jpeg")
        print("Mengunduh", layer, "...", flush=True)
        try:
            req = urllib.request.Request(WMS + "?" + urllib.parse.urlencode(q),
                                         headers={"User-Agent": "peta-integrasi-jabodetabek"})
            with urllib.request.urlopen(req, timeout=180) as r:
                data = r.read()
        except Exception as e:  # noqa
            print("  gagal:", e)
            continue
        if data[:3] != b"\xff\xd8\xff" or len(data) < 100_000:
            print("  bukan citra yang valid:", data[:300])
            continue
        os.makedirs("assets", exist_ok=True)
        with open(ASSET, "wb") as f:
            f.write(data)
        print("  OK %.1f MB -> %s" % (len(data) / 1e6, ASSET))
        return
    sys.exit("Citra tidak berhasil diunduh.")


def merge():
    found = [f for f in os.listdir(".") if re.fullmatch(r"peta-kereta-jabodetabek-v\.\d+\.\d+\.\d{14}\.html", f)]
    if not found:
        sys.exit("File peta-kereta-jabodetabek-v.xx.yy.YYYYMMDDhhmmss.html tidak ada di folder ini.")
    src = max(found, key=lambda f: [int(n) for n in re.findall(r"\d+", f)])
    with open(ASSET, "rb") as f:
        uri = "data:image/jpeg;base64," + base64.b64encode(f.read()).decode("ascii")
    with open(src, encoding="utf-8") as f:
        html = f.read()
    p = html.index('<svg id="m"')
    out = src[:-5] + "-offline.html"
    with open(out, "w", encoding="utf-8") as f:
        f.write(html[:p] + '<script>window.EMBED={sat:"%s"}</script>\n' % uri + html[p:])
    print("Selesai:", out)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--hanya-unduh", action="store_true")
    ap.add_argument("--skip-download", action="store_true")
    a = ap.parse_args()
    if not a.skip_download:
        download()
    if not a.hanya_unduh:
        merge()
