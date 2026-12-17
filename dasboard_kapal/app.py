import base64
import os
import tempfile

from theme import apply_theme

import numpy as np
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Deteksi Kapal Nelayan - Teluk Kendari", page_icon="🚢", layout="wide")
from PIL import Image


BASE = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE, "models", "best.pt")
LOGO_PATH = os.path.join(BASE, "assets", "logo.svg")
HASIL_DIR = os.path.join(BASE, "hasil_training")
RESULTS_CSV = os.path.join(HASIL_DIR, "results.csv")
GAMBAR_DIR = os.path.join(BASE, "data", "gambar")
NMS_CSV = os.path.join(BASE, "data", "nms_sweep.csv")
NMS_LIST = [0.30, 0.45, 0.50, 0.60, 0.70]

TEST_METRICS = {"Precision": 0.8476, "Recall": 0.7375, "F1-score": 0.7887,
                "mAP@0,5": 0.823, "mAP@0,5:0,95": 0.505}
DATASET = {"Total citra": 611, "Bounding box": 1889, "Latih": 427, "Validasi": 122, "Uji": 62}
NMS_FALLBACK = pd.DataFrame({
    "Ambang IoU NMS": [0.30, 0.45, 0.50, 0.60, 0.70],
    "Precision": [0.929, 0.925, 0.898, 0.902, 0.848],
    "Recall": [0.740, 0.750, 0.756, 0.750, 0.738],
    "mAP@0,5": [0.825, 0.849, 0.850, 0.842, 0.823],
    "mAP@0,5:0,95": [0.491, 0.499, 0.503, 0.508, 0.505],
    "Deteksi": [140, 145, 148, 153, 161],
})



apply_theme("Deteksi Kapal Nelayan di Teluk Kendari", "Unggah foto atau video untuk mendeteksi kapal nelayan secara otomatis")


def fmt(x, d=3):
    return f"{x:.{d}f}".replace(".", ",")


def add_f1(df):
    df = df.copy()
    df["F1-score"] = 2 * df["Precision"] * df["Recall"] / (df["Precision"] + df["Recall"])
    return df


@st.cache_data
def load_results(path):
    df = pd.read_csv(path)
    df.columns = df.columns.str.strip()
    return df


@st.cache_data
def load_nms():
    if os.path.exists(NMS_CSV):
        return add_f1(pd.read_csv(NMS_CSV))
    return add_f1(NMS_FALLBACK)


@st.cache_resource
def load_model(path):
    from ultralytics import YOLO
    return YOLO(path)


def draw(result):
    """Menggambar kotak deteksi dengan label berukuran kecil dan rapi."""
    try:
        im = result.plot(line_width=2, font_size=9)
    except TypeError:
        im = result.plot(line_width=2)
    return im[:, :, ::-1]


def run_predict(model, rgb, conf, iou):
    return model.predict(rgb, imgsz=640, conf=conf, iou=iou, verbose=False)[0]


def parse_label(upload, w, h):
    boxes = []
    if upload is None:
        return np.zeros((0, 4))
    for line in upload.getvalue().decode("utf-8", errors="ignore").splitlines():
        p = line.split()
        if len(p) >= 5:
            cx, cy, bw, bh = map(float, p[1:5])
            boxes.append([(cx - bw / 2) * w, (cy - bh / 2) * h, (cx + bw / 2) * w, (cy + bh / 2) * h])
    return np.array(boxes).reshape(-1, 4)


def iou_matrix(a, b):
    if len(a) == 0 or len(b) == 0:
        return np.zeros((len(a), len(b)))
    x1 = np.maximum(a[:, None, 0], b[None, :, 0])
    y1 = np.maximum(a[:, None, 1], b[None, :, 1])
    x2 = np.minimum(a[:, None, 2], b[None, :, 2])
    y2 = np.minimum(a[:, None, 3], b[None, :, 3])
    inter = np.clip(x2 - x1, 0, None) * np.clip(y2 - y1, 0, None)
    area_a = (a[:, 2] - a[:, 0]) * (a[:, 3] - a[:, 1])
    area_b = (b[:, 2] - b[:, 0]) * (b[:, 3] - b[:, 1])
    union = area_a[:, None] + area_b[None, :] - inter
    return inter / np.maximum(union, 1e-9)


def match(pred, conf_scores, gt, thr=0.5):
    m = iou_matrix(pred, gt)
    used = np.zeros(len(gt), dtype=bool)
    tp, fp, ious = 0, 0, []
    for i in np.argsort(-conf_scores):
        if len(gt) == 0:
            fp += 1
            continue
        cand = m[i].copy()
        cand[used] = -1
        j = int(np.argmax(cand))
        if cand[j] >= thr:
            used[j] = True
            tp += 1
            ious.append(cand[j])
        else:
            fp += 1
    return tp, fp, len(gt) - tp, (float(np.mean(ious)) if ious else 0.0)


