"""Autentikasi, sesi, dan pengelolaan akun SIPINTER."""

import hashlib
import hmac
import re
import secrets
import time
from datetime import datetime

import database as db


PASSWORD_HASH_ITERATIONS = 600_000
PASSWORD_MIN_LENGTH = 12
SESSION_TIMEOUT_SECONDS = 30 * 60
USERNAME_PATTERN = re.compile(r"[A-Za-z0-9._-]{3,32}\Z")


def _validasi_username(username):
    if not isinstance(username, str) or not USERNAME_PATTERN.fullmatch(username.strip()):
        raise ValueError(
            "Username harus 3-32 karakter: huruf, angka, titik, garis bawah, atau tanda hubung."
        )
    return username.strip()


def hash_password(password):
    if not isinstance(password, str) or len(password) < PASSWORD_MIN_LENGTH:
        raise ValueError(
            f"Password harus terdiri dari minimal {PASSWORD_MIN_LENGTH} karakter."
        )
    salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt, PASSWORD_HASH_ITERATIONS,
    )
    return (
        f"pbkdf2_sha256${PASSWORD_HASH_ITERATIONS}"
        f"${salt.hex()}${digest.hex()}"
    )


def verify_password(password, encoded_hash):
    if not isinstance(password, str) or not isinstance(encoded_hash, str):
        return False
    try:
        algorithm, rounds_text, salt_hex, digest_hex = encoded_hash.split("$")
        rounds = int(rounds_text)
        salt = bytes.fromhex(salt_hex)
        expected = bytes.fromhex(digest_hex)
    except (ValueError, TypeError):
        return False
    if (
        algorithm != "pbkdf2_sha256"
        or not 100_000 <= rounds <= 2_000_000
        or len(salt) != 16
        or len(expected) != 32
    ):
        return False
    actual = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt, rounds,
    )
    return hmac.compare_digest(actual, expected)


def _pastikan_admin_akun(conn, actor):
    if not isinstance(actor, dict):
        raise PermissionError("Pengelola akun yang melakukan tindakan tidak diketahui.")
    pelaku = conn.execute(
        "SELECT id_pengguna,username,role,aktif FROM pengguna WHERE id_pengguna=?",
        (actor.get("id"),),
    ).fetchone()
    if not pelaku or pelaku["role"] != "pimpinan" or not pelaku["aktif"]:
        raise PermissionError(
            "Hanya Pimpinan (Admin/Owner) aktif yang dapat mengelola akun."
        )
    return pelaku


def _pastikan_peran(conn, actor, roles):
    if not isinstance(actor, dict):
        raise PermissionError("Pengguna yang melakukan tindakan tidak diketahui.")
    pelaku = conn.execute(
        "SELECT id_pengguna,username,role,aktif FROM pengguna WHERE id_pengguna=?",
        (actor.get("id"),),
    ).fetchone()
    if not pelaku or not pelaku["aktif"] or pelaku["role"] not in roles:
        raise PermissionError("Peran pengguna tidak diizinkan untuk tindakan ini.")
    return pelaku


