
from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash
)

from app.extensions import db

from app.services.servis_service import (
    get_all_servis,
    get_servis_by_id,
    update_status_servis
)


kasir_bp = Blueprint(
    "kasir",
    __name__,
    url_prefix="/kasir"
)


# =====================================
# DAFTAR PESANAN SERVIS
# =====================================

@kasir_bp.route("/servis")
def servis():

    data_servis = get_all_servis()

    return render_template(
        "kasir/servis.html",
        data_servis=data_servis
    )


# =====================================
# DETAIL PESANAN SERVIS
# =====================================

@kasir_bp.route("/servis/<int:id_servis>")
def detail_servis(id_servis):

    data_servis = get_servis_by_id(id_servis)

    return render_template(
        "kasir/detail_servis.html",
        servis=data_servis
    )


# =====================================
# UBAH STATUS SERVIS
# =====================================

@kasir_bp.route(
    "/servis/<int:id_servis>/status",
    methods=["POST"]
)
def ubah_status_servis(id_servis):

    status = request.form.get(
        "status_servis",
        ""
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
