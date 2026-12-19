from datetime import datetime
from sqlalchemy import CheckConstraint
from app.extensions import db


class Pembayaran(db.Model):
    __tablename__ = "pembayaran"

    __table_args__ = (
        CheckConstraint(
            "metode_pembayaran IN ('Tunai', 'Transfer')",
            name="check_metode_pembayaran"
        ),
        CheckConstraint(
            "status_pembayaran IN ('Berhasil', 'Gagal')",
            name="check_status_pembayaran"
        ),
    )

    id_pembayaran = db.Column(
        db.BigInteger,
        primary_key=True,
        autoincrement=True
    )

    id_transaksi = db.Column(
        db.BigInteger,
        db.ForeignKey("transaksi.id_transaksi"),
        nullable=False
    )

    tanggal_pembayaran = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=datetime.now
    )

    jumlah_bayar = db.Column(
        db.Numeric(15, 2),
        nullable=False
    )

    metode_pembayaran = db.Column(
        db.String(20),
        nullable=False
    )

    status_pembayaran = db.Column(
        db.String(20),
        nullable=False,
        default="Berhasil"
    )

    keterangan = db.Column(
        db.Text,
        nullable=True
    )

    transaksi = db.relationship(
        "Transaksi",
        backref=db.backref("pembayaran", lazy=True)
    )

    def __repr__(self):
        return f"<Pembayaran {self.id_pembayaran}>"