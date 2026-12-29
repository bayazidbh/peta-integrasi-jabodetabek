# Peta Kereta & Bus Jabodetabek

**[Buka peta](https://bayazidbh.github.io/peta-integrasi-jabodetabek/)**

Peta HTML interaktif KRL, MRT, LRT, dan BRT Jabodetabek. Satu file peta per commit,
dinamai `peta-kereta-jabodetabek-v.xx.yy.YYYYMMDDhhmmss.html` (xx major, yy minor, waktu WIB).

`index.html` mengarah ke versi terbaru.

## Latar peta

Dua mode (satelit dan peta jalan), masing-masing 4 level resolusi yang dimuat sesuai zoom:

| Level | Satelit | Peta jalan |
|---|---|---|
| 1 | Sentinel-2, 59 m/piksel | Jalan tol dan arteri |
| 2 | Sentinel-2, 23 m/piksel | + jalan utama dan sekunder, rel |
| 3 | Sentinel-2, 10 m/piksel (sekitar jalur) | + jalan kolektor, sungai, taman |
| 4 | Esri World Imagery langsung (perlu internet) | + jalan permukiman (sekitar jalur) |

Ubin dibuat `alat/bangun_latar.py` lewat workflow *Bangun latar peta* di tab Actions. Kalau ubin tidak tersedia,
peta memakai Esri secara langsung, lalu peta vektor sederhana yang tertanam di HTML.

**Versi offline satu file:** buka peta di web, lalu Layer > Offline.

## Data dan lisensi


Posisi dan trase sebagian perkiraan. Jadwal bukan real-time dan berasal dari kompilasi pihak ketiga:
RiHuuang/JadwalKereta (GAPEKA 2026), rifqifdr/jakarta-transit-3d (MRT, LRT, KAI Commuter; data OSM, ODbL),
darren7753/Jakarta-Public-Transport-Dashboard (GTFS Transjakarta). 

- Citra satelit di `assets/`: [EOxCloudless](https://cloudless.eox.at) oleh EOX IT Services GmbH (memuat data Copernicus Sentinel 2024 yang dimodifikasi), [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/), hanya untuk penggunaan nonkomersial.
- Peta jalan di `assets/v/`: © kontributor [OpenStreetMap](https://www.openstreetmap.org/copyright), ODbL, diolah dari ekstrak [Geofabrik](https://download.geofabrik.de).
- Peta vektor cadangan: [Natural Earth](https://www.naturalearthdata.com), domain publik.
- Satelit level 4 dan cadangan: Esri, dimuat langsung dari server Esri dan tidak disimpan di repo.
