import unittest
from datetime import date

from laporan import (
    daftar_bulan,
    data_csv_audit,
    data_csv_transaksi,
    label_bulan,
    perubahan_persen,
    periode_sebelumnya,
    rentang_bulan,
    ringkasan_keputusan,
)


class ReportTests(unittest.TestCase):
    def test_month_picker_defaults_forward_and_uses_full_calendar_months(self):
        self.assertEqual(
            daftar_bulan(date(2026, 11, 12), date(2027, 1, 14)),
            [date(2027, 1, 1), date(2026, 12, 1), date(2026, 11, 1)],
        )
        self.assertEqual(label_bulan(date(2026, 12, 1)), "Desember 2026")
        self.assertEqual(
            rentang_bulan(date(2027, 2, 1)),
            (date(2027, 2, 1), date(2027, 2, 28)),
        )
        self.assertEqual(
            rentang_bulan(date(2028, 2, 1)),
            (date(2028, 2, 1), date(2028, 2, 29)),
        )

    def test_calendar_equivalent_periods_and_unavailable_ranges(self):
        self.assertEqual(
            periode_sebelumnya(date(2026, 12, 1), date(2026, 12, 13)),
            (date(2026, 11, 1), date(2026, 11, 13)),
        )
        self.assertEqual(
            periode_sebelumnya(date(2026, 12, 1), date(2026, 12, 31)),
            (date(2026, 11, 1), date(2026, 11, 30)),
        )
        self.assertEqual(
            periode_sebelumnya(date(2026, 1, 1), date(2026, 1, 31)),
            (date(2025, 12, 1), date(2025, 12, 31)),
        )
        self.assertEqual(
            periode_sebelumnya(date(2026, 10, 30), date(2026, 10, 31)),
            (None, None),
        )
        self.assertEqual(
            periode_sebelumnya(date(2026, 11, 25), date(2026, 12, 5)),
            (None, None),
        )
        with self.assertRaises(ValueError):
            periode_sebelumnya(date(2026, 12, 2), date(2026, 12, 1))

    def test_zero_baseline_has_no_invented_percentage(self):
        self.assertIsNone(perubahan_persen(4, 0))
        self.assertEqual(perubahan_persen(6, 4), 50)

    def test_summary_excludes_cancelled_but_csv_retains_audit_row(self):
        base = {
            "tanggal_pinjam": "2026-12-01",
            "nim": "99900001",
            "nama_peminjam": "ANGGOTA SIMULASI 001",
            "kode_buku": "BK001",
            "judul": "Buku Simulasi",
            "tanggal_tenggat": "2026-12-08",
            "tanggal_kembali": "",
            "total_denda": 0,
            "dibuat_oleh_nama": "PETUGAS DEMO",
            "dibatalkan_oleh_nama": "",
            "dibatalkan_pada": "",
            "alasan_pembatalan": "",
        }
        transactions = [
            {**base, "kode_transaksi": "TRX-001", "status": "DIPINJAM"},
            {
                **base,
                "kode_transaksi": "TRX-002",
                "status": "DIKEMBALIKAN",
                "tanggal_kembali": "2026-12-05",
                "total_denda": 500,
            },
            {
                **base,
                "kode_transaksi": "TRX-003",
                "status": "DIBATALKAN",
                "total_denda": 0,
                "dibatalkan_oleh_nama": "KEPALA DEMO",
                "dibatalkan_pada": "2026-12-06 12:00:00",
                "alasan_pembatalan": "Salah pencatatan simulasi",
            },
        ]

        summary = ringkasan_keputusan(transactions)
        csv_export = data_csv_transaksi(transactions).decode("utf-8-sig")

        self.assertEqual(summary["transaksi_nonbatal"], 2)
        self.assertEqual(summary["dikembalikan"], 1)
        self.assertEqual(summary["total_denda"], 500)
        self.assertEqual(csv_export.count("TRX-"), 3)
        self.assertIn("DIBATALKAN", csv_export)
        self.assertIn("Salah pencatatan simulasi", csv_export)

    def test_audit_csv_includes_all_displayed_audit_fields(self):
        csv_export = data_csv_audit([{
            "dibuat_pada": "2026-12-06 12:00:00",
            "username": "kepala.demo",
            "aksi": "BATALKAN_TRANSAKSI",
            "entitas": "transaksi",
            "id_entitas": 12,
            "rincian": "Kesalahan pencatatan",
        }]).decode("utf-8-sig")

        self.assertIn("Waktu,Pengguna,Aksi,Entitas,ID Entitas,Rincian", csv_export)
        self.assertIn("kepala.demo", csv_export)
        self.assertIn("BATALKAN_TRANSAKSI", csv_export)
        self.assertIn("Kesalahan pencatatan", csv_export)


if __name__ == "__main__":
    unittest.main()
