# SIPINTER — Sistem Informasi Peminjaman Interaktif dan Terpadu

SIPINTER membantu perpustakaan mencatat peminjaman, pengembalian, denda, dan
prioritas keterlambatan dengan hak akses terpisah.

**Aplikasi live:** [SIPINTER di Streamlit Community Cloud](https://sipinter-perpustakaan.streamlit.app/)

## Anggota kelompok

| Nama | NIM | Tanggung jawab tim |
|---|---|---|
| Febe Galih A. | 4.52.24.3.10 | Ketua tim; koordinasi proyek, analisis proses bisnis dan akses/KPI, integrasi fitur, serta kesiapan rilis |
| Saffa Adeline | 4.52.24.3.24 | Skema dan pengelolaan database, keamanan akun, serta otorisasi sisi server |
| Talitha Dafa A. | 4.52.24.3.27 | Antarmuka Streamlit, alur operasional multi-peran, dasbor keputusan, dan ekspor CSV |
| Windi Aprilia S. | 4.52.24.3.28 | Pengujian pytest dan black-box, dokumentasi pengguna/pengujian, serta dukungan deployment |

## Peran dan akun demo

Pada database simulasi baru, aplikasi membuat akun berikut. Ganti sandi setelah
demo dan jangan gunakan sandi ini untuk layanan lain.

| Username | Sandi simulasi | Peran |
|---|---|---|
| `petugas.demo` | `SimulasiPetugas2026!` | Petugas Operasional |
| `kepala.demo` | `SimulasiKepala2026!` | Kepala Perpustakaan |
| `pimpinan.demo` | `SimulasiPimpinan2026!` | Pimpinan (baca data bisnis) |

Petugas mencatat peminjaman/pengembalian dan melihat data; Kepala Perpustakaan
mengelola master dan akun serta membatalkan transaksi dengan alasan; Pimpinan
membaca Dasbor Keputusan dan laporan/CSV. Semua peran dapat mengganti sandi
sendiri. Sandi disimpan sebagai hash PBKDF2.

## Menjalankan lokal

Kebutuhan: Python 3.12 dan pip. Dependency utama: Streamlit `>=1.30.0`
(diuji dengan 1.68.0), pandas `>=2.0.0`, dan pytest `>=8.0.0`.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pytest -q
streamlit run app.py
```

Database SQLite lokal (`perpustakaan.db`) tidak disertakan di Git. Untuk
memulai dengan database kosong, pastikan file tersebut belum ada atau hapus
file lokal itu, lalu jalankan `python seed_simulasi.py` atau `streamlit run
app.py`. Seed membuat katalog simulasi, tiga akun demo, dan transaksi
simulasi dari beberapa periode secara otomatis; seed tidak menimpa database
yang sudah berisi transaksi/akun.

## Struktur repository

```text
app.py                 Antarmuka Streamlit dan alur peran
database.py            Skema SQLite, autentikasi, otorisasi, dan aturan bisnis
master_data.py         Katalog dan identitas anggota simulasi
laporan.py             Rekap KPI dan ekspor transaksi
seed_simulasi.py       Inisialisasi data demo saat database kosong
tests/                 Uji otomatis pytest
docs/                  ERD, rancangan akses/dasbor, pengujian, panduan
assets/                Logo dan stylesheet
```

## Sumber dan Alat Bantu

- Soal Project Ujian Akhir Semester yang diberikan untuk proyek ini.
- Dokumentasi resmi Python, Streamlit, SQLite, dan pytest.
- GitHub Copilot digunakan untuk membantu meninjau dan mengubah kode serta
  menyusun dokumentasi; hasilnya perlu ditinjau dan dipahami oleh seluruh
  anggota kelompok.
- Seluruh nama/NIM peminjam dan transaksi pada database seed adalah data
  simulasi. Metadata bibliografi buku dipakai sebagai data katalog.

## Status kelengkapan UAS

URL live sudah dicantumkan; akses publik dan demo end-to-end tetap perlu
diperiksa oleh kelompok sebelum pengumpulan. Bukti tangkapan layar dan
verifikasi catatan evaluasi UTS juga perlu dilengkapi bersama kelompok/dosen.
Repository tidak mengandung berkas database atau data peminjam nyata. Uji
otomatis terakhir di lingkungan Python 3.12: `15 passed`.
