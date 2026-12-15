# Bengkelin
### Sistem Informasi Manajemen Bengkel

Bengkelin merupakan aplikasi berbasis web untuk membantu pengelolaan operasional bengkel, mulai dari data pelanggan, kendaraan, layanan servis, pengerjaan mekanik, transaksi, hingga laporan.

## Anggota Kelompok

| No. | Nama | Tanggung Jawab |
|---|---|---|
| 1 | Wahyu | Backend Core, Database, dan Integrasi |
| 2 | Aniq | Pelanggan dan Kendaraan |
| 3 | Rony | Layanan dan Pesanan Servis |
| 4 | Rosyid | Mekanik dan Pengerjaan Servis |
| 5 | Akhwan | Transaksi dan Laporan |
| 6 | Rasya | UI/UX dan Tampilan |

## 1. Installation Program

### Windows

**1. Clone repository**

```powershell
git clone -b dev https://github.com/Aniqqqqq1570/Bengkelin.git
```

**2. Masuk ke folder project**

```powershell
cd Bengkelin
```

**3. Buat virtual environment**

```powershell
py -3.12 -m venv .venv
```

**4. Aktifkan virtual environment**

```powershell
.\.venv\Scripts\Activate.ps1
```

Jika PowerShell menolak aktivasi, jalankan:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

**5. Install dependencies**

```powershell
pip install -r requirements.txt
```

### Linux

**1. Clone repository**

```bash
git clone -b dev https://github.com/Aniqqqqq1570/Bengkelin.git
```

**2. Masuk ke folder project**

```bash
cd Bengkelin
```

**3. Buat virtual environment**

```bash
python3 -m venv .venv
```

**4. Aktifkan virtual environment**

```bash
source .venv/bin/activate
```

**5. Install dependencies**

```bash
pip install -r requirements.txt
```

## 2. Konfigurasi Database

Project menggunakan PostgreSQL sebagai database.

Buat database dengan nama:

```sql
CREATE DATABASE db_bengkel;
```

Buat file `.env` di folder utama project.

Contoh isi `.env`:

```env
SECRET_KEY=bengkelin_secret_key_2026
DATABASE_URL=postgresql://postgres:PASSWORD_POSTGRES_KAMU@localhost:5432/db_bengkel
```

Ganti `PASSWORD_POSTGRES_KAMU` dengan password PostgreSQL di komputer masing-masing.

Pastikan PostgreSQL sudah berjalan sebelum menjalankan aplikasi.

## 3. Menjalankan Program

Aktifkan virtual environment terlebih dahulu.

Jalankan aplikasi menggunakan:

```bash
python run.py
```

Kemudian buka browser:

```text
http://127.0.0.1:5000
```

## 4. Pembagian Tugas dan Folder

Setiap anggota mengerjakan bagian sesuai pembagian berikut. Gunakan struktur folder yang sudah tersedia dan jangan membuat struktur modul baru tanpa koordinasi.

### Anggota 1 — Wahyu
**Backend Core, Database, dan Integrasi**

File yang dikerjakan:

```text
app/models/
app/routes/auth.py
app/utils/
app/extensions.py
app/__init__.py
config.py
run.py
```

Tanggung jawab:
- Mengatur koneksi PostgreSQL dan SQLAlchemy.
- Membuat model dan relasi database.
- Membuat login dan logout.
- Mengatur hashing password.
- Mengatur hak akses Admin, Kasir, Mekanik, dan Pelanggan.
- Mengintegrasikan seluruh modul anggota.

### Anggota 2 — Aniq
**Pelanggan dan Kendaraan**

File yang dikerjakan:

```text
app/routes/pelanggan.py

app/templates/pelanggan/
app/templates/kasir/pelanggan.html
app/templates/kasir/kendaraan.html
```

Tanggung jawab:
- CRUD data pelanggan.
- CRUD data kendaraan.
- Membuat halaman profil pelanggan.
- Membuat fitur booking servis oleh pelanggan.
- Menampilkan status dan riwayat servis.
- Menampilkan data pelanggan dan kendaraan untuk kasir.

### Anggota 3 — Rony
**Layanan dan Pesanan Servis**

File yang dikerjakan:

```text
app/routes/admin.py
app/routes/kasir.py

app/services/servis_service.py

app/templates/admin/layanan.html
app/templates/admin/servis.html

app/templates/kasir/servis.html
app/templates/kasir/detail_servis.html
```

