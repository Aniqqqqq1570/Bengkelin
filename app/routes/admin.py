
from datetime import datetime
from decimal import Decimal, InvalidOperation

from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash
)

from app.extensions import db
from app.models.mekanik import Mekanik

from app.services.servis_service import (
    get_all_layanan,
    create_layanan,
    update_layanan,
    delete_layanan,
    toggle_status_layanan,
    get_all_servis,
    get_all_booking,
    update_jadwal_booking,
    buat_servis_dari_booking
)


admin_bp = Blueprint("admin", __name__, url_prefix="/admin")



# =====================================
# DASHBOARD ADMIN
# =====================================

@admin_bp.route("/")
def dashboard():
    data_layanan = get_all_layanan()
    data_booking = get_all_booking()
    data_servis = get_all_servis()

    return render_template(
        "admin/dashboard.html",
        jumlah_layanan=len(data_layanan),
        jumlah_booking=len(data_booking),
        jumlah_servis=len(data_servis),
        booking_terbaru=data_booking[:5],
        servis_terbaru=data_servis[:5]
    )

# =====================================
# CRUD LAYANAN SERVIS
# =====================================

@admin_bp.route("/layanan")
def layanan():
    return render_template(
        "admin/layanan.html",
        layanan=get_all_layanan()
    )


@admin_bp.route("/layanan/tambah", methods=["POST"])
def tambah_layanan():
    nama = request.form.get("nama_layanan", "").strip()
    deskripsi = request.form.get("deskripsi", "").strip()
    harga_input = request.form.get("harga", "").strip()
    estimasi_input = request.form.get("estimasi_menit", "").strip()

    if not nama or not harga_input:
        flash("Nama dan harga layanan wajib diisi.", "danger")
        return redirect(url_for("admin.layanan"))

    try:
        harga = Decimal(harga_input)
        estimasi = int(estimasi_input) if estimasi_input else None

        if (
            not harga.is_finite()
            or harga < 0
            or (estimasi is not None and estimasi <= 0)
        ):
            raise ValueError

    except (InvalidOperation, ValueError):
        flash("Harga atau estimasi tidak valid.", "danger")
        return redirect(url_for("admin.layanan"))

    try:
        create_layanan(nama, deskripsi, harga, estimasi)
        flash("Layanan berhasil ditambahkan.", "success")

    except Exception:
        db.session.rollback()
        flash(
            "Layanan gagal ditambahkan. Periksa data dan koneksi database.",
            "danger"
        )

    return redirect(url_for("admin.layanan"))


@admin_bp.route("/layanan/edit/<int:id_layanan>", methods=["POST"])
def edit_layanan(id_layanan):
    nama = request.form.get("nama_layanan", "").strip()
    deskripsi = request.form.get("deskripsi", "").strip()
    harga_input = request.form.get("harga", "").strip()
    estimasi_input = request.form.get("estimasi_menit", "").strip()

    if not nama or not harga_input:
        flash("Nama dan harga layanan wajib diisi.", "danger")
        return redirect(url_for("admin.layanan"))

    try:
        harga = Decimal(harga_input)
        estimasi = int(estimasi_input) if estimasi_input else None

        if (
            not harga.is_finite()
            or harga < 0
            or (estimasi is not None and estimasi <= 0)
        ):
            raise ValueError

        update_layanan(
            id_layanan,
            nama,
            deskripsi,
            harga,
            estimasi
        )

        flash("Layanan berhasil diperbarui.", "success")

    except (InvalidOperation, ValueError):
        db.session.rollback()
        flash("Harga atau estimasi tidak valid.", "danger")

    except Exception:
        db.session.rollback()
        flash("Layanan gagal diperbarui.", "danger")

    return redirect(url_for("admin.layanan"))


