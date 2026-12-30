# Database stasiun

Isi tombol info (i) di peta. Untuk sekarang baru stasiun yang sudah beroperasi; halte menyusul.

- `database/{moda}/{nama}.txt`: satu file per stasiun. Formatnya `Nama : isi`, dan ringkasan ada di bagian bawah. Kolom boleh dikosongkan.
- `pictures/{moda}/`: gambar stasiun. Kolom `Gambar` berisi lokasinya di dalam folder ini, lengkap dengan kredit dan lisensinya.

Cara mengubah:

1. Edit file teksnya. Atau jalankan `python tools/fetch_stops.py` untuk mengisi ringkasan dan gambar dari Wikipedia dan Wikimedia Commons.
2. Jalankan `python tools/build_stops.py` supaya isinya masuk ke peta.

Kalau gambarnya belum ada di sini, versi online mengambilnya langsung dari Wikipedia. Versi offline hanya menampilkan teks dan tautannya.

Sumber: © kontributor OpenStreetMap (ODbL) untuk posisi, kode, alamat, dan ketinggian. Ringkasan dari Wikipedia bahasa Indonesia (CC BY-SA 4.0). Lisensi tiap gambar tertulis di file teksnya.
