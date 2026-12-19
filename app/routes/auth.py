from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required, current_user
from app.models.user import User
from app.utils.helpers import verify_password
from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app

auth_bp = Blueprint("auth", __name__)


def redirect_by_role(role):
    dashboards = {
        "Admin": "admin.dashboard",
        "Kasir": "kasir.dashboard",
        "Mekanik": "mekanik.dashboard",
        "Pelanggan": "pelanggan.dashboard",
    }

    endpoint = dashboards.get(role)

    if endpoint and endpoint in current_app.view_functions:
        return redirect(url_for(endpoint))

    if role in dashboards:
        return redirect(url_for("auth.dashboard"))

    logout_user()
    flash("Role pengguna tidak dikenali.", "danger")
    return redirect(url_for("auth.login"))


    endpoint = dashboards.get(role)

    if endpoint:
        return redirect(url_for(endpoint))

    logout_user()
    flash("Role pengguna tidak dikenali.", "danger")
    return redirect(url_for("auth.login"))

@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect_by_role(current_user.role)

    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        user = User.query.filter_by(email=email).first()

        if not user or not verify_password(user.password, password):
            flash("Email atau password salah.", "danger")
            return redirect(url_for("auth.login"))

        if not user.status_aktif:
            flash("Akun kamu tidak aktif.", "warning")
            return redirect(url_for("auth.login"))

        login_user(user)
        flash("Login berhasil.", "success")

        return redirect_by_role(user.role)

    return render_template("auth/login.html")


@auth_bp.route("/dashboard")
@login_required
def dashboard():
    return f"Login berhasil! Selamat datang, {current_user.nama}."


@auth_bp.route("/logout", methods=["POST"])
@login_required
def logout():
    logout_user()
    flash("Kamu berhasil logout.", "success")
    return redirect(url_for("auth.login"))
