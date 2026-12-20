
from datetime import datetime
from types import SimpleNamespace

from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash
)
from flask_login import current_user

from app.extensions import db
from app.models.mekanik import Mekanik
from app.models.servis import Servis
from app.models.kendaraan import Kendaraan
from app.models.pelanggan import Pelanggan
from app.models.sparepart import Sparepart
from app.models.penggunaan_sparepart import PenggunaanSparepart
from app.utils.decorators import role_required


mekanik_bp = Blueprint("mekanik", __name__, url_prefix="/mekanik")


def get_mekanik_login():
    """Mengambil data mekanik berdasarkan akun yang sedang login."""
    return Mekanik.query.filter_by(id_user=current_user.id_user).first()


def get_tugas_mekanik(id_servis):
    """Mengambil servis yang memang ditugaskan kepada mekanik login."""
    mekanik = get_mekanik_login()

    if not mekanik:
        return None

    servis = (
        Servis.query
        .filter_by(
            id_servis=id_servis,
            id_mekanik=mekanik.id_mekanik
        )
        .first()
    )

    if servis:
        servis.nama_pelanggan = servis.pelanggan.nama_pelanggan
        servis.nomor_polisi = servis.kendaraan.nomor_polisi
        servis.merk = servis.kendaraan.merk
        servis.tipe = servis.kendaraan.tipe
        servis.tahun = servis.kendaraan.tahun

    return servis


# =========================================================
# DASHBOARD MEKANIK
# =========================================================

@mekanik_bp.route("/dashboard")
@role_required("Mekanik")
def dashboard():
    mekanik = get_mekanik_login()

    if not mekanik:
        flash("Data mekanik belum terhubung dengan akun ini.", "danger")
        return redirect(url_for("auth.login"))

    query = Servis.query.filter_by(id_mekanik=mekanik.id_mekanik)

    total_tugas = query.count()

    tugas_berjalan = query.filter_by(
        status_servis="Sedang Dikerjakan"
    ).count()

    tugas_selesai = query.filter(
        Servis.status_servis.in_(["Selesai", "Sudah Diambil"])
    ).count()

    daftar_tugas = (
        query
        .order_by(Servis.tanggal_masuk.desc())
        .limit(5)
        .all()
    )

    for servis in daftar_tugas:
        servis.merk = servis.kendaraan.merk
        servis.tipe = servis.kendaraan.tipe
        servis.nomor_polisi = servis.kendaraan.nomor_polisi

    return render_template(
        "mekanik/dashboard.html",
        mekanik=mekanik,
        total_tugas=total_tugas,
        tugas_berjalan=tugas_berjalan,
        tugas_selesai=tugas_selesai,
        daftar_tugas=daftar_tugas
    )


# =========================================================
# DAFTAR TUGAS SERVIS
# =========================================================

@mekanik_bp.route("/tugas-servis")
@role_required("Mekanik")
def tugas_servis():
    mekanik = get_mekanik_login()

    if not mekanik:
        flash("Data mekanik belum terhubung dengan akun ini.", "danger")
        return redirect(url_for("auth.login"))

    query = Servis.query.filter_by(id_mekanik=mekanik.id_mekanik)

    status = request.args.get("status", "").strip()

    if status in ["Menunggu", "Sedang Dikerjakan", "Selesai"]:
        query = query.filter_by(status_servis=status)

    daftar_tugas = (
        query
        .order_by(Servis.tanggal_masuk.desc())
        .all()
    )

    for servis in daftar_tugas:
        servis.merk = servis.kendaraan.merk
        servis.tipe = servis.kendaraan.tipe
        servis.nomor_polisi = servis.kendaraan.nomor_polisi

    return render_template(
        "mekanik/tugas_servis.html",
        mekanik=mekanik,
        daftar_tugas=daftar_tugas
    )


# =========================================================
# DETAIL SERVIS, HASIL PENGERJAAN, DAN SPAREPART
# =========================================================

