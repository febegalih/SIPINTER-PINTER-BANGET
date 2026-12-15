import sqlite3
import tempfile
import unittest
from pathlib import Path
from datetime import date

import database as db
from streamlit.testing.v1 import AppTest


ROOT = Path(__file__).resolve().parent
APP_PATH = ROOT / "app.py"
LIBRARY_TABLES = ("buku", "peminjam", "transaksi", "pengaturan")


class AuthenticationTests(unittest.TestCase):
    def setUp(self):
        self.original_db_path = db.DB_PATH
        self.temp_dir = tempfile.TemporaryDirectory()
        self.test_db_path = Path(self.temp_dir.name) / "perpustakaan.db"
        db.DB_PATH = self.test_db_path
        db.inisialisasi()

    def tearDown(self):
        db.DB_PATH = self.original_db_path
        self.temp_dir.cleanup()

    def test_fresh_database_initialization_handles_nested_transactions(self):
        db.DB_PATH = Path(self.temp_dir.name) / "fresh.sqlite"
        try:
            db.inisialisasi()
            self.assertGreater(
                db.q("SELECT COUNT(*) AS jumlah FROM buku")[0]["jumlah"], 0
            )
            self.assertGreater(
                db.q("SELECT COUNT(*) AS jumlah FROM peminjam")[0]["jumlah"], 0
            )
        finally:
            db.DB_PATH = self.test_db_path

    def test_primary_keys_use_entity_specific_columns(self):
        conn = db.koneksi()
        try:
            for table, primary_key in db.PRIMARY_KEY_COLUMNS.items():
                columns = conn.execute(f"PRAGMA table_info({table})").fetchall()
                primary_keys = [row["name"] for row in columns if row["pk"]]
                self.assertEqual(primary_keys, [primary_key], table)
                self.assertNotIn("id", {row["name"] for row in columns}, table)
            self.assertEqual(conn.execute("PRAGMA foreign_key_check").fetchall(), [])
        finally:
            conn.close()

        book = db.q("SELECT * FROM buku LIMIT 1")[0]
        self.assertEqual(book["id"], book["id_buku"])

    def test_legacy_id_alias_follows_first_table_in_join(self):
        book_first = db.q(
            """SELECT b.*, pn.* FROM buku b
               JOIN penulis pn ON pn.id_penulis=b.id_penulis LIMIT 1"""
        )[0]
        author_first = db.q(
            """SELECT pn.*, b.* FROM penulis pn
               JOIN buku b ON b.id_penulis=pn.id_penulis LIMIT 1"""
        )[0]

        self.assertEqual(book_first["id"], book_first["id_buku"])
        self.assertEqual(author_first["id"], author_first["id_penulis"])

    def test_legacy_generic_primary_keys_are_renamed_without_losing_data(self):
        conn = sqlite3.connect(self.test_db_path)
        try:
            ids_before = {
                table: [
                    row[0]
                    for row in conn.execute(
                        f"SELECT {primary_key} FROM {table} ORDER BY {primary_key}"
                    )
                ]
                for table, primary_key in db.PRIMARY_KEY_COLUMNS.items()
            }
            conn.execute("PRAGMA foreign_keys=OFF")
            for table, primary_key in db.PRIMARY_KEY_COLUMNS.items():
                conn.execute(
                    f"ALTER TABLE {table} RENAME COLUMN {primary_key} TO id"
                )
            conn.commit()
        finally:
            conn.close()

        db.inisialisasi()

        conn = db.koneksi()
        try:
            for table, primary_key in db.PRIMARY_KEY_COLUMNS.items():
                ids_after = [
                    row[0]
                    for row in conn.execute(
                        f"SELECT {primary_key} FROM {table} ORDER BY {primary_key}"
                    )
                ]
                self.assertEqual(ids_after, ids_before[table], table)
            self.assertEqual(conn.execute("PRAGMA foreign_key_check").fetchall(), [])
        finally:
            conn.close()

    def test_password_hash_and_authentication(self):
        password = "Password Aman # 2026"
        user = db.buat_kepala_awal("admin.testing", password)
        stored_hash = db.q(
            "SELECT password_hash FROM pengguna WHERE id_pengguna=?", (user["id"],)
        )[0]["password_hash"]

        self.assertNotIn(password, stored_hash)
        self.assertTrue(stored_hash.startswith("pbkdf2_sha256$"))
        self.assertTrue(db.verify_password(password, stored_hash))
        self.assertFalse(db.verify_password("password salah", stored_hash))
        self.assertEqual(
            db.autentikasi_pengguna("ADMIN.TESTING", password),
            {"id": user["id"], "username": "admin.testing", "role": "kepala"},
        )
        self.assertIsNone(db.autentikasi_pengguna("admin.testing", "password salah"))

    def test_password_change_and_audit(self):
        admin = db.buat_kepala_awal("admin.testing", "Password Lama # 2026")
        self.assertTrue(
            db.ubah_password(
                admin["id"],
                "Password Lama # 2026",
                "Password Baru # 2026",
            )
        )
        self.assertIsNone(
            db.autentikasi_pengguna("admin.testing", "Password Lama # 2026")
        )
        self.assertIsNotNone(
            db.autentikasi_pengguna("admin.testing", "Password Baru # 2026")
        )
        audit = db.daftar_jejak_audit()
        self.assertTrue(any(row["aksi"] == "UBAH_PASSWORD" for row in audit))

    def test_cancellation_reverses_stock_and_is_audited(self):
        admin = db.buat_kepala_awal("admin.testing", "Password Aman # 2026")
        pimpinan = db.buat_pengguna(
            "pimpinan.testing", "Password Pimpinan # 2026", "pimpinan", admin
        )
        petugas = db.buat_pengguna(
            "petugas.testing", "Password Petugas # 2026", "petugas", pimpinan
        )
        kepala = db.buat_pengguna(
            "kepala.testing", "Password Kepala # 2026", "kepala", pimpinan
        )
        anggota = None
        for kandidat in db.q("SELECT * FROM peminjam"):
            aktif = db.q(
                "SELECT 1 FROM transaksi "
                "WHERE id_peminjam=? AND status IN ('DIPINJAM','TERLAMBAT')",
                (kandidat["id"],),
            )
            if not aktif:
                anggota = kandidat
                break
        self.assertIsNotNone(anggota)
        buku = db.q("SELECT * FROM buku WHERE stok_tersedia>0 LIMIT 1")[0]
        stok_awal = buku["stok_tersedia"]

        id_trx, kode, _ = db.proses_peminjaman(
            anggota["id"], buku["id"], anggota["no_whatsapp"], date.today(), admin
        )
        stok_sesudah_pinjam = db.q(
            "SELECT stok_tersedia FROM buku WHERE id_buku=?", (buku["id"],)
        )[0]["stok_tersedia"]
        self.assertEqual(stok_sesudah_pinjam, stok_awal - 1)

        with self.assertRaises(PermissionError):
            db.batalkan_transaksi(id_trx, petugas, "Percobaan petugas")
        with self.assertRaises(PermissionError):
            db.batalkan_transaksi(
                id_trx,
                {**pimpinan, "role": "kepala"},
                "Percobaan peran palsu",
            )
        stok_sebelum = db.q(
            "SELECT stok_tersedia FROM buku WHERE id_buku=?", (buku["id"],)
        )[0]["stok_tersedia"]
        with self.assertRaises(PermissionError):
            db.x(
                "UPDATE buku SET stok_tersedia=stok_tersedia+1 WHERE id_buku=?",
                (buku["id"],),
                pimpinan,
            )
        self.assertEqual(
            db.q("SELECT stok_tersedia FROM buku WHERE id_buku=?", (buku["id"],))[0][
                "stok_tersedia"
            ],
            stok_sebelum,
        )

        self.assertTrue(
            db.batalkan_transaksi(id_trx, kepala, "Kesalahan pencatatan")
        )
        transaksi = db.q("SELECT * FROM transaksi WHERE id_transaksi=?", (id_trx,))[0]
        stok_sesudah_batal = db.q(
            "SELECT stok_tersedia FROM buku WHERE id_buku=?", (buku["id"],)
        )[0]["stok_tersedia"]
        self.assertEqual(transaksi["status"], "DIBATALKAN")
        self.assertEqual(transaksi["kode_transaksi"], kode)
        self.assertEqual(transaksi["alasan_pembatalan"], "Kesalahan pencatatan")
        self.assertEqual(stok_sesudah_batal, stok_awal)
        self.assertTrue(db.cek_boleh_pinjam(anggota["id"])[0])
        self.assertFalse(
            db.q(
                "SELECT 1 FROM transaksi "
                "WHERE id_peminjam=? AND status IN ('DIPINJAM','TERLAMBAT')",
                (anggota["id"],),
            )
        )
        audit = db.daftar_jejak_audit()
        self.assertTrue(
            any(
                row["aksi"] == "BATALKAN_TRANSAKSI"
                and row["id_entitas"] == id_trx
                for row in audit
            )
        )

        laporan = db.laporan_transaksi_periode(date.today(), date.today())
        self.assertTrue(any(row["id"] == id_trx for row in laporan))

        id_returned, _, _ = db.proses_peminjaman(
            anggota["id"], buku["id"], anggota["no_whatsapp"], date.today(), admin
        )
        db.proses_pengembalian(id_returned, date.today(), admin)
        stok_setelah_kembali = db.q(
            "SELECT stok_tersedia FROM buku WHERE id_buku=?", (buku["id"],)
        )[0]["stok_tersedia"]
        db.batalkan_transaksi(id_returned, kepala, "Koreksi nota yang sudah selesai")
        stok_setelah_batal_selesai = db.q(
            "SELECT stok_tersedia FROM buku WHERE id_buku=?", (buku["id"],)
        )[0]["stok_tersedia"]
        self.assertEqual(stok_setelah_batal_selesai, stok_setelah_kembali)

    def test_initial_admin_can_only_be_created_once(self):
        db.buat_kepala_awal("admin.testing", "Password Aman # 2026")
        with self.assertRaises(ValueError):
            db.buat_kepala_awal("admin.kedua", "Password Aman # 2027")
        self.assertEqual(db.jumlah_pengguna(), 1)

    def test_auth_reset_is_applied_once_without_removing_library_data(self):
        admin = db.buat_kepala_awal("admin.testing", "Password Aman # 2026")
        db.buat_sesi_pengguna(admin["id"])
        conn = sqlite3.connect(self.test_db_path)
        try:
            conn.execute("DELETE FROM migrasi_autentikasi")
            conn.commit()
        finally:
            conn.close()

        jumlah_buku = db.q("SELECT COUNT(*) AS jumlah FROM buku")[0]["jumlah"]
        db.inisialisasi()
        self.assertEqual(db.jumlah_pengguna(), 0)
        self.assertEqual(db.daftar_jejak_audit(), [])
        self.assertEqual(
            db.q("SELECT COUNT(*) AS jumlah FROM sesi_pengguna")[0]["jumlah"], 0
        )
        self.assertEqual(
            db.q("SELECT COUNT(*) AS jumlah FROM buku")[0]["jumlah"], jumlah_buku
        )

        db.buat_kepala_awal("admin.testing", "Password Aman # 2026")
        db.inisialisasi()
        self.assertEqual(db.jumlah_pengguna(), 1)

    def test_single_active_session_timeout_and_account_deactivation(self):
        admin = db.buat_kepala_awal("admin.testing", "Password Aman # 2026")
        pimpinan = db.buat_pengguna(
            "pimpinan.testing", "Password Pimpinan # 2026", "pimpinan", admin
        )
        petugas = db.buat_pengguna(
            "petugas.testing", "Password Petugas # 2026", "petugas", pimpinan
        )

        sesi_lama = db.buat_sesi_pengguna(petugas["id"])
        sesi_baru = db.buat_sesi_pengguna(petugas["id"])
        self.assertFalse(
            db.perbarui_sesi_pengguna(petugas["id"], sesi_lama)
        )
        self.assertTrue(
            db.perbarui_sesi_pengguna(petugas["id"], sesi_baru)
        )
        self.assertFalse(
            db.perbarui_sesi_pengguna(
                petugas["id"], sesi_baru, waktu_sekarang=10**12
            )
        )

        sesi_aktif = db.buat_sesi_pengguna(petugas["id"])
        self.assertTrue(db.atur_status_pengguna(petugas["id"], False, pimpinan))
        self.assertIsNone(
            db.autentikasi_pengguna("petugas.testing", "Password Petugas # 2026")
        )
        self.assertFalse(
            db.perbarui_sesi_pengguna(petugas["id"], sesi_aktif)
        )
        self.assertTrue(db.atur_status_pengguna(petugas["id"], True, pimpinan))

    def test_kepala_can_reset_another_users_password_and_revoke_session(self):
        admin = db.buat_kepala_awal("admin.testing", "Password Aman # 2026")
        pimpinan = db.buat_pengguna(
            "pimpinan.testing", "Password Pimpinan # 2026", "pimpinan", admin
        )
        petugas = db.buat_pengguna(
            "petugas.testing", "Password Petugas # 2026", "petugas", pimpinan
        )
        token = db.buat_sesi_pengguna(petugas["id"])

        self.assertTrue(
            db.reset_password_pengguna(
                petugas["id"], "Password Reset # 2026", pimpinan
            )
        )
        self.assertFalse(db.perbarui_sesi_pengguna(petugas["id"], token))
        self.assertIsNone(
            db.autentikasi_pengguna("petugas.testing", "Password Petugas # 2026")
        )
        self.assertIsNotNone(
            db.autentikasi_pengguna("petugas.testing", "Password Reset # 2026")
        )

    def test_kepala_can_delete_user_and_audit_history_is_preserved(self):
        admin = db.buat_kepala_awal("admin.testing", "Password Aman # 2026")
        pimpinan = db.buat_pengguna(
            "pimpinan.testing", "Password Pimpinan # 2026", "pimpinan", admin
        )
        petugas = db.buat_pengguna(
            "petugas.testing", "Password Petugas # 2026", "petugas", pimpinan
        )
        audit_id = db.catat_jejak_audit(
            petugas["id"],
            petugas["username"],
            "AKSI_UJI",
            "pengguna",
            petugas["id"],
            "Jejak sebelum akun dihapus.",
        )

        with self.assertRaises(PermissionError):
            db.hapus_pengguna(petugas["id"], petugas)
        with self.assertRaises(PermissionError):
            db.hapus_pengguna(petugas["id"], admin)
        with self.assertRaises(ValueError):
            db.hapus_pengguna(pimpinan["id"], pimpinan)

        app = AppTest.from_file(str(APP_PATH), default_timeout=30).run()
        app.text_input(key="login_username").set_value("pimpinan.testing")
        app.text_input(key="login_password").set_value("Password Pimpinan # 2026")
        app.form_submit_button[0].click().run()
        app.button(key="nav_Pengguna").click().run()
        app.button(key=f"hapus_pengguna_{petugas['id']}").click().run()
        app.button(key="konfirmasi_hapus_pengguna_ya").click().run()

        self.assertEqual(
            db.q("SELECT COUNT(*) AS jumlah FROM pengguna WHERE id_pengguna=?", (petugas["id"],))[0]["jumlah"],
            0,
        )
        jejak_lama = db.q("SELECT * FROM jejak_audit WHERE id_jejak_audit=?", (audit_id,))[0]
        self.assertIsNone(jejak_lama["id_pengguna"])
        self.assertEqual(jejak_lama["username"], petugas["username"])
        jejak_hapus = db.q(
            "SELECT * FROM jejak_audit WHERE aksi='HAPUS_PENGGUNA' AND id_entitas=?",
            (petugas["id"],),
        )[0]
        self.assertEqual(jejak_hapus["id_pengguna"], pimpinan["id"])
        self.assertEqual(jejak_hapus["username"], pimpinan["username"])

    def test_seed_creates_simulated_accounts_and_periods_idempotently(self):
        from seed_simulasi import inisialisasi_data_simulasi

        inisialisasi_data_simulasi()
        jumlah_awal = db.jumlah_transaksi()
        self.assertGreaterEqual(jumlah_awal, 15)
        self.assertGreaterEqual(
            db.q(
                "SELECT COUNT(DISTINCT substr(tanggal_pinjam,1,7)) AS bulan "
                "FROM transaksi"
            )[0]["bulan"],
            3,
        )
        self.assertEqual(
            {row["role"] for row in db.daftar_pengguna()},
            {"petugas", "kepala", "pimpinan"},
        )
        self.assertGreater(
            db.q(
                "SELECT COUNT(*) AS jumlah FROM transaksi "
                "WHERE status='DIBATALKAN' AND alasan_pembatalan IS NOT NULL"
            )[0]["jumlah"],
            0,
        )
        inisialisasi_data_simulasi()
        self.assertEqual(db.jumlah_transaksi(), jumlah_awal)

    def test_legacy_database_migration_preserves_library_data(self):
        conn = sqlite3.connect(self.test_db_path)
        try:
            conn.execute("DROP TABLE pengguna")
            before = {
                table: conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
                for table in LIBRARY_TABLES
            }
        finally:
            conn.close()

        db.inisialisasi()

        after = {
            table: db.q(f"SELECT COUNT(*) AS jumlah FROM {table}")[0]["jumlah"]
            for table in LIBRARY_TABLES
        }
        self.assertEqual(after, before)
        self.assertEqual(db.jumlah_pengguna(), 0)

    def test_legacy_role_schema_is_migrated_without_losing_users(self):
        conn = sqlite3.connect(self.test_db_path)
        try:
            conn.execute("DROP TABLE pengguna")
            conn.execute(
                """CREATE TABLE pengguna (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT NOT NULL COLLATE NOCASE UNIQUE,
                    password_hash TEXT NOT NULL,
                    role TEXT NOT NULL CHECK (role IN ('admin','petugas')),
                    dibuat_pada TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    aktif INTEGER NOT NULL DEFAULT 1 CHECK (aktif IN (0,1)))"""
            )
            conn.execute(
                "INSERT INTO pengguna (username,password_hash,role) VALUES (?,?,?)",
                ("admin.lama", db.hash_password("Password Lama # 2026"), "admin"),
            )
            conn.commit()
        finally:
            conn.close()

        db.inisialisasi()

        akun = db.q("SELECT * FROM pengguna")[0]
        self.assertEqual(akun["username"], "admin.lama")
        self.assertEqual(akun["role"], "kepala")
        self.assertIsNotNone(
            db.autentikasi_pengguna("admin.lama", "Password Lama # 2026")
        )
        pimpinan = db.buat_pengguna(
            "pimpinan.testing", "Password Pimpinan # 2026", "pimpinan", dict(akun)
        )
        kepala = db.buat_pengguna(
            "kepala.testing", "Password Kepala # 2026", "kepala", pimpinan
        )
        self.assertEqual(kepala["role"], "kepala")

    def test_login_logout_and_sessions_are_isolated(self):
        pimpinan = AppTest.from_file(str(APP_PATH), default_timeout=30).run()
        self.assertFalse(pimpinan.exception)
        self.assertFalse(any(button.key == "nav_dash" for button in pimpinan.button))
        self.assertTrue(any(item.label == "Username" for item in pimpinan.text_input))
        pimpinan.text_input(key="login_username").set_value("pimpinan.demo")
        pimpinan.text_input(key="login_password").set_value("SimulasiPimpinan2026!")
        pimpinan.form_submit_button[0].click().run()
        self.assertEqual(pimpinan.session_state["pengguna_login"]["role"], "pimpinan")

        pimpinan.button(key="nav_Pengguna").click().run()
        pimpinan.text_input(key="user_new_username").set_value("petugas.testing")
        pimpinan.text_input(key="user_new_password").set_value("Password Petugas # 2026")
        pimpinan.text_input(key="user_new_password_confirmation").set_value(
            "Password Petugas # 2026"
        )
        pimpinan.form_submit_button[0].click().run()
        self.assertEqual(db.jumlah_pengguna(), 4)

        petugas = AppTest.from_file(str(APP_PATH), default_timeout=30).run()
        self.assertFalse(petugas.exception)
        self.assertFalse(any(button.key == "nav_dash" for button in petugas.button))
        petugas.text_input(key="login_username").set_value("petugas.testing")
        petugas.text_input(key="login_password").set_value("password salah")
        petugas.form_submit_button[0].click().run()
        self.assertIsNone(petugas.session_state.get("pengguna_login"))
        self.assertFalse(any(button.key == "nav_dash" for button in petugas.button))
        self.assertTrue(any("Username atau password salah" in item.value for item in petugas.error))

        petugas.text_input(key="login_password").set_value("Password Petugas # 2026")
        petugas.form_submit_button[0].click().run()
        self.assertEqual(petugas.session_state["pengguna_login"]["role"], "petugas")
        self.assertTrue(any(button.key == "nav_dash" for button in petugas.button))
        self.assertFalse(any(button.key == "nav_Pengguna" for button in petugas.button))

        petugas.session_state["halaman"] = "Pengguna"
        petugas.run()
        self.assertEqual(petugas.session_state["halaman"], "Dashboard")
        self.assertFalse(any(title.value == "Pengelolaan Pengguna" for title in petugas.title))

        pimpinan.button(key="logout_button").click().run()
        self.assertIsNone(pimpinan.session_state.get("pengguna_login"))
        self.assertFalse(any(button.key == "nav_dash" for button in pimpinan.button))
        self.assertEqual(petugas.session_state["pengguna_login"]["role"], "petugas")

        petugas.button(key="logout_button").click().run()
        self.assertIsNone(petugas.session_state.get("pengguna_login"))
        self.assertFalse(any(button.key == "nav_dash" for button in petugas.button))

    def test_pimpinan_dashboard_is_read_only_and_renders(self):
        app = AppTest.from_file(str(APP_PATH), default_timeout=30).run()
        app.text_input(key="login_username").set_value("pimpinan.demo")
        app.text_input(key="login_password").set_value("SimulasiPimpinan2026!")
        app.form_submit_button[0].click().run()

        self.assertFalse(app.exception)
        self.assertTrue(
            any(
                item.key == f"decision_periode_{date.today():%Y_%m}"
                for item in app.selectbox
            )
        )
        self.assertFalse(app.date_input)
        self.assertTrue(any(button.key == "nav_keputusan" for button in app.button))
        self.assertTrue(any(button.key == "nav_Laporan" for button in app.button))
        self.assertFalse(any(button.key == "nav_Peminjaman" for button in app.button))
        self.assertTrue(any(button.key == "nav_Pengguna" for button in app.button))
        self.assertTrue(any("Dasbor Keputusan Bisnis" in title.value for title in app.title))
        self.assertTrue(
            any(item.label == "Terlambat saat ini" for item in app.metric)
        )
        self.assertTrue(
            any(item.label == "Peminjaman nonbatal" for item in app.metric)
        )

    def test_cancellation_redirects_and_report_and_fines_controls_render(self):
        from seed_simulasi import inisialisasi_data_simulasi

        inisialisasi_data_simulasi()
        app = AppTest.from_file(str(APP_PATH), default_timeout=30).run()
        app.text_input(key="login_username").set_value("kepala.demo")
        app.text_input(key="login_password").set_value("SimulasiKepala2026!")
        app.form_submit_button[0].click().run()

        self.assertTrue(
            any(
                item.key == f"dashboard_periode_{date.today():%Y_%m}"
                for item in app.selectbox
            )
        )
        app.button(key="nav_Denda").click().run()
        self.assertTrue(any(item.key == "denda_search" for item in app.text_input))
        self.assertFalse(app.selectbox)
        app.text_input(key="denda_search").set_value("BK").run()
        self.assertFalse(app.exception)

        app.button(key="nav_Transaksi").click().run()
        key_periode = f"trx_periode_{date.today():%Y_%m}"
        self.assertTrue(any(item.key == key_periode for item in app.selectbox))
        self.assertTrue(
            any("Periode transaksi:" in item.value for item in app.caption)
        )
        id_transaksi_tampil = next(
            int(button.key.removeprefix("tbl_id_"))
            for button in app.button
            if button.key.startswith("tbl_id_")
            and db.q(
                """SELECT 1 FROM transaksi
                   WHERE id_transaksi=? AND status IN
                   ('DIPINJAM','TERLAMBAT','DIKEMBALIKAN')""",
                (int(button.key.removeprefix("tbl_id_")),),
            )
        )
        app.button(key=f"tbl_id_{id_transaksi_tampil}").click().run()
        app.text_area(
            key=f"alasan_batal_{id_transaksi_tampil}"
        ).set_value("Uji alur pembatalan")
        app.button(key=f"batal_trx_{id_transaksi_tampil}").click().run()
        self.assertEqual(app.session_state["halaman"], "Peminjaman")
        self.assertIsNone(app.session_state["detail_trx"])
        self.assertTrue(
            any("berhasil dibatalkan" in item.value for item in app.success)
        )

        app.button(key="logout_button").click().run()
        app.text_input(key="login_username").set_value("pimpinan.demo")
        app.text_input(key="login_password").set_value("SimulasiPimpinan2026!")
        app.form_submit_button[0].click().run()
        app.button(key="nav_Laporan").click().run()
        self.assertTrue(
            any(
                item.label == "Unduh CSV Audit"
                for item in app.get("download_button")
            )
        )
        self.assertFalse(app.exception)


if __name__ == "__main__":
    unittest.main()
