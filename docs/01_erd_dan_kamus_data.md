# ERD dan Kamus Data SIPINTER

ERD berikut merangkum tabel inti yang dibuat oleh `database.py`.

```mermaid
erDiagram
    PENGGUNA ||--o{ JEJAK_AUDIT : melakukan
    PENGGUNA ||--o{ TRANSAKSI : membuat
    PENGGUNA ||--o{ TRANSAKSI : membatalkan
    PEMINJAM ||--o{ TRANSAKSI : meminjam
    BUKU ||--o{ TRANSAKSI : dipinjam
    PENULIS ||--o{ BUKU : menulis
    PENERBIT ||--o{ BUKU : menerbitkan
    KATEGORI_BUKU ||--o{ BUKU : mengelompokkan
    TRANSAKSI ||--o{ LOG_WHATSAPP : notifikasi
```

`dibuat_oleh` dan `dibatalkan_oleh` menyimpan ID akun bila tindakan berasal
dari akun; kolom nama menyimpan snapshot pelaku supaya jejak tetap terbaca.
Data contoh yang dibuat seed dapat menggunakan label pelaku `PETUGAS DEMO` /
`KEPALA DEMO`.
Relasi dari `transaksi` ke akun adalah relasi logis: kolom pelaku transaksi
tidak memiliki deklarasi foreign key pada skema SQLite saat ini.

| Tabel | Kolom penting | Fungsi |
|---|---|---|
| `pengguna` | `id`, `username`, `password_hash`, `role`, `aktif`, `dibuat_pada` | Akun dan status akses. `role` dibatasi ke `petugas`, `kepala`, `pimpinan`. |
| `sesi_pengguna` | `id_pengguna`, `token_hash`, `dibuat_pada`, `aktivitas_terakhir` | Sesi aktif; token mentah tidak disimpan. |
| `buku` | `id`, `kode_buku`, `judul`, `kategori`, `stok_total`, `stok_tersedia` | Katalog dan ketersediaan buku. |
| `peminjam` | `id`, `nim`, `nama`, `program_studi`, `jurusan`, `kelas`, `no_whatsapp` | Identitas anggota simulasi. |
| `transaksi` | `kode_transaksi`, `id_peminjam`, `id_buku`, tanggal, `status`, `total_denda` | Peminjaman/pengembalian dan keadaan aktif. |
| `transaksi` (jejak) | `dibuat_oleh`, `dibuat_oleh_nama`, `dibatalkan_oleh`, `dibatalkan_oleh_nama`, `dibatalkan_pada`, `alasan_pembatalan` | Pelaku, waktu, dan alasan pembatalan tanpa penghapusan fisik. |
| `jejak_audit` | `id_pengguna`, `username`, `aksi`, `entitas`, `id_entitas`, `rincian`, `dibuat_pada` | Riwayat aktivitas dan perubahan akun/transaksi. |
| `kategori_buku`, `penulis`, `penerbit` | ID dan atribut nama/kode | Normalisasi data master. |
| `pengaturan` | `lama_pinjam`, `maks_perpanjang`, `tarif_denda_per_hari` | Konfigurasi operasional. |

Status transaksi: `DIPINJAM`, `TERLAMBAT`, `DIKEMBALIKAN`, dan
`DIBATALKAN`. Transaksi batal tetap disimpan; stok dipulihkan hanya bila
pembatalan mengakhiri pinjaman yang masih aktif.
