# ERD dan Kamus Data SIPINTER

ERD ini mengikuti definisi tabel pada `SKEMA` di `database.py`. Diagram dapat
dirender langsung oleh GitHub karena menggunakan Mermaid.

```mermaid
erDiagram
    PENGGUNA {
        INTEGER id PK
        TEXT username UK
        TEXT password_hash
        TEXT role "petugas | kepala | pimpinan"
        INTEGER aktif
        TEXT dibuat_pada
    }

    SESI_PENGGUNA {
        INTEGER id_pengguna PK, FK
        TEXT token_hash UK
        REAL dibuat_pada
        REAL aktivitas_terakhir
    }

    JEJAK_AUDIT {
        INTEGER id PK
        INTEGER id_pengguna FK "nullable"
        TEXT username
        TEXT aksi
        TEXT entitas
        INTEGER id_entitas "nullable"
        TEXT rincian "nullable"
        TEXT dibuat_pada
    }

    PEMINJAM {
        INTEGER id PK
        TEXT nim UK
        TEXT nama
        TEXT program_studi
        TEXT jurusan
        TEXT kelas
        TEXT no_whatsapp
    }

    BUKU {
        INTEGER id PK
        TEXT kode_buku UK
        TEXT isbn
        TEXT judul
        TEXT kategori "relasi logis ke KATEGORI_BUKU.nama_kategori"
        INTEGER id_penulis FK
        INTEGER id_penerbit FK
        INTEGER tahun_terbit
        INTEGER stok_total
        INTEGER stok_tersedia
    }

    TRANSAKSI {
        INTEGER id PK
        TEXT kode_transaksi UK
        INTEGER id_peminjam FK
        INTEGER id_buku FK
        TEXT tanggal_pinjam
        TEXT tanggal_tenggat
        INTEGER jumlah_perpanjang
        TEXT tanggal_kembali "nullable"
        INTEGER hari_terlambat
        INTEGER total_denda
        INTEGER denda_lunas
        TEXT status
        INTEGER dibuat_oleh "nullable, relasi logis"
        TEXT dibuat_oleh_nama "nullable"
        INTEGER dibatalkan_oleh "nullable, relasi logis"
        TEXT dibatalkan_oleh_nama "nullable"
        TEXT dibatalkan_pada "nullable"
        TEXT alasan_pembatalan "nullable"
    }

    LOG_WHATSAPP {
        INTEGER id PK
        INTEGER id_transaksi FK
        TEXT jenis
        TEXT no_tujuan
        TEXT isi_pesan
        TEXT status
        TEXT waktu_kirim
    }

    KATEGORI_BUKU {
        INTEGER id PK
        TEXT nama_kategori UK
        TEXT kode UK
    }

    PENULIS {
        INTEGER id PK
        TEXT nama_penulis UK
    }

    PENERBIT {
        INTEGER id PK
        TEXT nama_penerbit UK
    }

    PENGATURAN {
        INTEGER id PK
        INTEGER lama_pinjam
        INTEGER maks_perpanjang
        INTEGER tarif_denda_per_hari
        TEXT token_whatsapp "nullable"
    }

    MASTER_DATA_SYNC {
        TEXT sumber PK
        TEXT checksum
    }

    MASTER_BUKU_REF {
        TEXT kode_sumber PK
        INTEGER id_buku FK, UK
    }

    MIGRASI_AUTENTIKASI {
        TEXT versi PK
        TEXT diterapkan_pada
    }

    PENGGUNA ||--o| SESI_PENGGUNA : memiliki
    PENGGUNA o|--o{ JEJAK_AUDIT : melakukan
    PENGGUNA o|..o{ TRANSAKSI : membuat
    PENGGUNA o|..o{ TRANSAKSI : membatalkan
    PEMINJAM ||--o{ TRANSAKSI : meminjam
    BUKU ||--o{ TRANSAKSI : dirujuk_oleh_id_buku
    TRANSAKSI ||--o{ LOG_WHATSAPP : menghasilkan
    PENULIS ||--o{ BUKU : menulis
    PENERBIT ||--o{ BUKU : menerbitkan
    KATEGORI_BUKU ||..o{ BUKU : mengelompokkan_secara_logis
    BUKU o|--|| MASTER_BUKU_REF : dirujuk
```

**Keterangan relasi:** garis utuh (`--`) menunjukkan foreign key yang
dideklarasikan pada skema SQLite. Garis putus-putus (`..`) menunjukkan relasi
logis yang tidak memiliki constraint foreign key. Karena itu, relasi `BUKU`
ke `TRANSAKSI` harus menuju `TRANSAKSI.id_buku`; sementara `dibuat_oleh` dan
`dibatalkan_oleh` bukan foreign key database. `BUKU.kategori` menyimpan nama
kategori, bukan `KATEGORI_BUKU.id`.

`JEJAK_AUDIT.id_pengguna` adalah foreign key nullable. Jika akun dihapus,
kode aplikasi mengosongkan referensi pengguna tersebut agar riwayat audit
tetap tersimpan. Kolom `dibuat_oleh` dan `dibatalkan_oleh` pada transaksi
juga nullable dan tidak memiliki foreign key; kolom nama pelaku menyimpan
snapshot identitas untuk riwayat.

Tabel `PENGATURAN`, `MASTER_DATA_SYNC`, dan `MIGRASI_AUTENTIKASI` berdiri
sendiri pada skema saat ini karena tidak memiliki relasi foreign key ke tabel
lain.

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

Database menggunakan SQLite. Nilai tanggal disimpan sebagai `TEXT`, sedangkan
waktu sesi (`sesi_pengguna.dibuat_pada` dan `aktivitas_terakhir`) memakai
`REAL` berupa timestamp.

Pembatalan transaksi tidak menghapus baris transaksi. Sistem menyimpan akun
atau snapshot nama pembatal, waktu pembatalan, dan alasan; stok dikembalikan
jika transaksi yang dibatalkan masih berstatus pinjaman aktif.
