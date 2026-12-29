# Peta Kereta & Bus Jabodetabek

**[Buka peta](https://bayazidbh.github.io/peta-integrasi-jabodetabek/)**

Peta HTML interaktif KRL, MRT, LRT, dan BRT Jabodetabek. Satu file peta per commit,
dinamai `peta-kereta-jabodetabek-v.xx.yy.YYYYMMDDhhmmss.html` (xx major, yy minor, waktu WIB).

`index.html` mengarah ke versi terbaru.

## Latar peta

Dicoba berurutan: citra yang tertanam di file, `assets/` di repo, salinan di GitHub Pages, lalu Esri secara langsung.
Kalau semuanya gagal, peta vektor sederhana yang sudah ada di dalam HTML tetap tampil.

- **Versi offline satu file:** buka peta di web, lalu Layer > Unduh 1 file HTML. Alternatif: `python unduh_dan_gabung.py`.
- **Memperbarui citra:** jalankan workflow *Perbarui citra satelit* di tab Actions.

## Data dan lisensi


Posisi dan trase sebagian perkiraan. Jadwal bukan real-time dan berasal dari kompilasi pihak ketiga:
RiHuuang/JadwalKereta (GAPEKA 2026), rifqifdr/jakarta-transit-3d (MRT, LRT, KAI Commuter; data OSM, ODbL),
darren7753/Jakarta-Public-Transport-Dashboard (GTFS Transjakarta). 

- Citra satelit di `assets/`: [EOxCloudless](https://cloudless.eox.at) oleh EOX IT Services GmbH (memuat data Copernicus Sentinel 2024 yang dimodifikasi), [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/), hanya untuk penggunaan nonkomersial.
- Peta vektor: [Natural Earth](https://www.naturalearthdata.com), domain publik.
- Peta jalan dan cadangan satelit: Esri, dimuat langsung dari server Esri dan tidak disimpan di repo.