def _buat_pengguna(username, password, role, kepala_awal=False, actor=None):
    username = _validasi_username(username)
    password_hash = hash_password(password)
    if role not in ("kepala", "petugas", "pimpinan"):
        raise ValueError("Peran pengguna tidak valid.")

    conn = db.koneksi()
    try:
        conn.execute("BEGIN IMMEDIATE")
        if kepala_awal and conn.execute(
            "SELECT 1 FROM pengguna LIMIT 1"
        ).fetchone():
            raise ValueError("Akun Kepala awal sudah dibuat. Silakan masuk dengan akun yang ada.")
        if not kepala_awal:
            pelaku = conn.execute(
                "SELECT id_pengguna,username,role,aktif FROM pengguna WHERE id_pengguna=?",
                (actor.get("id"),) if isinstance(actor, dict) else (None,),
            ).fetchone()
            sudah_ada_pimpinan = conn.execute(
                "SELECT 1 FROM pengguna WHERE role='pimpinan' LIMIT 1"
            ).fetchone()
            bootstrap_pimpinan = (
                role == "pimpinan"
                and not sudah_ada_pimpinan
                and pelaku
                and pelaku["role"] == "kepala"
                and pelaku["aktif"]
            )
            if not bootstrap_pimpinan:
                pelaku = _pastikan_admin_akun(conn, actor)
        cur = conn.execute(
            """INSERT INTO pengguna (username,password_hash,role)
               VALUES (?,?,?)""",
            (username, password_hash, role),
        )
        if kepala_awal:
            pelaku_id, pelaku_username = cur.lastrowid, username
        else:
            pelaku_id, pelaku_username = pelaku["id"], pelaku["username"]
        db._catat_jejak_audit_conn(
            conn,
            pelaku_id,
            pelaku_username,
            "BUAT_PENGGUNA",
            "pengguna",
            cur.lastrowid,
            f"Akun {username} dibuat dengan peran {role}.",
        )
        conn.commit()
        return {"id": cur.lastrowid, "username": username, "role": role}
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def buat_kepala_awal(username, password):
    return _buat_pengguna(username, password, "kepala", kepala_awal=True)


buat_admin_awal = buat_kepala_awal


def buat_pengguna(username, password, role, actor=None):
    return _buat_pengguna(username, password, role, actor=actor)


def autentikasi_pengguna(username, password):
    if not isinstance(username, str) or not isinstance(password, str):
        return None
    username = username.strip()
    if not username:
        return None
    rows = db.q(
        """SELECT id_pengguna,username,password_hash,role FROM pengguna
           WHERE username=? COLLATE NOCASE AND aktif=1""",
        (username,),
    )
    if not rows or not verify_password(password, rows[0]["password_hash"]):
        return None
    return {
        "id": rows[0]["id"],
        "username": rows[0]["username"],
        "role": rows[0]["role"],
    }


def jumlah_pengguna():
    return db.q("SELECT COUNT(*) AS jumlah FROM pengguna")[0]["jumlah"]


def daftar_pengguna():
    return db.q(
        "SELECT id_pengguna,username,role,aktif,dibuat_pada FROM pengguna ORDER BY username"
    )


