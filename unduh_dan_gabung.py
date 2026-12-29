#!/usr/bin/env python3
"""
Unduh gambar latar (satelit + peta simpel) dari server.arcgisonline.com,
lalu (opsional) tanamkan ke peta HTML agar bisa dibuka OFFLINE.

Cara pakai (Windows / macOS / Linux, butuh Python 3, tanpa library tambahan):
  1. Taruh file ini satu folder dengan peta-kereta-jabodetabek-v.xx.yy.YYYYMMDDhhmmss.html
  2. Jalankan:   python unduh_dan_gabung.py
  Hasil: sat.jpg, map.jpg, dan peta-kereta-jabodetabek-v.xx.yy.YYYYMMDDhhmmss-offline.html

Opsi:
  --skip-download   pakai sat.jpg / map.jpg yang sudah ada
  --html NAMA.html  nama file HTML sumber (default: versi tertinggi di folder ini)

Kalau tidak mau menggabung sendiri, unggah sat.jpg dan map.jpg ke chat Claude.
Batas peta harus sama dengan peta: 105.85,-7.1,107.55,-5.8 (lon/lat), ukuran 2200x1682.
"""
import argparse, base64, os, re, sys, time, urllib.request

BBOX = "105.85,-7.1,107.55,-5.8"
SIZE = "2200,1682"
BASE = "https://server.arcgisonline.com/ArcGIS/rest/services/{svc}/MapServer/export"
QS = "?bbox={bbox}&bboxSR=4326&imageSR=4326&size={size}&format=jpg&f=image"
JOBS = {  # berkas -> layanan (urutan = cadangan)
    "sat.jpg": ["World_Imagery"],
    "map.jpg": ["World_Street_Map", "World_Topo_Map"],
}
UA = {"User-Agent": "Mozilla/5.0 (peta-kereta-jabodetabek)"}


def fetch(url, tries=3):
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=120) as r:
                data = r.read()
                ctype = r.headers.get("Content-Type", "")
            if data[:3] == b"\xff\xd8\xff" or "image" in ctype:
                return data
            last = "bukan gambar: " + data[:200].decode("utf-8", "ignore")
        except Exception as e:  # noqa
            last = str(e)
        time.sleep(2 * (i + 1))
    raise RuntimeError(last)


def download():
    for fname, services in JOBS.items():
        ok = False
        for svc in services:
            url = (BASE + QS).format(svc=svc, bbox=BBOX, size=SIZE)
            print(f"Mengunduh {fname} dari {svc} ...", flush=True)
            try:
                data = fetch(url)
            except Exception as e:  # noqa
                print("  gagal:", e)
                continue
            with open(fname, "wb") as f:
                f.write(data)
            print(f"  OK  {len(data)/1e6:.1f} MB")
            ok = True
            break
        if not ok:
            sys.exit(f"Gagal mengunduh {fname}. Cek koneksi/firewall ke server.arcgisonline.com.")


def latest_html():
    found = [f for f in os.listdir(".") if re.fullmatch(r"peta-kereta-jabodetabek-v\.\d+\.\d+\.\d{14}\.html", f)]
    if not found:
        return "peta-kereta-jabodetabek-v.xx.yy.YYYYMMDDhhmmss.html"
    return max(found, key=lambda f: [int(n) for n in re.findall(r"\d+", f)])


def merge(html_name):
    out_name = os.path.splitext(html_name)[0] + "-offline.html"
    if not os.path.exists(html_name):
        print(f"({html_name} tidak ditemukan; lewati penggabungan. Unggah sat.jpg & map.jpg ke chat saja.)")
        return
    uri = {}
    for k in ("sat", "map"):
        with open(f"{k}.jpg", "rb") as f:
            uri[k] = "data:image/jpeg;base64," + base64.b64encode(f.read()).decode("ascii")
    src = open(html_name, encoding="utf-8").read()
    new = ("const BASE={sat:{n:'Satelit',u:['%s']},map:{n:'Peta simpel',u:['%s']}};"
           % (uri["sat"], uri["map"]))
    out, n = re.subn(r"const BASE=\{.*?\};\n", lambda m: new + "\n", src, count=1, flags=re.S)
    if n != 1:
        sys.exit("Baris 'const BASE=' tidak ditemukan di HTML; file mungkin sudah berubah.")
    with open(out_name, "w", encoding="utf-8") as f:
        f.write(out)
    print(f"Selesai: {out_name} ({len(out)/1e6:.1f} MB) - bisa dibuka tanpa internet.")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--skip-download", action="store_true")
    ap.add_argument("--html", default=None)
    a = ap.parse_args()
    if not a.skip_download:
        download()
    merge(a.html or latest_html())
