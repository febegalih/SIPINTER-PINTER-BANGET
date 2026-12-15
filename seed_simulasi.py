"""Inisialisasi akun dan transaksi demo sintetis untuk instalasi kosong."""

import database as db
import keamanan as sec


AKUN_DEMO = (
    ("pimpinan.demo", "SimulasiPimpinan2026!", "pimpinan"),
    ("petugas.demo", "SimulasiPetugas2026!", "petugas"),
)


def inisialisasi_data_simulasi():
    db.inisialisasi()
    if sec.jumlah_pengguna() == 0:
        kepala = sec.buat_kepala_awal("kepala.demo", "SimulasiKepala2026!")
        pimpinan = None
        for username, password, role in AKUN_DEMO:
            actor = pimpinan if role == "petugas" else kepala
            akun = sec.buat_pengguna(username, password, role, actor)
            if role == "pimpinan":
                pimpinan = akun
    if db.jumlah_transaksi() == 0:
        db.buat_data_demo()


if __name__ == "__main__":
    inisialisasi_data_simulasi()
    print(
        f"Simulasi siap: {sec.jumlah_pengguna()} akun dan "
        f"{db.jumlah_transaksi()} transaksi."
    )
