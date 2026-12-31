# Database stasiun

Isi tombol info (i) di peta. Untuk sekarang baru stasiun yang sudah beroperasi; halte menyusul.

- `database/{moda}/{nama}.txt`: satu file per stasiun. Formatnya `Nama : isi`, dan ringkasan ada di bagian bawah. Kolom boleh dikosongkan.
- `pictures/{moda}/`: gambar stasiun. Kolom `Gambar` berisi lokasinya di dalam folder ini, lengkap dengan kredit dan lisensinya.

- `google-maps.txt`: semua stasiun dan halte dengan Google Place ID-nya, untuk tombol pin. Kalau ID-nya kosong, tombolnya mencari nama tempat itu di Google Maps. ID bisa diisi dengan `python tools/fetch_places.py` (butuh API key Google Maps Platform).

Cara mengubah:

1. Edit file teksnya. Atau jalankan `python tools/fetch_stops.py` untuk mengisi ringkasan dan gambar dari Wikipedia dan Wikimedia Commons.
2. Jalankan `python tools/build_stops.py` supaya isinya masuk ke peta.

Foto yang belum ada di folder `pictures` ditampilkan langsung dari alamat di kolom `Gambar online` (Wikimedia). Versi offline hanya menampilkan teks dan tautannya.

`fetch_stops.py` mengunduh satu per satu dengan jeda, dan berhenti sendiri kalau Wikimedia menolak. Jalankan lagi di lain waktu; yang sudah terunduh tidak diulang. Pakai `--text` kalau hanya mau memperbarui ringkasan dan kredit.

Kolom `Nama lama` tampil di bawah nama stasiun sebagai "Dulu ...", dan bisa dipakai untuk mencari. Kolom `Nama lain` hanya untuk pencarian dan panel info.

Sumber: © kontributor OpenStreetMap (ODbL) untuk posisi, kode, alamat, dan ketinggian. Ringkasan dari Wikipedia bahasa Indonesia (CC BY-SA 4.0). Lisensi tiap gambar tertulis di file teksnya.
