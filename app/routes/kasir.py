
from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash
)

from sqlalchemy import or_

from app.extensions import db

from app.models import (
    Pelanggan,
    Kendaraan,
    Servis,
    Transaksi
)

from app.models.user import User

from app.utils.decorators import role_required

from app.services.servis_service import (
    get_all_servis,
    get_servis_by_id,
    update_status_servis
)

from app.services.transaksi_service import (
    ambil_servis_selesai_belum_transaksi,
    buat_transaksi,
    ambil_semua_transaksi,
    ambil_transaksi_by_id,
    ambil_semua_pembayaran,
    proses_pembayaran_tunai,
    proses_pembayaran_transfer,
    hitung_total_pembayaran,
    hitung_sisa_tagihan
)


kasir_bp = Blueprint(
    "kasir",
    __name__,
    url_prefix="/kasir"
)


# ==========================================
# DASHBOARD KASIR
# ==========================================

@kasir_bp.route("/")
@role_required("Kasir")
def dashboard():

    jumlah_pelanggan = Pelanggan.query.count()
    jumlah_kendaraan = Kendaraan.query.count()
    jumlah_servis = Servis.query.count()
    jumlah_transaksi = Transaksi.query.count()

    jumlah_belum_lunas = Transaksi.query.filter(
        Transaksi.status_pembayaran != "Lunas"
    ).count()

    transaksi_terbaru = (
        Transaksi.query
        .order_by(Transaksi.tanggal_transaksi.desc())
        .limit(5)
        .all()
    )

    servis_terbaru = (
        Servis.query
        .order_by(Servis.tanggal_masuk.desc())
        .limit(5)
        .all()
    )

    return render_template(
        "kasir/dashboard.html",
        jumlah_pelanggan=jumlah_pelanggan,
        jumlah_kendaraan=jumlah_kendaraan,
        jumlah_servis=jumlah_servis,
        jumlah_transaksi=jumlah_transaksi,
        jumlah_belum_lunas=jumlah_belum_lunas,
        transaksi_terbaru=transaksi_terbaru,
        servis_terbaru=servis_terbaru
    )


# ==========================================
# DATA PELANGGAN
# ==========================================

@kasir_bp.route("/pelanggan")
@role_required("Kasir")
def pelanggan():

    keyword = request.args.get(
        "keyword", ""
    ).strip()

    query = Pelanggan.query

    if keyword:
        query = (
            query
            .join(User, Pelanggan.id_user == User.id_user)
            .filter(
                or_(
                    Pelanggan.nama_pelanggan.ilike(
                        f"%{keyword}%"
                    ),
                    Pelanggan.no_hp.ilike(
                        f"%{keyword}%"
                    ),
                    User.email.ilike(
                        f"%{keyword}%"
                    )
                )
            )
        )

    data_pelanggan = (
        query
        .order_by(Pelanggan.nama_pelanggan.asc())
        .all()
    )

    return render_template(
        "kasir/pelanggan.html",
        pelanggan=data_pelanggan
    )


# ==========================================
# DATA KENDARAAN
# ==========================================

@kasir_bp.route("/kendaraan")
@role_required("Kasir")
def kendaraan():

    keyword = request.args.get(
        "keyword", ""
    ).strip()

    query = Kendaraan.query

    if keyword:
        query = (
            query
            .join(Kendaraan.pelanggan)
            .filter(
                or_(
                    Kendaraan.nomor_polisi.ilike(
                        f"%{keyword}%"
                    ),
                    Kendaraan.merk.ilike(
                        f"%{keyword}%"
                    ),
                    Kendaraan.tipe.ilike(
                        f"%{keyword}%"
                    ),
                    Pelanggan.nama_pelanggan.ilike(
                        f"%{keyword}%"
                    )
                )
            )
        )

    data_kendaraan = (
        query
        .order_by(Kendaraan.id_kendaraan.desc())
        .all()
    )

    return render_template(
        "kasir/kendaraan.html",
        kendaraan=data_kendaraan
    )


