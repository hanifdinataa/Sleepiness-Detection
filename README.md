# AI Deteksi Kantuk Pengemudi

Project ini mendeteksi kantuk pengemudi secara real-time menggunakan webcam, `MediaPipe Face Mesh`, dan `OpenCV`. Sistem memantau:

- Mata tertutup terlalu lama dengan Eye Aspect Ratio (EAR)
- Menguap dengan Mouth Aspect Ratio (MAR)
- Status pengemudi secara langsung di layar
- Alarm suara saat indikasi kantuk berbahaya
- Logging event ke file CSV

## Fitur Utama

- Real-time monitoring via kamera laptop/USB
- Overlay informasi EAR, MAR, FPS, dan status
- Alarm otomatis saat mata tertutup melewati batas aman
- Pencatatan event ke folder `logs/`
- Opsi menyimpan hasil video deteksi
- Struktur project rapi dan siap dikembangkan

## Struktur Folder

```text
deteksi_kantuk/
|-- app.py
|-- requirements.txt
|-- start.bat
|-- README.md
|-- deteksi_kantuk/
|   |-- __init__.py
|   |-- alerts.py
|   |-- config.py
|   |-- detector.py
|   |-- landmarks.py
|   |-- logger.py
|   |-- metrics.py
|   |-- overlay.py
|-- logs/
|   |-- .gitkeep
|-- output/
|   |-- .gitkeep
|-- tests/
|   |-- test_metrics.py
```

## Cara Menjalankan

### 1. Buat virtual environment

```bash
python -m venv --system-site-packages .venv
```

### 2. Aktifkan virtual environment

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Windows CMD:

```bat
.\.venv\Scripts\activate.bat
```

### 3. Install dependency

```bash
pip install -r requirements.txt
```

### 4. Jalankan aplikasi

```bash
python app.py
```

Atau di Windows bisa langsung satu langkah dengan:

```powershell
.\start.bat
```

`start.bat` akan memakai dependency yang sudah ada jika tersedia, dan hanya menginstall paket bila memang dibutuhkan.

## Opsi Tambahan

Menampilkan titik face mesh:

```bash
python app.py --show-mesh
```

Menyimpan hasil video:

```bash
python app.py --save-video output/hasil_deteksi.mp4
```

Mengganti threshold:

```bash
python app.py --ear-threshold 0.22 --mar-threshold 0.58
```

## Kontrol Keyboard

- `Q`: keluar dari aplikasi

## Catatan Penting

- Pastikan pencahayaan wajah cukup baik
- Posisi wajah sebaiknya menghadap kamera
- Jika alarm terlalu sensitif, naikkan `--eye-frames` atau turunkan `--ear-threshold`
- Jika menguap terlalu sering terdeteksi, naikkan `--mar-threshold`

## Testing

Menjalankan unit test untuk fungsi metrik:

```bash
python -m unittest discover -s tests
```

## Ide Pengembangan Lanjut

- Tambahkan deteksi pose kepala
- Tambahkan notifikasi Telegram/desktop
- Simpan snapshot saat alarm aktif
- Integrasi dashboard Streamlit atau Flask