@mekanik_bp.route("/detail-servis/<int:id_servis>", methods=["GET", "POST"])
@role_required("Mekanik")
def detail_servis(id_servis):
    mekanik = get_mekanik_login()

    if not mekanik:
        flash("Data mekanik belum terhubung dengan akun ini.", "danger")
        return redirect(url_for("auth.login"))

    servis = get_tugas_mekanik(id_servis)

    if not servis:
        flash("Tugas servis tidak ditemukan atau bukan milik Anda.", "danger")
        return redirect(url_for("mekanik.tugas_servis"))

    if request.method == "POST":

        # Ambil aksi dari form
        aksi = request.form.get("aksi", "").strip()

        # Jika aksi tidak terkirim, kenali berdasarkan data form
        if not aksi:
            if "kondisi_kendaraan" in request.form:
                aksi = "simpan_hasil"

            elif "id_sparepart" in request.form:
                aksi = "tambah_sparepart"

            elif "status_servis" in request.form:
                aksi = "ubah_status"

        # DEBUG: tampilkan data form di terminal
        print("DATA FORM:", request.form.to_dict())
        print("AKSI DITERIMA:", repr(aksi))

        # -------------------------------------------------
        # SIMPAN HASIL PEMERIKSAAN
        # -------------------------------------------------
        if aksi == "simpan_hasil":
            kondisi = request.form.get("kondisi_kendaraan", "").strip()
            hasil = request.form.get("hasil_pengerjaan", "").strip()
            catatan = request.form.get("catatan", "").strip()

            if not kondisi:
                flash("Kondisi kendaraan wajib diisi.", "warning")
                return redirect(
                    url_for("mekanik.detail_servis", id_servis=id_servis)
                )

            servis.kondisi_kendaraan = kondisi
            servis.hasil_pengerjaan = hasil or None
            servis.catatan = catatan or None

            try:
                db.session.commit()
                flash("Hasil pemeriksaan berhasil disimpan.", "success")

            except Exception as e:
                db.session.rollback()
                print("ERROR SIMPAN HASIL:", str(e))
                flash("Gagal menyimpan hasil pemeriksaan.", "danger")

        # -------------------------------------------------
        # TAMBAH PENGGUNAAN SPAREPART
        # -------------------------------------------------
        elif aksi == "tambah_sparepart":
            try:
                id_sparepart = int(request.form.get("id_sparepart", "0"))
                jumlah = int(request.form.get("jumlah", "0"))

                if jumlah <= 0:
                    raise ValueError

                sparepart = (
                    Sparepart.query
                    .filter_by(
                        id_sparepart=id_sparepart,
                        status_aktif=True
                    )
                    .with_for_update()
                    .first()
                )

                if not sparepart:
                    flash(
                        "Sparepart tidak ditemukan atau tidak aktif.",
                        "danger"
                    )
                    return redirect(
                        url_for("mekanik.detail_servis", id_servis=id_servis)
                    )

                if sparepart.stok < jumlah:
                    flash(
                        f"Stok {sparepart.nama_sparepart} tidak mencukupi. "
                        f"Stok tersedia: {sparepart.stok}.",
                        "warning"
                    )
                    return redirect(
                        url_for("mekanik.detail_servis", id_servis=id_servis)
                    )

                harga = sparepart.harga_jual
                subtotal = harga * jumlah

                penggunaan = PenggunaanSparepart(
                    id_servis=servis.id_servis,
                    id_sparepart=sparepart.id_sparepart,
                    jumlah=jumlah,
                    harga_satuan=harga,
                    subtotal=subtotal
                )

                sparepart.stok -= jumlah

                db.session.add(penggunaan)
                db.session.commit()

                flash("Penggunaan sparepart berhasil dicatat.", "success")

            except (ValueError, TypeError):
                db.session.rollback()
                flash(
                    "Jumlah atau sparepart yang dipilih tidak valid.",
                    "warning"
                )

            except Exception as e:
                db.session.rollback()
                print("ERROR TAMBAH SPAREPART:", str(e))
                flash("Gagal mencatat penggunaan sparepart.", "danger")

        # -------------------------------------------------
        # UBAH STATUS SERVIS
        # -------------------------------------------------
        elif aksi == "ubah_status":
            status_baru = request.form.get("status_servis", "").strip()

            status_diizinkan = [
                "Menunggu",
                "Sedang Dikerjakan",
                "Selesai"
            ]

            if status_baru not in status_diizinkan:
                flash("Status servis tidak valid.", "danger")
                return redirect(
                    url_for("mekanik.detail_servis", id_servis=id_servis)
                )

            if servis.status_servis in ["Sudah Diambil", "Dibatalkan"]:
                flash(
                    "Status servis ini tidak dapat diubah lagi.",
                    "warning"
                )
                return redirect(
                    url_for("mekanik.detail_servis", id_servis=id_servis)
                )

            servis.status_servis = status_baru

            if status_baru == "Selesai":
                servis.tanggal_selesai = datetime.now()
            else:
                servis.tanggal_selesai = None

            try:
                db.session.commit()
                flash("Status servis berhasil diperbarui.", "success")

            except Exception as e:
                db.session.rollback()
                print("ERROR UBAH STATUS:", str(e))
                flash("Gagal memperbarui status servis.", "danger")

        else:
            flash("Tindakan tidak dikenali. Silakan periksa form yang dikirim.", "danger")

        return redirect(
            url_for("mekanik.detail_servis", id_servis=id_servis)
        )

    # -----------------------------------------------------
    # DAFTAR SPAREPART AKTIF
    # -----------------------------------------------------
    daftar_sparepart = (
        Sparepart.query
        .filter_by(status_aktif=True)
        .order_by(Sparepart.nama_sparepart.asc())
        .all()
    )

    # -----------------------------------------------------
    # RIWAYAT PENGGUNAAN SPAREPART
    # -----------------------------------------------------
    penggunaan_data = (
        PenggunaanSparepart.query
        .filter_by(id_servis=servis.id_servis)
        .order_by(PenggunaanSparepart.tanggal_penggunaan.asc())
        .all()
    )

    penggunaan_sparepart = []

    for item in penggunaan_data:
        penggunaan_sparepart.append(
            SimpleNamespace(
                nama_sparepart=item.sparepart.nama_sparepart,
                jumlah=item.jumlah,
                harga_satuan=item.harga_satuan,
                subtotal=item.subtotal
            )
        )

    return render_template(
        "mekanik/detail_servis.html",
        mekanik=mekanik,
        servis=servis,
        daftar_sparepart=daftar_sparepart,
        penggunaan_sparepart=penggunaan_sparepart
    )


