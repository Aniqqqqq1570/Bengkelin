
import os
import uuid

from datetime import datetime, date

from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    current_app
)

from flask_login import current_user
from sqlalchemy.exc import IntegrityError
from werkzeug.utils import secure_filename

from app.extensions import db
from app.models import Pelanggan, Kendaraan, Booking, Servis
from app.utils.decorators import role_required


pelanggan_bp = Blueprint(
    "pelanggan",
    __name__,
    url_prefix="/pelanggan"
)


# ==========================================
# FUNGSI BANTU
# ==========================================

def get_pelanggan():
    return Pelanggan.query.filter_by(
        id_user=current_user.id_user
    ).first()


def profil_required():
    pelanggan = get_pelanggan()

    if not pelanggan:
        flash("Silakan lengkapi profil pelanggan terlebih dahulu.", "warning")
        return None

    return pelanggan


# ==========================================
# DASHBOARD PELANGGAN
# ==========================================

@pelanggan_bp.route("/dashboard")
@role_required("Pelanggan")
def dashboard():
    pelanggan = get_pelanggan()

    if not pelanggan:
        return redirect(url_for("pelanggan.profil"))

    jumlah_kendaraan = Kendaraan.query.filter_by(
        id_pelanggan=pelanggan.id_pelanggan
    ).count()

    jumlah_booking = Booking.query.filter_by(
        id_pelanggan=pelanggan.id_pelanggan
    ).count()

    jumlah_servis = Servis.query.filter_by(
        id_pelanggan=pelanggan.id_pelanggan
    ).count()

    booking_terbaru = Booking.query.filter_by(
        id_pelanggan=pelanggan.id_pelanggan
    ).order_by(
        Booking.created_at.desc()
    ).limit(5).all()

    servis_terbaru = Servis.query.filter_by(
        id_pelanggan=pelanggan.id_pelanggan
    ).order_by(
        Servis.tanggal_masuk.desc()
    ).limit(5).all()

    return render_template(
        "pelanggan/dashboard.html",
        pelanggan=pelanggan,
        jumlah_kendaraan=jumlah_kendaraan,
        jumlah_booking=jumlah_booking,
        jumlah_servis=jumlah_servis,
        booking_terbaru=booking_terbaru,
        servis_terbaru=servis_terbaru
    )


# ==========================================
# PROFIL PELANGGAN
# ==========================================

