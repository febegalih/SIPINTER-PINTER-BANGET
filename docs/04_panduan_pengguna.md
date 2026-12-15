# Panduan Pengguna SIPINTER

SIPINTER adalah sistem simulasi administrasi perpustakaan untuk katalog,
anggota, peminjaman, pengembalian, denda, dan laporan.

**URL aplikasi live:** [https://sipinter-perpustakaan2.streamlit.app/](https://sipinter-perpustakaan2.streamlit.app/)

Tautan di atas diberikan oleh kelompok. Status akses dan alur end-to-end live
perlu diperiksa oleh kelompok dari browser publik sebelum pengumpulan.

## 1. Akun demo dan peran

Untuk instalasi database kosong, akun dibuat oleh `seed_simulasi.py` saat
aplikasi mulai. Kredensial berikut hanya untuk data demo:

| Peran | Username | Sandi simulasi | Tanggung jawab |
|---|---|---|---|
| Petugas Operasional | `petugas.demo` | `SimulasiPetugas2026!` | Melihat data kerja; mencatat peminjaman dan pengembalian. |
| Kepala Perpustakaan | `kepala.demo` | `SimulasiKepala2026!` | Mengelola master dan membatalkan transaksi dengan alasan. |
| Pimpinan/Admin/Owner | `pimpinan.demo` | `SimulasiPimpinan2026!` | Mengelola akun; membaca Dasbor Keputusan dan Laporan/Jejak Audit/CSV. |

Semua peran dapat mengganti sandi sendiri dari sidebar. Sandi minimum
12 karakter dan disimpan sebagai hash. Ganti sandi demo jika aplikasi akan
dipakai di lingkungan selain data simulasi.

## 2. Menu menurut peran

| Peran | Menu bisnis |
|---|---|
| Petugas | Dashboard, Peminjaman, Pengembalian, Transaksi, Denda, Buku, Anggota, Penulis, Penerbit, Kategori |
| Kepala | Dashboard, Peminjaman, Pengembalian, Transaksi, Denda, Buku, Anggota, Penulis, Penerbit, Kategori |
| Pimpinan/Admin/Owner | Dasbor Keputusan, Laporan + Jejak Audit, Pengguna |

Menu ganti sandi dan tombol Keluar tersedia di sidebar setelah login. Petugas
tidak dapat mengubah data master atau membatalkan transaksi. Pimpinan/Admin/Owner
tidak dapat melakukan transaksi atau mengubah master. Pembatasan tindakan tulis
juga diperiksa backend, bukan hanya melalui tampilan menu.

## 3. Masuk, ganti sandi, dan keluar

1. Buka URL live atau jalankan aplikasi lokal sesuai langkah di README.
2. Pada halaman SIPINTER, isi **Username** dan **Password**, lalu tekan
   **Masuk**.
3. Jika kredensial tidak cocok atau akun tidak aktif, login ditolak.
4. Untuk mengganti sandi, buka **Ganti Password** di sidebar; isi sandi lama,
   sandi baru, dan konfirmasi sandi baru, lalu simpan.
5. Tekan **Keluar** untuk mengakhiri sesi. Sistem membatalkan token sesi di
   server.

Jika database lokal belum memiliki akun, seed membuat akun simulasi. Untuk
uji mulai dari DB kosong, gunakan clone atau folder kerja baru yang tidak
memiliki `perpustakaan.db`, lalu jalankan `python seed_simulasi.py` atau
`streamlit run app.py`.

## 4. Petugas Operasional

### Melihat data

- **Dashboard** menampilkan kondisi stok dan daftar pinjaman aktif yang dapat
  diprioritaskan.
- **Buku**, **Anggota**, **Penulis**, **Penerbit**, dan **Kategori** dapat
  digunakan untuk melihat data master. Menu ini tidak memberikan izin ubah
  master kepada Petugas.
- **Transaksi** menampilkan riwayat pada bulan terpilih; pilih bulan kalender
  dari menu periode (default mengikuti bulan berjalan), lalu cari dengan
  kode transaksi, nama/NIM simulasi, kode buku, atau judul. Filter status dan
  kategori juga tersedia.
- **Denda** menampilkan transaksi yang telah dikembalikan dengan denda lunas;
  gunakan bilah pencarian untuk menemukan nama/NIM, kode transaksi, atau buku.

### Mencatat peminjaman

1. Buka **Peminjaman Buku**.
2. Pilih anggota dan buku yang tersedia; lengkapi nomor WhatsApp simulasi bila
   diperlukan.
3. Tekan tombol pemrosesan peminjaman.
4. Sistem membuat transaksi berstatus `DIPINJAM`, mengurangi stok satu, dan
   menyimpan akun Petugas sebagai pembuat.
5. Buka detail transaksi untuk memeriksa bukti peminjaman.

### Mencatat pengembalian

1. Buka **Pengembalian Buku** dan cari NIM simulasi atau kode transaksi.
2. Periksa tenggat dan denda yang tampil.
3. Tekan **Proses Pengembalian & Lunas Denda**.
4. Sistem mengubah status menjadi `DIKEMBALIKAN`, mengisi tanggal kembali,
   menandai denda lunas, memulihkan stok, dan mencatat aktivitas Petugas.

Petugas tidak dapat membatalkan atau mengoreksi transaksi yang sudah dicatat.
Jika terjadi kesalahan, minta Kepala Perpustakaan meninjau dan membatalkan
transaksi dengan alasan.

## 5. Kepala Perpustakaan

Kepala memiliki Dashboard operasional, proses transaksi, Denda, dan master data.
Kepala tidak memiliki menu Laporan/Jejak Audit maupun pengelolaan akun.

### Mengelola data master

1. Buka tabel yang ingin diperbarui, misalnya **Data Buku** atau
   **Data Anggota**.
2. Gunakan tombol tambah, ubah, atau hapus yang disediakan.
3. Isi nilai yang diminta dan simpan. Aksi perubahan dicatat pada jejak audit.
4. Data master yang terkait riwayat transaksi dapat dibatasi untuk mencegah
   putusnya referensi transaksi.

### Membatalkan transaksi

1. Buka **Transaksi**, cari kode, kemudian buka detail transaksi.
2. Pada bagian **Pembatalan Transaksi**, masukkan alasan yang dapat ditinjau.
3. Tekan **Batalkan Nota**.
4. Transaksi tidak dihapus. Status menjadi `DIBATALKAN`; data pembuat,
   pembatal, waktu, dan alasan tersimpan. Jika pinjaman masih aktif, stok
   dipulihkan dan pinjaman tersebut tidak lagi dihitung sebagai pinjaman aktif
   anggota.
5. Setelah berhasil, sistem memberi pemberitahuan dan otomatis kembali ke
   halaman **Peminjaman**. Transaksi tetap dapat diperiksa melalui riwayat.

Alasan kosong, transaksi yang sudah dibatalkan, atau status yang tidak
didukung akan ditolak.

## 6. Pimpinan: Dasbor Keputusan dan laporan

Pimpinan/Admin/Owner mendapat dashboard dan laporan baca-saja, serta akses
pengelolaan akun. Pimpinan tidak mendapat menu peminjaman, pengembalian,
master, atau pembatalan transaksi.

### Mengelola akun

1. Buka **Pengguna**.
2. Buat akun baru dengan username, sandi, konfirmasi, dan peran yang sesuai.
3. Untuk mengganti akses, gunakan fungsi reset sandi, nonaktif/aktif, atau
   hapus akun yang tersedia.
4. Akun nonaktif tidak dapat login dan sesi aktifnya dicabut. Jejak audit
   disimpan meski akun dihapus.

Hanya Pimpinan/Admin/Owner aktif yang boleh mengelola akun.

### Membaca Dasbor Keputusan

1. Buka **Dasbor Keputusan**.
2. Pilih **Periode Bulan**. Awalnya otomatis bulan berjalan, misalnya
   **Desember 2026**, dan pilihan akan mengikuti bulan/tahun berikutnya.
3. Baca KPI:
   - **Peminjaman nonbatal**: semua transaksi pada periode selain
     `DIBATALKAN`.
   - **Peminjaman dikembalikan**: transaksi berstatus `DIKEMBALIKAN`.
   - **Total denda tercatat**: jumlah denda pada transaksi nonbatal.
4. Pada bagian **Kondisi saat ini**, baca Peminjaman nonbatal, Peminjaman
   dikembalikan, Total denda tercatat, dan Terlambat saat ini. Nilai saat ini
   dibandingkan dengan nilai periode bulan yang terpilih.
5. Grafik batang membandingkan transaksi `DIPINJAM`, `TERLAMBAT`, dan
   `DIKEMBALIKAN`. Tabel prioritas menampilkan paling banyak 10 transaksi
   terlambat, dimulai dari keterlambatan/denda terbesar.
6. Bila bulan terpilih kosong, pesan periode kosong ditampilkan. Bila bulan
   pembanding kosong atau bernilai nol, persentase perubahan tidak ditampilkan.
7. Tekan **Unduh CSV periode** untuk mengunduh transaksi pada bulan terpilih.
   CSV juga menyimpan baris batal sebagai riwayat; keluarkan status
   `DIBATALKAN` saat mencocokkan KPI nonbatal.

Pembanding selalu satu bulan kalender penuh sebelumnya. Contohnya,
Desember 2026 dibandingkan dengan November 2026, lalu Januari 2027 dengan
Desember 2026.

### Laporan

Menu **Laporan** menyediakan pilihan bulan, ringkasan status, dan tabel
transaksi untuk bulan tersebut beserta tombol **Unduh Laporan CSV**. Pimpinan
Admin/Owner juga dapat mengunduh tabel **Jejak Audit** melalui tombol
**Unduh CSV Audit**. Untuk
mengecek angka, jumlahkan
transaksi nonbatal sesuai periode dan bandingkan dengan KPI; baris batal pada
CSV tetap ditampilkan untuk keterlacakan, bukan sebagai peminjaman aktif.

## 7. Data simulasi dan privasi

Seed membuat katalog dan identitas anggota fiktif serta transaksi aktif,
selesai, terlambat, dan batal lintas beberapa bulan. Gunakan data seed untuk
demo/pengujian. Jangan memasukkan nama, nomor kontak, NIM, transaksi, sandi,
atau data pribadi nyata ke screenshot maupun repository publik.

## 8. Tangkapan layar

Screenshot JPG UI dan alur pengujian tersedia pada `screenshot/uji/`.
`08_dashboard kepala.jpeg` menunjukkan dashboard Kepala tanpa menu Laporan
atau Pengguna; `09_owner dasbor.jpeg` menunjukkan Dasbor Keputusan Pimpinan
dengan pilihan bulan dan KPI kondisi saat ini. Screenshot lokal bukan bukti
bahwa URL live sudah diuji. Gunakan data simulasi dan jangan tampilkan
kredensial atau data nyata.
