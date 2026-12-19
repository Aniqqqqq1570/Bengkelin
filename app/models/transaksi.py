from datetime import datetime
from sqlalchemy import CheckConstraint
from app.extensions import db


class Transaksi(db.Model):
    __tablename__ = "transaksi"

    __table_args__ = (
        CheckConstraint(
            "status_pembayaran IN ('Belum Dibayar', "
            "'Dibayar Sebagian', 'Lunas')",
            name="check_status_pembayaran_transaksi"
        ),
    )

    id_transaksi = db.Column(
        db.BigInteger,
        primary_key=True,
        autoincrement=True
    )

    id_servis = db.Column(
        db.BigInteger,
        db.ForeignKey("servis.id_servis"),
        unique=True,
        nullable=False
    )

    kode_transaksi = db.Column(
        db.String(50),
        unique=True,
        nullable=False
    )

    tanggal_transaksi = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=datetime.now
    )

    total_tagihan = db.Column(
        db.Numeric(15, 2),
        nullable=False,
        default=0
    )

    diskon = db.Column(
        db.Numeric(15, 2),
        nullable=False,
        default=0
    )

    grand_total = db.Column(
        db.Numeric(15, 2),
        nullable=False,
        default=0
    )

    status_pembayaran = db.Column(
        db.String(30),
        nullable=False,
        default="Belum Dibayar"
    )

    servis = db.relationship(
        "Servis",
        backref=db.backref("transaksi", uselist=False)
    )

    def __repr__(self):
        return f"<Transaksi {self.kode_transaksi}>"