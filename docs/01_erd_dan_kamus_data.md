# ERD dan Kamus Data SIPINTER

ERD ini mengikuti definisi tabel pada `SKEMA` di `database.py`. Diagram dapat
dirender langsung oleh GitHub karena menggunakan Mermaid. Sumber Draw.io
editable tersedia di [`erd/erd-sipinter.drawio`](erd/erd-sipinter.drawio);
PNG tidak disertakan. Setiap PK integer memakai nama khusus sesuai tabel,
sedangkan FK memakai nama tabel induknya. Skema berisi 14 tabel dan 8 foreign
key yang dideklarasikan SQLite.

```mermaid
erDiagram
    pengguna ||--o| sesi_pengguna : "memiliki"
    pengguna o|--o{ jejak_audit : "melakukan"
    peminjam ||--o{ transaksi : "memiliki"
    buku ||--o{ transaksi : "dipinjam"
    penulis ||--o{ buku : "menulis"
    penerbit ||--o{ buku : "menerbitkan"
    transaksi ||--o{ log_whatsapp : "menghasilkan"
    buku o|--|| master_buku_ref : "dipetakan"
    kategori_buku ||..o{ buku : "mengelompokkan secara logis"
    pengguna o|..o{ transaksi : "membuat"
    pengguna o|..o{ transaksi : "membatalkan"

    pengguna {
        int id_pengguna PK
        string username UK
        string password_hash
        string role
        int aktif
        datetime dibuat_pada
    }
    sesi_pengguna {
        int id_pengguna PK, FK
        string token_hash UK
        real dibuat_pada
        real aktivitas_terakhir
    }
    jejak_audit {
        int id_jejak_audit PK
        int id_pengguna FK "nullable"
        string username
        string aksi
        string entitas
        int id_entitas "nullable"
        string rincian "nullable"
        datetime dibuat_pada
    }
    peminjam {
        int id_peminjam PK
        string nim UK
        string nama
        string program_studi
        string jurusan
        string kelas
        string no_whatsapp
    }
    buku {
        int id_buku PK
        string kode_buku UK
        string isbn
        string judul
        string kategori "relasi logis"
        int id_penulis FK
        int id_penerbit FK
        int tahun_terbit
        int stok_total
        int stok_tersedia
    }
    transaksi {
        int id_transaksi PK
        string kode_transaksi UK
        int id_peminjam FK
        int id_buku FK
        date tanggal_pinjam
        date tanggal_tenggat
        int jumlah_perpanjang
        date tanggal_kembali "nullable"
        int hari_terlambat
        int total_denda
        int denda_lunas
        string status
        int dibuat_oleh "relasi logis, nullable"
        string dibuat_oleh_nama "nullable"
        int dibatalkan_oleh "relasi logis, nullable"
        string dibatalkan_oleh_nama "nullable"
        datetime dibatalkan_pada "nullable"
        string alasan_pembatalan "nullable"
    }
    log_whatsapp {
        int id_log_whatsapp PK
        int id_transaksi FK
        string jenis
        string no_tujuan
        string isi_pesan
        string status
        datetime waktu_kirim
    }
    kategori_buku {
        int id_kategori_buku PK
        string nama_kategori UK
        string kode UK
    }
    penulis {
        int id_penulis PK
        string nama_penulis UK
    }
    penerbit {
        int id_penerbit PK
        string nama_penerbit UK
    }
    pengaturan {
        int id_pengaturan PK
        int lama_pinjam
        int maks_perpanjang
        int tarif_denda_per_hari
        string token_whatsapp "nullable"
    }
    master_data_sync {
        string sumber PK
        string checksum
    }
    master_buku_ref {
        string kode_sumber PK
        int id_buku FK, UK
    }
    migrasi_autentikasi {
        string versi PK
        datetime diterapkan_pada
    }
```

**Keterangan relasi:** garis utuh (`--`) menunjukkan foreign key yang
dideklarasikan pada skema SQLite. Garis putus-putus (`..`) menunjukkan relasi
logis yang tidak memiliki constraint foreign key. Karena itu, relasi `BUKU`
ke `TRANSAKSI` harus menuju `TRANSAKSI.id_buku`; sementara `dibuat_oleh` dan
`dibatalkan_oleh` bukan foreign key database. `BUKU.kategori` menyimpan nama
kategori, bukan `kategori_buku.id_kategori_buku`.

Setiap primary key memiliki nama unik sesuai tabel, misalnya
`pengguna.id_pengguna` dan `buku.id_buku`. Foreign key selalu menunjuk pasangan
tabel dan kolom yang spesifik, misalnya
`transaksi.id_buku -> buku.id_buku`.
Inisialisasi database mengganti nama kolom PK generik pada database lama tanpa
mengubah nilai ID atau alur transaksi; akses aplikasi lama `row["id"]` tetap
disediakan sebagai alias kompatibilitas.

