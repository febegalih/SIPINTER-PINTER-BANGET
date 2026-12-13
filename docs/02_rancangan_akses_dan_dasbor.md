# Rancangan Akses dan Dasbor Keputusan SIPINTER

Dokumen ini menggambarkan peran, izin, sumber KPI, dan tindak lanjut untuk
SIPINTER, aplikasi simulasi administrasi peminjaman perpustakaan. Pemisahan
peran mengikuti kebutuhan kerja Petugas, Kepala Perpustakaan, dan Pimpinan.

## 1. Peran pengguna

| Pola peran UAS | Peran SIPINTER | Tanggung jawab | Akun demo |
|---|---|---|---|
| Operasional/Pencatat | Petugas Operasional (`petugas`) | Melihat katalog/anggota dan riwayat; mencatat peminjaman dan pengembalian. | `petugas.demo` |
| Pengawas/Korektor | Kepala Perpustakaan (`kepala`) | Semua alur operasional; mengubah data master, mengelola akun, dan membatalkan transaksi dengan alasan. | `kepala.demo` |
| Pengambil Keputusan | Pimpinan (`pimpinan`) | Membaca Dasbor Keputusan dan Laporan/CSV; tidak melakukan operasi bisnis tulis. | `pimpinan.demo` |

Akun lokal baru mendapat sandi simulasi yang dicantumkan di README. Jangan
gunakan sandi demo sebagai kredensial pribadi. Seluruh akun dapat mengganti
sandi sendiri.

## 2. Matriks hak akses

| Tindakan | Petugas | Kepala | Pimpinan | Pemeriksaan / letak | Alasan bisnis |
|---|---:|---:|---:|---|---|
| Lihat data master dan riwayat operasional | Ya | Ya | Tidak | Menu `app.py`; baca melalui query database | Petugas bekerja langsung dengan data operasional; pimpinan menerima ringkasan. |
| Catat peminjaman dan pengembalian | Ya | Ya | Tidak | `database.proses_peminjaman`, `database.proses_pengembalian` | Dicatat oleh pelaksana atau pengawas perpustakaan. |
| Ubah data master buku/anggota/penulis/penerbit/kategori | Tidak | Ya | Tidak | `database.x`, `tambah_kategori_buku`, `ubah_kategori_buku`; peran dibaca ulang dari database | Perubahan katalog dibatasi pada pengawas. |
| Batalkan transaksi dengan alasan | Tidak | Ya | Tidak | `database.batalkan_transaksi` | Pembatalan mengubah status dan dapat memulihkan stok; diperlukan alasan dan jejak. |
| Kelola akun pengguna | Tidak | Ya | Tidak | `buat_pengguna`, `reset_password_pengguna`, `atur_status_pengguna`, `hapus_pengguna` | Kepala bertanggung jawab atas akun staf. |
| Baca Dasbor Keputusan dan unduh laporan/CSV | Tidak | Ya | Ya | Menu berbeda per peran; Dasbor Keputusan hanya untuk Pimpinan | Pimpinan mendapat laporan baca-saja; Kepala dapat membaca laporan operasional. |
| Ganti sandi sendiri | Ya | Ya | Ya | `database.ubah_password` | Setiap pemilik akun menjaga kredensial sendiri. |

Penolakan di backend tidak bergantung hanya pada menu yang disembunyikan:
fungsi transaksi memeriksa akun aktif dan perannya dari database saat operasi
dijalankan. Fungsi tulis umum `database.x` juga membatasi tabel dan peran yang
boleh mengubahnya. Kartu KPI, grafik, dan prioritas diimplementasikan pada
`app.py`; Pimpinan hanya memperoleh menu baca dan tidak memiliki menu
operasional.

## 3. Skenario uji penolakan akses

Skenario ini dijalankan pada database sementara oleh pytest. Catatan hasil
terperinci terdapat di `docs/03_hasil_pengujian.md`.

**Akses P1 — Petugas mencoba membatalkan transaksi**

```text
Akun dan peran       : petugas.testing (Petugas Operasional)
Tindakan terlarang   : memanggil database.batalkan_transaksi untuk transaksi aktif
Hasil diharapkan     : PermissionError; status transaksi dan stok tidak berubah
Data yang tetap sama : status tetap DIPINJAM/TERLAMBAT; stok_tersedia tetap sama
Bukti otomatis       : test_keamanan.py::AuthenticationTests::test_cancellation_reverses_stock_and_is_audited
```

**Akses P2 — Pimpinan mencoba mengubah data master**

```text
Akun dan peran       : pimpinan.testing (Pimpinan)
Tindakan terlarang   : UPDATE buku melalui database.x
Hasil diharapkan     : PermissionError sebelum perubahan dilakukan
Data yang tetap sama : stok_tersedia buku sama dengan nilai sebelum tindakan
Bukti otomatis       : test_keamanan.py::AuthenticationTests::test_cancellation_reverses_stock_and_is_audited
```

## 4. Empat pertanyaan uji dasbor

