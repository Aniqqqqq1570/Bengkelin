from app.extensions import db


class Kendaraan(db.Model):
    __tablename__ = "kendaraan"

    id_kendaraan = db.Column(
        db.BigInteger,
        primary_key=True,
        autoincrement=True
    )

    id_pelanggan = db.Column(
        db.BigInteger,
        db.ForeignKey("pelanggan.id_pelanggan"),
        nullable=False
    )

    nomor_polisi = db.Column(
        db.String(20),
        unique=True,
        nullable=False
    )

    merk = db.Column(db.String(50), nullable=False)
    tipe = db.Column(db.String(50), nullable=False)
    tahun = db.Column(db.Integer, nullable=False)
    warna = db.Column(db.String(30), nullable=False)

    nomor_rangka = db.Column(
        db.String(100),
        nullable=False
    )

    nomor_mesin = db.Column(
        db.String(100),
        nullable=False
    )

    pelanggan = db.relationship(
        "Pelanggan",
        backref=db.backref("kendaraan", lazy=True)
    )

    def __repr__(self):
        return f"<Kendaraan {self.nomor_polisi}>"