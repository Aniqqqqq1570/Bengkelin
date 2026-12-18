"""
===============================================================================
PERINGATAN: RUNNER PREVIEW UI/UX SEMENTARA (ANGGOTA 6 — RASYA)
===============================================================================
File run.py aslinya adalah bagian Anggota 1 (Wahyu).
Isi file ini hanya untuk pratinjau tampilan UI/UX di VS Code sebelum backend siap.
SEBELUM melakukan `git add .`, `git commit`, atau `git push origin dev`,
kembalikan file ini ke kondisi semula dengan perintah:
    git checkout -- run.py
===============================================================================
"""

import os
from types import SimpleNamespace

from flask import (
    Blueprint,
    Flask,
    flash,
    redirect,
    render_template,
    render_template_string,
    request,
    session,
    url_for,
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TEMPLATE_DIR = os.path.join(BASE_DIR, "app", "templates")
STATIC_DIR = os.path.join(BASE_DIR, "app", "static")

app = Flask(__name__, template_folder=TEMPLATE_DIR, static_folder=STATIC_DIR)
app.secret_key = "bengkelin-ui-preview-secret"


ROLE_PROFILES = {
    "admin": {
        "nama": "Rasya Administrator",
        "username": "rasya.admin",
        "email": "admin@bengkelin.local",
        "role": "admin",
        "is_authenticated": True,
    },
    "kasir": {
        "nama": "Siti Kasir",
        "username": "siti.kasir",
        "email": "kasir@bengkelin.local",
        "role": "kasir",
        "is_authenticated": True,
    },
    "mekanik": {
        "nama": "Budi Mekanik",
        "username": "budi.mekanik",
        "email": "mekanik@bengkelin.local",
        "role": "mekanik",
        "is_authenticated": True,
    },
    "pelanggan": {
        "nama": "Andi Pelanggan",
        "username": "andi.pelanggan",
        "email": "andi@bengkelin.local",
        "role": "pelanggan",
        "is_authenticated": True,
    },
    "guest": {
        "nama": "Tamu",
        "username": "tamu",
        "email": "",
        "role": "",
        "is_authenticated": False,
    },
}


def get_preview_user():
    path = request.path or "/"
    for role_key in ("admin", "kasir", "mekanik", "pelanggan"):
        if path.startswith(f"/{role_key}/"):
            session["preview_role"] = role_key
            break
    role_key = session.get("preview_role", "guest")
    profile = ROLE_PROFILES.get(role_key, ROLE_PROFILES["guest"])
    return SimpleNamespace(**profile)


@app.context_processor
def inject_mock_user():
    return {"current_user": get_preview_user()}


AUTH_LOGIN_TEMPLATE = """{% extends 'base.html' %}
{% block full_title %}Masuk — Bengkelin{% endblock %}
{% block body_class %}bk-body-auth{% endblock %}
{% block page_css %}<link rel="stylesheet" href="{{ url_for('static', filename='css/auth.css') }}">{% endblock %}
{% block page_js %}<script src="{{ url_for('static', filename='js/form.js') }}"></script>{% endblock %}

{% block app_shell %}
<div class="bk-auth-wrapper">
  <div class="bk-auth-card">
    <div class="bk-auth-form-panel">
      <div class="mb-4">
        <a href="/" class="bk-brand">
          <span class="bk-brand-title">Bengkelin</span>
        </a>
      </div>

      {% include 'components/flash.html' %}
      <h1 class="bk-auth-heading">Masuk ke Akun</h1>
      <p class="bk-auth-subheading">Masukkan username atau email beserta kata sandi Anda.</p>

      <form method="post" action="{{ url_for('auth.login') }}" class="needs-validation" novalidate>
        <div class="mb-3">
          <label for="loginUsername" class="form-label bk-form-label">Username atau Email</label>
          <input type="text" class="form-control" id="loginUsername" name="username" placeholder="Contoh: rasya.admin" required>
          <div class="invalid-feedback">Masukkan username atau email Anda.</div>
        </div>

        <div class="mb-3">
          <label for="loginPassword" class="form-label bk-form-label">Kata Sandi</label>
          <div class="bk-password-field">
            <input type="password" class="form-control" id="loginPassword" name="password" placeholder="Masukkan kata sandi" required>
            <button type="button" class="bk-password-toggle" data-toggle-password="#loginPassword" aria-label="Tampilkan kata sandi">
              <i class="bi bi-eye"></i>
            </button>
            <div class="invalid-feedback">Kata sandi wajib diisi.</div>
          </div>
        </div>

        <div class="d-grid mb-3">
          <button type="submit" class="btn btn-bk-primary py-2">Masuk</button>
        </div>
      </form>

      <div class="bk-auth-divider">Pratinjau Peran</div>
      <div class="row g-2 mb-3">
        <div class="col-6 col-sm-3"><a href="{{ url_for('preview_role', role='admin') }}" class="btn btn-bk-outline btn-sm w-100">Admin</a></div>
        <div class="col-6 col-sm-3"><a href="{{ url_for('preview_role', role='kasir') }}" class="btn btn-bk-outline btn-sm w-100">Kasir</a></div>
        <div class="col-6 col-sm-3"><a href="{{ url_for('preview_role', role='mekanik') }}" class="btn btn-bk-outline btn-sm w-100">Mekanik</a></div>
        <div class="col-6 col-sm-3"><a href="{{ url_for('preview_role', role='pelanggan') }}" class="btn btn-bk-outline btn-sm w-100">Pelanggan</a></div>
      </div>

      <div class="d-flex justify-content-between align-items-center small pt-2 border-top">
        <a href="/" class="text-muted">Beranda</a>
        <a href="{{ url_for('auth.register') }}" class="fw-medium">Daftar Pelanggan</a>
      </div>
    </div>
  </div>
</div>
{% endblock %}"""


AUTH_REGISTER_TEMPLATE = """{% extends 'base.html' %}
{% block full_title %}Daftar Pelanggan — Bengkelin{% endblock %}
{% block body_class %}bk-body-auth{% endblock %}
{% block page_css %}<link rel="stylesheet" href="{{ url_for('static', filename='css/auth.css') }}">{% endblock %}
{% block page_js %}<script src="{{ url_for('static', filename='js/form.js') }}"></script>{% endblock %}

{% block app_shell %}
<div class="bk-auth-wrapper bk-auth-wrapper-sm">
  <div class="bk-auth-card">
    <div class="bk-auth-form-panel">
      {% include 'components/flash.html' %}
      <div class="d-flex align-items-center justify-content-between mb-4">
        <a href="/" class="bk-brand">
          <span class="bk-brand-title">Bengkelin</span>
        </a>
        <a href="{{ url_for('auth.login') }}" class="btn btn-bk-outline btn-sm">Masuk</a>
      </div>

      <h1 class="bk-auth-heading">Daftar Pelanggan</h1>
      <p class="bk-auth-subheading">Buat akun untuk melakukan booking dan memantau riwayat servis.</p>

      <form method="post" action="{{ url_for('auth.register') }}" class="needs-validation" novalidate>
        <div class="mb-3">
          <label for="regNama" class="form-label bk-form-label">Nama Lengkap</label>
          <input type="text" class="form-control" id="regNama" placeholder="Nama lengkap" required>
          <div class="invalid-feedback">Nama lengkap wajib diisi.</div>
        </div>
        <div class="mb-3">
          <label for="regTelp" class="form-label bk-form-label">Nomor Telepon</label>
          <input type="text" class="form-control" id="regTelp" data-phone-input placeholder="08xxxxxxxxxx" required>
          <div class="invalid-feedback">Nomor telepon wajib diisi.</div>
        </div>
        <div class="mb-3">
          <label for="regPass" class="form-label bk-form-label">Kata Sandi</label>
          <div class="bk-password-field">
            <input type="password" class="form-control" id="regPass" data-password-strength="#regStrength" minlength="6" required>
            <button type="button" class="bk-password-toggle" data-toggle-password="#regPass" aria-label="Tampilkan kata sandi">
              <i class="bi bi-eye"></i>
            </button>
          </div>
          <div class="bk-password-strength" id="regStrength">
            <div class="bk-password-strength-bar"><div class="bk-password-strength-fill"></div></div>
            <div class="bk-password-strength-label">Kekuatan kata sandi: Masukkan kata sandi</div>
          </div>
        </div>
        <div class="mb-4">
          <label for="regPassConfirm" class="form-label bk-form-label">Konfirmasi Kata Sandi</label>
          <div class="bk-password-field">
            <input type="password" class="form-control" id="regPassConfirm" data-match-password="#regPass" required>
            <button type="button" class="bk-password-toggle" data-toggle-password="#regPassConfirm" aria-label="Tampilkan kata sandi">
              <i class="bi bi-eye"></i>
            </button>
            <div class="invalid-feedback">Konfirmasi kata sandi harus sama.</div>
          </div>
        </div>
        <button type="submit" class="btn btn-bk-primary w-100 py-2">Daftar</button>
      </form>
    </div>
  </div>
</div>
{% endblock %}"""


AUTH_CHANGE_PASSWORD_TEMPLATE = """{% extends 'base.html' %}
{% block title %}Ubah Password{% endblock %}
{% set page_heading = 'Ubah Password' %}

{% block page_header %}
<div class="bk-page-header">
  <div>
    <nav class="bk-breadcrumb" aria-label="breadcrumb">
      <ol class="breadcrumb mb-1">
        <li class="breadcrumb-item"><a href="/">Beranda</a></li>
        <li class="breadcrumb-item active" aria-current="page">Ubah Password</li>
      </ol>
    </nav>
    <h2 class="bk-page-title">Ubah Kata Sandi</h2>
    <p class="bk-page-subtitle">Perbarui kata sandi akun Anda secara berkala.</p>
  </div>
</div>
{% endblock %}

{% block content %}
<div class="row">
  <div class="col-lg-6">
    <div class="bk-card">
      <div class="bk-card-header">
        <h3 class="bk-card-title">Formulir Ubah Kata Sandi</h3>
      </div>
      <div class="bk-card-body">
        <form method="post" class="needs-validation" novalidate>
          <div class="mb-3">
            <label for="oldPass" class="form-label bk-form-label">Kata Sandi Lama</label>
            <input type="password" class="form-control" id="oldPass" required>
            <div class="invalid-feedback">Masukkan kata sandi lama.</div>
          </div>
          <div class="mb-3">
            <label for="newPass" class="form-label bk-form-label">Kata Sandi Baru</label>
            <input type="password" class="form-control" id="newPass" data-password-strength="#pwStrength" minlength="6" required>
            <div class="bk-password-strength" id="pwStrength">
              <div class="bk-password-strength-bar"><div class="bk-password-strength-fill"></div></div>
              <div class="bk-password-strength-label">Kekuatan kata sandi: Masukkan kata sandi</div>
            </div>
          </div>
          <div class="mb-4">
            <label for="confirmPass" class="form-label bk-form-label">Ulangi Kata Sandi Baru</label>
            <input type="password" class="form-control" id="confirmPass" data-match-password="#newPass" required>
            <div class="invalid-feedback">Kata sandi baru belum cocok.</div>
          </div>
          <button type="submit" class="btn btn-bk-primary">Simpan Perubahan</button>
        </form>
      </div>
    </div>
  </div>
</div>
{% endblock %}"""


DASHBOARD_PREVIEW_TEMPLATE = """{% extends 'base.html' %}
{% block title %}{{ title }}{% endblock %}
{% set page_heading = title %}

{% block page_header %}
<div class="bk-page-header">
  <div>
    <nav class="bk-breadcrumb" aria-label="breadcrumb">
      <ol class="breadcrumb mb-1">
        <li class="breadcrumb-item"><a href="/">Beranda</a></li>
        <li class="breadcrumb-item">{{ role_label }}</li>
        <li class="breadcrumb-item active" aria-current="page">{{ title }}</li>
      </ol>
    </nav>
    <h2 class="bk-page-title">{{ title }}</h2>
    <p class="bk-page-subtitle">{{ subtitle }}</p>
  </div>

  <div class="d-flex flex-wrap align-items-center gap-2 bk-no-print">
    <div class="btn-group btn-group-sm" role="group" aria-label="Ganti peran pratinjau">
      <a href="{{ url_for('preview_role', role='admin') }}" class="btn {% if active_role == 'admin' %}btn-bk-accent{% else %}btn-bk-outline{% endif %}">Admin</a>
      <a href="{{ url_for('preview_role', role='kasir') }}" class="btn {% if active_role == 'kasir' %}btn-bk-accent{% else %}btn-bk-outline{% endif %}">Kasir</a>
      <a href="{{ url_for('preview_role', role='mekanik') }}" class="btn {% if active_role == 'mekanik' %}btn-bk-accent{% else %}btn-bk-outline{% endif %}">Mekanik</a>
      <a href="{{ url_for('preview_role', role='pelanggan') }}" class="btn {% if active_role == 'pelanggan' %}btn-bk-accent{% else %}btn-bk-outline{% endif %}">Pelanggan</a>
    </div>
    <button type="button" class="btn btn-bk-outline btn-sm" onclick="window.print();">
      <i class="bi bi-printer"></i>
      <span>Cetak</span>
    </button>
  </div>
</div>
{% endblock %}

{% block content %}
<div class="row g-3 mb-4">
  {% for card in stats %}
  <div class="col-sm-6 col-xl-3">
    <div class="bk-stat-card bk-stat-{{ card.variant }}">
      <div>
        <div class="bk-stat-label">{{ card.label }}</div>
        <div class="bk-stat-value" data-count-up="{{ card.raw }}" {% if card.rupiah %}data-count-rupiah{% endif %}>{{ card.display }}</div>
        <div class="bk-stat-meta">{{ card.meta }}</div>
      </div>
      <div class="bk-stat-icon"><i class="bi {{ card.icon }}"></i></div>
    </div>
  </div>
  {% endfor %}
</div>

<div class="row g-3 mb-4">
  <div class="col-lg-7">
    <div class="bk-card h-100">
      <div class="bk-card-header">
        <h3 class="bk-card-title">Status Pengerjaan Servis</h3>
        <span class="bk-plate">B 1428 KJL</span>
      </div>
      <div class="bk-card-body">
        <div class="bk-stepper mb-4">
          <div class="bk-step is-done">
            <div class="bk-step-dot"><i class="bi bi-check-lg"></i></div>
            <div class="bk-step-label">Booking</div>
          </div>
          <div class="bk-step is-done">
            <div class="bk-step-dot"><i class="bi bi-check-lg"></i></div>
            <div class="bk-step-label">Cek Kasir</div>
          </div>
          <div class="bk-step is-active">
            <div class="bk-step-dot">3</div>
            <div class="bk-step-label">Dikerjakan</div>
          </div>
          <div class="bk-step">
            <div class="bk-step-dot">4</div>
            <div class="bk-step-label">Pembayaran</div>
          </div>
        </div>

        <ul class="bk-timeline">
          <li class="bk-timeline-item">
            <div class="fw-medium small">Mekanik memulai pengerjaan Tune Up &amp; Ganti Oli</div>
            <div class="text-muted" style="font-size: 0.78rem;">10:15 WIB &middot; Sparepart: Oli Mesin 1L</div>
          </li>
          <li class="bk-timeline-item">
            <div class="fw-medium small">Kasir memvalidasi antrean dan menugaskan Budi Mekanik</div>
            <div class="text-muted" style="font-size: 0.78rem;">09:40 WIB</div>
          </li>
          <li class="bk-timeline-item">
            <div class="fw-medium small">Booking servis dibuat oleh pelanggan</div>
            <div class="text-muted" style="font-size: 0.78rem;">08:55 WIB</div>
          </li>
        </ul>
      </div>
    </div>
  </div>

  <div class="col-lg-5">
    <div class="bk-card h-100">
      <div class="bk-card-header">
        <h3 class="bk-card-title">Jumlah Servis Mingguan</h3>
        <span class="bk-badge bk-badge-neutral">7 Hari</span>
      </div>
      <div class="bk-card-body">
        <div class="bk-bar-chart" aria-label="Grafik jumlah servis mingguan">
          <div class="bk-bar-col"><div class="bk-bar-fill" style="height: 55%;"></div><span class="bk-bar-label">Sen</span></div>
          <div class="bk-bar-col"><div class="bk-bar-fill" style="height: 75%;"></div><span class="bk-bar-label">Sel</span></div>
          <div class="bk-bar-col"><div class="bk-bar-fill" style="height: 62%;"></div><span class="bk-bar-label">Rab</span></div>
          <div class="bk-bar-col"><div class="bk-bar-fill" style="height: 88%;"></div><span class="bk-bar-label">Kam</span></div>
          <div class="bk-bar-col"><div class="bk-bar-fill" style="height: 70%;"></div><span class="bk-bar-label">Jum</span></div>
          <div class="bk-bar-col"><div class="bk-bar-fill" style="height: 95%;"></div><span class="bk-bar-label">Sab</span></div>
        </div>
      </div>
    </div>
  </div>
</div>

<div class="bk-card">
  <div class="bk-card-header">
    <h3 class="bk-card-title">Daftar Antrean Servis</h3>
    <div class="d-flex gap-2">
      <button type="button"
              class="btn btn-bk-outline btn-sm"
              onclick="window.Bengkelin.showToast('Contoh notifikasi tersimpan.', 'success')">
        <span>Uji Notifikasi</span>
      </button>
      <a href="{{ url_for('error_403') }}" class="btn btn-bk-outline btn-sm">403</a>
      <a href="{{ url_for('error_404') }}" class="btn btn-bk-outline btn-sm">404</a>
    </div>
  </div>
  <div class="bk-card-body">
    <div class="bk-toolbar">
      <div class="bk-search-box">
        <i class="bi bi-search"></i>
        <input type="search" class="form-control" placeholder="Cari plat nomor, pelanggan, atau layanan..." data-table-search="#previewServisTable">
      </div>
      <div class="bk-filter-pills">
        <button type="button" class="bk-filter-pill active" data-table-filter="#previewServisTable" data-filter-column="status" data-filter-value="all">Semua</button>
        <button type="button" class="bk-filter-pill" data-table-filter="#previewServisTable" data-filter-column="status" data-filter-value="menunggu">Menunggu</button>
        <button type="button" class="bk-filter-pill" data-table-filter="#previewServisTable" data-filter-column="status" data-filter-value="dikerjakan">Dikerjakan</button>
        <button type="button" class="bk-filter-pill" data-table-filter="#previewServisTable" data-filter-column="status" data-filter-value="selesai">Selesai</button>
      </div>
    </div>

    <div class="table-responsive bk-table-wrapper">
      <table class="table bk-table" id="previewServisTable">
        <thead>
          <tr>
            <th>Kode</th>
            <th>Plat Nomor</th>
            <th>Pelanggan &amp; Kendaraan</th>
            <th>Layanan</th>
            <th>Biaya</th>
            <th>Status</th>
            <th class="text-end">Aksi</th>
          </tr>
        </thead>
        <tbody>
          <tr data-status="dikerjakan">
            <td class="bk-mono fw-medium">SRV-0101</td>
            <td><span class="bk-plate">B 1428 KJL</span></td>
            <td>Andi Pratama &middot; Honda Vario 160</td>
            <td>Tune Up &amp; Ganti Oli</td>
            <td class="bk-mono">Rp 235.000</td>
            <td><span class="bk-badge bk-badge-dikerjakan">Dikerjakan</span></td>
            <td class="text-end">
              <button type="button" class="btn btn-sm btn-bk-outline text-danger" data-confirm="Batalkan pesanan servis SRV-0101?" data-confirm-title="Konfirmasi Pembatalan">
                <i class="bi bi-trash"></i>
              </button>
            </td>
          </tr>
          <tr data-status="selesai">
            <td class="bk-mono fw-medium">SRV-0100</td>
            <td><span class="bk-plate">D 4092 VRS</span></td>
            <td>Rina Kusuma &middot; Toyota Avanza</td>
            <td>Servis Rem &amp; Spooring</td>
            <td class="bk-mono">Rp 480.000</td>
            <td><span class="bk-badge bk-badge-selesai">Selesai</span></td>
            <td class="text-end">
              <button type="button" class="btn btn-sm btn-bk-outline" onclick="window.Bengkelin.showToast('Detail servis SRV-0100 dibuka.', 'info')">
                <i class="bi bi-eye"></i>
              </button>
            </td>
          </tr>
          <tr data-status="menunggu">
            <td class="bk-mono fw-medium">SRV-0102</td>
            <td><span class="bk-plate">L 8821 MNB</span></td>
            <td>Bagus Wijaya &middot; Yamaha NMAX</td>
            <td>Cek Kelistrikan &amp; Aki</td>
            <td class="bk-mono">Rp 150.000</td>
            <td><span class="bk-badge bk-badge-menunggu">Menunggu</span></td>
            <td class="text-end">
              <button type="button" class="btn btn-sm btn-bk-outline text-danger" data-confirm="Hapus antrean SRV-0102?" data-confirm-title="Hapus Antrean">
                <i class="bi bi-trash"></i>
              </button>
            </td>
          </tr>
          <tr data-empty-row style="display: none;">
            <td colspan="7">
              <div class="bk-empty-state py-4">
                <div class="bk-empty-icon"><i class="bi bi-search"></i></div>
                <div class="fw-semibold">Data tidak ditemukan</div>
                <div class="small">Ubah kata kunci pencarian atau filter status.</div>
              </div>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</div>
{% endblock %}"""


ROLE_DASHBOARD_META = {
    "admin": {
        "role_label": "Admin",
        "subtitle": "Ringkasan operasional bengkel, master data, dan laporan pendapatan.",
        "stats": [
            {"label": "Total Pelanggan", "raw": 148, "display": "148", "rupiah": False, "meta": "+12 bulan ini", "icon": "bi-people", "variant": "primary"},
            {"label": "Servis Aktif", "raw": 14, "display": "14", "rupiah": False, "meta": "5 sedang dikerjakan", "icon": "bi-wrench", "variant": "info"},
            {"label": "Stok Menipis", "raw": 4, "display": "4", "rupiah": False, "meta": "Perlu restock", "icon": "bi-box-seam", "variant": "warning"},
            {"label": "Pendapatan Bulan Ini", "raw": 18450000, "display": "Rp 18.450.000", "rupiah": True, "meta": "64 transaksi lunas", "icon": "bi-cash-stack", "variant": "success"},
        ],
    },
    "kasir": {
        "role_label": "Kasir",
        "subtitle": "Kelola antrean servis masuk, kendaraan, tagihan, dan pembayaran.",
        "stats": [
            {"label": "Antrean Hari Ini", "raw": 9, "display": "9", "rupiah": False, "meta": "3 menunggu verifikasi", "icon": "bi-clipboard2-check", "variant": "primary"},
            {"label": "Menunggu Bayar", "raw": 3, "display": "3", "rupiah": False, "meta": "Siap cetak struk", "icon": "bi-receipt", "variant": "warning"},
            {"label": "Transaksi Lunas", "raw": 11, "display": "11", "rupiah": False, "meta": "Tunai & transfer", "icon": "bi-check2-circle", "variant": "success"},
            {"label": "Pemasukan Hari Ini", "raw": 3240000, "display": "Rp 3.240.000", "rupiah": True, "meta": "Shift aktif", "icon": "bi-cash-coin", "variant": "info"},
        ],
    },
    "mekanik": {
        "role_label": "Mekanik",
        "subtitle": "Daftar kendaraan yang ditugaskan, catatan pemeriksaan, dan sparepart.",
        "stats": [
            {"label": "Tugas Hari Ini", "raw": 5, "display": "5", "rupiah": False, "meta": "2 prioritas segera", "icon": "bi-tools", "variant": "primary"},
            {"label": "Sedang Dikerjakan", "raw": 2, "display": "2", "rupiah": False, "meta": "B 1428 KJL & L 8821 MNB", "icon": "bi-gear", "variant": "info"},
            {"label": "Selesai Minggu Ini", "raw": 19, "display": "19", "rupiah": False, "meta": "Tercatat selesai", "icon": "bi-check-circle", "variant": "success"},
            {"label": "Sparepart Dipakai", "raw": 27, "display": "27", "rupiah": False, "meta": "Minggu ini", "icon": "bi-box2", "variant": "warning"},
        ],
    },
    "pelanggan": {
        "role_label": "Pelanggan",
        "subtitle": "Kelola kendaraan pribadi, booking servis, dan pantau status pengerjaan.",
        "stats": [
            {"label": "Kendaraan Saya", "raw": 2, "display": "2", "rupiah": False, "meta": "Motor & Mobil", "icon": "bi-car-front", "variant": "primary"},
            {"label": "Servis Berjalan", "raw": 1, "display": "1", "rupiah": False, "meta": "Status: Dikerjakan", "icon": "bi-hourglass-split", "variant": "warning"},
            {"label": "Riwayat Selesai", "raw": 6, "display": "6", "rupiah": False, "meta": "Terakhir 2 minggu lalu", "icon": "bi-journal-check", "variant": "success"},
            {"label": "Total Pengeluaran", "raw": 1450000, "display": "Rp 1.450.000", "rupiah": True, "meta": "Tahun 2026", "icon": "bi-wallet2", "variant": "info"},
        ],
    },
}


def render_role_page(role_key, title):
    session["preview_role"] = role_key
    meta = ROLE_DASHBOARD_META[role_key]
    return render_template_string(
        DASHBOARD_PREVIEW_TEMPLATE,
        title=title,
        active_role=role_key,
        role_label=meta["role_label"],
        subtitle=meta["subtitle"],
        stats=meta["stats"],
    )


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/403")
def error_403():
    return render_template("403.html")


@app.route("/404")
def error_404():
    return render_template("404.html")


@app.route("/preview-role/<role>")
def preview_role(role):
    if role in ("admin", "kasir", "mekanik", "pelanggan"):
        session["preview_role"] = role
        flash(f"Beralih ke pratinjau tampilan {role.capitalize()}.", "success")
        return redirect(url_for(f"{role}.dashboard"))
    session["preview_role"] = "guest"
    return redirect(url_for("index"))


auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        session["preview_role"] = "admin"
        flash("Login pratinjau berhasil.", "success")
        return redirect(url_for("admin.dashboard"))
    return render_template_string(AUTH_LOGIN_TEMPLATE)


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        session["preview_role"] = "pelanggan"
        flash("Registrasi pratinjau berhasil.", "success")
        return redirect(url_for("pelanggan.dashboard"))
    return render_template_string(AUTH_REGISTER_TEMPLATE)


@auth_bp.route("/ubah-password", methods=["GET", "POST"])
def ubah_password():
    if request.method == "POST":
        flash("Kata sandi berhasil diperbarui.", "success")
    return render_template_string(AUTH_CHANGE_PASSWORD_TEMPLATE)


@auth_bp.route("/logout")
def logout():
    session["preview_role"] = "guest"
    flash("Anda telah keluar dari sesi.", "info")
    return redirect(url_for("index"))


admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


@admin_bp.route("/dashboard")
def dashboard():
    return render_role_page("admin", "Dashboard Admin")


@admin_bp.route("/pengguna")
def pengguna():
    return render_role_page("admin", "Pengguna")


@admin_bp.route("/pelanggan")
def pelanggan():
    return render_role_page("admin", "Pelanggan")


@admin_bp.route("/mekanik")
def mekanik():
    return render_role_page("admin", "Mekanik")


@admin_bp.route("/layanan")
def layanan():
    return render_role_page("admin", "Layanan Servis")


@admin_bp.route("/sparepart")
def sparepart():
    return render_role_page("admin", "Sparepart")


@admin_bp.route("/servis")
def servis():
    return render_role_page("admin", "Data Servis")


@admin_bp.route("/laporan")
def laporan():
    return render_role_page("admin", "Laporan Pendapatan")


kasir_bp = Blueprint("kasir", __name__, url_prefix="/kasir")


@kasir_bp.route("/dashboard")
def dashboard():
    return render_role_page("kasir", "Dashboard Kasir")


@kasir_bp.route("/pelanggan")
def pelanggan():
    return render_role_page("kasir", "Pelanggan")


@kasir_bp.route("/kendaraan")
def kendaraan():
    return render_role_page("kasir", "Kendaraan")


@kasir_bp.route("/servis")
def servis():
    return render_role_page("kasir", "Pesanan Servis")


@kasir_bp.route("/transaksi")
def transaksi():
    return render_role_page("kasir", "Transaksi")


@kasir_bp.route("/pembayaran")
def pembayaran():
    return render_role_page("kasir", "Pembayaran")


mekanik_bp = Blueprint("mekanik", __name__, url_prefix="/mekanik")


@mekanik_bp.route("/dashboard")
def dashboard():
    return render_role_page("mekanik", "Dashboard Mekanik")


@mekanik_bp.route("/tugas-servis")
def tugas_servis():
    return render_role_page("mekanik", "Tugas Servis")


@mekanik_bp.route("/riwayat")
def riwayat():
    return render_role_page("mekanik", "Riwayat Pekerjaan")


pelanggan_bp = Blueprint("pelanggan", __name__, url_prefix="/pelanggan")


@pelanggan_bp.route("/dashboard")
def dashboard():
    return render_role_page("pelanggan", "Dashboard Pelanggan")


@pelanggan_bp.route("/kendaraan")
def kendaraan():
    return render_role_page("pelanggan", "Kendaraan Saya")


@pelanggan_bp.route("/booking")
def booking():
    return render_role_page("pelanggan", "Booking Servis")


@pelanggan_bp.route("/riwayat-servis")
def riwayat_servis():
    return render_role_page("pelanggan", "Riwayat Servis")


@pelanggan_bp.route("/profil")
def profil():
    return render_role_page("pelanggan", "Profil Saya")


app.register_blueprint(auth_bp)
app.register_blueprint(admin_bp)
app.register_blueprint(kasir_bp)
app.register_blueprint(mekanik_bp)
app.register_blueprint(pelanggan_bp)


@app.errorhandler(403)
def handle_403(_err):
    return render_template("403.html"), 403


@app.errorhandler(404)
def handle_404(_err):
    return render_template("404.html"), 404


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
