
from app import create_app
from app.extensions import db
from app.models.user import User
from app.models.mekanik import Mekanik
from app.utils.helpers import hash_password


daftar_mekanik = [
    {
        "nama": "Andi Saputra",
        "email": "andi@bengkelin.com",
        "no_hp": "081234567801",
        "spesialisasi": "Mesin"
    },
    {
        "nama": "Budi Santoso",
        "email": "budi@bengkelin.com",
        "no_hp": "081234567802",
        "spesialisasi": "Kelistrikan"
    },
    {
        "nama": "Dimas Pratama",
        "email": "dimas@bengkelin.com",
        "no_hp": "081234567803",
        "spesialisasi": "Transmisi"
    },
    {
        "nama": "Fajar Ramadhan",
        "email": "fajar@bengkelin.com",
        "no_hp": "081234567804",
        "spesialisasi": "Rem"
    },
    {
        "nama": "Rizky Maulana",
        "email": "rizky@bengkelin.com",
        "no_hp": "081234567805",
        "spesialisasi": "Servis Umum"
    }
]


def tambah_mekanik():
    aplikasi = create_app()

    with aplikasi.app_context():
        berhasil = 0

        try:
            for data in daftar_mekanik:

                # Cek email agar tidak duplikat
                user = User.query.filter_by(
                    email=data["email"]
                ).first()

                if user:
                    print(
                        f"[SKIP] {data['nama']} "
                        "sudah memiliki akun."
                    )
                    continue

                # Buat akun pengguna
                user = User(
                    nama=data["nama"],
                    email=data["email"],
                    password=hash_password("Mekanik123!"),
                    role="Mekanik",
                    status_aktif=True
                )

                db.session.add(user)
                db.session.flush()

                # Buat data mekanik
                mekanik = Mekanik(
                    id_user=user.id_user,
                    nama_mekanik=data["nama"],
                    no_hp=data["no_hp"],
                    spesialisasi=data["spesialisasi"],
                    status_tersedia=True
                )

                db.session.add(mekanik)

                berhasil += 1

            db.session.commit()

            print("\n================================")
            print("PROSES PENAMBAHAN MEKANIK SELESAI")
            print("================================")
            print(f"Jumlah mekanik baru: {berhasil}")
            print("Password awal: Mekanik123!")

        except Exception as error:
            db.session.rollback()
            print("GAGAL MENAMBAHKAN MEKANIK:")
            print(error)


if __name__ == "__main__":
    tambah_mekanik()
