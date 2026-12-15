# Hasil Pengujian SIPINTER

## 1. Ringkasan

| Hal | Hasil |
|---|---|
| Lingkungan uji otomatis | Python 3.12.3, Streamlit 1.68.0, pandas 3.1.2, pytest 9.2.0; virtualenv dibuat dari `requirements.txt`; Streamlit AppTest dan SQLite sementara |
| Berkas uji | `test_keamanan.py`, `test_laporan.py` |
| Hasil pytest | 23 passed (lihat keluaran uji dan perintah pada Bagian 4) |
| Data uji | Master katalog dan identitas anggota sintetis; transaksi uji berada pada database sementara |
| URL live | `https://sipinter-perpustakaan2.streamlit.app/`; belum bisa dinyatakan lulus dari lingkungan ini |
| Bukti tangkapan layar | Screenshot JPG untuk 15 skenario UI tersedia di `docs/screenshot/uji/`; screenshot peran dan dasbor diperbarui dari UI lokal terkini. URL live dan alur manual belum diverifikasi. |

Tabel berikut adalah matriks skenario black-box SIPINTER, bukan klaim bahwa
semua alur manual sudah diuji. Kolom hasil dan status membedakan cakupan pytest
dari verifikasi yang masih perlu dilakukan langsung pada antarmuka/deployment.

## 2. Skenario uji