@pelanggan_bp.route("/profil", methods=["GET", "POST"])
@role_required("Pelanggan")
def profil():
    pelanggan = get_pelanggan()

    if request.method == "POST":
        nama = request.form.get("nama_pelanggan", "").strip()
        no_hp = request.form.get("no_hp", "").strip()
        alamat = request.form.get("alamat", "").strip()

        file_foto = request.files.get("foto_profil")

        # Validasi data profil
        if not nama or not no_hp or not alamat:
            flash("Semua data profil wajib diisi.", "danger")
            return redirect(url_for("pelanggan.profil"))

        nama_file_baru = None
        path_foto_baru = None

        # ==========================================
        # UPLOAD FOTO PROFIL
        # ==========================================

        if file_foto and file_foto.filename:
            ekstensi = file_foto.filename.rsplit(".", 1)

            if len(ekstensi) != 2:
                flash("Format foto tidak valid.", "danger")
                return redirect(url_for("pelanggan.profil"))

            ekstensi = ekstensi[1].lower()

            ekstensi_diizinkan = {
                "jpg",
                "jpeg",
                "png",
                "webp"
            }

            if ekstensi not in ekstensi_diizinkan:
                flash(
                    "Foto harus berformat JPG, JPEG, PNG, atau WEBP.",
                    "danger"
                )
                return redirect(url_for("pelanggan.profil"))

            # Periksa ukuran file maksimal 2 MB
            file_foto.seek(0, os.SEEK_END)
            ukuran_file = file_foto.tell()
            file_foto.seek(0)

            if ukuran_file > 2 * 1024 * 1024:
                flash("Ukuran foto maksimal 2 MB.", "danger")
                return redirect(url_for("pelanggan.profil"))

            # Siapkan folder penyimpanan
            folder_upload = os.path.join(
                current_app.root_path,
                "static",
                "uploads",
                "profil"
            )

            os.makedirs(folder_upload, exist_ok=True)

            # Gunakan nama file acak agar tidak bertabrakan
            nama_file_baru = secure_filename(
                f"{uuid.uuid4().hex}.{ekstensi}"
            )

            path_foto_baru = os.path.join(
                folder_upload,
                nama_file_baru
            )

            file_foto.save(path_foto_baru)

        foto_lama = (
            pelanggan.foto_profil
            if pelanggan else None
        )

        # ==========================================
        # SIMPAN DATA PROFIL
        # ==========================================

        try:
            if pelanggan:
                pelanggan.nama_pelanggan = nama
                pelanggan.no_hp = no_hp
                pelanggan.alamat = alamat

                if nama_file_baru:
                    pelanggan.foto_profil = nama_file_baru

            else:
                pelanggan = Pelanggan(
                    id_user=current_user.id_user,
                    nama_pelanggan=nama,
                    no_hp=no_hp,
                    alamat=alamat,
                    foto_profil=nama_file_baru
                )

                db.session.add(pelanggan)

            # Sinkronkan nama akun dengan nama pelanggan
            current_user.nama = nama

            db.session.commit()

            # Hapus foto sebelumnya setelah data berhasil disimpan
            if nama_file_baru and foto_lama:
                folder_upload = os.path.join(
                    current_app.root_path,
                    "static",
                    "uploads",
                    "profil"
                )

                path_foto_lama = os.path.join(
                    folder_upload,
                    os.path.basename(foto_lama)
                )

                if os.path.isfile(path_foto_lama):
                    os.remove(path_foto_lama)

            flash("Profil berhasil diperbarui.", "success")

        except IntegrityError:
            db.session.rollback()

            if path_foto_baru and os.path.isfile(path_foto_baru):
                os.remove(path_foto_baru)

            flash(
                "Profil gagal disimpan. Periksa kembali data kamu.",
                "danger"
            )

        except Exception:
            db.session.rollback()

            if path_foto_baru and os.path.isfile(path_foto_baru):
                os.remove(path_foto_baru)

            current_app.logger.exception(
                "Gagal memperbarui profil pelanggan"
            )

            flash(
                "Terjadi kesalahan saat menyimpan profil.",
                "danger"
            )

        return redirect(url_for("pelanggan.profil"))

    return render_template(
        "pelanggan/profil.html",
        pelanggan=pelanggan
    )


# ==========================================
# DATA KENDARAAN PELANGGAN
# ==========================================

@pelanggan_bp.route("/kendaraan")
@role_required("Pelanggan")
def kendaraan():
    pelanggan = profil_required()

    if not pelanggan:
        return redirect(url_for("pelanggan.profil"))

    data_kendaraan = Kendaraan.query.filter_by(
        id_pelanggan=pelanggan.id_pelanggan
    ).order_by(
        Kendaraan.id_kendaraan.desc()
    ).all()

    return render_template(
        "pelanggan/kendaraan.html",
        pelanggan=pelanggan,
        kendaraan=data_kendaraan
    )