# ---------- Pengaturan (sidebar) ----------
with st.sidebar:
    st.header("Pengaturan deteksi")
    conf = st.slider("Confidence minimum", 0.05, 0.95, 0.25, 0.05)
    iou = st.slider("IoU untuk NMS", 0.30, 0.70, 0.45, 0.05)
    st.caption(
        "Confidence dinaikkan: hanya deteksi yang lebih yakin tampil. Diturunkan: lebih banyak kapal "
        "tertangkap, tetapi salah deteksi bisa bertambah.\n\n"
        "IoU NMS diturunkan: lebih banyak kotak tumpang tindih dibuang. Terlalu rendah: dua kapal yang "
        "berdempetan bisa terhitung satu."
    )

model = None
if os.path.exists(MODEL_PATH):
    try:
        model = load_model(MODEL_PATH)
        st.sidebar.success("Model siap digunakan")
    except Exception:
        st.sidebar.error(
            "Model gagal dimuat. Penyebab paling umum: versi Python tidak sesuai. "
            "Pastikan aplikasi memakai Python 3.11."
        )
else:
    st.sidebar.error("Model tidak ditemukan. Pastikan file models/best.pt ada di repositori.")

tab_gambar, tab_video, tab_nms, tab_eval, tab_dataset = st.tabs(
    ["Gambar", "Video", "Uji NMS", "Evaluasi model", "Dataset"]
)

# ---------- Gambar ----------
with tab_gambar:
    st.subheader("Deteksi kapal pada foto")
    kolom = st.columns(2)
    foto = kolom[0].file_uploader("Unggah foto (JPG atau PNG)", type=["jpg", "jpeg", "png"], key="foto")
    label = kolom[1].file_uploader("Label asli (opsional, format YOLO .txt)", type=["txt"], key="label")
    if foto is None:
        st.markdown('<div class="status">Unggah satu foto untuk melihat hasil deteksi.</div>', unsafe_allow_html=True)
    elif model is None:
        st.error("Model belum tersedia.")
    else:
        arr = np.array(Image.open(foto).convert("RGB"))
        h, w = arr.shape[:2]
        hasil = run_predict(model, arr, conf, iou)
        if len(hasil.boxes):
            pred = hasil.boxes.xyxy.cpu().numpy()
            scores = hasil.boxes.conf.cpu().numpy()
        else:
            pred, scores = np.zeros((0, 4)), np.zeros(0)
        st.image(draw(hasil), caption=f"{len(pred)} kapal terdeteksi", width=600)
        c1, c2 = st.columns(2)
        c1.metric("Jumlah kapal terdeteksi", len(pred))
        c2.metric("Confidence rata-rata", fmt(float(scores.mean())) if len(scores) else "-")
        if label is not None:
            gt = parse_label(label, w, h)
            tp, fp, fn, miou = match(pred, scores, gt)
            d1, d2, d3, d4 = st.columns(4)
            d1.metric("TP (benar)", tp)
            d2.metric("FP (salah)", fp)
            d3.metric("FN (terlewat)", fn)
            d4.metric("IoU rata-rata", fmt(miou) if tp else "-")
            st.caption("Pencocokan memakai IoU minimal 0,5, dimulai dari prediksi dengan confidence tertinggi.")

# ---------- Video ----------
with tab_video:
    st.subheader("Deteksi kapal pada video")
    video = st.file_uploader("Unggah video (MP4, MOV, atau AVI)", type=["mp4", "mov", "avi"], key="video")
    step = st.select_slider("Proses setiap frame ke-", options=[1, 3, 5, 10, 15, 30], value=5)
    if video is None:
        st.markdown('<div class="status">Unggah video untuk memulai.</div>', unsafe_allow_html=True)
    elif model is None:
        st.error("Model belum tersedia.")
    elif st.button("Proses video"):
        import cv2  # dimuat di sini agar error OpenCV tidak menghentikan seluruh aplikasi
        tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".mp4")
        tmp.write(video.getvalue())
        tmp.close()
        cap = cv2.VideoCapture(tmp.name)
        total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        fps = cap.get(cv2.CAP_PROP_FPS) or 25
        bar = st.progress(0.0, text="Memproses...")
        counts, idx = [], 0
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            if idx % step == 0:
                r = run_predict(model, cv2.cvtColor(frame, cv2.COLOR_BGR2RGB), conf, iou)
                counts.append({"Detik": round(idx / fps, 1), "Jumlah kapal": len(r.boxes)})
            idx += 1
            if total > 0 and idx % 30 == 0:
                bar.progress(min(idx / total, 1.0), text=f"Frame {idx} dari {total}")
        cap.release()
        bar.empty()
        os.unlink(tmp.name)
        df = pd.DataFrame(counts)
        if df.empty:
            st.warning("Tidak ada frame yang bisa dibaca dari video ini.")
        else:
            st.line_chart(df.set_index("Detik"))
            m1, m2 = st.columns(2)
            m1.metric("Frame yang diproses", len(df))
            m2.metric("Jumlah kapal maksimum dalam satu frame", int(df["Jumlah kapal"].max()))
            st.caption("Ini jumlah kapal per frame, bukan jumlah kapal unik. Kapal yang sama bisa muncul di banyak frame.")

