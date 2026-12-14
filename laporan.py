"""Rekap bisnis SIPINTER dari baris transaksi yang sama dengan laporan CSV."""

import calendar
from datetime import date

import pandas as pd


NAMA_BULAN = (
    "Januari", "Februari", "Maret", "April", "Mei", "Juni",
    "Juli", "Agustus", "September", "Oktober", "November", "Desember",
)


def daftar_bulan(tanggal_mulai, tanggal_selesai):
    if tanggal_mulai > tanggal_selesai:
        raise ValueError("Tanggal mulai tidak boleh setelah tanggal selesai.")
    kode_mulai = tanggal_mulai.year * 12 + tanggal_mulai.month - 1
    kode_selesai = tanggal_selesai.year * 12 + tanggal_selesai.month - 1
    return [
        date(kode // 12, kode % 12 + 1, 1)
        for kode in range(kode_selesai, kode_mulai - 1, -1)
    ]


def label_bulan(bulan):
    return f"{NAMA_BULAN[bulan.month - 1]} {bulan.year}"


def rentang_bulan(bulan):
    hari_dalam_bulan = calendar.monthrange(bulan.year, bulan.month)[1]
    return (
        date(bulan.year, bulan.month, 1),
        date(bulan.year, bulan.month, hari_dalam_bulan),
    )


def periode_sebelumnya(tanggal_mulai, tanggal_selesai):
    if tanggal_mulai > tanggal_selesai:
        raise ValueError("Tanggal mulai tidak boleh setelah tanggal selesai.")
    if (tanggal_mulai.year, tanggal_mulai.month) != (
        tanggal_selesai.year,
        tanggal_selesai.month,
    ):
        return None, None

    hari_dalam_bulan = calendar.monthrange(
        tanggal_mulai.year, tanggal_mulai.month
    )[1]
    bulan_sebelumnya = tanggal_mulai.month - 1 or 12
    tahun_sebelumnya = tanggal_mulai.year - (tanggal_mulai.month == 1)
    hari_bulan_sebelumnya = calendar.monthrange(
        tahun_sebelumnya, bulan_sebelumnya
    )[1]
    awal_bulan_sebelumnya = date(tahun_sebelumnya, bulan_sebelumnya, 1)

    if tanggal_mulai.day == 1 and tanggal_selesai.day == hari_dalam_bulan:
        return (
            awal_bulan_sebelumnya,
            date(tahun_sebelumnya, bulan_sebelumnya, hari_bulan_sebelumnya),
        )
    if (
        tanggal_mulai.day > hari_bulan_sebelumnya
        or tanggal_selesai.day > hari_bulan_sebelumnya
    ):
        return None, None
    return (
        date(tahun_sebelumnya, bulan_sebelumnya, tanggal_mulai.day),
        date(tahun_sebelumnya, bulan_sebelumnya, tanggal_selesai.day),
    )


def perubahan_persen(nilai, pembanding):
    if pembanding == 0:
        return None
    return (nilai - pembanding) / pembanding * 100


def ringkasan_keputusan(transaksi):
    nonbatal = [row for row in transaksi if row["status"] != "DIBATALKAN"]
    return {
        "transaksi_nonbatal": len(nonbatal),
        "dipinjam": sum(row["status"] == "DIPINJAM" for row in nonbatal),
        "terlambat": sum(row["status"] == "TERLAMBAT" for row in nonbatal),
        "dikembalikan": sum(row["status"] == "DIKEMBALIKAN" for row in nonbatal),
        "total_denda": sum(row["total_denda"] for row in nonbatal),
    }


def data_csv_transaksi(transaksi):
    rows = [
        {
            "Kode Transaksi": row["kode_transaksi"],
            "Tanggal Pinjam": row["tanggal_pinjam"],
            "NIM Simulasi": row["nim"],
            "Nama Peminjam Simulasi": row["nama_peminjam"],
            "Kode Buku": row["kode_buku"],
            "Judul Buku": row["judul"],
            "Tanggal Tenggat": row["tanggal_tenggat"],
            "Tanggal Kembali": row["tanggal_kembali"] or "",
            "Status": row["status"],
            "Denda": row["total_denda"],
            "Pembuat": row["dibuat_oleh_nama"] or "",
            "Pembatal": row["dibatalkan_oleh_nama"] or "",
            "Waktu Pembatalan": row["dibatalkan_pada"] or "",
            "Alasan Pembatalan": row["alasan_pembatalan"] or "",
        }
        for row in transaksi
    ]
    return pd.DataFrame(rows).to_csv(index=False).encode("utf-8-sig")


def data_csv_audit(jejak):
    rows = [
        {
            "Waktu": row["dibuat_pada"],
            "Pengguna": row["username"],
            "Aksi": row["aksi"],
            "Entitas": row["entitas"],
            "ID Entitas": row["id_entitas"] or "",
            "Rincian": row["rincian"] or "",
        }
        for row in jejak
    ]
    return pd.DataFrame(rows).to_csv(index=False).encode("utf-8-sig")
