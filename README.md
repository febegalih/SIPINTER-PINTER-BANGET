# SIPINTER — Sistem Informasi Peminjaman Interaktif dan Terpadu

**Aplikasi live:** [https://sipinter-perpustakaan2.streamlit.app/](https://sipinter-perpustakaan2.streamlit.app/)

**Repository:** [febegalih/SIPINTER-perpustakaan-kelompok3](https://github.com/febegalih/SIPINTER-perpustakaan-kelompok3)

**Versi PDF:** https://github.com/febegalih/SIPINTER-perpustakaan-kelompok3/blob/759ac2b600f859f11eb1b0c2054910ce0a726641/Readme%20PDF.pdf

SIPINTER adalah aplikasi administrasi perpustakaan untuk katalog buku,
anggota, peminjaman, pengembalian, denda, dan laporan. Aplikasi membantu
petugas mencatat sirkulasi dengan konsisten, kepala mengoreksi transaksi
dengan jejak audit, dan pimpinan memantau indikator operasional untuk
menentukan tindak lanjut.

Seluruh identitas peminjam, akun demo, dan transaksi di repository/seed adalah
data simulasi. Metadata bibliografi katalog digunakan sebagai data master.
Jangan memasukkan data pemustaka nyata atau sandi pribadi ke repository publik.

## Anggota kelompok

| Nama | NIM | Peran dan tanggung jawab tim |
|---|---|---|
| Febe Galih A. | 4.52.24.3.10 | Ketua tim; koordinasi proyek dan pembagian kerja, analisis proses bisnis/hak akses/KPI, integrasi fitur, serta kesiapan rilis. |
| Saffa Adeline | 4.52.24.3.24 | Skema dan pengelolaan SQLite, autentikasi/hash sandi, otorisasi backend, dan konsistensi transaksi/stok. |
| Talitha Dafa A. | 4.52.24.3.27 | Antarmuka Streamlit, alur operasional multi-peran, Dasbor Keputusan, laporan, dan ekspor CSV. |
| Windi Aprilia S. | 4.52.24.3.28 | Uji pytest/black-box, dokumentasi pengguna dan pengujian, pengelolaan data simulasi, dan dukungan deployment. |

Ketua mendapat tanggung jawab koordinasi dan integrasi tambahan; setiap anggota
tetap memiliki area teknis utama.

## Peran aplikasi dan akun demo

Akun berikut dibuat otomatis saat database simulasi baru pertama kali
diinisialisasi. Kredensial ini khusus untuk data demo; ganti sandi dari
sidebar bila digunakan untuk sesi presentasi.

| Peran | Pola UAS | Username | Sandi simulasi | Izin utama |
|---|---|---|---|---|
| Petugas Operasional | Operasional/Pencatat | `petugas.demo` | `SimulasiPetugas2026!` | Melihat data operasional dan riwayat; mencatat peminjaman/pengembalian. |
| Kepala Perpustakaan | Pengawas/Korektor | `kepala.demo` | `SimulasiKepala2026!` | Mengelola master, membatalkan transaksi dengan alasan, serta melakukan tugas operasional. Tidak mengelola akun atau membuka laporan/jejak audit. |
| Pimpinan (Admin/Owner) | Pengambil Keputusan | `pimpinan.demo` | `SimulasiPimpinan2026!` | Mengelola akun; membaca Dasbor Keputusan, Laporan/Jejak Audit/CSV; dapat mengganti sandi sendiri. |

Hash sandi dibuat dengan PBKDF2-HMAC-SHA256. Operasi backend/database
memeriksa peran akun aktif; pembatasan tidak hanya mengandalkan menu UI.
Rincian matriks akses ada di
[docs/02_rancangan_akses_dan_dasbor.md](docs/02_rancangan_akses_dan_dasbor.md).

## Dokumen UAS

| Dokumen | Isi |
|---|---|
| [docs/01_erd_dan_kamus_data.md](docs/01_erd_dan_kamus_data.md) | ERD Mermaid, relasi/FK SQLite aktual, kamus data, aturan bisnis, dan pemeriksaan skema. |
| [docs/02_rancangan_akses_dan_dasbor.md](docs/02_rancangan_akses_dan_dasbor.md) | Matriks peran, contoh penolakan akses, 4 pertanyaan uji dasbor, KPI, pembanding, dan rekonsiliasi CSV. |
| [docs/03_hasil_pengujian.md](docs/03_hasil_pengujian.md) | 26 skenario black-box dengan status bukti otomatis/manual dan hasil pytest. |
| [docs/04_panduan_pengguna.md](docs/04_panduan_pengguna.md) | Langkah penggunaan per peran dan akun demo. |

Diagram ERD tersedia sebagai Mermaid dan file Draw.io yang dapat diedit pada
[`docs/erd/`](docs/erd/). PNG tidak disertakan. Folder
[`docs/screenshot/`](docs/screenshot/) disiapkan untuk screenshot panduan dan
uji yang akan ditambahkan kemudian.

## Struktur repository

```text
app.py                 Antarmuka Streamlit, login, navigasi, dan halaman aplikasi
database.py            Skema SQLite, transaksi, seed master, dan akses data
keamanan.py            Hash sandi, autentikasi, sesi, dan pengelolaan akun
master_data.py         Katalog dan identitas anggota simulasi
laporan.py             Ringkasan KPI, pembanding kalender, dan ekspor CSV transaksi/audit
seed_simulasi.py       Inisialisasi akun demo dan transaksi simulasi
requirements.txt       Dependency aplikasi untuk deployment/lokal
requirements-uji.txt   Dependency aplikasi ditambah pytest
test_keamanan.py       Tes autentikasi, sesi, izin, migrasi skema, seed, dan UI
test_laporan.py        Tes pembanding kalender, KPI, dan ekspor CSV transaksi/audit
docs/                  Empat dokumen UAS, ERD Draw.io, dan bukti screenshot UI
  erd/erd-sipinter.drawio
  screenshot/panduan/   Disiapkan untuk screenshot panduan (PNG tidak disertakan)
  screenshot/uji/       Bukti JPG pengujian antarmuka peran dan alur aplikasi
assets/                Logo dan stylesheet yang dipakai langsung oleh aplikasi
.gitignore             Mengecualikan database, rahasia, virtualenv, dan cache lokal
```

File pendukung `master_data.py`, `seed_simulasi.py`, dan folder `assets/`
dipertahankan karena aplikasi SIPINTER menggunakannya saat berjalan. File
contoh khusus sistem Persediaan ATK seperti `data_awal.py`, `isi_contoh.py`,
dan modul KPI owner tidak ditambahkan karena alur dan skema tersebut berbeda
dari SIPINTER.

## Menjalankan di komputer sendiri

Kebutuhan: Python 3.12 dan pip. Versi validasi terakhir: Python 3.12.3,
Streamlit 1.68.0, pandas 3.1.2, pytest 9.2.0. Requirements menyatakan batas
minimum Streamlit `>=1.30.0`, pandas `>=2.0.0`, pytest `>=8.0.0`.

### Linux/macOS

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-uji.txt
python -m pytest -q
python -m streamlit run app.py
```

Untuk Windows PowerShell:

```powershell
py -3.12 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements-uji.txt
.venv\Scripts\python.exe -m pytest -q
.venv\Scripts\python.exe -m streamlit run app.py
```

Tes menggunakan SQLite sementara. ERD, nama kolom, dan relasi foreign key
database dirangkum pada `docs/01_erd_dan_kamus_data.md`. Untuk mencocokkan
ringkasan KPI dengan CSV, gunakan periode yang sama pada menu Dasbor Keputusan
dan Laporan; aturan rekonsiliasinya ada di
`docs/02_rancangan_akses_dan_dasbor.md`.

Dashboard, Dasbor Keputusan, Transaksi, dan Laporan menggunakan pilihan satu
bulan kalender, bukan rentang tanggal. Bulan berjalan dipilih otomatis dan
pilihan akan berganti mengikuti bulan/tahun saat ini; riwayat bulan sebelumnya
tetap dapat dipilih.

## Database kosong dan data simulasi

File database lokal `perpustakaan.db` tidak dilacak Git. Pada instalasi baru,
jalankan:

```bash
python seed_simulasi.py
python -m streamlit run app.py
```

`seed_simulasi.py` membuat tabel, master katalog, tiga akun demo, dan transaksi
lintas beberapa bulan, termasuk transaksi aktif/selesai/terlambat/batal. Seed
tidak menggandakan data bila database telah berisi akun atau transaksi.
Aplikasi juga menjalankan inisialisasi seed saat start agar deployment tanpa
file SQLite tetap langsung menyediakan akun dan data simulasi.

Untuk mengulang dari keadaan kosong, gunakan database uji baru atau buat
cadangan dahulu; jangan menghapus database lokal yang berisi data yang ingin
disimpan. SQLite pada hosting gratis dapat bersifat ephemeral, jadi perubahan
uji di URL live dapat kembali ke seed setelah aplikasi tidur atau di-deploy
ulang.

## URL live

URL yang diberikan kelompok:
[https://sipinter-perpustakaan2.streamlit.app/](https://sipinter-perpustakaan2.streamlit.app/).
Status akses publik, login tiap peran, ekspor CSV, dan alur end-to-end masih
harus diverifikasi dari jaringan/browser kelompok. Lihat status mutakhir pada
[docs/03_hasil_pengujian.md](docs/03_hasil_pengujian.md); jangan menyatakan
deployment lulus sebelum benar-benar diuji.

## Sumber dan Alat Bantu

- Soal Project Ujian Akhir Semester mata kuliah Pemrograman Bisnis dan
  Perancangan Sistem Administrasi, serta materi/modul kuliah yang relevan.
- Dokumentasi resmi Python (`sqlite3`, `hashlib`, `unittest`), Streamlit,
  pandas, dan pytest.
- GitHub Copilot digunakan untuk membantu meninjau/mengubah kode, menyusun
  dokumentasi, dan membuat uji; perubahan dan hasilnya diverifikasi dengan
  pytest serta pemeriksaan skema. Seluruh anggota kelompok perlu memahami dan
  meninjau hasil sebelum pengumpulan.

## Status kelengkapan

Uji otomatis terakhir: **22 passed**. Dokumen menandai skenario yang perlu
verifikasi manual, screenshot, dan pemeriksaan URL live sebagai belum
terverifikasi. Kelompok juga perlu mencocokkan catatan evaluasi UTS dengan
dosen sebelum pengumpulan final.
