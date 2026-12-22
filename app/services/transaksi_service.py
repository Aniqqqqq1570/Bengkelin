
from decimal import Decimal, InvalidOperation
from datetime import datetime
import random

from app.extensions import db

from app.models.transaksi import Transaksi
from app.models.detail_transaksi import DetailTransaksi
from app.models.detail_servis import DetailServis
from app.models.penggunaan_sparepart import PenggunaanSparepart
from app.models.servis import Servis
from app.models.pembayaran import Pembayaran


# ==========================================
# FUNGSI PERHITUNGAN
# ==========================================

def konversi_decimal(nilai):
    try:
        hasil = Decimal(str(nilai or 0))

        if not hasil.is_finite():
            raise ValueError("Nominal pembayaran tidak valid.")

        return hasil

    except (InvalidOperation, TypeError, ValueError):
        raise ValueError("Nominal harus berupa angka yang valid.")


def hitung_total(biaya_jasa, biaya_sparepart=0):
    biaya_jasa = konversi_decimal(biaya_jasa)
    biaya_sparepart = konversi_decimal(biaya_sparepart)

    return biaya_jasa + biaya_sparepart


# ==========================================
# PERHITUNGAN PEMBAYARAN
# ==========================================

def hitung_total_pembayaran(id_transaksi):
    pembayaran = Pembayaran.query.filter_by(
        id_transaksi=id_transaksi,
        status_pembayaran="Berhasil"
    ).all()

    return sum(
        (
            konversi_decimal(item.jumlah_bayar)
            for item in pembayaran
        ),
        Decimal("0")
    )


def hitung_sisa_tagihan(transaksi):
    total_dibayar = hitung_total_pembayaran(
        transaksi.id_transaksi
    )

    grand_total = konversi_decimal(
        transaksi.grand_total
    )

    sisa = grand_total - total_dibayar

    return max(sisa, Decimal("0"))


def perbarui_status_pembayaran(transaksi):
    total_dibayar = hitung_total_pembayaran(
        transaksi.id_transaksi
    )

    grand_total = konversi_decimal(
        transaksi.grand_total
    )

    if total_dibayar <= 0:
        transaksi.status_pembayaran = "Belum Dibayar"

    elif total_dibayar >= grand_total:
        transaksi.status_pembayaran = "Lunas"

    else:
        transaksi.status_pembayaran = "Dibayar Sebagian"


# ==========================================
# SERVIS SELESAI BELUM MEMILIKI TRANSAKSI
# ==========================================

def ambil_servis_selesai_belum_transaksi():
    return Servis.query.outerjoin(
        Transaksi,
        Servis.id_servis == Transaksi.id_servis
    ).filter(
        Servis.status_servis == "Selesai",
        Transaksi.id_transaksi.is_(None)
    ).order_by(
        Servis.tanggal_masuk.desc()
    ).all()


# ==========================================
# MEMBUAT KODE TRANSAKSI
# ==========================================

def buat_kode_transaksi():
    tanggal = datetime.now().strftime("%Y%m%d")

    for _ in range(20):
        kode = (
            f"TRX-{tanggal}-"
            f"{random.randint(1000, 9999)}"
        )

        sudah_ada = Transaksi.query.filter_by(
            kode_transaksi=kode
        ).first()

        if not sudah_ada:
            return kode

    raise ValueError(
        "Gagal membuat kode transaksi. Silakan coba kembali."
    )


# ==========================================
# MEMBUAT TRANSAKSI
# ==========================================

def buat_transaksi(id_servis, diskon=0):
    servis = db.session.get(Servis, id_servis)

    if not servis:
        raise ValueError("Data servis tidak ditemukan.")

    if servis.status_servis != "Selesai":
        raise ValueError(
            "Transaksi hanya bisa dibuat untuk servis yang selesai."
        )

    transaksi_lama = Transaksi.query.filter_by(
        id_servis=id_servis
    ).first()

    if transaksi_lama:
        raise ValueError(
            "Transaksi untuk servis ini sudah tersedia."
        )

    # Ambil rincian jasa.
    detail_jasa = DetailServis.query.filter_by(
        id_servis=id_servis
    ).all()

    # Ambil rincian sparepart.
    detail_sparepart = PenggunaanSparepart.query.filter_by(
        id_servis=id_servis
    ).all()

    # Hitung biaya jasa.
    biaya_jasa = sum(
        (
            konversi_decimal(item.subtotal)
            for item in detail_jasa
        ),
        Decimal("0")
    )

    # Hitung biaya sparepart.
    biaya_sparepart = sum(
        (
            konversi_decimal(item.subtotal)
            for item in detail_sparepart
        ),
        Decimal("0")
    )

    # Total tagihan = jasa + sparepart.
    total = hitung_total(
        biaya_jasa,
        biaya_sparepart
    )

    # Gunakan estimasi biaya jika rincian kosong.
    if total <= 0:
        total = konversi_decimal(
            servis.estimasi_biaya
        )

    if total <= 0:
        raise ValueError(
            "Transaksi tidak dapat dibuat karena total tagihan masih nol."
        )

    # Tidak menggunakan diskon.
    grand_total = total

    transaksi = Transaksi(
        id_servis=id_servis,
        kode_transaksi=buat_kode_transaksi(),
        total_tagihan=total,
        diskon=Decimal("0"),
        grand_total=grand_total,
        status_pembayaran="Belum Dibayar"
    )

    try:
        db.session.add(transaksi)
        db.session.flush()

        # Salin detail layanan.
        for item in detail_jasa:
            db.session.add(
                DetailTransaksi(
                    id_transaksi=transaksi.id_transaksi,
                    nama_item=item.nama_layanan,
                    jenis_item="Layanan",
                    jumlah=item.jumlah,
                    harga_satuan=item.harga,
                    subtotal=item.subtotal
                )
            )

        # Salin detail sparepart.
        for item in detail_sparepart:
            db.session.add(
                DetailTransaksi(
                    id_transaksi=transaksi.id_transaksi,
                    nama_item=item.sparepart.nama_sparepart,
                    jenis_item="Sparepart",
                    jumlah=item.jumlah,
                    harga_satuan=item.harga_satuan,
                    subtotal=item.subtotal
                )
            )

        db.session.commit()

        return transaksi

    except Exception:
        db.session.rollback()
        raise


