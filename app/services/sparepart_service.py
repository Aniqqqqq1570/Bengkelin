
from decimal import Decimal

from app.extensions import db
from app.models.servis import Servis
from app.models.sparepart import Sparepart
from app.models.penggunaan_sparepart import PenggunaanSparepart


def hitung_total_sparepart(id_servis):
    penggunaan = PenggunaanSparepart.query.filter_by(
        id_servis=id_servis
    ).all()

    total = sum(
        (
            Decimal(str(item.subtotal or 0))
            for item in penggunaan
        ),
        Decimal("0")
    )

    return total


def perbarui_estimasi_biaya(id_servis):
    servis = Servis.query.filter_by(
        id_servis=id_servis
    ).first()

    if not servis:
        raise ValueError("Data servis tidak ditemukan.")

    total_sparepart = hitung_total_sparepart(id_servis)

    servis.estimasi_biaya = total_sparepart

    return servis.estimasi_biaya


def tambah_penggunaan_sparepart(id_servis, id_sparepart, jumlah):
    if jumlah <= 0:
        raise ValueError("Jumlah sparepart harus lebih dari nol.")

    servis = Servis.query.filter_by(
        id_servis=id_servis
    ).first()

    if not servis:
        raise ValueError("Data servis tidak ditemukan.")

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
        raise ValueError("Sparepart tidak ditemukan atau tidak aktif.")

    if sparepart.stok < jumlah:
        raise ValueError(
            f"Stok {sparepart.nama_sparepart} tidak mencukupi."
        )

    harga = Decimal(str(sparepart.harga_jual))
    subtotal = harga * jumlah

    penggunaan = PenggunaanSparepart(
        id_servis=id_servis,
        id_sparepart=id_sparepart,
        jumlah=jumlah,
        harga_satuan=harga,
        subtotal=subtotal
    )

    sparepart.stok -= jumlah

    db.session.add(penggunaan)
    db.session.flush()

    perbarui_estimasi_biaya(id_servis)

    db.session.commit()

    return penggunaan
