from datetime import datetime
from app.extensions import db

class PenggunaanSparepart(db.Model):
    __tablename__ = "penggunaan_sparepart"

    __table_args__ = (
    db.CheckConstraint(
        "jumlah > 0",
        name="check_penggunaan_sparepart_jumlah"
    ),
)
    id_penggunaan = db.Column(
        db.BigInteger,
        primary_key=True,
        autoincrement=True
    )

    id_servis = db.Column(
        db.BigInteger,
        db.ForeignKey("servis.id_servis"),
        nullable=False
    )

    id_sparepart = db.Column(
        db.BigInteger,
        db.ForeignKey("sparepart.id_sparepart"),
        nullable=False
    )

    jumlah = db.Column(
        db.Integer,
        nullable=False
    )

    harga_satuan = db.Column(
        db.Numeric(15, 2),
        nullable=False
    )

    subtotal = db.Column(
        db.Numeric(15, 2),
        nullable=False
    )

    tanggal_penggunaan = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=datetime.now
    )

    servis = db.relationship(
        "Servis",
        backref=db.backref("penggunaan_sparepart", lazy=True)
    )

    sparepart = db.relationship("Sparepart")

    def __repr__(self):
        return f"<PenggunaanSparepart {self.id_penggunaan}>"