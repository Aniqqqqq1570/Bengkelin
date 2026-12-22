
from datetime import datetime

from flask import abort
from sqlalchemy import text

from app.extensions import db

from app.models.layanan import Layanan
from app.models.servis import Servis
from app.models.booking import Booking
from app.models.mekanik import Mekanik


# =====================================
# MANAJEMEN LAYANAN SERVIS
# =====================================

def get_all_layanan():
    return Layanan.query.order_by(
        Layanan.id_layanan.desc()
    ).all()


def get_layanan_by_id(id_layanan):
    return Layanan.query.get_or_404(id_layanan)


def create_layanan(
    nama_layanan,
    deskripsi,
    harga,
    estimasi_menit
):
    layanan = Layanan(
        nama_layanan=nama_layanan,
        deskripsi=deskripsi,
        harga=harga,
        estimasi_menit=estimasi_menit,
        status_aktif=True
    )

    db.session.add(layanan)
    db.session.commit()

    return layanan


def update_layanan(
    id_layanan,
    nama_layanan,
    deskripsi,
    harga,
    estimasi_menit
):
    layanan = get_layanan_by_id(id_layanan)

    layanan.nama_layanan = nama_layanan
    layanan.deskripsi = deskripsi
    layanan.harga = harga
    layanan.estimasi_menit = estimasi_menit

    db.session.commit()

    return layanan


def delete_layanan(id_layanan):
    layanan = get_layanan_by_id(id_layanan)

    db.session.delete(layanan)
    db.session.commit()

    return True


def toggle_status_layanan(id_layanan):
    layanan = get_layanan_by_id(id_layanan)

    layanan.status_aktif = not layanan.status_aktif

    db.session.commit()

    return layanan


# =====================================
# DAFTAR PESANAN SERVIS
# =====================================

def get_all_servis():
    query = text("""
        SELECT
            s.id_servis,
            s.id_booking,
            s.id_pelanggan,
            s.id_kendaraan,
            s.id_mekanik,
            s.tanggal_masuk,
            s.tanggal_selesai,
            s.keluhan,
            s.kondisi_kendaraan,
            s.status_servis,
            s.estimasi_biaya,
            s.catatan,
            p.nama_pelanggan,
            p.no_hp,
            k.nomor_polisi,
            k.merk,
            k.tipe,
            k.tahun,
            k.warna,
            m.nama_mekanik
        FROM servis s
        JOIN pelanggan p
            ON s.id_pelanggan = p.id_pelanggan
        JOIN kendaraan k
            ON s.id_kendaraan = k.id_kendaraan
        LEFT JOIN mekanik m
            ON s.id_mekanik = m.id_mekanik
        ORDER BY s.id_servis DESC
    """)

    hasil = db.session.execute(query)

    return hasil.mappings().all()


# =====================================
# DETAIL PESANAN SERVIS
# =====================================

def get_servis_by_id(id_servis):
    query = text("""
        SELECT
            s.*,
            p.nama_pelanggan,
            p.no_hp,
            p.alamat,
            k.nomor_polisi,
            k.merk,
            k.tipe,
            k.tahun,
            k.warna,
            m.nama_mekanik,
            m.no_hp AS hp_mekanik,
            m.spesialisasi,

            COALESCE((
                SELECT SUM(ds.subtotal)
                FROM detail_servis ds
                WHERE ds.id_servis = s.id_servis
            ), 0) AS total_biaya_jasa,

            COALESCE((
                SELECT SUM(ps.subtotal)
                FROM penggunaan_sparepart ps
                WHERE ps.id_servis = s.id_servis
            ), 0) AS total_biaya_sparepart,

            (
                COALESCE((
                    SELECT SUM(ds.subtotal)
                    FROM detail_servis ds
                    WHERE ds.id_servis = s.id_servis
                ), 0)
                +
                COALESCE((
                    SELECT SUM(ps.subtotal)
                    FROM penggunaan_sparepart ps
                    WHERE ps.id_servis = s.id_servis
                ), 0)
            ) AS total_tagihan

        FROM servis s

        JOIN pelanggan p
            ON s.id_pelanggan = p.id_pelanggan

        JOIN kendaraan k
            ON s.id_kendaraan = k.id_kendaraan

        LEFT JOIN mekanik m
            ON s.id_mekanik = m.id_mekanik

        WHERE s.id_servis = :id
    """)

    hasil = db.session.execute(
        query,
        {"id": id_servis}
    ).mappings().first()

    if hasil is None:
        abort(404)

    return hasil


# =====================================
# PERUBAHAN STATUS SERVIS
# =====================================

def update_status_servis(id_servis, status):
    status_mapping = {
        "Menunggu": "Menunggu",
        "Dikerjakan": "Sedang Dikerjakan",
        "Sedang Dikerjakan": "Sedang Dikerjakan",
        "Selesai": "Selesai",
        "Sudah Diambil": "Sudah Diambil",
        "Dibatalkan": "Dibatalkan"
    }

    if status not in status_mapping:
        raise ValueError("Status servis tidak valid.")

    servis = Servis.query.get_or_404(id_servis)

    status_baru = status_mapping[status]

    servis.status_servis = status_baru

    if status_baru == "Selesai":
        if servis.tanggal_selesai is None:
            servis.tanggal_selesai = db.func.current_timestamp()

    db.session.commit()

    return servis