@pelanggan_bp.route("/kendaraan/tambah", methods=["POST"])
@role_required("Pelanggan")
def tambah_kendaraan():
    pelanggan = profil_required()

    if not pelanggan:
        return redirect(url_for("pelanggan.profil"))

    data = {
        "nomor_polisi": request.form.get("nomor_polisi", "").strip().upper(),
        "merk": request.form.get("merk", "").strip(),
        "tipe": request.form.get("tipe", "").strip(),
        "tahun": request.form.get("tahun", "").strip(),
        "warna": request.form.get("warna", "").strip(),
        "nomor_rangka": request.form.get("nomor_rangka", "").strip(),
        "nomor_mesin": request.form.get("nomor_mesin", "").strip()
    }

    if not all(data.values()):
        flash("Semua data kendaraan wajib diisi.", "danger")
        return redirect(url_for("pelanggan.kendaraan"))

    try:
        tahun = int(data["tahun"])

        if tahun < 1900 or tahun > date.today().year + 1:
            raise ValueError

        kendaraan_baru = Kendaraan(
            id_pelanggan=pelanggan.id_pelanggan,
            nomor_polisi=data["nomor_polisi"],
            merk=data["merk"],
            tipe=data["tipe"],
            tahun=tahun,
            warna=data["warna"],
            nomor_rangka=data["nomor_rangka"],
            nomor_mesin=data["nomor_mesin"]
        )

        db.session.add(kendaraan_baru)
        db.session.commit()

        flash("Kendaraan berhasil ditambahkan.", "success")

    except ValueError:
        db.session.rollback()
        flash("Tahun kendaraan tidak valid.", "danger")

    except IntegrityError:
        db.session.rollback()
        flash("Nomor polisi sudah digunakan.", "danger")

    return redirect(url_for("pelanggan.kendaraan"))


@pelanggan_bp.route("/kendaraan/<int:id_kendaraan>/ubah", methods=["POST"])
@role_required("Pelanggan")
def ubah_kendaraan(id_kendaraan):
    pelanggan = profil_required()

    if not pelanggan:
        return redirect(url_for("pelanggan.profil"))

    kendaraan = Kendaraan.query.filter_by(
        id_kendaraan=id_kendaraan,
        id_pelanggan=pelanggan.id_pelanggan
    ).first_or_404()

    try:
        tahun = int(request.form.get("tahun", ""))

        if tahun < 1900 or tahun > date.today().year + 1:
            raise ValueError

        kendaraan.nomor_polisi = request.form.get(
            "nomor_polisi", ""
        ).strip().upper()

        kendaraan.merk = request.form.get("merk", "").strip()
        kendaraan.tipe = request.form.get("tipe", "").strip()
        kendaraan.tahun = tahun
        kendaraan.warna = request.form.get("warna", "").strip()
        kendaraan.nomor_rangka = request.form.get("nomor_rangka", "").strip()
        kendaraan.nomor_mesin = request.form.get("nomor_mesin", "").strip()

        if not all([
            kendaraan.nomor_polisi,
            kendaraan.merk,
            kendaraan.tipe,
            kendaraan.warna,
            kendaraan.nomor_rangka,
            kendaraan.nomor_mesin
        ]):
            flash("Semua data kendaraan wajib diisi.", "danger")
            return redirect(url_for("pelanggan.kendaraan"))

        db.session.commit()
        flash("Data kendaraan berhasil diperbarui.", "success")

    except ValueError:
        db.session.rollback()
        flash("Tahun kendaraan tidak valid.", "danger")

    except IntegrityError:
        db.session.rollback()
        flash("Nomor polisi sudah digunakan.", "danger")

    return redirect(url_for("pelanggan.kendaraan"))


@pelanggan_bp.route("/kendaraan/<int:id_kendaraan>/hapus", methods=["POST"])
@role_required("Pelanggan")
def hapus_kendaraan(id_kendaraan):
    pelanggan = profil_required()

    if not pelanggan:
        return redirect(url_for("pelanggan.profil"))

    kendaraan = Kendaraan.query.filter_by(
        id_kendaraan=id_kendaraan,
        id_pelanggan=pelanggan.id_pelanggan
    ).first_or_404()

    if kendaraan.booking or Servis.query.filter_by(
        id_kendaraan=kendaraan.id_kendaraan
    ).first():
        flash(
            "Kendaraan yang memiliki riwayat servis tidak dapat dihapus.",
            "warning"
        )
        return redirect(url_for("pelanggan.kendaraan"))

    db.session.delete(kendaraan)
    db.session.commit()

    flash("Kendaraan berhasil dihapus.", "success")

    return redirect(url_for("pelanggan.kendaraan"))