# ==========================================
# DAFTAR SERVIS
# ==========================================

@kasir_bp.route("/servis")
@role_required("Kasir")
def servis():

    data_servis = get_all_servis()

    return render_template(
        "kasir/servis.html",
        data_servis=data_servis
    )


# ==========================================
# DETAIL SERVIS
# ==========================================

@kasir_bp.route("/servis/<int:id_servis>")
@role_required("Kasir")
def detail_servis(id_servis):

    data_servis = get_servis_by_id(id_servis)

    if not data_servis:
        flash(
            "Data servis tidak ditemukan.",
            "warning"
        )
        return redirect(url_for("kasir.servis"))

    return render_template(
        "kasir/detail_servis.html",
        servis=data_servis
    )


# ==========================================
# UBAH STATUS SERVIS
# ==========================================

@kasir_bp.route(
    "/servis/<int:id_servis>/status",
    methods=["POST"]
)
@role_required("Kasir")
def ubah_status_servis(id_servis):

    status = request.form.get(
        "status_servis", ""
    ).strip()

    try:
        update_status_servis(
            id_servis,
            status
        )

        flash(
            "Status servis berhasil diperbarui.",
            "success"
        )

    except Exception as e:
        db.session.rollback()

        flash(
            "Gagal memperbarui status servis: " + str(e),
            "danger"
        )

    return redirect(
        url_for(
            "kasir.detail_servis",
            id_servis=id_servis
        )
    )


# ==========================================
# DAFTAR TRANSAKSI
# ==========================================

@kasir_bp.route("/transaksi")
@role_required("Kasir")
def transaksi():

    servis_belum_transaksi = (
        ambil_servis_selesai_belum_transaksi()
    )

    data_transaksi = ambil_semua_transaksi()

    return render_template(
        "kasir/transaksi.html",
        servis_belum_transaksi=servis_belum_transaksi,
        transaksi=data_transaksi
    )


# ==========================================
# MEMBUAT TRANSAKSI
# ==========================================

@kasir_bp.route(
    "/transaksi/buat/<int:id_servis>",
    methods=["POST"]
)
@role_required("Kasir")
def buat_transaksi_kasir(id_servis):

    try:
        transaksi_baru = buat_transaksi(
            id_servis=id_servis
        )

        flash(
            "Transaksi berhasil dibuat.",
            "success"
        )

        return redirect(
            url_for(
                "kasir.struk_transaksi",
                id_transaksi=transaksi_baru.id_transaksi
            )
        )

    except ValueError as e:
        db.session.rollback()
        flash(str(e), "danger")

    except Exception:
        db.session.rollback()

        import traceback
        traceback.print_exc()

        flash(
            "Terjadi kesalahan saat membuat transaksi. "
            "Periksa terminal untuk melihat penyebabnya.",
            "danger"
        )

    return redirect(url_for("kasir.transaksi"))


# ==========================================
# STRUK TRANSAKSI
# ==========================================

@kasir_bp.route(
    "/transaksi/<int:id_transaksi>/struk"
)
@role_required("Kasir")
def struk_transaksi(id_transaksi):

    transaksi = ambil_transaksi_by_id(id_transaksi)

    if not transaksi:
        flash(
            "Data transaksi tidak ditemukan.",
            "warning"
        )
        return redirect(url_for("kasir.transaksi"))

    detail_transaksi = transaksi.detail_transaksi

    total_dibayar = hitung_total_pembayaran(
        transaksi.id_transaksi
    )

    sisa_tagihan = hitung_sisa_tagihan(transaksi)

    return render_template(
        "kasir/struk.html",
        transaksi=transaksi,
        detail_transaksi=detail_transaksi,
        total_dibayar=total_dibayar,
        sisa_tagihan=sisa_tagihan
    )


# ==========================================
# DAFTAR PEMBAYARAN
# ==========================================

