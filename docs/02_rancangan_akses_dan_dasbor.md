# Rancangan Akses dan Dasbor Keputusan

## Matriks akses

| Tindakan | Petugas Operasional | Kepala Perpustakaan | Pimpinan | Alasan bisnis |
|---|---:|---:|---:|---|
| Lihat data master dan riwayat operasional | Ya | Ya | Tidak | Operasional perlu data kerja; pimpinan menerima ringkasan. |
| Catat peminjaman/pengembalian | Ya | Ya | Tidak | Pencatatan berada pada pelaksana dan pengawas operasional. |
| Ubah data master | Tidak | Ya | Tidak | Perubahan katalog membutuhkan kontrol pengawas. |
| Batalkan transaksi dengan alasan | Tidak | Ya | Tidak | Koreksi memiliki jejak dan memerlukan tanggung jawab pengawas. |
| Kelola akun | Tidak | Ya | Tidak | Akun dikelola oleh peran pengawas, bukan operator/pembaca. |
| Baca Dasbor Keputusan dan unduh CSV | Tidak | Ya | Ya | Pimpinan memiliki akses baca untuk keputusan bisnis. |
| Ganti sandi sendiri | Ya | Ya | Ya | Pemilik akun dapat menjaga kredensialnya sendiri. |

Pemeriksaan operasi tulis dilakukan di fungsi backend/database. UI juga
membatasi navigasi, tetapi pembatasan tampilan bukan satu-satunya kontrol.

## Empat pertanyaan uji dasbor

1. **Siapa dan keputusan apa?** Pimpinan Perpustakaan membaca dashboard untuk
   menentukan prioritas pengingat/pengembalian dan mengevaluasi kebutuhan
   layanan.
2. **Apa rumus dan sumbernya?** KPI dan grafik dihitung dari baris
   `transaksi` pada `laporan_transaksi_periode`. Jumlah transaksi nonbatal
   menghitung seluruh baris selain status `DIBATALKAN`; pengembalian adalah
   jumlah `DIKEMBALIKAN`; denda menjumlah `total_denda`. Transaksi batal tidak
   ikut KPI periode.
   Daftar prioritas berasal dari transaksi `TERLAMBAT` saat ini.
3. **Kapan dan apa pembandingnya?** Pengguna memilih tanggal awal/akhir.
   Pembanding memakai jumlah hari yang sama tepat sebelum periode tersebut.
   KPI kondisi saat ini (jumlah keterlambatan) terpisah dari filter. Jika
   periode kosong ditampilkan sebagai kosong; jika nilai pembanding 0,
   persentase perubahan tidak dihitung.
4. **Lalu apa?** Dahulukan transaksi terlambat terlama/berdenda tertinggi,
   kirim pengingat melalui prosedur perpustakaan, lalu pantau status setelah
   pengembalian. Keberhasilan ditandai status menjadi `DIKEMBALIKAN` dan
   jumlah prioritas berkurang.

## KPI periode dan saat ini

| Jenis | KPI | Definisi |
|---|---|---|
| Periode terpilih | Peminjaman nonbatal | Jumlah semua transaksi pada tanggal pinjam periode, kecuali `DIBATALKAN`. |
| Periode terpilih | Peminjaman dikembalikan | Transaksi pada tanggal pinjam periode dengan status `DIKEMBALIKAN`. |
| Periode terpilih | Total denda tercatat | Jumlah `total_denda` pada transaksi periode selain `DIBATALKAN`. |
| Kondisi saat ini | Transaksi terlambat | Jumlah transaksi berstatus `TERLAMBAT`, tanpa mengikuti tanggal filter. |

Grafik batang berawal dari nol dan membandingkan jumlah transaksi per status.
Peringkat prioritas diurutkan berdasarkan keterlambatan, lalu nilai denda.
CSV dan KPI mengambil baris periode yang sama.