Tanggung jawab:
- CRUD jenis layanan servis.
- Membuat dan mengelola pesanan servis.
- Mengatur jadwal servis.
- Mengelola pesanan yang masuk.
- Menghubungkan pesanan dengan pelanggan dan kendaraan.

### Anggota 4 — Rosyid
**Mekanik dan Pengerjaan Servis**

File yang dikerjakan:

```text
app/routes/mekanik.py

app/services/sparepart_service.py

app/templates/admin/mekanik.html

app/templates/mekanik/
```

Tanggung jawab:
- Mengelola tugas mekanik.
- Melihat daftar kendaraan yang harus diperbaiki.
- Mencatat hasil pemeriksaan kendaraan.
- Mencatat hasil pengerjaan servis.
- Mencatat sparepart yang digunakan.
- Memperbarui status pengerjaan servis.
- Melihat riwayat pekerjaan mekanik.

### Anggota 5 — Akhwan
**Transaksi dan Laporan**

File yang dikerjakan:

```text
app/services/transaksi_service.py
app/services/laporan_service.py

app/templates/kasir/transaksi.html
app/templates/kasir/pembayaran.html

app/templates/admin/laporan.html
```

Tanggung jawab:
- Menghitung total biaya servis.
- Membuat tagihan.
- Mencatat pembayaran tunai dan transfer.
- Mengelola status pembayaran.
- Membuat bukti pembayaran.
- Membuat laporan pendapatan.

### Anggota 6 — Rasya
**UI/UX dan Tampilan**

File yang dikerjakan:

```text
app/templates/components/
app/templates/base.html
app/templates/index.html
app/templates/403.html
app/templates/404.html

app/static/css/
app/static/js/
app/static/img/
```

Tanggung jawab:
- Membuat rancangan tampilan.
- Membuat template utama Bootstrap.
- Membuat navbar, sidebar, dan footer.
- Mengatur CSS dan JavaScript umum.
- Membuat tampilan dashboard.
- Menyamakan desain seluruh halaman.

## 5. Git Workflow

Semua anggota menggunakan satu branch bersama, yaitu `dev`.

### A. Pertama Kali Mengambil Project

Jika belum memiliki project di komputer:

```bash
git clone -b dev https://github.com/Aniqqqqq1570/Bengkelin.git
cd Bengkelin
```

Setelah itu buat virtual environment dan install dependencies sesuai panduan instalasi.

### B. Sebelum Mulai Mengerjakan Tugas

Pastikan berada di branch `dev`:

```bash
git switch dev
```

Ambil perubahan terbaru dari GitHub:

```bash
git pull origin dev
```

### C. Setelah Selesai Mengerjakan Tugas

Periksa perubahan:

```bash
git status
```

Tambahkan file yang sudah dikerjakan:

```bash
git add .
```

Buat commit:

```bash
git commit -m "Menambahkan fitur sesuai tugas"
```

Kirim perubahan ke GitHub:

```bash
git push origin dev
```

### D. Sebelum Melanjutkan Pekerjaan Berikutnya

Selalu ambil perubahan terbaru:

```bash
git pull origin dev
```

Dengan begitu, pekerjaan anggota lain dapat diterima di komputer masing-masing.

## 6. Aturan Kerja Kelompok

1. Semua anggota wajib menggunakan branch `dev`.
2. Sebelum coding, jalankan `git pull origin dev`.
3. Kerjakan file sesuai pembagian tugas.
4. Jangan mengubah file milik anggota lain tanpa koordinasi.
5. Jika membutuhkan perubahan model atau database, koordinasikan dengan Wahyu.
6. Rony dan Rosyid harus berkoordinasi mengenai alur pesanan dan pengerjaan servis.
7. Setiap anggota wajib melakukan commit dan push setelah pekerjaannya selesai.
8. Jangan melakukan `git push --force`.
9. Jangan mengunggah folder `.venv/` dan file `.env` ke GitHub.
10. Jika terjadi konflik Git, koordinasikan terlebih dahulu sebelum menyelesaikannya.

## 7. Catatan Penting

- Folder `.venv` dibuat masing-masing anggota di komputer sendiri.
- File `.env` juga dibuat masing-masing anggota sesuai konfigurasi PostgreSQL lokal.
- File `requirements.txt` digunakan bersama untuk menyamakan dependencies.
- Jangan menghapus atau memindahkan struktur folder yang sudah disepakati.
- Setiap anggota bertanggung jawab memastikan modulnya dapat diintegrasikan dengan modul anggota lainnya.

---

**Repository:** https://github.com/Aniqqqqq1570/Bengkelin

**Branch utama pengerjaan:** `dev`
