"""Rekap bisnis SIPINTER dari baris transaksi yang sama dengan laporan CSV."""

from datetime import timedelta

import pandas as pd


def periode_sebelumnya(tanggal_mulai, tanggal_selesai):
    jumlah_hari = (tanggal_selesai - tanggal_mulai).days + 1
    tanggal_akhir = tanggal_mulai - timedelta(days=1)
    return tanggal_akhir - timedelta(days=jumlah_hari - 1), tanggal_akhir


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
