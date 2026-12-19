from sqlalchemy import CheckConstraint
from app.extensions import db

class DetailTransaksi(db.Model):
    __tablename__ = "detail_transaksi"

    __table_args__ = (
        CheckConstraint(
            "jenis_item IN ('Layanan', 'Sparepart')",
            name="check_jenis_item"
        ),
        CheckConstraint(
            "jumlah > 0",
            name="check_jumlah_detail_transaksi"
        ),
    )

    id_detail_transaksi = db.Column(
        db.BigInteger,
        primary_key=True,
        autoincrement=True
    )

    id_transaksi = db.Column(
        db.BigInteger,
        db.ForeignKey("transaksi.id_transaksi"),
        nullable=False
    )

    nama_item = db.Column(
        db.String(100),
        nullable=False
    )

    jenis_item = db.Column(
        db.String(20),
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

    transaksi = db.relationship(
        "Transaksi",
        backref=db.backref("detail_transaksi", lazy=True)
    )

    def __repr__(self):
        return f"<DetailTransaksi {self.id_detail_transaksi}>"