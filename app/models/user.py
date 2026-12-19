from datetime import datetime, timezone

from flask_login import UserMixin
from sqlalchemy import CheckConstraint

from app.extensions import db, login_manager


class User(UserMixin, db.Model):
    __tablename__ = "users"

    __table_args__ = (
        CheckConstraint(
            "role IN ('Admin', 'Kasir', 'Mekanik', 'Pelanggan')",
            name="check_user_role"
        ),
    )

    id_user = db.Column(
        db.BigInteger,
        primary_key=True,
        autoincrement=True
    )

    nama = db.Column(db.String(100), nullable=False)

    email = db.Column(
        db.String(120),
        unique=True,
        nullable=False
    )

    password = db.Column(db.String(255), nullable=False)

    role = db.Column(db.String(20), nullable=False)

    status_aktif = db.Column(
        db.Boolean,
        nullable=False,
        default=True
    )

    created_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc)
    )

    def get_id(self):
        return str(self.id_user)

    def __repr__(self):
        return f"<User {self.email}>"

@login_manager.user_loader
def load_user(user_id):
    try:
        return db.session.get(User, int(user_id))
    except (TypeError, ValueError):
        return None