| ID | Kondisi awal | Langkah / input | Hasil yang diharapkan | Hasil aktual | Status / bukti |
|---|---|---|---|---|---|
| B01 | Database kosong | Inisialisasi SQLite; jalankan seed simulasi | Tabel master tersedia dan akun demo dapat dibuat | Inisialisasi DB kosong teruji; seed membuat data sesuai uji seed | Otomatis lulus — `test_fresh_database_initialization_handles_nested_transactions`, `test_seed_creates_simulated_accounts_and_periods_idempotently` |
| B02 | Akun demo aktif | Login dengan sandi benar | Login sukses dan peran akun terbaca | Login sukses diuji melalui AppTest | Otomatis lulus — `test_login_logout_and_sessions_are_isolated` |
| B03 | Akun demo aktif | Login dengan sandi salah | Ditolak dengan pesan generik; tidak mendapat sesi | Penolakan dan pesan login diuji melalui AppTest | Otomatis lulus — `test_login_logout_and_sessions_are_isolated` |
| B04 | Belum ada akun | Buat akun Kepala awal, lalu coba buat Kepala awal kedua | Pembuatan kedua ditolak | Akun pertama dapat dibuat sekali; pembuatan kedua menimbulkan `ValueError` | Otomatis lulus — `test_initial_admin_can_only_be_created_once` |
| B05 | Akun ada di database sementara | Periksa nilai hash dan login | Sandi tidak tersimpan sebagai teks biasa; login benar diterima dan salah ditolak | Hash berawalan `pbkdf2_sha256$`; sandi benar/salah diverifikasi | Otomatis lulus — `test_password_hash_and_authentication` |
| B06 | Pengguna sudah login | Ganti sandi memakai sandi lama benar, lalu coba sandi lama dan baru | Sandi lama ditolak; sandi baru diterima; jejak audit tercatat | Perubahan hash, autentikasi, dan audit terverifikasi | Otomatis lulus — `test_password_change_and_audit` |
| B07 | Tiga akun seed tersedia | Buka aplikasi sebagai Pimpinan | Pimpinan mendapat Dasbor Keputusan, Laporan, dan Pengguna; menu operasional/master tidak muncul; KPI periode dibedakan dari kondisi saat ini | AppTest memastikan menu Pimpinan dan KPI tampil | Otomatis lulus — `test_pimpinan_dashboard_is_read_only_and_renders` |
| B08 | Transaksi baru dibuat | Petugas mencatat peminjaman buku yang tersedia | Status menjadi `DIPINJAM`; stok buku berkurang satu; pembuat tercatat | Fungsi transaksi/stock dipakai oleh skenario pembatalan dan status awal terverifikasi | Otomatis lulus sebagai bagian alur — `test_cancellation_reverses_stock_and_is_audited` |
| B09 | Ada transaksi aktif | Petugas mencoba membatalkan transaksi dengan alasan | Ditolak backend; status dan stok tidak berubah | Fungsi melempar `PermissionError`; transaksi tetap aktif | Otomatis lulus — `test_cancellation_reverses_stock_and_is_audited` |
| B10 | Ada transaksi aktif; akun Pimpinan dibuat | Pimpinan mencoba membatalkan transaksi | Ditolak backend; status dan stok tidak berubah | Pimpinan ditolak, termasuk actor palsu yang mengaku sebagai Kepala | Otomatis lulus — `test_cancellation_reverses_stock_and_is_audited` |
| B11 | Ada buku dan anggota | Pimpinan mencoba `UPDATE buku` melalui fungsi tulis `database.x` | Ditolak sebelum database berubah | `PermissionError`; nilai stok sesudah sama dengan sebelum | Otomatis lulus — `test_cancellation_reverses_stock_and_is_audited` |
| B12 | Transaksi aktif | Kepala membatalkan transaksi dengan alasan kosong | Ditolak dengan alasan wajib; transaksi dan stok tidak berubah | Validasi alasan kosong terjadi sebelum perubahan | Otomatis lulus pada validasi backend — `test_cancellation_reverses_stock_and_is_audited`; UI perlu uji manual |
| B13 | Transaksi aktif; buku stoknya berkurang saat pinjam | Kepala membatalkan dengan alasan yang diisi | Baris transaksi tetap ada; status `DIBATALKAN`; pembuat, pembatal, waktu, alasan tersimpan; stok dipulihkan dan anggota dapat meminjam kembali | Jejak, stok, dan status pinjaman aktif anggota diperiksa setelah pembatalan | Otomatis lulus — `test_cancellation_reverses_stock_and_is_audited` |
| B14 | Transaksi sudah dikembalikan | Kepala membatalkan transaksi selesai | Transaksi batal tersimpan, tetapi stok tidak dipulihkan untuk kedua kali | Stok setelah pembatalan sama dengan stok setelah pengembalian | Otomatis lulus — `test_cancellation_reverses_stock_and_is_audited` |
| B15 | Periode uji memiliki transaksi aktif dan dibatalkan | Hitung ringkasan nonbatal, lalu buat CSV dari baris laporan | Batal dikecualikan dari KPI aktif; CSV tetap menampilkan baris transaksi untuk audit | Ringkasan nonbatal tidak menghitung batal; CSV memuat tiga transaksi termasuk status/alasan batal | Otomatis lulus — `test_laporan.py::ReportTests::test_summary_excludes_cancelled_but_csv_retains_audit_row` |
| B16 | Rentang tanggal berada di satu bulan | Bandingkan 1–13 Desember 2026 | Periode pembanding 1–13 November, bukan 18–30 November | Helper memilih tanggal kalender yang sama di bulan sebelumnya | Otomatis lulus — `test_laporan.py::ReportTests::test_calendar_equivalent_periods_and_unavailable_ranges` |
| B17 | Periode penuh dengan bulan berdurasi berbeda | Bandingkan Desember penuh dengan bulan sebelumnya | Desember penuh dibandingkan dengan November penuh; Januari penuh dengan Desember tahun sebelumnya | Uji mengonfirmasi 1–31 Des → 1–30 Nov dan Januari → Desember tahun sebelumnya | Otomatis lulus — `test_laporan.py::ReportTests::test_calendar_equivalent_periods_and_unavailable_ranges` |
| B18 | Pilihan bulan penuh | Pilih Desember 2026 | Periode pembanding adalah November 2026 penuh, termasuk perbedaan jumlah hari | Helper mengembalikan 1–30 November 2026 | Otomatis lulus — `test_laporan.py::ReportTests::test_calendar_equivalent_periods_and_unavailable_ranges` |
| B19 | Jumlah pembanding nol | Hitung perubahan KPI dengan pembanding 0 | Tidak membagi nol dan tidak menampilkan persentase karangan | Helper mengembalikan `None` | Otomatis lulus — `test_laporan.py::ReportTests::test_zero_baseline_has_no_invented_percentage` |
| B20 | Database kosong | Seed akun dan transaksi beberapa periode dua kali | Tiga peran dan transaksi simulasi lintas minimal tiga bulan tersedia; seed kedua tidak menggandakan data | Tiga peran, status aktif/batal, ≥3 bulan, dan idempotensi diverifikasi | Otomatis lulus — `test_seed_creates_simulated_accounts_and_periods_idempotently` |
| B21 | Petugas aktif dan sesi aktif | Kepala menonaktifkan akun; coba autentikasi dan gunakan sesi lama | Login dan sesi aktif akun nonaktif ditolak | Sesi ditolak; akun tidak dapat login saat nonaktif | Otomatis lulus — `test_single_active_session_timeout_and_account_deactivation` |
| B22 | Akun Kepala dan Petugas telah dibuat | Kepala reset sandi Petugas | Sandi lama ditolak; sesi lama dicabut; sandi reset diterima | Reset, pencabutan sesi, dan autentikasi ulang diverifikasi | Otomatis lulus — `test_kepala_can_reset_another_users_password_and_revoke_session` |
| B23 | Aplikasi aktif di deployment publik | Incognito: login semua peran, buka dasbor, unduh CSV | Tidak ada traceback; alur dan data simulasi bisa diuji publik | Belum terverifikasi; pemeriksaan dari lingkungan ini sebelumnya gagal DNS (`ERR_NAME_NOT_RESOLVED`) | Belum lulus — perlu uji kelompok pada URL live dan lampirkan screenshot |
| B24 | Terdapat jejak audit | Pimpinan membuka Laporan dan mengunduh CSV audit | CSV memuat kolom waktu, pengguna, aksi, entitas, ID entitas, dan rincian | Tombol ekspor ditampilkan dan isi CSV helper diuji | Otomatis lulus — `test_audit_csv_includes_all_displayed_audit_fields`, `test_cancellation_redirects_and_report_and_fines_controls_render` |
| B25 | Kepala membuka detail transaksi yang dapat dibatalkan | Isi alasan dan tekan Batalkan Nota | Pemberitahuan sukses tampil, detail ditutup, dan halaman berubah ke Peminjaman | AppTest memastikan pesan dan rute setelah pembatalan | Otomatis lulus — `test_cancellation_redirects_and_report_and_fines_controls_render` |
| B26 | Kepala membuka Denda | Cari dengan teks pencarian | Bilah pencarian tampil; kontrol urut nama lama tidak lagi digunakan | AppTest mengetikkan pencarian dan memastikan UI tetap berjalan | Otomatis lulus — `test_cancellation_redirects_and_report_and_fines_controls_render` |
| B27 | Pengguna membuka Dashboard, Dasbor Keputusan, Transaksi, atau Laporan | Periksa pilihan periode dan bulan awal | Periode berupa satu bulan kalender; bulan berjalan terpilih otomatis dan tahun berpindah saat pergantian bulan | AppTest memastikan selector bulanan tampil pada Transaksi; helper menguji urutan bulan, label, dan panjang bulan | Otomatis lulus — `test_cancellation_redirects_and_report_and_fines_controls_render`, `test_month_picker_defaults_forward_and_uses_full_calendar_months` |