@kasir_bp.route(
    "/pembayaran",
    methods=["GET", "POST"]
)
@role_required("Kasir")
def pembayaran():

    if request.method == "POST":

        id_transaksi = request.form.get(
            "id_transaksi", ""
        ).strip()

        metode = request.form.get(
            "metode_pembayaran", ""
        ).strip()

        keterangan = request.form.get(
            "keterangan", ""
        ).strip()

        try:
            if not id_transaksi.isdigit():
                raise ValueError(
                    "Pilih transaksi yang valid."
                )

            id_transaksi = int(id_transaksi)

            if metode == "Tunai":

                uang_diterima = request.form.get(
                    "uang_diterima", ""
                ).strip()

                hasil = proses_pembayaran_tunai(
                    id_transaksi=id_transaksi,
                    uang_diterima=uang_diterima
                )

                flash(
                    "Pembayaran tunai berhasil. "
                    f"Kembalian: Rp{hasil['kembalian']:,.0f}",
                    "success"
                )

            elif metode == "Transfer":

                jumlah_bayar = request.form.get(
                    "jumlah_bayar", ""
                ).strip()

                proses_pembayaran_transfer(
                    id_transaksi=id_transaksi,
                    jumlah_bayar=jumlah_bayar,
                    keterangan=keterangan or None
                )

                flash(
                    "Pembayaran transfer berhasil dicatat.",
                    "success"
                )

            else:
                raise ValueError(
                    "Pilih metode pembayaran yang valid."
                )

        except ValueError as e:
            db.session.rollback()
            flash(str(e), "danger")

        except Exception:
            db.session.rollback()

            import traceback
            traceback.print_exc()

            flash(
                "Terjadi kesalahan saat memproses pembayaran.",
                "danger"
            )

        return redirect(
            url_for("kasir.pembayaran")
        )

    data_transaksi = ambil_semua_transaksi()

    data_pembayaran = ambil_semua_pembayaran()

    ringkasan_pembayaran = {}

    for item in data_transaksi:
        ringkasan_pembayaran[item.id_transaksi] = {
            "total_dibayar": hitung_total_pembayaran(
                item.id_transaksi
            ),
            "sisa_tagihan": hitung_sisa_tagihan(
                item
            )
        }

    return render_template(
        "kasir/pembayaran.html",
        transaksi=data_transaksi,
        pembayaran=data_pembayaran,
        ringkasan_pembayaran=ringkasan_pembayaran
    )


# ==========================================
# PROSES PEMBAYARAN MELALUI URL LAMA
# ==========================================

@kasir_bp.route(
    "/pembayaran/<int:id_transaksi>/proses",
    methods=["POST"]
)
@role_required("Kasir")
def proses_pembayaran_kasir(id_transaksi):

    metode = request.form.get(
        "metode_pembayaran", ""
    ).strip()

    keterangan = request.form.get(
        "keterangan", ""
    ).strip()

    try:
        if metode == "Tunai":

            uang_diterima = request.form.get(
                "uang_diterima", ""
            ).strip()

            hasil = proses_pembayaran_tunai(
                id_transaksi=id_transaksi,
                uang_diterima=uang_diterima
            )

            flash(
                "Pembayaran tunai berhasil. "
                f"Kembalian: Rp{hasil['kembalian']:,.0f}",
                "success"
            )

        elif metode == "Transfer":

            jumlah_bayar = request.form.get(
                "jumlah_bayar", ""
            ).strip()

            proses_pembayaran_transfer(
                id_transaksi=id_transaksi,
                jumlah_bayar=jumlah_bayar,
                keterangan=keterangan or None
            )

            flash(
                "Pembayaran transfer berhasil dicatat.",
                "success"
            )

        else:
            raise ValueError(
                "Pilih metode pembayaran yang valid."
            )

    except ValueError as e:
        db.session.rollback()
        flash(str(e), "danger")

    except Exception:
        db.session.rollback()

        import traceback
        traceback.print_exc()

        flash(
            "Terjadi kesalahan saat memproses pembayaran.",
            "danger"
        )

    return redirect(
        url_for("kasir.pembayaran")
    )
