
from datetime import datetime

from app.extensions import db


class Pelanggan(db.Model):
    __tablename__ = "pelanggan"

    id_pelanggan = db.Column(
        db.BigInteger,
        primary_key=True,
        autoincrement=True
    )

    id_user = db.Column(
        db.BigInteger,
        db.ForeignKey("users.id_user"),
        unique=True,
        nullable=False
    )

    nama_pelanggan = db.Column(
        db.String(100),
        nullable=False
    )

    no_hp = db.Column(
        db.String(20),
        nullable=False
    )

    alamat = db.Column(
        db.Text,
        nullable=False
    )

    foto_profil = db.Column(
        db.String(255),
        nullable=True
    )

    created_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=datetime.now
    )

    user = db.relationship(
        "User",
        backref=db.backref("pelanggan", uselist=False)
    )

    def __repr__(self):
        return f"<Pelanggan {self.nama_pelanggan}>"