# ---------- Uji NMS ----------
with tab_nms:
    st.subheader("Pengaruh IoU NMS pada satu foto")
    foto2 = st.file_uploader("Unggah foto (JPG atau PNG)", type=["jpg", "jpeg", "png"], key="foto_nms")
    if foto2 is None:
        st.markdown('<div class="status">Unggah satu foto. Foto yang sama akan diproses dengan lima ambang NMS.</div>', unsafe_allow_html=True)
    elif model is None:
        st.error("Model belum tersedia.")
    else:
        arr = np.array(Image.open(foto2).convert("RGB"))
        kolom = st.columns(len(NMS_LIST))
        for col, thr in zip(kolom, NMS_LIST):
            r = run_predict(model, arr, conf, thr)
            col.image(draw(r), caption=f"NMS {fmt(thr, 2)}: {len(r.boxes)} kapal", use_container_width=True)
        st.caption("Ambang rendah membuang lebih banyak kotak. Ambang tinggi mempertahankan lebih banyak kotak, termasuk kotak ganda.")

# ---------- Evaluasi model ----------
with tab_eval:
    st.subheader("Hasil evaluasi pada data uji (62 citra)")
    cols = st.columns(len(TEST_METRICS))
    for col, (nama, nilai) in zip(cols, TEST_METRICS.items()):
        col.metric(nama, fmt(nilai))
    st.markdown(
        "| Metrik | Nilai | Artinya |\n|---|---|---|\n"
        "| Precision | 84,8% | Dari semua kotak yang dibuat model, sekitar 85% benar |\n"
        "| Recall | 73,8% | Dari semua kapal yang ada, sekitar 74% ditemukan |\n"
        "| F1-score | 78,9% | Keseimbangan precision dan recall |\n"
        "| mAP@0,5 | 82,3% | Ketepatan rata-rata dengan syarat IoU 0,5 |\n"
        "| mAP@0,5:0,95 | 50,5% | Sama, tetapi dirata-rata dari IoU 0,5 sampai 0,95 sehingga lebih ketat |"
    )
    st.info("Selisih mAP@0,5 dan mAP@0,5:0,95 menunjukkan model cukup baik menemukan kapal, "
            "tetapi posisi dan ukuran kotaknya belum selalu pas.")
    st.markdown("**Sensitivitas ambang NMS**")
    nms = load_nms()
    st.dataframe(
        nms.style.highlight_max(subset=["F1-score"], color="#FFF1B8").format(
            {c: "{:.3f}" for c in ["Precision", "Recall", "mAP@0,5", "mAP@0,5:0,95", "F1-score"]}
        ),
        use_container_width=True, hide_index=True,
    )
    if os.path.exists(RESULTS_CSV):
        st.markdown("**Grafik pelatihan**")
        df = load_results(RESULTS_CSV)
        kiri, kanan = st.columns(2)
        kiri.line_chart(df.set_index("epoch")[["train/box_loss", "val/box_loss"]])
        kanan.line_chart(df.set_index("epoch")[["metrics/mAP50(B)", "metrics/mAP50-95(B)"]])
    gambar_list = []
    for folder in [HASIL_DIR, GAMBAR_DIR]:
        if os.path.isdir(folder):
            for nama in sorted(os.listdir(folder)):
                if nama.lower().endswith((".png", ".jpg", ".jpeg")):
                    gambar_list.append(os.path.join(folder, nama))
    if gambar_list:
        st.markdown("**Gambar hasil pelatihan**")
        kolom = st.columns(2)
        for i, path in enumerate(gambar_list):
            kolom[i % 2].image(path, caption=os.path.basename(path), use_container_width=True)

# ---------- Dataset ----------
with tab_dataset:
    st.subheader("Ringkasan dataset")
    cols = st.columns(len(DATASET))
    for col, (nama, nilai) in zip(cols, DATASET.items()):
        col.metric(nama, f"{nilai:,}".replace(",", "."))
    st.bar_chart(pd.DataFrame({"Subset": ["Latih", "Validasi", "Uji"],
                               "Jumlah citra": [427, 122, 62]}), x="Subset", y="Jumlah citra")
    st.caption("Pembagian 70:20:10 dengan random state 42. Seluruh 1.889 bounding box berkelas kapal_nelayan.")

st.markdown('<div class="footer">Cindy Rahmayanti · Program Studi Teknik Informatika · Universitas Halu Oleo</div>',
            unsafe_allow_html=True)