# ==========================================
# BOOKING SERVIS
# ==========================================

@pelanggan_bp.route("/booking", methods=["GET", "POST"])
@role_required("Pelanggan")
def booking():
    pelanggan = profil_required()

    if not pelanggan:
        return redirect(url_for("pelanggan.profil"))

    data_kendaraan = Kendaraan.query.filter_by(
        id_pelanggan=pelanggan.id_pelanggan
    ).all()

    if request.method == "POST":
        id_kendaraan = request.form.get("id_kendaraan", type=int)
        tanggal = request.form.get("tanggal_booking", "")
        jam = request.form.get("jam_booking", "")
        keluhan = request.form.get("keluhan", "").strip()

        kendaraan = Kendaraan.query.filter_by(
            id_kendaraan=id_kendaraan,
            id_pelanggan=pelanggan.id_pelanggan
        ).first()

        if not kendaraan or not tanggal or not jam or not keluhan:
            flash("Lengkapi semua data booking.", "danger")
            return redirect(url_for("pelanggan.booking"))

        try:
            tanggal_booking = datetime.strptime(
                tanggal, "%Y-%m-%d"
            ).date()

            jam_booking = datetime.strptime(
                jam, "%H:%M"
            ).time()

            if tanggal_booking < date.today():
                flash(
                    "Tanggal booking tidak boleh di masa lalu.",
                    "danger"
                )
                return redirect(url_for("pelanggan.booking"))

            booking_baru = Booking(
                id_pelanggan=pelanggan.id_pelanggan,
                id_kendaraan=kendaraan.id_kendaraan,
                tanggal_booking=tanggal_booking,
                jam_booking=jam_booking,
                keluhan=keluhan,
                status_booking="Menunggu"
            )

            db.session.add(booking_baru)
            db.session.commit()

            flash("Booking servis berhasil dikirim.", "success")

            return redirect(
                url_for("pelanggan.riwayat_servis")
            )

        except ValueError:
            flash("Format tanggal atau jam tidak valid.", "danger")

    return render_template(
        "pelanggan/booking.html",
        pelanggan=pelanggan,
        kendaraan=data_kendaraan,
        today=date.today().isoformat()
    )


# ==========================================
# RIWAYAT SERVIS
# ==========================================

@pelanggan_bp.route("/riwayat-servis")
@role_required("Pelanggan")
def riwayat_servis():
    pelanggan = profil_required()

    if not pelanggan:
        return redirect(url_for("pelanggan.profil"))

    data_booking = Booking.query.filter_by(
        id_pelanggan=pelanggan.id_pelanggan
    ).order_by(
        Booking.created_at.desc()
    ).all()

    data_servis = Servis.query.filter_by(
        id_pelanggan=pelanggan.id_pelanggan
    ).order_by(
        Servis.tanggal_masuk.desc()
    ).all()

    return render_template(
        "pelanggan/riwayat_servis.html",
        pelanggan=pelanggan,
        booking=data_booking,
        servis=data_servis
    )


# ==========================================
# DETAIL SERVIS
# ==========================================

@pelanggan_bp.route("/riwayat-servis/<int:id_servis>")
@role_required("Pelanggan")
def detail_servis(id_servis):
    pelanggan = profil_required()

    if not pelanggan:
        return redirect(url_for("pelanggan.profil"))

    servis = Servis.query.filter_by(
        id_servis=id_servis,
        id_pelanggan=pelanggan.id_pelanggan
    ).first_or_404()

    return render_template(
        "pelanggan/detail_servis.html",
        pelanggan=pelanggan,
        servis=servis
    )
