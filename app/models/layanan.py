from app.extensions import db


class Layanan(db.Model):
    __tablename__ = "layanan_servis"

    id_layanan = db.Column(
        db.BigInteger,
        primary_key=True,
        autoincrement=True
    )

    nama_layanan = db.Column(
        db.String(100),
        nullable=False
    )

    deskripsi = db.Column(
        db.Text,
        nullable=True
    )

    harga = db.Column(
        db.Numeric(15, 2),
        nullable=False
    )

    estimasi_menit = db.Column(
        db.Integer,
        nullable=False
    )

    status_aktif = db.Column(
        db.Boolean,
        nullable=False,
        default=True
    )

    def __repr__(self):
        return f"<Layanan {self.nama_layanan}>"