def buat_sesi_pengguna(id_pengguna):
    token = secrets.token_urlsafe(32)
    token_hash = hashlib.sha256(token.encode("utf-8")).hexdigest()
    sekarang = time.time()
    conn = db.koneksi()
    try:
        conn.execute("BEGIN IMMEDIATE")
        pengguna = conn.execute(
            "SELECT id_pengguna,username,role FROM pengguna WHERE id_pengguna=? AND aktif=1",
            (id_pengguna,),
        ).fetchone()
        if not pengguna:
            raise ValueError("Akun tidak aktif atau tidak ditemukan.")
        sesi_lama = conn.execute(
            "SELECT 1 FROM sesi_pengguna WHERE id_pengguna=?",
            (id_pengguna,),
        ).fetchone()
        if sesi_lama:
            conn.execute("DELETE FROM sesi_pengguna WHERE id_pengguna=?", (id_pengguna,))
            db._catat_jejak_audit_conn(
                conn,
                id_pengguna,
                pengguna["username"],
                "SESI_DIGANTIKAN",
                "sesi",
                id_pengguna,
                "Sesi lama digantikan oleh login baru.",
            )
        conn.execute(
            """INSERT INTO sesi_pengguna
               (id_pengguna,token_hash,dibuat_pada,aktivitas_terakhir)
               VALUES (?,?,?,?)""",
            (id_pengguna, token_hash, sekarang, sekarang),
        )
        db._catat_jejak_audit_conn(
            conn, id_pengguna, pengguna["username"], "LOGIN", "sesi", id_pengguna
        )
        conn.commit()
        return token
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def perbarui_sesi_pengguna(id_pengguna, token, waktu_sekarang=None):
    if not isinstance(token, str) or not token:
        return False
    token_hash = hashlib.sha256(token.encode("utf-8")).hexdigest()
    sekarang = time.time() if waktu_sekarang is None else float(waktu_sekarang)
    conn = db.koneksi()
    try:
        conn.execute("BEGIN IMMEDIATE")
        sesi = conn.execute(
            """SELECT s.aktivitas_terakhir,u.username,u.aktif
               FROM sesi_pengguna s JOIN pengguna u ON u.id_pengguna=s.id_pengguna
               WHERE s.id_pengguna=? AND s.token_hash=?""",
            (id_pengguna, token_hash),
        ).fetchone()
        if not sesi:
            conn.commit()
            return False
        if not sesi["aktif"] or sekarang - sesi["aktivitas_terakhir"] >= SESSION_TIMEOUT_SECONDS:
            conn.execute(
                "DELETE FROM sesi_pengguna WHERE id_pengguna=? AND token_hash=?",
                (id_pengguna, token_hash),
            )
            if sesi["aktif"]:
                db._catat_jejak_audit_conn(
                    conn,
                    id_pengguna,
                    sesi["username"],
                    "SESI_KEDALUWARSA",
                    "sesi",
                    id_pengguna,
                    "Sesi berakhir karena tidak ada aktivitas selama 30 menit.",
                )
            conn.commit()
            return False
        conn.execute(
            """UPDATE sesi_pengguna SET aktivitas_terakhir=?
               WHERE id_pengguna=? AND token_hash=?""",
            (sekarang, id_pengguna, token_hash),
        )
        conn.commit()
        return True
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def akhiri_sesi_pengguna(token):
    if not isinstance(token, str) or not token:
        return False
    token_hash = hashlib.sha256(token.encode("utf-8")).hexdigest()
    conn = db.koneksi()
    try:
        conn.execute("BEGIN IMMEDIATE")
        pengguna = conn.execute(
            """SELECT u.id_pengguna,u.username FROM sesi_pengguna s
               JOIN pengguna u ON u.id_pengguna=s.id_pengguna WHERE s.token_hash=?""",
            (token_hash,),
        ).fetchone()
        if not pengguna:
            conn.commit()
            return False
        conn.execute(
            "DELETE FROM sesi_pengguna WHERE id_pengguna=? AND token_hash=?",
            (pengguna["id"], token_hash),
        )
        db._catat_jejak_audit_conn(
            conn, pengguna["id"], pengguna["username"], "LOGOUT", "sesi", pengguna["id"]
        )
        conn.commit()
        return True
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def ubah_password(id_pengguna, password_lama, password_baru):
    hash_baru = hash_password(password_baru)
    conn = db.koneksi()
    try:
        conn.execute("BEGIN IMMEDIATE")
        pengguna = conn.execute(
            """SELECT id_pengguna,username,password_hash FROM pengguna
               WHERE id_pengguna=? AND aktif=1""",
            (id_pengguna,),
        ).fetchone()
        if not pengguna:
            raise ValueError("Pengguna tidak aktif atau tidak ditemukan.")
        if not verify_password(password_lama, pengguna["password_hash"]):
            raise ValueError("Password lama tidak sesuai.")
        conn.execute(
            "UPDATE pengguna SET password_hash=? WHERE id_pengguna=?",
            (hash_baru, id_pengguna),
        )
        conn.execute("DELETE FROM sesi_pengguna WHERE id_pengguna=?", (id_pengguna,))
        db._catat_jejak_audit_conn(
            conn,
            id_pengguna,
            pengguna["username"],
            "UBAH_PASSWORD",
            "pengguna",
            id_pengguna,
            "Password pengguna diperbarui.",
        )
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
    return True


