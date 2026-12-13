# Skenario Black-box dan Hasil Pengujian

Hasil lokal terakhir: `python -m pytest -q` — **15 passed**. Pengujian
deployment publik dan beberapa langkah UI manual tetap perlu dilengkapi.

| No. | Kondisi awal | Langkah / input | Hasil diharapkan | Hasil aktual | Status / bukti |
|---:|---|---|---|---|---|
| 1 | Database seed, akun aktif | Login `petugas.demo` dengan sandi benar | Login berhasil sebagai Petugas | Login valid diuji melalui AppTest | Lulus otomatis — `test_login_logout_and_sessions_are_isolated` |
| 2 | Database seed | Login dengan sandi salah | Ditolak, pesan generik, sandi tidak disimpan di sesi | Penolakan pesan salah sandi diverifikasi | Lulus otomatis — `test_login_logout_and_sessions_are_isolated` |
| 3 | Pengguna sudah login | Ganti sandi dengan sandi lama benar dan sandi baru sesuai | Hash berubah, sandi lama ditolak, sesi lama dicabut | Hash dan autentikasi sandi lama/baru terverifikasi | Lulus otomatis — `test_password_change_and_audit` |
| 4 | Tiga akun demo tersedia | Masuk bergantian sebagai Petugas, Kepala, Pimpinan | Menu sesuai matriks; Pimpinan hanya dapat membaca dasbor/laporan | Menu Pimpinan dibatasi; alur Petugas/Kepala diuji dengan AppTest | Lulus otomatis terbatas — `test_pimpinan_dashboard_is_read_only_and_renders`, `test_login_logout_and_sessions_are_isolated` |
| 5 | Ada transaksi aktif; akun Petugas/Pimpinan | Akun → batalkan transaksi → penolakan; bandingkan stok/status | Ditolak backend dan data tetap sama | Peran Petugas dan Pimpinan palsu ditolak; master tetap sama | Lulus otomatis — `test_cancellation_reverses_stock_and_is_audited` |
| 6 | Buku tersedia dan anggota simulasi | Petugas → catat peminjaman → Kepala → batalkan dengan alasan | Transaksi tetap tersimpan; stok dipulihkan; pembuat/pembatal/waktu/alasan tercatat | Stok dan kolom jejak transaksi diverifikasi | Lulus otomatis — `test_cancellation_reverses_stock_and_is_audited` |
| 7 | Kepala login | Kepala → Pengguna → buat akun dengan peran valid | Akun hash tersimpan dan dapat login | Pembuatan, reset, nonaktif, dan penghapusan akun diuji | Lulus otomatis — `test_login_logout_and_sessions_are_isolated`, `test_kepala_can_reset_another_users_password_and_revoke_session`, `test_kepala_can_delete_user_and_audit_history_is_preserved` |
| 8 | Riwayat audit tersedia | Kepala → Laporan → Jejak Audit | Aksi, pelaku, waktu, entitas dan rincian terlihat | Jejak audit database diverifikasi; tampilan UI belum diuji manual | Sebagian — `tests/test_auth.py`; perlu bukti screenshot |
| 9 | Periode memuat transaksi aktif dan batal | Bandingkan KPI/grafik dengan CSV | Baris sumber sama; transaksi batal tidak dihitung sebagai nilai aktif | Rekap mengecualikan batal; ekspor CSV menyertakan riwayat status | Lulus otomatis pada rekap/CSV — `test_cancellation_reverses_stock_and_is_audited`; visual chart perlu demo |
| 10 | Periode terisi dan periode sebelumnya terisi | Ubah tanggal periode | KPI periode dan pembanding berubah; KPI kondisi saat ini tetap | Jangka pembanding setara diuji; interaksi filter dan kondisi tetap perlu demo | Sebagian — `test_equal_period_comparison_and_zero_baseline` |
| 11 | Pilih tanggal tanpa transaksi | Buka Dasbor Keputusan | Pesan periode kosong; angka tidak dibuat-buat | Logika empty-state tersedia; belum diverifikasi melalui UI | Perlu verifikasi manual |
| 12 | Pembanding tidak memiliki transaksi | Pilih periode dengan pembanding kosong | Tampilkan keterangan; tidak membagi nol atau mengarang persentase | Helper mengembalikan tidak ada persentase untuk pembanding nol | Lulus logika otomatis; pesan UI perlu demo — `test_equal_period_comparison_and_zero_baseline` |
| 13 | Database SQLite belum ada | Jalankan `python seed_simulasi.py` | Tiga akun simulasi dan transaksi lintas periode dibuat; pengulangan tidak menggandakan | Tiga peran, 15+ transaksi, ≥3 bulan, dan idempotensi terverifikasi | Lulus otomatis — `test_seed_creates_simulated_accounts_and_periods_idempotently` |
| 14 | Clone baru dan Python 3.12 | Pasang requirements, jalankan `python -m pytest -q`, lalu Streamlit | Instalasi dan pytest berhasil; app dapat dimulai | Virtualenv dibuat dari requirements; 15 tes lulus | Lulus lokal — `15 passed`; belum ada bukti komputer anggota lain |
| 15 | URL aplikasi publik tercantum di README | Buka https://sipinter-perpustakaan.streamlit.app/ dalam mode incognito, login ketiga peran, unduh CSV | Tidak ada traceback; alur dan CSV dapat diuji publik | Belum terverifikasi saat dokumentasi diperbarui | Perlu uji langsung kelompok; akses dari lingkungan ini gagal karena DNS tidak dapat menyelesaikan hostname |

Uji manual dan deployment belum lulus sebelum bukti ditambahkan. Lengkapi
tanggal, perangkat/lingkungan, status, dan tangkapan layar yang hanya memuat
data simulasi.