`JEJAK_AUDIT.id_pengguna` adalah foreign key nullable. Jika akun dihapus,
kode aplikasi mengosongkan referensi pengguna tersebut agar riwayat audit
tetap tersimpan. Kolom `dibuat_oleh` dan `dibatalkan_oleh` pada transaksi
juga nullable dan tidak memiliki foreign key; kolom nama pelaku menyimpan
snapshot identitas untuk riwayat.

Tabel `PENGATURAN`, `MASTER_DATA_SYNC`, dan `MIGRASI_AUTENTIKASI` berdiri
sendiri pada skema saat ini karena tidak memiliki relasi foreign key ke tabel
lain.

## Relasi foreign key

| Tabel induk (PK) | Tabel anak (FK) | Kardinalitas | Penghapusan induk | Makna |
|---|---|---|---|---|
| `pengguna.id_pengguna` | `sesi_pengguna.id_pengguna` | Satu akun memiliki nol atau satu sesi aktif; satu sesi milik tepat satu akun | `CASCADE` | Sesi dihapus otomatis bersama akun. |
| `pengguna.id_pengguna` | `jejak_audit.id_pengguna` | Satu akun dapat tercatat di banyak baris audit; satu baris audit memiliki nol atau satu akun terkait | `NO ACTION`; aplikasi mengosongkan FK lebih dulu saat akun dihapus | Snapshot `username` menjaga audit tetap terbaca. |
| `peminjam.id_peminjam` | `transaksi.id_peminjam` | Satu peminjam dapat mempunyai banyak transaksi; satu transaksi mempunyai tepat satu peminjam | `NO ACTION` | Riwayat tidak boleh menunjuk ke peminjam yang tidak ada. |
| `buku.id_buku` | `transaksi.id_buku` | Satu buku dapat dirujuk banyak transaksi; satu transaksi mempunyai tepat satu buku | `NO ACTION` | Kolom transaksi yang menjadi FK adalah `id_buku`. |
| `penulis.id_penulis` | `buku.id_penulis` | Satu penulis dapat terhubung ke banyak buku; satu buku mempunyai tepat satu penulis | `NO ACTION` | Data penulis katalog. |
| `penerbit.id_penerbit` | `buku.id_penerbit` | Satu penerbit dapat terhubung ke banyak buku; satu buku mempunyai tepat satu penerbit | `NO ACTION` | Data penerbit katalog. |
| `transaksi.id_transaksi` | `log_whatsapp.id_transaksi` | Satu transaksi dapat mempunyai banyak log pesan; satu log terkait ke tepat satu transaksi | `NO ACTION` | Riwayat notifikasi transaksi. |
| `buku.id_buku` | `master_buku_ref.id_buku` | Satu buku dipetakan ke nol atau satu referensi master; satu referensi menunjuk tepat satu buku | `CASCADE` | Kode sumber master unik dan relasinya tidak dipakai sebagai riwayat transaksi. |

Kategori bukan relasi FK: `buku.kategori` menyimpan teks nama kategori, sementara
`kategori_buku.nama_kategori` mempunyai nilai unik. `transaksi.dibuat_oleh` dan
`transaksi.dibatalkan_oleh` juga bukan relasi FK, sehingga garisnya ditandai
relasi logis pada diagram.

## Komponen skema untuk kebutuhan UAS

| Komponen | Tabel/kolom aktual | Tujuan |
|---|---|---|
| Akun dan peran | `pengguna` (`username`, `password_hash`, `role`, `aktif`) | Autentikasi sandi hash dan pemisahan tugas Petugas/Kepala/Pimpinan. |
| Sesi | `sesi_pengguna` | Token sesi disimpan dalam bentuk hash, mendukung logout dan pencabutan sesi. |
| Jejak aktivitas | `jejak_audit` | Mencatat aksi akun dan waktu aktivitas. |
| Jejak transaksi | `transaksi.dibuat_oleh*`, `dibatalkan_oleh*`, `dibatalkan_pada`, `alasan_pembatalan` | Menyimpan pembuat, pembatal, waktu, dan alasan tanpa hapus fisik transaksi. |
| Konsistensi stok | `buku.stok_total`, `buku.stok_tersedia`, `transaksi.status` | Backend mengurangi stok saat pinjam dan memulihkan stok sesuai status saat pembatalan/pengembalian. |
| Pelaporan | `laporan.py` dan data `transaksi` | Menghasilkan KPI periode, pembanding kalender, dan CSV dari baris transaksi. |

