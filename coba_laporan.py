"""Reconcile dashboard period KPIs with exported transaction CSV rows."""

import argparse
import csv
from datetime import date
from io import StringIO
from pathlib import Path

import database as db
from laporan import data_csv_transaksi, ringkasan_keputusan


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--mulai",
        type=date.fromisoformat,
        default=date.today().replace(day=1),
        help="Tanggal awal ISO (default: hari pertama bulan ini)",
    )
    parser.add_argument(
        "--selesai",
        type=date.fromisoformat,
        default=date.today(),
        help="Tanggal akhir ISO (default: hari ini)",
    )
    parser.add_argument(
        "--database",
        type=Path,
        default=db.DB_PATH,
        help="SQLite database to inspect (default: perpustakaan.db)",
    )
    args = parser.parse_args()
    if args.mulai > args.selesai:
        parser.error("Tanggal mulai tidak boleh setelah tanggal selesai.")
    if not args.database.is_file():
        parser.error(
            f"Database tidak ditemukan: {args.database}. "
            "Jalankan python seed_simulasi.py terlebih dahulu."
        )

    db.DB_PATH = args.database
    transactions = db.laporan_transaksi_periode(args.mulai, args.selesai)
    summary = ringkasan_keputusan(transactions)
    csv_text = data_csv_transaksi(transactions).decode("utf-8-sig")
    exported_rows = list(csv.DictReader(StringIO(csv_text))) if csv_text else []
    non_cancelled_csv = [
        row for row in exported_rows if row["Status"] != "DIBATALKAN"
    ]
    csv_fines = sum(int(row["Denda"]) for row in non_cancelled_csv)

    print(f"Periode: {args.mulai} sampai {args.selesai}")
    print(f"Jumlah seluruh baris CSV: {len(exported_rows)}")
    print(f"Transaksi nonbatal (KPI): {summary['transaksi_nonbatal']}")
    print(f"Pengembalian (KPI): {summary['dikembalikan']}")
    print(f"Total denda nonbatal (KPI): {summary['total_denda']}")
    print(f"Total denda nonbatal (CSV): {csv_fines}")
    if (
        len(non_cancelled_csv) != summary["transaksi_nonbatal"]
        or csv_fines != summary["total_denda"]
    ):
        raise SystemExit("Rekonsiliasi KPI dan CSV gagal.")
    print("Rekonsiliasi KPI/CSV: cocok")


if __name__ == "__main__":
    main()