| Pertanyaan | Jawaban untuk SIPINTER |
|---|---|
| Siapa pembacanya dan keputusan apa yang diambil? | Pimpinan Perpustakaan membaca jumlah transaksi nonbatal, pengembalian, denda, dan transaksi terlambat untuk menentukan prioritas pengingat serta memantau layanan. |
| Apa rumus KPI dan sumber datanya? | Semua KPI periode dihitung dari transaksi yang dikembalikan `laporan_transaksi_periode`. KPI nonbatal menghitung seluruh baris kecuali `DIBATALKAN`; KPI pengembalian menghitung `DIKEMBALIKAN`; KPI denda menjumlah `total_denda` tanpa transaksi batal. Kondisi saat ini menghitung transaksi berstatus `TERLAMBAT`. Grafik membagi transaksi nonbatal menurut status. |
| Kapan periode dipakai dan apa pembanding setaranya? | Pimpinan memilih tanggal awal/akhir. Periode dalam satu bulan dibandingkan dengan tanggal kalender yang sama di bulan sebelumnya. Bulan penuh dibandingkan dengan bulan penuh sebelumnya. Jika tanggal setara tidak ada atau rentang melewati beberapa bulan, persentase pembanding tidak ditampilkan. KPI terlambat saat ini tidak mengikuti filter tanggal. |
| Tindak lanjut apa yang dipilih dan bagaimana mengecek hasilnya? | Dahulukan daftar transaksi terlambat yang diurutkan menurut hari keterlambatan dan denda, kirim pengingat melalui prosedur perpustakaan, lalu pantau setelah transaksi dikembalikan. Periksa perubahan status dan jumlah terlambat saat ini. |

## 5. KPI, rumus, dan sumber

| KPI | Jenis | Rumus / cakupan | Sumber |
|---|---|---|---|
| Peminjaman nonbatal | Periode | Jumlah baris dalam periode selain `DIBATALKAN` (termasuk `DIPINJAM`, `TERLAMBAT`, dan `DIKEMBALIKAN`). | `transaksi` |
| Peminjaman dikembalikan | Periode | Jumlah baris dengan status `DIKEMBALIKAN` pada periode tanggal pinjam. | `transaksi` |
| Total denda tercatat | Periode | Jumlah `total_denda` pada baris selain `DIBATALKAN`. | `transaksi` |
| Transaksi terlambat | Kondisi saat ini | Jumlah transaksi berstatus `TERLAMBAT`, tidak bergantung filter periode. | `transaksi` |

Grafik batang menampilkan jumlah status `DIPINJAM`, `TERLAMBAT`, dan
`DIKEMBALIKAN`; transaksi batal tidak masuk hitungan. Tabel prioritas saat ini
menampilkan paling banyak 10 transaksi `TERLAMBAT`, diurutkan dari
`hari_terlambat` dan `total_denda` terbesar.

## 6. Periode, pembanding, dan periode kosong

- Bila rentang tanggal berada di satu bulan, periode pembanding memakai
  tanggal kalender yang sama pada bulan sebelumnya.
- Bila filter mencakup satu bulan kalender penuh, pembandingnya adalah bulan
  penuh sebelumnya, termasuk saat jumlah hari dalam kedua bulan berbeda.
- Jika tanggal akhir/awal yang sama tidak ada pada bulan sebelumnya (contoh
  30–31 Oktober dibanding September), atau rentang melintasi dua bulan,
  aplikasi menyatakan tidak ada rentang setara dan tidak menampilkan
  persentase.
- Jika rentang pembanding ada tetapi jumlah transaksi nonbatalnya nol,
  aplikasi memberi keterangan pembanding nol dan tidak membagi dengan nol.
- Jika periode pilihan kosong, aplikasi memberi pesan periode kosong dan KPI
  periode bernilai nol. Data kosong tidak diisi dengan angka perkiraan.
- KPI “Transaksi terlambat” menghitung keadaan terkini dan tidak berubah hanya
  karena filter periode diganti.

**Contoh kalender untuk 2026:**

| Filter | Periode pembanding |
|---|---|
| 1–13 Desember 2026 | 1–13 November 2026 |
| 1–31 Desember 2026 (bulan penuh) | 1–30 November 2026 (bulan penuh) |
| 1–31 Januari 2026 (bulan penuh) | 1–31 Desember 2025 (bulan penuh) |
| 30–31 Oktober 2026 | Tidak ada rentang tanggal kalender setara di September |

## 7. Rekonsiliasi KPI dan CSV

KPI dan grafik mengambil ringkasan dari baris yang dikembalikan
`database.laporan_transaksi_periode`. Tombol CSV memakai baris transaksi yang
sama dan mencantumkan kode, tanggal, peminjam simulasi, buku, status, denda,
pembuat, pembatal, waktu pembatalan, dan alasan.

CSV mempertahankan transaksi berstatus `DIBATALKAN` agar riwayat dapat
ditelusuri; untuk merekonsiliasi KPI periode, keluarkan baris berstatus
`DIBATALKAN`. Jumlah transaksi nonbatal yang tersisa harus sama dengan kartu
“Peminjaman nonbatal”. Jumlah per status nonbatal harus sama dengan batang
grafik dan kartu pengembalian; jumlah `total_denda` nonbatal harus sama dengan
kartu denda. Logika ringkasan dan CSV diuji pada
`test_laporan.py::ReportTests::test_summary_excludes_cancelled_but_csv_retains_audit_row`.
Screenshot dan bukti unduhan CSV dari UI belum disertakan dalam repository.

Semua baris seed menggunakan identitas peminjam simulasi. Jangan mengisi
repositori atau deployment dengan data pemustaka nyata.