## Kamus data ringkas

| Tabel | Fungsi |
|---|---|
| `pengguna` | Akun, hash sandi, peran, status aktif, dan waktu pembuatan. Peran valid: `petugas`, `kepala`, `pimpinan`. |
| `sesi_pengguna` | Sesi aktif per akun. Hanya hash token yang disimpan; token mentah tidak disimpan di database. |
| `jejak_audit` | Riwayat aktivitas dan pelaku; referensi akun dapat kosong tanpa menghapus audit. |
| `peminjam` | Data peminjam simulasi perpustakaan. |
| `buku` | Katalog buku, relasi penulis/penerbit, kategori, dan informasi stok. |
| `transaksi` | Peminjaman, pengembalian, denda, status, dan jejak pembuat/pembatalan. Status aplikasi: `DIPINJAM`, `TERLAMBAT`, `DIKEMBALIKAN`, `DIBATALKAN`. |
| `log_whatsapp` | Catatan pesan notifikasi terkait transaksi. |
| `kategori_buku`, `penulis`, `penerbit` | Data referensi katalog. |
| `pengaturan` | Lama pinjam, batas perpanjangan, tarif denda, dan token WhatsApp. |
| `master_data_sync` | Checksum sumber data master untuk sinkronisasi. |
| `master_buku_ref` | Pemetaan kode sumber katalog ke baris buku; `id_buku` unik dan memiliki FK ke `buku`. |
| `migrasi_autentikasi` | Penanda versi migrasi autentikasi yang sudah diterapkan. |

## Kamus data kolom

`PK` unik per tabel; `FK` hanya dicantumkan bila dideklarasikan di SQLite;
`UNIQUE` berarti constraint unik. Kolom yang tidak ditandai nullable adalah
`NOT NULL` pada skema.

| Tabel | Kolom (tipe; kunci/nullable/default penting) |
|---|---|
| `pengguna` | `id_pengguna` INTEGER PK; `username` TEXT UNIQUE NOT NULL; `password_hash` TEXT NOT NULL; `role` TEXT NOT NULL, CHECK `kepala/petugas/pimpinan`; `aktif` INTEGER NOT NULL DEFAULT 1, CHECK 0/1; `dibuat_pada` TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP. |
| `sesi_pengguna` | `id_pengguna` INTEGER PK, FK → `pengguna.id_pengguna` ON DELETE CASCADE; `token_hash` TEXT UNIQUE NOT NULL; `dibuat_pada`, `aktivitas_terakhir` REAL NOT NULL. |
| `jejak_audit` | `id_jejak_audit` INTEGER PK; `id_pengguna` INTEGER nullable FK → `pengguna.id_pengguna`; `username`, `aksi`, `entitas` TEXT NOT NULL; `id_entitas` INTEGER nullable; `rincian` TEXT nullable; `dibuat_pada` TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP. |
| `peminjam` | `id_peminjam` INTEGER PK; `nim` TEXT UNIQUE NOT NULL; `nama`, `program_studi`, `jurusan`, `kelas`, `no_whatsapp` TEXT NOT NULL. Data seed memakai identitas sintetis. |
| `buku` | `id_buku` INTEGER PK; `kode_buku` TEXT UNIQUE NOT NULL; `isbn`, `judul`, `kategori` TEXT NOT NULL; `id_penulis` INTEGER NOT NULL FK → `penulis.id_penulis`; `id_penerbit` INTEGER NOT NULL FK → `penerbit.id_penerbit`; `tahun_terbit` INTEGER NOT NULL; `stok_total`, `stok_tersedia` INTEGER NOT NULL DEFAULT 0. `kategori` bukan FK. |
| `transaksi` | `id_transaksi` INTEGER PK; `kode_transaksi` TEXT UNIQUE NOT NULL; `id_peminjam` INTEGER NOT NULL FK → `peminjam.id_peminjam`; `id_buku` INTEGER NOT NULL FK → `buku.id_buku`; `tanggal_pinjam`, `tanggal_tenggat` TEXT NOT NULL; `jumlah_perpanjang` INTEGER NOT NULL DEFAULT 0; `tanggal_kembali` TEXT nullable; `hari_terlambat`, `total_denda`, `denda_lunas` INTEGER NOT NULL DEFAULT 0; `status` TEXT NOT NULL DEFAULT `DIPINJAM`; `dibuat_oleh`, `dibatalkan_oleh` INTEGER nullable (relasi logis); `dibuat_oleh_nama`, `dibatalkan_oleh_nama`, `dibatalkan_pada`, `alasan_pembatalan` TEXT nullable. |
| `log_whatsapp` | `id_log_whatsapp` INTEGER PK; `id_transaksi` INTEGER NOT NULL FK → `transaksi.id_transaksi`; `jenis`, `no_tujuan`, `isi_pesan`, `status`, `waktu_kirim` TEXT NOT NULL. |
| `kategori_buku` | `id_kategori_buku` INTEGER PK; `nama_kategori`, `kode` TEXT UNIQUE NOT NULL. |
| `penulis` | `id_penulis` INTEGER PK; `nama_penulis` TEXT UNIQUE NOT NULL. |
| `penerbit` | `id_penerbit` INTEGER PK; `nama_penerbit` TEXT UNIQUE NOT NULL. |
| `pengaturan` | `id_pengaturan` INTEGER PK CHECK `id_pengaturan = 1`; `lama_pinjam` INTEGER NOT NULL DEFAULT 7; `maks_perpanjang` INTEGER NOT NULL DEFAULT 1; `tarif_denda_per_hari` INTEGER NOT NULL DEFAULT 1000; `token_whatsapp` TEXT nullable DEFAULT string kosong. |
| `master_data_sync` | `sumber` TEXT PK; `checksum` TEXT NOT NULL. |
| `master_buku_ref` | `kode_sumber` TEXT PK; `id_buku` INTEGER NOT NULL UNIQUE FK → `buku.id_buku` ON DELETE CASCADE. |
| `migrasi_autentikasi` | `versi` TEXT PK; `diterapkan_pada` TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP. |

