"""Tema visual bersama untuk seluruh halaman dashboard."""
import base64
import os

import streamlit as st

BASE = os.path.dirname(os.path.abspath(__file__))
LOGO_PATH = os.path.join(BASE, "assets", "logo.svg")

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
html, body, [class*="css"], p, label, li, h1, h2, h3, h4 { font-family: 'Inter', system-ui, -apple-system, sans-serif; }
.block-container { padding-top: 3.4rem; padding-bottom: 3rem; max-width: 1280px; }
#MainMenu, footer { visibility: hidden; }
h1, h2, h3, h4 { color: #0A2F6E; letter-spacing: -0.2px; }

.hero { background: linear-gradient(120deg, #0A2F6E 0%, #1E5BB8 60%, #2E74D6 100%);
  border-radius: 20px; padding: 24px 30px; display: flex; align-items: center; gap: 24px;
  box-shadow: 0 10px 30px rgba(10, 47, 110, .25); position: relative; overflow: hidden; }
.hero:after { content: ""; position: absolute; right: -70px; top: -70px; width: 240px; height: 240px;
  border-radius: 50%; background: rgba(255, 198, 41, .12); }
.hero .logo { height: 88px; width: 88px; flex-shrink: 0; filter: drop-shadow(0 4px 8px rgba(0,0,0,.25)); }
.hero h1 { color: #FFFFFF; margin: 0; font-size: 30px; font-weight: 700; letter-spacing: -0.4px; }
.hero .sub { color: #FFE28A; margin: 8px 0 0; font-size: 15px; font-weight: 500; }
.pills { margin-top: 12px; display: flex; gap: 8px; flex-wrap: wrap; }
.pill { background: rgba(255,255,255,.14); color: #FFFFFF; border: 1px solid rgba(255,255,255,.28);
  border-radius: 999px; padding: 3px 12px; font-size: 12px; font-weight: 600; }
.accent { height: 4px; background: linear-gradient(90deg, #FFC629, #FFE28A); border-radius: 4px; margin: 16px 0 24px; }

[data-testid="stMetric"] { background: #FFFFFF; border: 1px solid #E3EAF5; border-top: 3px solid #FFC629;
  border-radius: 14px; padding: 16px 18px; box-shadow: 0 2px 10px rgba(10, 47, 110, .06); }
[data-testid="stMetricValue"] { color: #0A2F6E; font-weight: 700; }
[data-testid="stMetricLabel"] { color: #5B6B82; font-weight: 600; }

.stTabs [data-baseweb="tab-list"] { gap: 4px; border-bottom: 1px solid #E3EAF5; }
.stTabs [data-baseweb="tab"] { color: #5B6B82; font-weight: 600; padding: 12px 18px; font-size: 15px; }
.stTabs [aria-selected="true"] { color: #0A2F6E !important; }
.stTabs [data-baseweb="tab-highlight"] { background: #FFC629 !important; height: 3px; }

[data-testid="stSidebar"] { background: linear-gradient(180deg, #F4F8FE, #EAF1FB); border-right: 1px solid #E3EAF5; }
[data-testid="stSidebar"] h2, [data-testid="stSidebar"] h3 { color: #0A2F6E; }
.stButton > button { background: #FFC629; color: #0A2F6E; border: none; font-weight: 700; border-radius: 10px;
  padding: .55rem 1.4rem; box-shadow: 0 4px 12px rgba(255, 198, 41, .35); }
.stButton > button:hover { background: #F5B800; color: #0A2F6E; }

.card { background: #FFFFFF; border: 1px solid #E3EAF5; border-radius: 14px; padding: 16px 18px;
  box-shadow: 0 2px 10px rgba(10, 47, 110, .06); margin-bottom: 12px; }
.card h4 { margin: 0 0 6px; color: #0A2F6E; font-size: 16px; font-weight: 700; }
.card p { margin: 0; color: #3D4A5C; font-size: 14px; line-height: 1.55; }
.status { background: #FFF8DB; border: 1px solid #FFE58A; border-left: 4px solid #FFC629; padding: 12px 16px;
  border-radius: 10px; color: #4A3B00; font-size: 14px; }
.footer { color: #7A8799; font-size: 12.5px; text-align: center; margin-top: 34px;
  border-top: 1px solid #E3EAF5; padding-top: 14px; }

/* Warna slider: biru dan kuning, bukan merah bawaan Streamlit */
[data-testid="stSlider"] [role="slider"] { background-color: #FFC629 !important; border: 2px solid #1E5BB8 !important; box-shadow: 0 2px 6px rgba(10,47,110,.25) !important; }
[data-testid="stSlider"] [data-testid="stThumbValue"] { color: #0A2F6E !important; font-weight: 700; }
[data-testid="stSlider"] [style*="255, 75, 75"], [data-testid="stSlider"] [style*="rgb(255, 75, 75)"] { background-color: #1E5BB8 !important; background: #1E5BB8 !important; }
[data-testid="stSlider"] [style*="rgba(255, 75, 75"] { background-color: #1E5BB8 !important; }

/* Kotak status di sidebar: biru muda, bukan hijau atau merah bawaan */
[data-testid="stSidebar"] [data-testid="stAlert"] { background: #E8F1FB !important; color: #0A2F6E !important; border: 1px solid #C9DBF3 !important; border-left: 4px solid #1E5BB8 !important; border-radius: 10px !important; }
[data-testid="stSidebar"] [data-testid="stAlert"] p { color: #0A2F6E !important; font-weight: 600; }

/* Progress bar video: kuning */
[data-testid="stProgress"] > div > div > div > div { background-color: #FFC629 !important; }

/* Tombol unggah: warna biru saat hover atau fokus */
[data-testid="stFileUploaderDropzone"] { border-color: #C9DBF3 !important; background: #F4F8FE !important; }
[data-testid="stFileUploaderDropzone"]:hover { border-color: #1E5BB8 !important; }
</style>
"""


def _logo_html():
    if not os.path.exists(LOGO_PATH):
        return ""
    with open(LOGO_PATH, "rb") as f:
        b64 = base64.b64encode(f.read()).decode()
    return f'<img class="logo" src="data:image/svg+xml;base64,{b64}" alt="Logo">'


def apply_theme(title, subtitle, pills=("YOLOv8n", "IoU", "NMS")):
    """Memasang CSS, header gradasi dengan logo, dan garis aksen. Panggil sekali di awal setiap halaman."""
    st.markdown(CSS, unsafe_allow_html=True)
    pill_html = "".join(f'<span class="pill">{p}</span>' for p in pills)
    st.markdown(
        f'<div class="hero">{_logo_html()}<div>'
        f'<h1>{title}</h1>'
        f'<div class="sub">{subtitle}</div>'
        f'<div class="pills">{pill_html}</div>'
        f'</div></div><div class="accent"></div>',
        unsafe_allow_html=True,
    )
