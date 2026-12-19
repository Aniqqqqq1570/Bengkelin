from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required
from werkzeug.security import check_password_hash

from app.models.user import User

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")

        user = User.query.filter_by(email=email).first()

        if user and check_password_hash(user.password, password):
            if not user.status_aktif:
                flash("Akun kamu tidak aktif.", "warning")
                return redirect(url_for("auth.login"))

            login_user(user)
            return redirect(url_for("auth.dashboard"))

        flash("Email atau password salah.", "danger")

    return render_template("auth/login.html")


@auth_bp.route("/dashboard")
@login_required
def dashboard():
    return f"Login berhasil! Selamat datang."
    

@auth_bp.route("/logout")
@login_required
def logout():
    logout_user()
    flash("Kamu berhasil logout.", "success")
    return redirect(url_for("auth.login"))
