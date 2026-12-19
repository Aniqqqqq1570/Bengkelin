from datetime import date, time, datetime
from sqlalchemy import CheckConstraint
from app.extensions import db


class Booking(db.Model):
    __tablename__ = "booking"

    __table_args__ = (
        CheckConstraint(
            "status_booking IN ('Menunggu', 'Diterima', 'Ditolak', "
            "'Dijadwalkan', 'Dibatalkan', 'Selesai')",
            name="check_status_booking"
        ),
    )

    id_booking = db.Column(
        db.BigInteger,
        primary_key=True,
        autoincrement=True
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

    tanggal_booking = db.Column(
        db.Date,
        nullable=False
    )

    jam_booking = db.Column(
        db.Time,
        nullable=False
    )

    keluhan = db.Column(
        db.Text,
        nullable=False
    )

    status_booking = db.Column(
        db.String(30),
        nullable=False,
        default="Menunggu"
    )

    catatan = db.Column(
        db.Text,
        nullable=True
    )

    created_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=datetime.now
    )

    pelanggan = db.relationship(
        "Pelanggan",
        backref=db.backref("booking", lazy=True)
    )

    kendaraan = db.relationship(
        "Kendaraan",
        backref=db.backref("booking", lazy=True)
    )

    def __repr__(self):
        return f"<Booking {self.id_booking}>"