# =====================================
# DAFTAR BOOKING PELANGGAN
# =====================================

def get_all_booking():
    query = text("""
        SELECT
            b.id_booking,
            b.tanggal_booking,
            b.jam_booking,
            b.keluhan,
            b.status_booking,
            b.catatan,
            p.id_pelanggan,
            p.nama_pelanggan,
            p.no_hp,
            k.id_kendaraan,
            k.nomor_polisi,
            k.merk,
            k.tipe
        FROM booking b
        JOIN pelanggan p
            ON b.id_pelanggan = p.id_pelanggan
        JOIN kendaraan k
            ON b.id_kendaraan = k.id_kendaraan
        ORDER BY
            b.tanggal_booking DESC,
            b.jam_booking DESC,
            b.id_booking DESC
    """)

    hasil = db.session.execute(query)

    return hasil.mappings().all()


# =====================================
# MEMBUAT TANGGAL MASUK DARI BOOKING
# =====================================

def _buat_tanggal_masuk_wib(booking):
    """
    Menggabungkan tanggal dan jam booking.
    Menggunakan datetime tanpa ZoneInfo agar
    kompatibel dengan lingkungan Python.
    """

    return datetime.combine(
        booking.tanggal_booking,
        booking.jam_booking
    )


# =====================================
# MENGATUR JADWAL BOOKING
# =====================================

def update_jadwal_booking(
    id_booking,
    tanggal_booking,
    jam_booking
):
    booking = Booking.query.get_or_404(id_booking)

    if booking.status_booking in (
        "Ditolak",
        "Dibatalkan",
        "Selesai"
    ):
        raise ValueError(
            "Booking yang sudah ditolak, dibatalkan, "
            "atau selesai tidak dapat dijadwalkan."
        )

    booking.tanggal_booking = tanggal_booking
    booking.jam_booking = jam_booking
    booking.status_booking = "Dijadwalkan"

    servis = Servis.query.filter_by(
        id_booking=id_booking
    ).first()

    if servis is not None:
        servis.tanggal_masuk = _buat_tanggal_masuk_wib(
            booking
        )

    db.session.commit()

    return booking


# =====================================
# MEMBUAT PESANAN SERVIS DARI BOOKING
# =====================================

def buat_servis_dari_booking(id_booking):
    booking = Booking.query.get_or_404(id_booking)

    if booking.status_booking in (
        "Ditolak",
        "Dibatalkan"
    ):
        raise ValueError(
            "Booking yang ditolak atau dibatalkan "
            "tidak dapat dibuat menjadi pesanan servis."
        )

    tanggal_masuk = _buat_tanggal_masuk_wib(
        booking
    )

    servis_lama = Servis.query.filter_by(
        id_booking=id_booking
    ).first()

    if servis_lama is not None:

        servis_lama.tanggal_masuk = tanggal_masuk

        if servis_lama.status_servis == "Dibatalkan":
            servis_lama.status_servis = "Menunggu"

        booking.status_booking = "Dijadwalkan"

        db.session.commit()

        return servis_lama, False

    servis = Servis(
        id_booking=booking.id_booking,
        id_pelanggan=booking.id_pelanggan,
        id_kendaraan=booking.id_kendaraan,
        tanggal_masuk=tanggal_masuk,
        keluhan=booking.keluhan,
        status_servis="Menunggu",
        estimasi_biaya=0
    )

    booking.status_booking = "Dijadwalkan"

    db.session.add(servis)
    db.session.commit()

    return servis, True


def buat_servis_dari_booking(id_booking, id_mekanik):
    booking = Booking.query.get_or_404(id_booking)

    if booking.status_booking in ("Ditolak", "Dibatalkan"):
        raise ValueError(
            "Booking yang ditolak atau dibatalkan "
            "tidak dapat dibuat menjadi pesanan servis."
        )

    mekanik = Mekanik.query.filter_by(
        id_mekanik=id_mekanik,
        status_tersedia=True
    ).first()

    if mekanik is None:
        raise ValueError(
            "Mekanik tidak ditemukan atau sedang tidak tersedia."
        )

    tanggal_masuk = _buat_tanggal_masuk_wib(booking)

    servis_lama = Servis.query.filter_by(
        id_booking=id_booking
    ).first()

    if servis_lama is not None:
        servis_lama.tanggal_masuk = tanggal_masuk
        servis_lama.id_mekanik = mekanik.id_mekanik

        if servis_lama.status_servis == "Dibatalkan":
            servis_lama.status_servis = "Menunggu"

        booking.status_booking = "Dijadwalkan"

        db.session.commit()

        return servis_lama, False

    servis = Servis(
        id_booking=booking.id_booking,
        id_pelanggan=booking.id_pelanggan,
        id_kendaraan=booking.id_kendaraan,
        id_mekanik=mekanik.id_mekanik,
        tanggal_masuk=tanggal_masuk,
        keluhan=booking.keluhan,
        status_servis="Menunggu",
        estimasi_biaya=0
    )

    booking.status_booking = "Dijadwalkan"

    db.session.add(servis)
    db.session.commit()

    return servis, True