Database menggunakan SQLite. Nilai tanggal disimpan sebagai `TEXT`, sedangkan
waktu sesi (`sesi_pengguna.dibuat_pada` dan `aktivitas_terakhir`) memakai
`REAL` berupa timestamp.

Pembatalan transaksi tidak menghapus baris transaksi. Sistem menyimpan akun
atau snapshot nama pembatal, waktu pembatalan, dan alasan; stok dikembalikan
jika transaksi yang dibatalkan masih berstatus pinjaman aktif.

## Aturan bisnis dan penjaganya

| Aturan | Constraint database | Validasi aplikasi/backend |
|---|---|---|
| Login menggunakan hash, bukan sandi teks biasa | `pengguna.password_hash` wajib | `hash_password` menggunakan PBKDF2-HMAC-SHA256; login hanya menerima akun aktif. |
| Peran diakui sistem | Tidak ada nilai role di luar CHECK | Pembuatan akun hanya menerima `petugas`, `kepala`, `pimpinan`; fungsi tulis memeriksa peran terbaru dari DB. |
| Transaksi merujuk peminjam dan buku yang ada | FK `transaksi.id_peminjam`, `transaksi.id_buku` | `proses_peminjaman` memeriksa status pinjaman aktif dan stok. |
| Stok tidak negatif saat meminjam | Tidak ada CHECK stok nonnegatif | `proses_peminjaman` mengurangi stok bersyarat dan membatalkan transaksi DB jika gagal. |
| Pembatalan menyimpan jejak dan tidak menghapus transaksi | Kolom pembatal nullable; tidak ada operasi delete transaksi | `batalkan_transaksi` hanya mengizinkan Kepala aktif, wajib alasan, mencatat akun/nama/waktu, dan memulihkan stok jika masih dipinjam dalam transaksi DB. |
| Pimpinan dapat mengelola akun tetapi tidak menulis data bisnis/ master | Tidak ada CHECK peran per tabel | Fungsi pengelolaan akun mengizinkan Pimpinan aktif; transaksi dan master tetap dibatasi pada peran operasional/pengawas. |
| Satu akun memiliki paling banyak satu sesi aktif | PK `sesi_pengguna.id_pengguna` | Login baru mengganti sesi lama; sesi kedaluwarsa atau akun nonaktif ditolak. |

## Pemeriksaan kesesuaian skema

Jalankan pemeriksaan ini setelah inisialisasi database untuk melihat kolom dan
foreign key aktual; cocokkan hasilnya dengan ERD di atas.

```python
import database as db

db.inisialisasi()
conn = db.koneksi()
try:
    tabel = conn.execute(
        "SELECT name FROM sqlite_master "
        "WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name"
    )
    for (nama,) in tabel:
        kolom = conn.execute(f"PRAGMA table_info({nama})").fetchall()
        foreign_keys = conn.execute(
            f"PRAGMA foreign_key_list({nama})"
        ).fetchall()
        print(nama, [row["name"] for row in kolom])
        print([
            f'{row["from"]} -> {row["table"]}.{row["to"]}'
            for row in foreign_keys
        ])
finally:
    conn.close()
```
