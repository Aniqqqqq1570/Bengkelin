from app.extensions import db
from sqlalchemy import CheckConstraint


class Sparepart(db.Model):
    __tablename__ = "sparepart"

    __table_args__ = (
        CheckConstraint("stok >= 0", name="check_stok"),
        CheckConstraint("stok_minimum >= 0", name="check_stok_minimum"),
    )

    id_sparepart = db.Column(
        db.BigInteger,
        primary_key=True,
        autoincrement=True
    )

    kode_sparepart = db.Column(
        db.String(50),
        unique=True,
        nullable=False
    )

    nama_sparepart = db.Column(
        db.String(100),
        nullable=False
    )

    stok = db.Column(
        db.Integer,
        nullable=False,
        default=0
    )

    stok_minimum = db.Column(
        db.Integer,
        nullable=False,
        default=0
    )

    harga_beli = db.Column(
        db.Numeric(15, 2),
        nullable=False
    )

    harga_jual = db.Column(
        db.Numeric(15, 2),
        nullable=False
    )

    status_aktif = db.Column(
        db.Boolean,
        nullable=False,
        default=True
    )

    def __repr__(self):
        return f"<Sparepart {self.nama_sparepart}>"