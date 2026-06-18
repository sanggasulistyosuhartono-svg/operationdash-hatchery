# Panduan Deploy Online - OperationDash Hatchery

## Target
Dashboard berjalan online melalui Streamlit Community Cloud.

## Struktur File Wajib
Pastikan repository GitHub berisi file berikut:

- app.py
- requirements.txt
- README.md
- .streamlit/config.toml

## Tahap Deploy

### 1. Buat Repository GitHub
Nama yang disarankan:

operationdash-hatchery

Pilihan repository:
- Private: disarankan untuk data dan project perusahaan
- Public: hanya untuk demo tanpa data sensitif

### 2. Upload File Project
Upload semua file dari folder ini ke repository GitHub.

File utama yang harus ada:
- app.py
- requirements.txt
- README.md
- .streamlit/config.toml

### 3. Masuk ke Streamlit Community Cloud
Login menggunakan akun GitHub.

### 4. Deploy App
Pilih:
- Repository: operationdash-hatchery
- Branch: main
- Main file path: app.py
- Python version: 3.11 jika tersedia
- App URL: operationdash-hatchery

### 5. Jalankan
Klik Deploy.

Jika sukses, dashboard akan tersedia dalam bentuk link:

https://operationdash-hatchery.streamlit.app

Catatan:
Nama link bisa berbeda jika nama tersebut sudah dipakai orang lain.

## Cara Update Aplikasi
Setiap kali file app.py di GitHub diperbarui, Streamlit Cloud akan membaca update terbaru.

## Catatan Keamanan Data
Versi awal ini membaca file Excel yang diupload user saat sesi berjalan.
Aplikasi tidak menyimpan file Excel ke database.
Untuk data perusahaan, gunakan repository private dan batasi akses viewer.