@admin_bp.route("/layanan/hapus/<int:id_layanan>", methods=["POST"])
def hapus_layanan(id_layanan):
    try:
        delete_layanan(id_layanan)
        flash("Layanan berhasil dihapus.", "success")

    except Exception:
        db.session.rollback()
        flash(
            "Layanan tidak dapat dihapus. Mungkin sudah digunakan pada transaksi/servis.",
            "danger"
        )

    return redirect(url_for("admin.layanan"))


@admin_bp.route("/layanan/status/<int:id_layanan>", methods=["POST"])
def ubah_status_layanan(id_layanan):
    try:
        toggle_status_layanan(id_layanan)
        flash("Status layanan berhasil diperbarui.", "success")

    except Exception:
        db.session.rollback()
        flash("Status layanan gagal diperbarui.", "danger")

    return redirect(url_for("admin.layanan"))


# =====================================
# DAFTAR PESANAN SERVIS
# =====================================

@admin_bp.route("/servis")
def servis():
    return render_template(
        "admin/servis.html",
        data_servis=get_all_servis()
    )


# =====================================
# BOOKING MASUK DAN JADWAL SERVIS
# =====================================

@admin_bp.route("/booking")
def daftar_booking():
    daftar_mekanik = Mekanik.query.filter_by(
        status_tersedia=True
    ).order_by(
        Mekanik.nama_mekanik.asc()
    ).all()

    return render_template(
        "admin/booking.html",
        data_booking=get_all_booking(),
        daftar_mekanik=daftar_mekanik
    )


@admin_bp.route("/booking/<int:id_booking>/jadwal", methods=["POST"])
def jadwalkan_booking(id_booking):
    tanggal_input = request.form.get("tanggal_booking", "").strip()
    jam_input = request.form.get("jam_booking", "").strip()

    try:
        tanggal = datetime.strptime(
            tanggal_input, "%Y-%m-%d"
        ).date()

        jam = datetime.strptime(
            jam_input, "%H:%M"
        ).time()

        update_jadwal_booking(id_booking, tanggal, jam)

        flash("Jadwal booking berhasil diperbarui.", "success")

    except ValueError as error:
        db.session.rollback()
        flash(
            str(error) or "Format tanggal/jam tidak valid.",
            "danger"
        )

    except Exception:
        db.session.rollback()
        flash(
            "Jadwal gagal diperbarui. Periksa data booking.",
            "danger"
        )

    return redirect(url_for("admin.daftar_booking"))


# =====================================
# KONVERSI BOOKING MENJADI PESANAN SERVIS
# =====================================

@admin_bp.route(
    "/booking/<int:id_booking>/buat-servis",
    methods=["POST"]
)
def konversi_booking_servis(id_booking):
    id_mekanik_input = request.form.get("id_mekanik", "").strip()

    if not id_mekanik_input:
        flash("Silakan pilih mekanik terlebih dahulu.", "danger")
        return redirect(url_for("admin.daftar_booking"))

    try:
        id_mekanik = int(id_mekanik_input)

        mekanik = Mekanik.query.filter_by(
            id_mekanik=id_mekanik,
            status_tersedia=True
        ).first()

        if mekanik is None:
            flash(
                "Mekanik tidak ditemukan atau sedang tidak tersedia.",
                "danger"
            )
            return redirect(url_for("admin.daftar_booking"))

        servis, dibuat = buat_servis_dari_booking(
            id_booking,
            id_mekanik
        )

        if dibuat:
            flash(
                f"Booking berhasil dibuat menjadi pesanan servis ID {servis.id_servis} "
                f"dan ditugaskan kepada {mekanik.nama_mekanik}.",
                "success"
            )
        else:
            flash(
                f"Booking ini sudah menjadi pesanan servis ID {servis.id_servis}.",
                "info"
            )

    except ValueError as error:
        db.session.rollback()
        flash(str(error), "danger")

    except Exception as error:
        db.session.rollback()
        print("ERROR KONVERSI BOOKING:", repr(error))

        flash(
            f"Booking gagal diproses: {str(error)}",
            "danger"
        )

    # Mengembalikan response setelah proses selesai
    return redirect(url_for("admin.daftar_booking"))
