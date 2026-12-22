
from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    current_app
)
from flask_login import (
    login_user,
    logout_user,
    login_required,
    current_user
)

from app.extensions import db
from app.models.user import User
from app.models.pelanggan import Pelanggan
from app.utils.helpers import verify_password, hash_password


auth_bp = Blueprint("auth", __name__)


# HALAMAN BERANDA PUBLIK
@auth_bp.route("/")
def index():
    return render_template("index.html")


# REDIRECT BERDASARKAN ROLE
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


# LOGIN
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


# REGISTER PELANGGAN
@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect_by_role(current_user.role)

    if request.method == "POST":
        nama = request.form.get("nama", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        konfirmasi_password = request.form.get("konfirmasi_password", "")
        no_hp = request.form.get("no_hp", "").strip()
        alamat = request.form.get("alamat", "").strip()

        if not all([nama, email, password, konfirmasi_password, no_hp, alamat]):
            flash("Semua kolom wajib diisi.", "danger")
            return redirect(url_for("auth.register"))

        if len(nama) > 100:
            flash("Nama maksimal 100 karakter.", "danger")
            return redirect(url_for("auth.register"))

        if len(email) > 120:
            flash("Email maksimal 120 karakter.", "danger")
            return redirect(url_for("auth.register"))

        if len(no_hp) > 20:
            flash("Nomor HP maksimal 20 karakter.", "danger")
            return redirect(url_for("auth.register"))

        if User.query.filter_by(email=email).first():
            flash("Email sudah terdaftar. Silakan gunakan email lain.", "danger")
            return redirect(url_for("auth.register"))

        if password != konfirmasi_password:
            flash("Konfirmasi password tidak cocok.", "danger")
            return redirect(url_for("auth.register"))

        if len(password) < 8:
            flash("Password minimal 8 karakter.", "danger")
            return redirect(url_for("auth.register"))

        try:
            user_baru = User(
                nama=nama,
                email=email,
                password=hash_password(password),
                role="Pelanggan",
                status_aktif=True
            )

            db.session.add(user_baru)
            db.session.flush()

            pelanggan_baru = Pelanggan(
                id_user=user_baru.id_user,
                nama_pelanggan=nama,
                no_hp=no_hp,
                alamat=alamat
            )

            db.session.add(pelanggan_baru)
            db.session.commit()

            flash("Pendaftaran berhasil. Silakan login menggunakan akun kamu.", "success")
            return redirect(url_for("auth.login"))

        except Exception:
            db.session.rollback()
            current_app.logger.exception("Gagal melakukan registrasi pelanggan.")
            flash("Pendaftaran gagal. Silakan coba lagi.", "danger")
            return redirect(url_for("auth.register"))

    return render_template("auth/register.html")


# DASHBOARD
@auth_bp.route("/dashboard")
@login_required
def dashboard():
    return f"Login berhasil! Selamat datang, {current_user.nama}."


# LOGOUT
@auth_bp.route("/logout", methods=["POST"])
@login_required
def logout():
    logout_user()
    flash("Kamu berhasil logout.", "success")
    return redirect(url_for("auth.login"))
