from sqlalchemy import func

from app.extensions import db
from app.models.transaksi import Transaksi
from app.models.pembayaran import Pembayaran


def ambil_semua_transaksi():
    return Transaksi.query.order_by(
        Transaksi.tanggal_transaksi.desc()
    ).all()


def hitung_total_pendapatan():
    total = db.session.query(
        func.coalesce(func.sum(Pembayaran.jumlah_bayar), 0)
    ).filter(
        Pembayaran.status_pembayaran == "Berhasil",
        Pembayaran.metode_pembayaran == "Tunai"
    ).scalar()

    return total


def hitung_jumlah_transaksi():
    return Transaksi.query.count()


def hitung_transaksi_lunas():
    return Transaksi.query.filter_by(
        status_pembayaran="Lunas"
    ).count()


def ambil_laporan_tanggal(tanggal_awal, tanggal_akhir):
    return Transaksi.query.filter(
        Transaksi.tanggal_transaksi >= tanggal_awal,
        Transaksi.tanggal_transaksi < tanggal_akhir
    ).order_by(
        Transaksi.tanggal_transaksi.desc()
    ).all()