# ==========================================
# PROSES PEMBAYARAN
# ==========================================

def proses_pembayaran(
    id_transaksi,
    jumlah_bayar,
    metode_pembayaran,
    keterangan=None,
    uang_diterima=None
):
    transaksi = (
        Transaksi.query
        .filter_by(id_transaksi=id_transaksi)
        .with_for_update()
        .first()
    )

    if not transaksi:
        raise ValueError("Transaksi tidak ditemukan.")

    metode_pembayaran = (
        metode_pembayaran or ""
    ).strip().title()

    if metode_pembayaran not in ("Tunai", "Transfer"):
        raise ValueError(
            "Metode pembayaran hanya Tunai atau Transfer."
        )

    sisa_tagihan = hitung_sisa_tagihan(transaksi)

    if sisa_tagihan <= 0:
        raise ValueError("Transaksi sudah lunas.")

    jumlah_bayar = konversi_decimal(jumlah_bayar)

    if jumlah_bayar <= 0:
        raise ValueError(
            "Jumlah pembayaran harus lebih dari nol."
        )

    if jumlah_bayar > sisa_tagihan:
        raise ValueError(
            "Pembayaran tidak boleh melebihi sisa tagihan."
        )

    kembalian = Decimal("0")

    if metode_pembayaran == "Tunai":
        if uang_diterima is not None:
            uang_diterima = konversi_decimal(
                uang_diterima
            )

            if uang_diterima < jumlah_bayar:
                raise ValueError(
                    "Uang diterima kurang dari jumlah pembayaran."
                )

            kembalian = uang_diterima - jumlah_bayar

    pembayaran = Pembayaran(
        id_transaksi=id_transaksi,
        jumlah_bayar=jumlah_bayar,
        metode_pembayaran=metode_pembayaran,
        status_pembayaran="Berhasil",
        keterangan=keterangan
    )

    try:
        db.session.add(pembayaran)
        db.session.flush()

        perbarui_status_pembayaran(transaksi)

        db.session.commit()

        return {
            "pembayaran": pembayaran,
            "uang_diterima": uang_diterima,
            "kembalian": kembalian,
            "total_dibayar": hitung_total_pembayaran(
                id_transaksi
            ),
            "sisa_tagihan": hitung_sisa_tagihan(
                transaksi
            )
        }

    except Exception:
        db.session.rollback()
        raise


# ==========================================
# PEMBAYARAN TUNAI
# ==========================================

def proses_pembayaran_tunai(
    id_transaksi,
    uang_diterima
):
    transaksi = db.session.get(
        Transaksi,
        id_transaksi
    )

    if not transaksi:
        raise ValueError("Transaksi tidak ditemukan.")

    sisa_tagihan = hitung_sisa_tagihan(transaksi)
    uang_diterima = konversi_decimal(uang_diterima)

    if uang_diterima <= 0:
        raise ValueError(
            "Uang pembayaran harus lebih dari nol."
        )

    jumlah_bayar = min(
        uang_diterima,
        sisa_tagihan
    )

    return proses_pembayaran(
        id_transaksi=id_transaksi,
        jumlah_bayar=jumlah_bayar,
        metode_pembayaran="Tunai",
        uang_diterima=uang_diterima
    )


# ==========================================
# PEMBAYARAN TRANSFER
# ==========================================

def proses_pembayaran_transfer(
    id_transaksi,
    jumlah_bayar,
    keterangan=None
):
    return proses_pembayaran(
        id_transaksi=id_transaksi,
        jumlah_bayar=jumlah_bayar,
        metode_pembayaran="Transfer",
        keterangan=keterangan
    )


# ==========================================
# DATA TRANSAKSI
# ==========================================

def ambil_semua_transaksi():
    return Transaksi.query.order_by(
        Transaksi.tanggal_transaksi.desc()
    ).all()


def ambil_transaksi_by_id(id_transaksi):
    return db.session.get(
        Transaksi,
        id_transaksi
    )


def ambil_semua_pembayaran():
    return Pembayaran.query.order_by(
        Pembayaran.tanggal_pembayaran.desc()
    ).all()


def ambil_pembayaran_by_transaksi(id_transaksi):
    return Pembayaran.query.filter_by(
        id_transaksi=id_transaksi
    ).order_by(
        Pembayaran.tanggal_pembayaran.desc()
    ).all()