def reset_password_pengguna(id_pengguna, password_baru, actor):
    password_hash = hash_password(password_baru)
    conn = db.koneksi()
    try:
        conn.execute("BEGIN IMMEDIATE")
        pelaku = _pastikan_admin_akun(conn, actor)
        target = conn.execute(
            "SELECT id_pengguna,username FROM pengguna WHERE id_pengguna=?", (id_pengguna,)
        ).fetchone()
        if not target:
            raise ValueError("Pengguna tidak ditemukan.")
        conn.execute(
            "UPDATE pengguna SET password_hash=? WHERE id_pengguna=?",
            (password_hash, id_pengguna),
        )
        conn.execute("DELETE FROM sesi_pengguna WHERE id_pengguna=?", (id_pengguna,))
        db._catat_jejak_audit_conn(
            conn,
            pelaku["id"],
            pelaku["username"],
            "RESET_PASSWORD",
            "pengguna",
            id_pengguna,
            f"Password akun {target['username']} direset oleh Pimpinan (Admin/Owner).",
        )
        conn.commit()
        return True
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def atur_status_pengguna(id_pengguna, aktif, actor):
    if not isinstance(aktif, bool):
        raise ValueError("Status akun tidak valid.")
    conn = db.koneksi()
    try:
        conn.execute("BEGIN IMMEDIATE")
        pelaku = _pastikan_admin_akun(conn, actor)
        target = conn.execute(
            "SELECT id_pengguna,username,role,aktif FROM pengguna WHERE id_pengguna=?",
            (id_pengguna,),
        ).fetchone()
        if not target:
            raise ValueError("Pengguna tidak ditemukan.")
        if pelaku["id"] == id_pengguna and not aktif:
            raise ValueError("Akun yang sedang digunakan tidak dapat dinonaktifkan sendiri.")
        if target["role"] == "kepala" and target["aktif"] and not aktif:
            kepala_aktif = conn.execute(
                "SELECT COUNT(*) FROM pengguna WHERE role='kepala' AND aktif=1"
            ).fetchone()[0]
            if kepala_aktif <= 1:
                raise ValueError("Kepala Perpustakaan aktif terakhir tidak dapat dinonaktifkan.")
        conn.execute(
            "UPDATE pengguna SET aktif=? WHERE id_pengguna=?", (int(aktif), id_pengguna)
        )
        if not aktif:
            conn.execute("DELETE FROM sesi_pengguna WHERE id_pengguna=?", (id_pengguna,))
        aksi = "AKTIFKAN_PENGGUNA" if aktif else "NONAKTIFKAN_PENGGUNA"
        status = "diaktifkan" if aktif else "dinonaktifkan"
        db._catat_jejak_audit_conn(
            conn,
            pelaku["id"],
            pelaku["username"],
            aksi,
            "pengguna",
            id_pengguna,
            f"Akun {target['username']} {status}.",
        )
        conn.commit()
        return True
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def hapus_pengguna(id_pengguna, actor=None):
    if not isinstance(actor, dict):
        raise PermissionError("Pengguna yang menghapus akun tidak diketahui.")

    conn = db.koneksi()
    try:
        conn.execute("BEGIN IMMEDIATE")
        pelaku = _pastikan_admin_akun(conn, actor)
        if pelaku["id"] == id_pengguna:
            raise ValueError("Akun yang sedang digunakan tidak dapat dihapus.")

        target = conn.execute(
            "SELECT id_pengguna,username,role FROM pengguna WHERE id_pengguna=?",
            (id_pengguna,),
        ).fetchone()
        if not target:
            raise ValueError("Pengguna tidak ditemukan.")
        if target["role"] == "kepala":
            jumlah_kepala = conn.execute(
                "SELECT COUNT(*) FROM pengguna WHERE role='kepala'"
            ).fetchone()[0]
            if jumlah_kepala <= 1:
                raise ValueError("Kepala Perpustakaan terakhir tidak dapat dihapus.")

        conn.execute(
            "UPDATE jejak_audit SET id_pengguna=NULL WHERE id_pengguna=?",
            (id_pengguna,),
        )
        conn.execute("DELETE FROM pengguna WHERE id_pengguna=?", (id_pengguna,))
        conn.execute(
            """INSERT INTO jejak_audit
               (id_pengguna,username,aksi,entitas,id_entitas,rincian,dibuat_pada)
               VALUES (?,?,?,?,?,?,?)""",
            (
                pelaku["id"],
                pelaku["username"],
                "HAPUS_PENGGUNA",
                "pengguna",
                id_pengguna,
                f"Akun {target['username']} dihapus.",
                datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            ),
        )
        conn.commit()
        return True
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
