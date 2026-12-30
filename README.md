<p align="right"><kbd>&nbsp;<b>ID | Bahasa Indonesia</b>&nbsp;</kbd> <kbd>&nbsp;<a href="README.en.md">EN | English</a>&nbsp;</kbd></p>

# Peta Integrasi Jabodetabek

Peta interaktif transportasi umum Jabodetabek: KRL, KA lokal, LRT, MRT, BRT, sampai TransJabodetabek, termasuk jalur yang
masih direncanakan atau sedang dibangun. Bisa juga dipakai buat cek jadwal dan cari rute.

**[Buka petanya di sini](https://bayazidbh.github.io/peta-integrasi-jabodetabek/)**

<p><img src="docs/desktop.png" alt="Rute dari Cibitung ke Tangerang di desktop" width="57%"> <img src="docs/phone.png" alt="Rute yang sama di HP" width="17%"> <img src="docs/phone-line.png" alt="Halaman jalur KRL Tangerang di HP" width="17%"></p>

## Fitur

**Rute**

- Cari rute gabungan kereta dan bus, lengkap dengan transit dan jalan kakinya
- Bisa pilih mau **Berangkat** jam berapa, atau harus **Sampai** jam berapa
- Bisa susun rute sendiri: pilih keretanya, turun di mana, lalu lanjut naik apa
- Ada warning kalau transitnya mepet, plus opsi keberangkatan berikutnya
- Estimasi bus dibuat lebih longgar di jam sibuk
- Undo dan redo kalau berubah pikiran

**Jalur dan stasiun**

- Tiap jalur punya halaman sendiri: arah, jam berangkat, daftar stasiun atau halte, dan jalur lain untuk transit
- Jadwal berangkat dan tiba di semua stasiun dan halte
- Jadwal semua jalur yang sudah beroperasi juga ada dalam bentuk [file teks](assets/schedule/)
- Info singkat dan foto tiap stasiun, plus tombol ke Google Maps; datanya ada di [database stasiun](assets/stops/)

**Peta**

- Jalur yang sudah beroperasi dan yang masih rencana ada di satu peta; jalur yang sudah beroperasi mengikuti rel dan jalan aslinya
- Rute atau jalur yang dipilih di-highlight, sisanya diredupkan
- Warna jalur mengikuti warna resmi kalau memang ada
- Background bisa satelit atau peta jalan, dan makin detail saat di-zoom
- Nyaman dipakai di HP, tablet, dan desktop, dengan light mode dan dark mode
- Bisa disimpan jadi satu file HTML untuk dibuka offline

## Cara pakai

Di HP, tab **Peta**, **Rute**, dan **Jalur** ada di bagian bawah layar. Di desktop, tombol **Rute** dan **Jalur** ada di
sebelah search bar dan akan membuka panel samping.

| Mau apa? | Caranya |
|---|---|
| Cari rute | Buka **Rute**, lalu isi **Dari** dan **Ke** |
| Cari rute dari stasiun tertentu | Tap stasiunnya, lalu pilih **Rute dari sini** atau **Rute ke sini** |
| Atur jam berangkat atau jam sampai | Di **Rute**, pilih **Berangkat** atau **Sampai**, lalu atur hari dan jamnya |
| Naik kereta saja atau bus saja | Di **Rute**, ganti **Semua moda** |
| Susun rute sendiri | Di **Rute**, tap **Susun sendiri per kereta**, atau tap salah satu jam di panel stasiun |
| Undo atau redo | Tap ikon panah di kanan atas halaman **Rute** |
| Lihat detail satu jalur | Buka **Jalur**, lalu cari atau pilih jalurnya |
| Lihat jadwal di stasiun | Tap stasiunnya, lalu pilih **Berangkat** atau **Tiba** |
| Lihat info dan foto stasiun | Tap stasiunnya, lalu tap **(i)** |
| Buka lokasinya di Google Maps | Tap stasiun atau haltenya, lalu tap ikon pin |
| Cek jadwal di hari atau jam lain | Tap tombol dengan ikon jam |
| Cari stasiun atau halte | Ketik namanya di search bar |
| Tampilkan atau sembunyikan moda | Tap **KRL**, **LRT**, **MRT**, atau **BRT** |
| Lihat jalur yang masih rencana | Nyalakan **Rencana**; yang muncul mengikuti moda yang aktif |
| Pakai tampilan siap pakai | Tap **Preset** |
| Pilih jalur satu per satu atau ganti background | Tap **Layer** |
| Geser dan zoom | Drag untuk geser; pinch, scroll, double tap, atau tombol + dan − untuk zoom |
| Balik ke tampilan awal | Tap tombol di bawah − |
| Refresh di HP | Geser peta sampai ujung utara, tarik ke bawah, lalu lepas |
| Munculkan lagi address bar di Android | Zoom out lagi saat peta sudah paling jauh, atau tap tombol di bawah − |
| Simpan untuk offline | **Layer** > **Simpan untuk offline** |

Shortcut keyboard: `/` untuk search, `+` dan `-` untuk zoom, `0` untuk reset, tombol panah untuk geser, `Esc` untuk menutup,
`Ctrl+Z` dan `Ctrl+Y` untuk undo dan redo rute.

## Soal jadwal dan estimasi

- **Jadwalnya bukan real-time.** Tetap cek aplikasi operator sebelum berangkat.
- **Bus:** jam dengan tanda ± adalah estimasi dari jarak waktu antarbus, bukan jadwal pasti.
- **TransJabodetabek:** waktu tempuh di jalan tol dihitung ulang, karena di data aslinya terlalu lama. Hasilnya dicocokkan dengan
  waktu tempuh yang diberitakan untuk B51, D41, P11, dan T31.
- **Transit mepet:** transit di bawah 5 menit diberi tanda ⚠️. Tanda ini juga muncul kalau waktunya hampir habis untuk jalan kaki.
- **Jalan kaki:** dihitung dari jarak garis lurus antarstasiun, jadi aslinya bisa lebih lama.
- **Jam sibuk:** di hari kerja pukul 06.00–09.00 dan 16.00–20.00, bus dianggap bisa telat sampai 20% di jalur BRT dan 50%
  untuk TransJabodetabek. Ini cuma asumsi, bukan data lalu lintas.
- **Jalur rencana:** garisnya putus-putus dan posisinya masih perkiraan. Stasiunnya baru bisa dipilih di **Rute** kalau
  **Rencana** menyala, dan jadwalnya memang belum ada.

## Sumber data

Jadwal

- KRL dan KA Bandara: [RiHuuang/JadwalKereta](https://github.com/RiHuuang/JadwalKereta) (GAPEKA 2026)
- Merak, Walahar, dan Jatiluhur: tabel GAPEKA 2026 di [168railway](https://168railway.com/gapeka-2026/krl)
- KA Pangrango: [BTHunter](https://bthunter.live/jadwal-kereta/pangrango) (GAPEKA 2026)
- LRT Jakarta: [ModaHub](https://modahub.petakpeta.com/rute/lrtj/LRT_JAKARTA/kelapa-gading-manggarai)
- MRT: [rifqifdr/jakarta-transit-3d](https://github.com/rifqifdr/jakarta-transit-3d), © 2026 Rifqi Fadhlurrakhman, Lisensi MIT
- LRT Jabodebek: [gtfs-lrt-jabodebek](https://github.com/MuhammadNafishZaldinanda/gtfs-lrt-jabodebek), © 2026 Muhammad Nafish Zaldinanda, Lisensi MIT
- Transjakarta: salinan GTFS dari [darren7753/Jakarta-Public-Transport-Dashboard](https://github.com/darren7753/Jakarta-Public-Transport-Dashboard)
- Jarak waktu bus B25, B51, D41, dan S61 di jam ramai dan sepi mengikuti pemberitaan saat rutenya diluncurkan

Info stasiun

- Posisi, kode, alamat, dan ketinggian: © kontributor OpenStreetMap (ODbL), dari salinan di
  [rifqifdr/jakarta-transit-3d](https://github.com/rifqifdr/jakarta-transit-3d)
- Ringkasan: Wikipedia bahasa Indonesia, CC BY-SA 4.0
- Foto: Wikimedia Commons; nama fotografer dan lisensinya tertulis di bawah tiap foto

Warna jalur

- KRL, MRT, dan LRT: pedoman wayfinding DKI Jakarta (Kepgub 31/2022), dari salinan di
  [rifqifdr/jakarta-transit-3d](https://github.com/rifqifdr/jakarta-transit-3d)
- Bus: GTFS Transjakarta
- KA Bandara, Merak, Walahar, Jatiluhur, Pangrango, dan jalur MRT rencana selain Utara–Selatan: warna pilihan sendiri

Peta

- Jalan, rel, dan nama tempat: © kontributor [OpenStreetMap](https://www.openstreetmap.org/copyright), ODbL, lewat [Geofabrik](https://download.geofabrik.de)
- Citra satelit: [EOxCloudless](https://cloudless.eox.at) oleh EOX IT Services GmbH (memuat data Copernicus Sentinel 2024 yang dimodifikasi), [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/)
- Satelit di level zoom paling detail: Esri World Imagery, di-load langsung dari Esri
- Peta cadangan (versi simpel): [Natural Earth](https://www.naturalearthdata.com)

## Lisensi

Source code © 2026 Bayazid B. Halim, dengan lisensi [GNU GPL v3.0 atau versi setelahnya](LICENSE).
Data peta dan jadwal tidak termasuk; lisensinya mengikuti sumber masing-masing di atas.