Minimal 15 skenario telah dirumuskan di atas. Hasil uji otomatis tidak
menggantikan uji manual UI, bukti instalasi anggota kelompok, atau pemeriksaan
URL live. Lengkapi hasil aktual, tanggal, peramban/perangkat, dan screenshot
setelah setiap langkah manual benar-benar dijalankan.

## 3. Temuan dan tindak lanjut

| ID | Temuan | Dampak | Tindak lanjut |
|---|---|---|---|
| T01 | Pembanding dashboard semula memakai jumlah hari sebelum periode terpilih sehingga tidak membandingkan rentang kalender yang setara. | Nilai perbandingan bulan dapat menyesatkan, terutama untuk bulan berdurasi berbeda. | Diperbaiki: periode dalam satu bulan dibandingkan dengan tanggal yang sama bulan sebelumnya; bulan penuh dibandingkan dengan bulan penuh; periode tanpa padanan tidak menampilkan persentase. |
| T02 | URL live belum berhasil diverifikasi dari lingkungan pengujian ini. | U15 belum dapat dinyatakan lulus. | Kelompok membuka URL dari browser lain/incognito, memastikan login/fitur/CSV berfungsi, lalu mencatat hasil dan bukti. |

## 4. Instalasi bersih dan uji pytest

Jalankan pada clone/folder baru dengan Python 3.12:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-uji.txt
python -m pytest -q
python seed_simulasi.py
streamlit run app.py
```

Database lokal `perpustakaan.db` diabaikan Git. Untuk uji database kosong,
gunakan direktori kerja/clone baru tanpa database tersebut. Jangan hapus
database kerja yang berisi data penting.

Hasil terakhir di lingkungan pengembangan (Python 3.12.3, Streamlit 1.68.0,
pandas 3.1.2, pytest 9.2.0):

```text
23 passed
```

`test_keamanan.py` mencakup autentikasi dan hash sandi, sesi, penonaktifan
akun, pengelolaan akun, penolakan otorisasi backend, pembatalan/konsistensi
stok dan peminjam, seed simulasi, migrasi skema, serta UI melalui Streamlit
AppTest. `test_laporan.py` memverifikasi pembanding kalender, periode tidak
setara, baseline nol, rekap nonbatal, dan ekspor CSV transaksi/audit.

Folder `docs/screenshot/uji/` berisi bukti JPG antarmuka, termasuk
`08_dashboard kepala.jpeg` dan `09_owner dasbor.jpeg` yang diperbarui agar
sesuai dengan hak akses dan dasbor saat ini. Screenshot lokal bukan pengganti
verifikasi URL live; status B23 tetap belum lulus.
