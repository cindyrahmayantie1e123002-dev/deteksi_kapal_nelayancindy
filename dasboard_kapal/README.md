# Deteksi Kapal Nelayan di Teluk Kendari

Dashboard Streamlit untuk mendeteksi kapal nelayan dengan YOLOv8n. Pengguna cukup mengunggah gambar atau video.

## Struktur folder
```
├── app.py                  ← dashboard satu halaman (lima tab)
├── theme.py                ← tema visual bersama
├── requirements.txt
├── .streamlit/config.toml
├── assets/logo.svg
├── models/best.pt          ← model hasil training (wajib)
├── hasil_training/         ← opsional: results.csv dan gambar dari Colab
└── data/
    ├── nms_sweep.csv       ← opsional: hasil sweep NMS asli
    └── gambar/             ← opsional: gambar tambahan untuk tab Evaluasi model
```

## Menjalankan lokal
```
pip install -r requirements.txt
streamlit run app.py
```

## Deploy ke Streamlit Community Cloud
1. Push seluruh folder ke repositori GitHub, termasuk `models/best.pt`.
2. Buka share.streamlit.io, pilih repositori, dan pilih file `app.py` sebagai main file.
3. Deploy. Model dimuat otomatis, pengguna tidak perlu mengunggah apa pun selain gambar atau video.

## Halaman Informasi Dataset
- Isi `data/info_dataset.json` untuk melengkapi lisensi, lokasi pengambilan, kamera, periode, dan cara anotasi. Kolom yang masih berisi tanda kurung siku akan ditandai di halaman.
- Salin folder dataset ke `data/dataset/` (dengan subfolder `train/images`, `train/labels`, dan seterusnya) agar grafik jumlah box per citra, distribusi luas box, dan resolusi citra dihitung otomatis.

## Arsip
Folder `arsip/` berisi versi multihalaman (Tentang Penelitian dan Informasi Dataset) jika suatu saat ingin dipakai lagi. Folder ini tidak mempengaruhi aplikasi utama.
