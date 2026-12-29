<p align="right"><kbd>&nbsp;<b>ID | Bahasa Indonesia</b>&nbsp;</kbd> <kbd>&nbsp;<a href="README.en.md">EN | English</a>&nbsp;</kbd></p>

# Peta Integrasi Jabodetabek

Peta interaktif kereta dan bus Jabodetabek: KRL, KA lokal, LRT, MRT, BRT, dan TransJabodetabek, termasuk jalur yang
masih direncanakan atau dibangun. Dilengkapi jadwal, perencana rute, dan halaman untuk setiap jalur yang beroperasi.

**[Buka peta](https://bayazidbh.github.io/peta-integrasi-jabodetabek/)**

<p><img src="docs/desktop.png" alt="Rute dari Cibitung ke Tangerang di PC" width="57%"> <img src="docs/phone.png" alt="Rute yang sama di HP" width="17%"> <img src="docs/phone-line.png" alt="Halaman jalur KRL Tangerang di HP" width="17%"></p>

## Fitur

**Rute**

- Mencari rute gabungan kereta dan bus, lengkap dengan transit dan jalan kaki
- Waktu bisa dihitung dari jam **Berangkat** atau jam **Sampai**
- Rute juga bisa disusun sendiri: pilih kendaraan, pilih tempat turun, lalu pilih sambungannya
- Peringatan untuk transit yang mepet, dengan pilihan keberangkatan berikutnya
- Perkiraan tiba bus dibuat lebih longgar pada jam sibuk hari kerja
- Undo dan redo untuk setiap perubahan rute

**Jalur dan stasiun**

- Halaman setiap jalur berisi arah, jam berangkat, daftar pemberhentian, dan jalur lain yang bisa disambung
- Jadwal berangkat dan tiba di setiap stasiun dan halte
- Jadwal semua jalur yang beroperasi juga tersedia sebagai [berkas teks](schedule/)

**Peta**

- Jalur yang beroperasi dan yang direncanakan dalam satu peta; jalur kereta yang beroperasi mengikuti rel sebenarnya
- Rute atau jalur yang dipilih disorot, dan jalur lain diredupkan
- Warna jalur mengikuti warna resmi, jika ada
- Latar satelit dan peta jalan yang makin rinci saat diperbesar
- Bisa dipakai di HP, tablet, dan PC, dalam mode terang maupun gelap
- Bisa disimpan sebagai satu file HTML yang berjalan tanpa internet

## Cara memakai

Di HP, tab **Peta**, **Rute**, dan **Jalur** ada di bawah layar. Di PC, tombol **Rute** dan **Jalur** ada di sebelah kolom
pencarian dan membuka panel samping.

| Yang ingin dilakukan | Caranya |
|---|---|
| Mencari rute | Buka **Rute**, lalu isi **Dari** dan **Ke** |
| Mencari rute dari sebuah stasiun | Ketuk stasiunnya, lalu pilih **Rute dari sini** atau **Rute ke sini** |
| Menentukan jam berangkat atau jam sampai | Di **Rute**, pilih **Berangkat** atau **Sampai**, lalu atur hari dan jamnya |
| Membatasi ke kereta atau bus saja | Di **Rute**, ganti **Semua moda** |
| Menyusun rute sendiri | Di **Rute**, ketuk **Susun sendiri per kereta**, atau ketuk salah satu jam di panel stasiun |
| Mengurungkan atau mengulangi perubahan | Ketuk panah melengkung di kanan atas halaman **Rute** |
| Melihat satu jalur | Buka **Jalur**, lalu pilih atau cari jalurnya |
| Melihat jadwal stasiun | Ketuk stasiunnya, lalu pilih **Berangkat** atau **Tiba** |
| Melihat jadwal hari atau jam lain | Ketuk tombol bergambar jam |
| Mencari stasiun atau halte | Ketik namanya di kolom pencarian |
| Menampilkan atau menyembunyikan moda | Ketuk **KRL**, **LRT**, **MRT**, atau **BRT** |
| Menampilkan jalur rencana dari moda yang dipilih | Nyalakan **Rencana** |
| Memakai tampilan siap pakai | Ketuk **Preset** |
| Memilih jalur satu per satu atau mengganti latar | Ketuk **Layer** |
| Menggeser dan memperbesar peta | Geser; cubit, gulir, atau ketuk dua kali; atau pakai tombol + dan − |
| Kembali ke tampilan Jabodetabek | Ketuk tombol bingkai di bawah − |
| Menyimpan salinan offline | **Layer** > **Simpan untuk offline** |

Papan ketik: `/` mencari, `+` `-` memperbesar dan memperkecil, `0` kembali ke tampilan awal, tombol panah menggeser,
`Esc` menutup, `Ctrl+Z` dan `Ctrl+Y` mengurungkan dan mengulangi perubahan rute.

## Tentang jadwal dan perkiraan

- **Bukan data real-time.** Periksa aplikasi operator sebelum berangkat.
- **Bus:** jam bertanda ± diperkirakan dari selang waktu antarbus, bukan jadwal pasti.
- **Transit mepet:** transit di bawah 5 menit diberi tanda ⚠️, begitu juga transit yang waktunya hampir habis untuk jalan kaki.
- **Jalan kaki:** dihitung dari jarak lurus antarstasiun, jadi waktu sebenarnya bisa berbeda.
- **Jam sibuk:** pada hari kerja pukul 06.00–09.00 dan 16.00–20.00, bus dianggap bisa terlambat sampai 20% di jalur BRT dan
  50% untuk TransJabodetabek. Angka ini asumsi, bukan data lalu lintas.
- **Jalur rencana:** digambar putus-putus dan letaknya masih perkiraan. Titiknya hanya bisa dipilih di **Rute** saat
  **Rencana** menyala, dan belum punya jadwal.

## Sumber data

Jadwal

- KRL dan KA Bandara: [RiHuuang/JadwalKereta](https://github.com/RiHuuang/JadwalKereta) (GAPEKA 2026)
- Merak, Walahar, dan Jatiluhur: tabel GAPEKA 2026 di [168railway](https://168railway.com/gapeka-2026/krl)
- KA Pangrango: [BTHunter](https://bthunter.live/jadwal-kereta/pangrango) (GAPEKA 2026)
- LRT Jakarta: [ModaHub](https://modahub.petakpeta.com/rute/lrtj/LRT_JAKARTA/kelapa-gading-manggarai)
- MRT: [rifqifdr/jakarta-transit-3d](https://github.com/rifqifdr/jakarta-transit-3d), © 2026 Rifqi Fadhlurrakhman, Lisensi MIT
- LRT Jabodebek: [gtfs-lrt-jabodebek](https://github.com/MuhammadNafishZaldinanda/gtfs-lrt-jabodebek), © 2026 Muhammad Nafish Zaldinanda, Lisensi MIT
- Transjakarta: salinan GTFS dari [darren7753/Jakarta-Public-Transport-Dashboard](https://github.com/darren7753/Jakarta-Public-Transport-Dashboard)

Warna jalur

- KRL, MRT, dan LRT: pedoman penunjuk arah DKI Jakarta (Keputusan Gubernur 31/2022), dari salinan di
  [rifqifdr/jakarta-transit-3d](https://github.com/rifqifdr/jakarta-transit-3d)
- Bus: GTFS Transjakarta
- KA Bandara, Merak, Walahar, Jatiluhur, Pangrango, dan jalur MRT rencana selain Utara–Selatan: pilihan sendiri

Peta

- Jalan, rel, dan nama tempat: © kontributor [OpenStreetMap](https://www.openstreetmap.org/copyright), ODbL, lewat [Geofabrik](https://download.geofabrik.de)
- Citra satelit: [EOxCloudless](https://cloudless.eox.at) oleh EOX IT Services GmbH (memuat data Copernicus Sentinel 2024 yang dimodifikasi), [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/)
- Satelit tingkat paling rinci: Esri World Imagery, dimuat langsung dari Esri
- Peta cadangan sederhana: [Natural Earth](https://www.naturalearthdata.com)

## Lisensi

Kode sumber © 2026 Bayazid B. Halim, berlisensi [GNU GPL v3.0 atau yang lebih baru](LICENSE).
Data peta dan jadwal tidak termasuk, dan tetap mengikuti lisensi sumbernya masing-masing di atas.
