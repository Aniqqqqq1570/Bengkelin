from datetime import datetime
from sqlalchemy import CheckConstraint
from app.extensions import db


class Servis(db.Model):
    __tablename__ = "servis"

    __table_args__ = (
        CheckConstraint(
            "status_servis IN ('Menunggu', 'Sedang Dikerjakan', "
            "'Selesai', 'Sudah Diambil', 'Dibatalkan')",
            name="check_status_servis"
        ),
    )

    id_servis = db.Column(
        db.BigInteger,
        primary_key=True,
        autoincrement=True
    )

    id_booking = db.Column(
        db.BigInteger,
        db.ForeignKey("booking.id_booking"),
        unique=True,
        nullable=True
    )

    id_pelanggan = db.Column(
        db.BigInteger,
        db.ForeignKey("pelanggan.id_pelanggan"),
        nullable=False
    )

    id_kendaraan = db.Column(
        db.BigInteger,
        db.ForeignKey("kendaraan.id_kendaraan"),
        nullable=False
    )

    id_mekanik = db.Column(
        db.BigInteger,
        db.ForeignKey("mekanik.id_mekanik"),
        nullable=True
    )

    tanggal_masuk = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=datetime.now
    )

    tanggal_selesai = db.Column(
        db.DateTime(timezone=True),
        nullable=True
    )

    keluhan = db.Column(db.Text, nullable=False)

    kondisi_kendaraan = db.Column(
        db.Text,
        nullable=True
    )

    status_servis = db.Column(
        db.String(30),
        nullable=False,
        default="Menunggu"
    )

    estimasi_biaya = db.Column(
        db.Numeric(15, 2),
        nullable=False,
        default=0
    )

    catatan = db.Column(db.Text, nullable=True)

    hasil_pengerjaan = db.Column(
        db.Text,
        nullable=True
    )

    hasil_pengerjaan = db.Column(
        db.Text,
        nullable=True
    )

    booking = db.relationship("Booking")
    pelanggan = db.relationship("Pelanggan")
    kendaraan = db.relationship("Kendaraan")
    mekanik = db.relationship("Mekanik")

    def __repr__(self):
        return f"<Servis {self.id_servis}>"