# =========================================================
# RIWAYAT PEKERJAAN
# =========================================================

@mekanik_bp.route("/riwayat")
@role_required("Mekanik")
def riwayat():
    mekanik = get_mekanik_login()

    if not mekanik:
        flash("Data mekanik belum terhubung dengan akun ini.", "danger")
        return redirect(url_for("auth.login"))

    query = Servis.query.filter(
        Servis.id_mekanik == mekanik.id_mekanik,
        Servis.status_servis.in_(["Selesai", "Sudah Diambil"])
    )

    tanggal_mulai = request.args.get("tanggal_mulai", "").strip()
    tanggal_akhir = request.args.get("tanggal_akhir", "").strip()

    if tanggal_mulai:
        try:
            tanggal = datetime.strptime(tanggal_mulai, "%Y-%m-%d").date()
            query = query.filter(
                db.func.date(Servis.tanggal_selesai) >= tanggal
            )
        except ValueError:
            flash("Format tanggal mulai tidak valid.", "warning")

    if tanggal_akhir:
        try:
            tanggal = datetime.strptime(tanggal_akhir, "%Y-%m-%d").date()
            query = query.filter(
                db.func.date(Servis.tanggal_selesai) <= tanggal
            )
        except ValueError:
            flash("Format tanggal akhir tidak valid.", "warning")

    daftar_riwayat = (
        query
        .order_by(Servis.tanggal_selesai.desc())
        .all()
    )

    for servis in daftar_riwayat:
        servis.merk = servis.kendaraan.merk
        servis.tipe = servis.kendaraan.tipe
        servis.nomor_polisi = servis.kendaraan.nomor_polisi

    return render_template(
        "mekanik/riwayat.html",
        mekanik=mekanik,
        daftar_riwayat=daftar_riwayat,
        total_riwayat=query.count()
    )
