from app.extensions import db


class DetailServis(db.Model):
    __tablename__ = "detail_servis"

    __table_args__ = (
        db.CheckConstraint("jumlah > 0", name="check_detail_servis_jumlah"),
        )
    

    id_detail_servis = db.Column(
        db.BigInteger,
        primary_key=True,
        autoincrement=True
    )

    id_servis = db.Column(
        db.BigInteger,
        db.ForeignKey("servis.id_servis"),
        nullable=False
    )

    id_layanan = db.Column(
        db.BigInteger,
        db.ForeignKey("layanan_servis.id_layanan"),
        nullable=False
    )

    nama_layanan = db.Column(
        db.String(100),
        nullable=False
    )

    harga = db.Column(
        db.Numeric(15, 2),
        nullable=False
    )

    jumlah = db.Column(
        db.Integer,
        nullable=False
    )

    subtotal = db.Column(
        db.Numeric(15, 2),
        nullable=False
    )

    servis = db.relationship(
        "Servis",
        backref=db.backref("detail_layanan", lazy=True)
    )

    layanan = db.relationship("Layanan")

    def __repr__(self):
        return f"<DetailServis {self.id_detail_servis}>"