from app.extensions import db


class Mekanik(db.Model):
    __tablename__ = "mekanik"

    id_mekanik = db.Column(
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

    nama_mekanik = db.Column(
        db.String(100),
        nullable=False
    )

    no_hp = db.Column(
        db.String(20),
        nullable=False
    )

    spesialisasi = db.Column(
        db.String(100),
        nullable=True
    )

    status_tersedia = db.Column(
        db.Boolean,
        nullable=False,
        default=True
    )

    user = db.relationship(
        "User",
        backref=db.backref("mekanik", uselist=False)
    )

    def __repr__(self):
        return f"<Mekanik {self.nama_mekanik}>"