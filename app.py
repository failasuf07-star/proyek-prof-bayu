
import streamlit as st
import requests
import base64
from html import escape
import csv
import math
import time
import threading
from collections import deque
import pandas as pd
import altair as alt
from pathlib import Path
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo


# =====================================================
# 1. KONFIGURASI WEBSITE
# =====================================================

st.set_page_config(
    page_title="Sistem Pemantauan Cuaca",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="collapsed"
)

LAT = -8.1708
LON = 113.7156
BMKG_CODE = "35.09.21.1002"
TZ = "Asia/Jakarta"


# =====================================================
# 2. CSS DAN DESAIN WEBSITE
# =====================================================

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Plus+Jakarta+Sans:wght@500;600;700;800&display=swap');

/* GLOBAL */
[data-testid="stRadio"] label,
[data-testid="stRadio"] label p,
[data-testid="stWidgetLabel"] p {
    color: #26382d !important;
}


html, body, [class*="css"] {
    font-family: 'Inter', sans-serif !important;
}

.stApp,
[data-testid="stAppViewContainer"],
[data-testid="stMain"] {
    background: #f1f6f2 !important;
    color: #26382d !important;
}

[data-testid="stHeader"] {
    background: transparent !important;
}

.block-container {
    max-width: 1450px !important;
    padding: 28px 35px 45px 35px !important;
}

h1, h2, h3, h4, h5 {
    font-family: 'Plus Jakarta Sans', sans-serif !important;
    color: #193d2b !important;
    letter-spacing: -0.5px;
}

.stMarkdown p {
    line-height: 1.7;
}

/* ANIMATION */

@keyframes fadeIn {
    from {
        opacity: 0;
        transform: translateY(9px);
    }
    to {
        opacity: 1;
        transform: translateY(0);
    }
}

/* MAIN HEADER */

.hero {
    background: linear-gradient(
        125deg,
        #123c2a 0%,
        #1d6240 55%,
        #31845a 100%
    ) !important;
    padding: 36px 38px !important;
    border-radius: 20px !important;
    color: white !important;
    margin-bottom: 28px !important;
    box-shadow: 0 8px 24px rgba(20,65,43,0.15);
    animation: fadeIn 0.7s ease;
}

.hero h1 {
    color: white !important;
    font-family: 'Plus Jakarta Sans', sans-serif !important;
    font-size: 30px !important;
    font-weight: 800 !important;
    margin: 0 0 12px 0 !important;
    letter-spacing: -1px;
}

.hero p {
    color: #e1f1e6 !important;
    font-size: 14px !important;
    margin: 6px 0 !important;
}

/* =========================================
   PARENT CARD MONITORING
========================================= */

/* Masing-masing container mempunyai class unik */

.st-key-iot-card,
.st-key-history-card,
.st-key-bmkg-card,
.st-key-openmeteo-card {
    background: #ffffff !important;
    border: 1px solid #dfeae2 !important;
    border-radius: 22px !important;
    padding: 20px 22px 18px 22px !important;
    margin: 20px 0 30px 0 !important;
    box-shadow: 0 7px 24px rgba(30,75,48,0.09) !important;
    overflow: hidden !important;
    animation: fadeIn 0.6s ease;
}

/* HEADER BANNER DI DALAM PARENT CARD */

.monitoring-group-header {
    display: block !important;
    width: 100% !important;
    box-sizing: border-box !important;
    padding: 23px 26px !important;
    border-radius: 15px !important;
    margin: 0 0 20px 0 !important;
    color: white !important;
}

.monitoring-group-header h3 {
    color: white !important;
    font-family: 'Plus Jakarta Sans', sans-serif !important;
    font-size: 21px !important;
    font-weight: 800 !important;
    margin: 0 !important;
    line-height: 1.4 !important;
}

.monitoring-group-header p {
    color: #edf7f0 !important;
    font-size: 13px !important;
    margin: 7px 0 0 0 !important;
    line-height: 1.6 !important;
}

.iot-header {
    background: linear-gradient(120deg, #123c2a, #31845a) !important;
}

.bmkg-header {
    background: linear-gradient(120deg, #17547d, #398fc1) !important;
}

.openmeteo-header {
    background: linear-gradient(120deg, #50377e, #8965bd) !important;
}

/* JARAK ANTAR PARAMETER */

.st-key-iot-card [data-testid="stHorizontalBlock"],
.st-key-bmkg-card [data-testid="stHorizontalBlock"],
.st-key-openmeteo-card [data-testid="stHorizontalBlock"] {
    gap: 14px !important;
}

/* SENSOR CARD */

.sensor-card {
    background: #ffffff !important;
    padding: 23px !important;
    border-radius: 16px !important;
    border: 1px solid #e6eee8 !important;
    border-left: 5px solid #29945e !important;
    box-shadow: 0 4px 14px rgba(30,75,48,0.055);
    min-height: 155px !important;
    margin-bottom: 15px !important;
    transition: all 0.25s ease;
    animation: fadeIn 0.6s ease;
}

.sensor-card:hover {
    transform: translateY(-5px);
    box-shadow: 0 9px 22px rgba(30,75,48,0.12);
}

.sensor-icon {
    font-size: 27px !important;
    margin-bottom: 9px;
}

.sensor-name {
    color: #687a6e !important;
    font-size: 13px !important;
    font-weight: 600 !important;
    margin-top: 7px !important;
}

.sensor-value {
    color: #174c30 !important;
    font-family: 'Plus Jakarta Sans', sans-serif !important;
    font-size: 29px !important;
    font-weight: 800 !important;
    margin-top: 8px !important;
    letter-spacing: -1px;
    word-break: break-word;
}

.sensor-value span {
    color: #4b7659 !important;
    font-size: 14px !important;
}

.sensor-device {
    color: #929e95 !important;
    font-size: 11px !important;
    margin-top: 7px !important;
}

/* WEATHER CARD */

.weather-card {
    background: #ffffff !important;
    padding: 22px !important;
    border-radius: 16px !important;
    border: 1px solid #e6eee8 !important;
    border-left: 5px solid #3988bd !important;
    box-shadow: 0 4px 14px rgba(30,75,48,0.055);
    min-height: 145px !important;
    margin-bottom: 15px !important;
    transition: all 0.25s ease;
    animation: fadeIn 0.6s ease;
}

.weather-card:hover {
    transform: translateY(-5px);
    box-shadow: 0 9px 22px rgba(30,75,48,0.12);
}

.weather-name {
    color: #687a6e !important;
    font-size: 13px !important;
    font-weight: 600 !important;
    margin-top: 8px !important;
}

.weather-value {
    color: #174c30 !important;
    font-family: 'Plus Jakarta Sans', sans-serif !important;
    font-size: 25px !important;
    font-weight: 800 !important;
    margin-top: 9px !important;
    letter-spacing: -0.7px;
    word-break: break-word;
}

.weather-value span {
    color: #4b7659 !important;
    font-size: 13px !important;
}

.weather-source {
    color: #929e95 !important;
    font-size: 11px !important;
    margin-top: 7px !important;
}

/* STATUS BADGE */

.status-badge {
    display: inline-block !important;
    padding: 9px 16px !important;
    border-radius: 30px !important;
    font-size: 11px !important;
    font-weight: 800 !important;
    margin: 5px 0 18px 0 !important;
}

.status-success {
    color: #187844 !important;
    background: #e4f6e9 !important;
}

.status-error {
    color: #c73737 !important;
    background: #ffeded !important;
}

.status-simulated {
    color: #946719 !important;
    background: #fff4d9 !important;
}

/* NOTICE BOX */

.notice-box {
    background: #fffaf0 !important;
    border: 1px solid #f0dfb9 !important;
    border-radius: 14px !important;
    padding: 17px 21px !important;
    color: #896329 !important;
    font-size: 13px !important;
    line-height: 1.8 !important;
    margin-top: 12px !important;
    margin-bottom: 8px !important;
}

.notice-box b {
    color: #80551a !important;
}

/* ERROR BOX */

.error-box {
    background: #fff8ed !important;
    border: 1px solid #f1d9ae !important;
    border-radius: 15px !important;
    padding: 21px !important;
    color: #79551f !important;
    margin-bottom: 18px !important;
    animation: fadeIn 0.5s ease;
}

.error-box h4 {
    color: #79551f !important;
    margin: 0 0 9px 0 !important;
    font-size: 16px !important;
}

/* SYSTEM INFORMATION */

.system-information-card {
    background: #ffffff !important;
    border: 1px solid #e4ece6 !important;
    border-radius: 18px !important;
    overflow: hidden !important;
    box-shadow: 0 5px 18px rgba(30,75,48,0.07);
    margin-top: 12px !important;
    margin-bottom: 22px !important;
}

.system-information-header {
    background: linear-gradient(120deg,#123c2a,#26734d) !important;
    color: white !important;
    padding: 25px 28px !important;
    border-radius: 14px !important;
}

.system-information-header h3 {
    color: white !important;
    font-family: 'Plus Jakarta Sans', sans-serif !important;
    font-size: 21px !important;
    font-weight: 800 !important;
    margin: 0 !important;
}

.system-information-header p {
    color: #e0efe5 !important;
    font-size: 13px !important;
    margin: 7px 0 0 0 !important;
}

.system-information-content {
    display: grid !important;
    grid-template-columns: repeat(3,minmax(0,1fr)) !important;
    padding: 24px !important;
    gap: 0 !important;
}

.system-information-item {
    padding: 12px 21px !important;
    border-right: 1px solid #e8eee9 !important;
    min-width: 0;
}

.system-information-item:last-child {
    border-right: none !important;
}

.system-information-item h4 {
    color: #204b31 !important;
    font-family: 'Plus Jakarta Sans', sans-serif !important;
    font-size: 15px !important;
    font-weight: 800 !important;
    margin: 0 0 13px 0 !important;
}

.system-information-item p {
    color: #68786d !important;
    font-size: 12px !important;
    line-height: 1.8 !important;
    margin: 7px 0 !important;
}

/* EXPANDER */

[data-testid="stExpander"] {
    background: #ffffff !important;
    border: 1px solid #e3ece5 !important;
    border-radius: 13px !important;
    overflow: hidden;
}

[data-testid="stExpander"] summary {
    font-family: 'Plus Jakarta Sans', sans-serif !important;
    font-weight: 700 !important;
    color: #244b33 !important;
}

/* REFRESH BUTTON */

.stButton > button {
    background: linear-gradient(120deg,#23764b,#318b59) !important;
    color: white !important;
    border: none !important;
    border-radius: 11px !important;
    padding: 11px 20px !important;
    font-family: 'Plus Jakarta Sans', sans-serif !important;
    font-weight: 700 !important;
    transition: all 0.25s ease;
}

.stButton > button:hover {
    background: #185b38 !important;
    color: white !important;
    transform: translateY(-2px);
    box-shadow: 0 5px 12px rgba(35,118,75,0.2);
}

/* CAPTION */

[data-testid="stCaptionContainer"] {
    color: #829087 !important;
    font-size: 11px !important;
}

/* FOOTER */

.footer {
    background: linear-gradient(120deg,#123c2a,#205e3d) !important;
    color: white !important;
    text-align: center !important;
    padding: 24px !important;
    border-radius: 15px !important;
    margin-top: 32px !important;
    font-size: 12px !important;
    line-height: 1.9 !important;
}

.footer b {
    color: white !important;
    font-family: 'Plus Jakarta Sans', sans-serif !important;
}

/* RESPONSIVE */

@media (max-width: 900px) {
    .block-container {
        padding: 20px !important;
    }

    .system-information-content {
        grid-template-columns: 1fr !important;
    }

    .system-information-item {
        border-right: none !important;
        border-bottom: 1px solid #e8eee9 !important;
        padding: 18px 5px !important;
    }

    .system-information-item:last-child {
        border-bottom: none !important;
    }
}

@media (max-width: 600px) {
    .hero {
        padding: 25px 21px !important;
    }

    .hero h1 {
        font-size: 22px !important;
    }

    .monitoring-group-header {
        padding: 19px !important;
    }

    .monitoring-group-header h3 {
        font-size: 17px !important;
    }

    .sensor-value {
        font-size: 24px !important;
    }

    .weather-value {
        font-size: 21px !important;
    }

    .block-container {
        padding: 15px !important;
    }

    .st-key-iot-card,
    .st-key-history-card,
    .st-key-bmkg-card,
    .st-key-openmeteo-card {
        padding: 13px !important;
        border-radius: 17px !important;
    }
}


/* Tiga panel utama, masing-masing 2 kolom x 3 baris. */
.st-key-weather-comparison [data-testid="stHorizontalBlock"] {
    align-items: stretch !important;
    gap: 12px !important;
}
.st-key-weather-comparison [data-testid="stColumn"] { min-width: 0 !important; }
.st-key-iot-card, .st-key-bmkg-card, .st-key-openmeteo-card {
    padding: 10px !important;
    margin: 0 !important;
    border-radius: 15px !important;
    animation: none !important;
    box-shadow: 0 5px 18px rgba(30,75,48,0.07) !important;
}
.aws-source-header {
    padding: 12px 13px; border-radius: 10px; min-height: 86px;
    box-sizing: border-box; color: white !important;
    display: flex; flex-direction: column; justify-content: center;
}
.aws-source-header h3 {
    color: white !important; font-size: 16px !important;
    line-height: 1.25 !important; margin: 0 !important;
    padding: 0 !important; letter-spacing: -0.2px;
}
.aws-source-header p {
    font-size: 11px !important; color: #eef7f2 !important;
    line-height: 1.35 !important; margin: 5px 0 0 !important;
}
.aws-source-status { min-height: 62px; padding: 8px 1px 6px; box-sizing: border-box; }
.aws-source-status .status-badge { margin: 0 0 4px !important; padding: 5px 8px !important; line-height: 1.4; font-size: 10px !important; }
.aws-source-status small { display:block; font-size: 10px; color: #52685a; overflow-wrap: anywhere; }
.aws-source-metrics {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    grid-auto-rows: minmax(96px, auto);
    gap: 7px;
    align-items: stretch;
}
.aws-metric {
    min-width: 0; min-height: 96px; padding: 8px 9px; box-sizing: border-box;
    border: 1px solid #e2ece5; border-left: 3px solid var(--source-accent);
    background: #ffffff; border-radius: 9px;
    display: flex; flex-direction: column; align-items: flex-start;
    gap: 4px; justify-content: flex-start;
}
.aws-metric > div:last-child { min-width: 0; width: 100%; }
.aws-metric-icon { font-size: 17px; line-height: 1.15; }
.aws-metric-name { color: #52685a; font-size: 11px; font-weight: 600; line-height: 1.25; overflow-wrap: anywhere; }
.aws-metric-value { color: #174c30; font-size: 19px; font-weight: 800; letter-spacing: -.35px; line-height: 1.2; margin: 4px 0 2px; overflow-wrap:anywhere; }
.aws-metric-value.is-text { font-size: 13px; letter-spacing: 0; }
.aws-metric-value span { color: #4b7659; font-size: 10px; font-weight: 600; letter-spacing:0; }
.aws-metric-source { font-size: 9px; color: #66796c; line-height: 1.3; overflow-wrap:anywhere; }
.aws-source-note { font-size: 10px; line-height: 1.5; color: #52685a; padding: 8px 2px 2px; overflow-wrap: anywhere; }
.st-key-history-card { margin-top: 24px !important; }
[data-testid="stCaptionContainer"] { color: #52685a !important; }
[data-testid="stToggle"] label p, [data-testid="stCheckbox"] label p { color: #26382d !important; }
@media(max-width: 1050px) {
    .st-key-weather-comparison [data-testid="stHorizontalBlock"] { flex-wrap: wrap !important; }
    .st-key-weather-comparison [data-testid="stColumn"] { flex: 1 1 100% !important; width: 100% !important; }
    .aws-source-header { min-height: 0; }
    .aws-source-status { min-height: 0; }
}

</style>
""", unsafe_allow_html=True)


# =====================================================
# 2A. BACKGROUND FOTO DENGAN EFEK FADE-OUT
# =====================================================

# File background.jpeg harus berada satu folder dengan file Python ini.
background_path = Path(__file__).parent / "background.jpeg"

if background_path.exists():
    with open(background_path, "rb") as image_file:
        encoded_bg = base64.b64encode(image_file.read()).decode("utf-8")

    st.markdown(f"""
    <style>
    /* Foto hanya menjadi latar belakang halaman putih.
       Banner .hero tetap menggunakan gradasi hijau aslinya. */
    .stApp {{
        background-color: #f1f6f2 !important;
        background-image:
            linear-gradient(
                to bottom,
                rgba(241, 246, 242, 0.08) 0%,
                rgba(241, 246, 242, 0.18) 25%,
                rgba(241, 246, 242, 0.48) 48%,
                rgba(241, 246, 242, 0.78) 68%,
                rgba(241, 246, 242, 0.95) 86%,
                #f1f6f2 100%
            ),
            url("data:image/jpeg;base64,{encoded_bg}") !important;
        background-size: 100% auto !important;
        background-position: top center !important;
        background-repeat: no-repeat !important;
        background-attachment: scroll !important;
    }}

    /* Membiarkan foto terlihat melalui area utama Streamlit. */
    [data-testid="stAppViewContainer"],
    [data-testid="stMain"],
    [data-testid="stMainBlockContainer"] {{
        background: transparent !important;
    }}

    /* Hero hijau tetap memakai desain gradasi lama. */
    .hero {{
        background: linear-gradient(
            125deg,
            #123c2a 0%,
            #1d6240 55%,
            #31845a 100%
        ) !important;
    }}

    @media (max-width: 600px) {{
        .stApp {{
            background-size: auto 560px !important;
            background-position: top center !important;
        }}
    }}
    </style>
    """, unsafe_allow_html=True)
else:
    st.warning(
        "File background.jpeg belum ditemukan. "
        "Pastikan file tersebut berada satu folder dengan aplikasi Python."
    )


# =====================================================
# 3. FUNGSI TAMPILAN
# =====================================================

def monitoring_header(title, subtitle, header_class):
    st.markdown(f"""
    <div class="monitoring-group-header {header_class}">
        <h3>{title}</h3>
        <p>{subtitle}</p>
    </div>
    """, unsafe_allow_html=True)


def sensor_card(icon, name, value, unit, device):
    st.markdown(f"""
    <div class="sensor-card">
        <div class="sensor-icon">{icon}</div>
        <div class="sensor-name">{name}</div>
        <div class="sensor-value">
            {value} <span>{unit}</span>
        </div>
        <div class="sensor-device">Sensor: {device}</div>
    </div>
    """, unsafe_allow_html=True)


def weather_card(icon, name, value, unit, color, source):
    st.markdown(f"""
    <div class="weather-card" style="border-left-color:{color}">
        <div class="sensor-icon">{icon}</div>
        <div class="weather-name">{name}</div>
        <div class="weather-value">
            {value} <span>{unit}</span>
        </div>
        <div class="weather-source">Sumber: {source}</div>
    </div>
    """, unsafe_allow_html=True)


def show_status(text, status_type):
    st.markdown(
        f'<div class="status-badge {status_type}">● {text}</div>',
        unsafe_allow_html=True
    )


def display_value(value, default="-"):
    if value is None or value == "":
        return default
    return value


# =====================================================
# 4. DATA SENSOR IoT LOKAL
# =====================================================

# API ESP32 pada jaringan Access Point
ESP32_URL = "http://192.168.4.1/data"

def get_local_sensor():
    with requests.Session() as session:
        session.trust_env = False  # jangan gunakan proxy untuk IP lokal
        response = session.get(ESP32_URL, timeout=0.8)
        response.raise_for_status()
        data = response.json()
    if not isinstance(data, dict):
        raise ValueError("Format data ESP32 tidak valid")
    required = ("suhu", "kelembapan", "tekanan", "angin",
                "curah_hujan", "total_tip")
    if not all(key in data for key in required):
        raise ValueError("Parameter ESP32 belum lengkap")
    for key in required:
        if data[key] is not None and not isinstance(data[key], (int, float)):
            raise ValueError("Nilai sensor bukan angka")
    return data


# =====================================================
# 4A. PENYIMPANAN DATA PENGAMATAN (LAPTOP)
# =====================================================

LOG_PATH = Path(__file__).resolve().parent / "data_pengamatan_aws.csv"
LOG_FIELDS = ["waktu_wib", "suhu", "kelembapan", "tekanan", "angin",
              "curah_hujan", "total_tip", "rpm", "tip_baru",
              "hujan_interval", "durasi"]
MAX_HISTORY = 900

# Grafik bergerak mengikuti jam laptop dalam WIB. Semua mode tetap
# menerima dan merekam data mentah setiap ~1 detik.
MODES = {
    "Per Detik": ("second", 60, "%H:%M:%S", "60 detik terakhir"),
    "Per Menit": ("minute", 60, "%H:%M", "60 menit terakhir"),
    "Per Jam": ("hour", 24, "%d/%m %H:%M", "24 jam kalender terakhir"),
    "Per Hari": ("day", 30, "%d/%m", "30 hari kalender terakhir"),
    "Per Bulan": ("month", 12, "%m/%Y", "12 bulan kalender terakhir"),
}
MEASUREMENTS = ("suhu", "kelembapan", "tekanan", "angin")
COUNTERS = ("curah_hujan", "total_tip")


def bucket_start(dt, mode):
    if mode == "second":
        return dt.replace(microsecond=0)
    if mode == "minute":
        return dt.replace(second=0, microsecond=0)
    if mode == "hour":
        return dt.replace(minute=0, second=0, microsecond=0)
    if mode == "day":
        return dt.replace(hour=0, minute=0, second=0, microsecond=0)
    return dt.replace(day=1, hour=0, minute=0, second=0, microsecond=0)


def shift_bucket(dt, mode, n):
    if mode == "month":
        number = dt.year * 12 + dt.month - 1 + n
        year, month = divmod(number, 12)
        return dt.replace(year=year, month=month + 1, day=1)
    return dt + timedelta(**{mode + "s": n})


def number_or_none(value):
    try:
        value = float(value)
        return value if math.isfinite(value) else None
    except (TypeError, ValueError):
        return None


def add_rollup(state, row):
    try:
        dt = datetime.fromisoformat(str(row["waktu_wib"]))
        if dt.tzinfo is not None:
            dt = dt.astimezone(ZoneInfo(TZ)).replace(tzinfo=None)
    except (KeyError, ValueError, TypeError):
        return
    values = {key: number_or_none(row.get(key)) for key in MEASUREMENTS + COUNTERS}
    # Simpan perubahan penghitung, bukan menjumlahkan nilai kumulatif.
    # Bila putus koneksi atau penghitung reset, waktu hujan tidak diketahui.
    previous = state["previous"]
    deltas = {}
    for key in COUNTERS:
        old = previous[1].get(key) if previous else None
        new = values[key]
        continuous = previous and 0 < (dt - previous[0]).total_seconds() <= 5
        deltas[key] = new - old if continuous and old is not None and new is not None and new >= old else None
    state["previous"] = (dt, values)

    for mode, limit, _, _ in MODES.values():
        start = bucket_start(dt, mode)
        bins = state["rollups"][mode]
        # Hanya simpan jendela terbaru (+2 slot) agar RAM tetap terbatas.
        if bins and start < min(bins) and len(bins) >= limit + 2:
            continue
        agg = bins.setdefault(start, {"samples": 0, "sum": {}, "count": {},
                                      "last": {}, "delta": {}, "delta_count": {},
                                      "latest": dt})
        agg["samples"] += 1
        for key in MEASUREMENTS:
            val = values[key]
            if val is not None:
                agg["sum"][key] = agg["sum"].get(key, 0.0) + val
                agg["count"][key] = agg["count"].get(key, 0) + 1
        for key in COUNTERS:
            if dt >= agg["latest"] and values[key] is not None:
                agg["last"][key] = values[key]
            if deltas[key] is not None:
                agg["delta"][key] = agg["delta"].get(key, 0.0) + deltas[key]
                agg["delta_count"][key] = agg["delta_count"].get(key, 0) + 1
        agg["latest"] = max(dt, agg["latest"])
        while len(bins) > limit + 2:
            del bins[min(bins)]


@st.cache_resource
def log_state():
    # Membangun agregat dari seluruh CSV sekali saat aplikasi dimulai.
    # Format CSV versi sebelumnya tetap kompatibel, tidak ditimpa.
    state = {"lock": threading.Lock(), "history": deque(maxlen=MAX_HISTORY),
             "last": None, "previous": None,
             "rollups": {mode: {} for mode, _, _, _ in MODES.values()}}
    if LOG_PATH.exists() and LOG_PATH.stat().st_size:
        with LOG_PATH.open("r", encoding="utf-8", newline="") as f:
            reader = csv.DictReader(f)
            if reader.fieldnames != LOG_FIELDS:
                raise ValueError("Header CSV berbeda. Cadangkan/ubah nama CSV lama.")
            for row in reader:
                if row.get("waktu_wib"):
                    state["history"].append(row)
                    add_rollup(state, row)
    return state


def record_sample(data, received, state):
    with state["lock"]:
        now_mono = time.monotonic()
        # Hanya satu worker mencatat data; tidak bergantung pada jumlah tab.
        row = {"waktu_wib": received.strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]}
        for key in LOG_FIELDS[1:]:
            v = data.get(key)
            row[key] = v if isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v) else None
        new_file = not LOG_PATH.exists() or LOG_PATH.stat().st_size == 0
        with LOG_PATH.open("a", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=LOG_FIELDS)
            if new_file:
                writer.writeheader()
            writer.writerow(row)
        state["history"].append(row)
        add_rollup(state, row)
        state["last"] = now_mono


# Pengambilan API dan pencatatan berjalan terpisah dari render Streamlit.
# Tidak memanggil fungsi st.* dari thread worker.
POLL_INTERVAL = 1.0


def collect_loop(state, stop_event):
    deadline = time.monotonic()
    while not stop_event.is_set():
        if stop_event.wait(max(0.0, deadline - time.monotonic())):
            break
        data = None
        received = None
        error = None
        log_error = None
        try:
            data = get_local_sensor()
            received = datetime.now(ZoneInfo(TZ))
            try:
                record_sample(data, received, state)
            except Exception as e:
                log_error = str(e)
        except Exception as e:
            error = str(e)
        with state["lock"]:
            state["live"] = (data, received, error, log_error)
        deadline += POLL_INTERVAL
        # Jangan mengejar slot terlewat dengan permintaan bertubi-tubi.
        now_mono = time.monotonic()
        if deadline < now_mono:
            deadline += (math.floor((now_mono - deadline) / POLL_INTERVAL) + 1) * POLL_INTERVAL


@st.cache_resource
def start_collector():
    state = log_state()
    stop_event = threading.Event()
    with state["lock"]:
        state["live"] = (None, None, None, None)
    worker = threading.Thread(target=collect_loop, args=(state, stop_event),
                              name="AWS-collector", daemon=True)
    worker.start()
    return state, stop_event, worker


def bridge_points(source, max_gap=3):
    # Hanya hubungkan sampel aktual yang dipisahkan 1–2 slot kosong.
    # Tidak membuat nilai baru, tidak mengisi CSV, tidak mengubah agregat.
    valid = source.sort_values("slot")
    pairs = []
    for i in range(1, len(valid)):
        left, right = valid.iloc[i-1], valid.iloc[i]
        if 1 < int(right["slot"] - left["slot"]) <= max_gap:
            pair = valid.iloc[i-1:i+1].copy()
            pair["bridge"] = str(i)
            pairs.append(pair)
    if pairs:
        return pd.concat(pairs, ignore_index=True)
    return valid.iloc[:0].assign(bridge="")


def chart_frame(state, now, mode, limit, period_rain=False):
    end = bucket_start(now, mode)
    starts = [shift_bucket(end, mode, i) for i in range(1-limit, 1)]
    rows = []
    for start in starts:
        agg = state["rollups"][mode].get(start, {})
        row = {"waktu": start, "samples": agg.get("samples", 0)}
        for key in MEASUREMENTS:
            count = agg.get("count", {}).get(key, 0)
            row[key] = agg["sum"][key] / count if count else None
        for key in COUNTERS:
            row[key] = (agg.get("delta", {}).get(key) if period_rain
                        else agg.get("last", {}).get(key))
        rows.append(row)
    frame = pd.DataFrame(rows)
    # Jam dinding WIB (tanpa konversi browser). Label sumbu menggunakan
    # kategori terurut, sehingga setiap periode mempunyai posisi sendiri.
    frame["waktu"] = pd.to_datetime(frame["waktu"])
    return frame


def show_history():
    with st.container(key="history-card"):
        monitoring_header(
            "📈 GRAFIK PENGAMATAN AWS LOKAL",
            "Grafik bergerak mengikuti waktu sekarang • WIB • data asli ESP32",
            "iot-header"
        )
        now = datetime.now(ZoneInfo(TZ)).replace(tzinfo=None)
        st.markdown("**Waktu sekarang: " + now.strftime("%d-%m-%Y | %H:%M:%S WIB") + "**")
        selected = st.radio("Mode grafik", list(MODES), horizontal=True, key="aws_time_mode")
        mode, limit, axis_format, window_label = MODES[selected]
        rain_mode = st.radio("Tampilan hujan dan tip", ["Per periode", "Kumulatif ESP32"],
                             horizontal=True, key="aws_rain_mode")
        period_rain = rain_mode == "Per periode"
        try:
            state = log_state()
            with state["lock"]:
                frame = chart_frame(state, now, mode, limit, period_rain)
                rows = list(state["history"])[-20:]
        except (OSError, ValueError) as e:
            st.warning("Riwayat tidak bisa dibuka: " + str(e))
            return

        st.caption(window_label + " • grafik diperbarui sekitar 1 detik • periode terakhir masih berjalan")
        axis_labels = frame["waktu"].dt.strftime(axis_format).tolist()
        tick_indices = sorted({round(i * (len(axis_labels) - 1) / 4) for i in range(5)})
        tick_labels = [axis_labels[i] for i in tick_indices]
        charts = [
            ("suhu", "Suhu Udara (°C)", "#d98733", False),
            ("kelembapan", "Kelembapan Udara (%)", "#3988bd", False),
            ("tekanan", "Tekanan Udara (hPa)", "#7353a6", False),
            ("angin", "Kecepatan Angin (m/s)", "#29945e", False),
            ("curah_hujan", "Curah Hujan " + ("per Periode" if period_rain else "Kumulatif") + " (mm)", "#3988bd", period_rain),
            ("total_tip", ("Tip per Periode" if period_rain else "Total Tip ESP32") + " (kali)", "#29945e", period_rain),
        ]
        cols = st.columns(2, gap="medium")
        for i, (key, label, color, bars) in enumerate(charts):
            with cols[i % 2]:
                st.markdown("**" + label + "**")
                source = frame[["waktu", key, "samples"]].copy()
                source["axis_wib"] = axis_labels
                source["label_wib"] = source["waktu"].dt.strftime("%d/%m/%Y %H:%M:%S")
                source["slot"] = range(len(source))
                # Kelompok baru setelah celah tanpa data. Jangan menarik
                # garis melintasi periode pengamatan yang hilang.
                source["segment"] = source[key].isna().cumsum()
                source = source.loc[source[key].notna(),
                                    ["axis_wib", "label_wib", "slot", "segment", key, "samples"]].copy()
                zero_based = key in ("angin", "curah_hujan", "total_tip")
                if zero_based and (source.empty or source[key].max() <= 0):
                    y_scale = alt.Scale(domain=[0, 1], nice=False)
                else:
                    y_scale = alt.Scale(zero=zero_based)
                y_axis = alt.Axis(format="~f", tickCount=4, tickMinStep=1) if key == "total_tip" else alt.Axis(format="~f", tickCount=5)
                base = alt.Chart(source).encode(
                    x=alt.X("axis_wib:O", title="Waktu (WIB)",
                            sort=axis_labels,
                            scale=alt.Scale(domain=axis_labels),
                            axis=alt.Axis(values=tick_labels, labelAngle=0,
                                          labelOverlap=False, labelLimit=100)),
                    y=alt.Y(key+":Q", title=None, scale=y_scale, axis=y_axis),
                    tooltip=[alt.Tooltip("label_wib:N", title="Periode mulai (WIB)"),
                             alt.Tooltip(key+":Q", title=label, format=".3f"),
                             alt.Tooltip("samples:Q", title="Jumlah sampel", format="d")]
                )
                if bars:
                    # Titik nol membuat periode kering tetap terlihat,
                    # tanpa mengisi periode yang tidak memiliki pengamatan.
                    graph = base.mark_bar(color=color, opacity=0.85) + base.transform_filter(alt.datum[key] == 0).mark_point(color=color, filled=True, size=28)
                else:
                    line = base.mark_line(color=color, strokeWidth=2).encode(
                        detail=alt.Detail("segment:N"), order=alt.Order("slot:Q"))
                    points = base.mark_point(color=color, filled=True, size=25)
                    graph = line + points
                    if mode == "second":
                        bridges = bridge_points(source)
                        if not bridges.empty:
                            dashed = (alt.Chart(bridges).mark_line(
                                color=color, strokeWidth=1.5, strokeDash=[4, 3], opacity=0.75
                            ).encode(
                                x=base.encoding.x, y=base.encoding.y,
                                detail=alt.Detail("bridge:N"), order=alt.Order("slot:Q")
                            ))
                            graph = dashed + line + points
                graph = (graph.properties(height=225)
                         .configure(background="#ffffff")
                         .configure_view(stroke=None, fill="#ffffff")
                         .configure_axis(labelColor="#52685a", titleColor="#193d2b",
                                         domainColor="#bccdc0", tickColor="#bccdc0",
                                         gridColor="#e4eee6", labelFontSize=10,
                                         titleFontSize=12, titlePadding=12))
                # Jangan gunakan tema gelap Streamlit pada grafik ini.
                st.altair_chart(graph, use_container_width=True, theme=None)
                if source.empty:
                    st.caption("Belum ada data valid pada jendela waktu ini.")
        st.caption(f"{int((frame['samples'] > 0).sum())}/{limit} periode memiliki data; "
                   f"{int(frame['samples'].sum())} sampel tercatat dalam jendela ini. "
                   "Suhu, RH, tekanan dan angin menggunakan rata-rata sampel valid per periode.")
        if mode == "second":
            st.caption("Garis putus-putus tipis menghubungkan dua sampel aktual jika hanya 1–2 detik tidak tercatat. "
                       "Jeda lebih panjang tetap kosong; tidak ada data buatan. Grafik batang hujan/tip tidak diisi otomatis.")
        if period_rain:
            st.caption("Hujan dan tip per periode dihitung dari kenaikan penghitung ESP32 "
                       "antar sampel berurutan (jeda maksimum 5 detik). Kenaikan ditempatkan pada "
                       "waktu penerimaan sampel terakhir. Jeda lebih lama dan penurunan karena reset "
                       "tidak dihitung; periode tanpa delta valid dibiarkan kosong. Nilai ini merupakan "
                       "akumulasi teramati, bukan total hujan lengkap jika pencatatan terputus.")
        else:
            st.caption("Grafik kumulatif menggunakan nilai terakhir tiap periode, bukan jumlah. "
                       "Penghitung ESP32 dapat kembali nol ketika program di-reset.")
        if rows:
            with st.expander("Lihat tabel pengamatan terakhir"):
                st.dataframe(pd.DataFrame(rows).iloc[::-1], hide_index=True, use_container_width=True)
        st.caption("File otomatis: data_pengamatan_aws.csv (folder dashboard). "
                   "Pencatatan berlangsung selama proses Streamlit aktif (meski tab ditutup) dan API dapat diakses. "
                   "Data lama tetap tersimpan setelah program ditutup.")
        if st.button("Siapkan / perbarui file CSV", key="aws_prepare_csv"):
            try:
                with state["lock"]:
                    st.session_state["aws_csv_snapshot"] = LOG_PATH.read_bytes()
                st.session_state["aws_csv_time"] = datetime.now(ZoneInfo(TZ)).strftime("%d-%m-%Y %H:%M:%S WIB")
            except OSError as e:
                st.warning("CSV belum tersedia: " + str(e))
        if "aws_csv_snapshot" in st.session_state:
            st.download_button("⬇️ Unduh data CSV (bisa dibuka di Excel)",
                               data=st.session_state["aws_csv_snapshot"],
                               file_name="data_pengamatan_aws.csv", mime="text/csv",
                               key="aws_download_csv")
            st.caption("Snapshot dibuat: " + st.session_state["aws_csv_time"])


# =====================================================
# 5. MENGAMBIL DATA BMKG
# =====================================================

@st.cache_data(ttl=900, show_spinner=False)
def get_bmkg():

    url = "https://api.bmkg.go.id/publik/prakiraan-cuaca"

    headers = {
        "User-Agent": (
            "Mozilla/5.0 "
            "(compatible; EnvironmentalMonitoringSystem/1.0)"
        ),
        "Accept": "application/json"
    }

    try:
        response = requests.get(
            url,
            params={"adm4": BMKG_CODE},
            headers=headers,
            timeout=20
        )

        if response.status_code == 403:
            return {
                "_error": "Akses ke API BMKG ditolak (403 Forbidden)."
            }, []

        response.raise_for_status()
        data = response.json()

        if not isinstance(data, dict):
            return {"_error": "Format data BMKG tidak sesuai."}, []

        forecasts = []

        def extract(obj):
            if isinstance(obj, dict):
                if "local_datetime" in obj and "t" in obj:
                    forecasts.append(obj)

                for value in obj.values():
                    extract(value)

            elif isinstance(obj, list):
                for item in obj:
                    extract(item)

        extract(data)

        forecasts.sort(
            key=lambda x: x.get("local_datetime", "")
        )

        if not forecasts:
            return {
                "_error": "Data prakiraan BMKG belum ditemukan."
            }, []

        return data, forecasts

    except requests.exceptions.Timeout:
        return {"_error": "Koneksi ke BMKG mengalami timeout."}, []

    except requests.exceptions.HTTPError:
        return {
            "_error": f"Server BMKG memberikan respons HTTP {response.status_code}."
        }, []

    except requests.exceptions.RequestException:
        return {
            "_error": "Tidak dapat terhubung ke server BMKG."
        }, []

    except ValueError:
        return {"_error": "Respons BMKG bukan JSON yang valid."}, []

    except Exception:
        return {
            "_error": "Terjadi kesalahan saat mengolah data BMKG."
        }, []


def nearest_forecast(forecasts):

    now = datetime.now(ZoneInfo(TZ))
    valid = []

    for item in forecasts:
        try:
            dt = datetime.fromisoformat(item["local_datetime"])

            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=ZoneInfo(TZ))

            valid.append((dt, item))

        except (ValueError, TypeError, KeyError):
            continue

    if not valid:
        return None

    future = [item for item in valid if item[0] >= now]

    if future:
        return min(future, key=lambda x: x[0])[1]

    return max(valid, key=lambda x: x[0])[1]


# =====================================================
# 6. MENGAMBIL DATA OPEN-METEO
# =====================================================

@st.cache_data(ttl=900, show_spinner=False)
def get_online_weather():

    url = "https://api.open-meteo.com/v1/forecast"

    params = {
        "latitude": LAT,
        "longitude": LON,
        "current": (
            "temperature_2m,"
            "relative_humidity_2m,"
            "precipitation,"
            "weather_code,"
            "wind_speed_10m,"
            "wind_direction_10m"
        ),
        "timezone": TZ,
        "wind_speed_unit": "kmh"
    }

    response = requests.get(
        url,
        params=params,
        timeout=20
    )

    response.raise_for_status()

    return response.json()


# =====================================================
# 7. DESKRIPSI CUACA
# =====================================================

def weather_description(code):

    descriptions = {
        0: "Cerah",
        1: "Cerah Berawan",
        2: "Berawan Sebagian",
        3: "Berawan",
        45: "Kabut",
        48: "Kabut Tebal",
        51: "Gerimis Ringan",
        53: "Gerimis Sedang",
        55: "Gerimis Lebat",
        61: "Hujan Ringan",
        63: "Hujan Sedang",
        65: "Hujan Lebat",
        80: "Hujan Lokal",
        81: "Hujan Lokal Sedang",
        82: "Hujan Lokal Lebat",
        95: "Badai Petir"
    }

    try:
        code = int(code)
    except (ValueError, TypeError):
        return "Kondisi Cuaca Tidak Diketahui"

    return descriptions.get(
        code,
        "Kondisi Cuaca Tidak Diketahui"
    )


# =====================================================
# 8. HEADER WEBSITE
# =====================================================

now = datetime.now(ZoneInfo(TZ))

st.markdown(f"""
<div class="hero">
    <h1>🌿 SISTEM PEMANTAUAN CUACA</h1>
    <p>Integrated IoT Sensor & Weather Information Dashboard</p>
    <p>📍 Sumbersari, Kecamatan Sumbersari, Jember, Jawa Timur</p>
    <p>🕒 Waktu aktual WIB tersedia pada grafik pengamatan</p>
</div>
""", unsafe_allow_html=True)


# =====================================================
# 9. TOMBOL REFRESH
# =====================================================

refresh_col1, refresh_col2 = st.columns([4, 1])

with refresh_col2:
    if st.button("🔄 REFRESH DATA", use_container_width=True):
        get_bmkg.clear()
        get_online_weather.clear()
        st.rerun()


# =====================================================
# 10. PENGAMBILAN DATA ONLINE
# =====================================================

# Mulai kolektor sebelum akses API cuaca online agar tidak ikut terhambat.
try:
    start_collector()
except (OSError, ValueError) as e:
    st.warning("Kolektor belum dapat dimulai: " + str(e))

online_enabled = st.toggle(
    "Aktifkan BMKG dan Open-Meteo (memerlukan internet)",
    value=False,
    help="Nonaktifkan saat laptop hanya tersambung ke WiFi AWS_ESP32."
)

if online_enabled:
    try:
        bmkg_data, bmkg_forecasts = get_bmkg()

        if bmkg_data and not bmkg_data.get("_error"):
            bmkg_current = nearest_forecast(bmkg_forecasts)
            bmkg_error = None
        else:
            bmkg_current = None
            bmkg_error = (
                bmkg_data.get("_error", "Data BMKG tidak tersedia.")
                if bmkg_data else "Data BMKG tidak tersedia."
            )

    except Exception:
        bmkg_current = None
        bmkg_error = "Terjadi kesalahan saat mengambil data BMKG."


    try:
        online_data = get_online_weather()
        online_current = online_data.get("current", {})
        online_error = None

    except Exception:
        online_data = None
        online_current = {}
        online_error = "Tidak dapat terhubung ke Open-Meteo."
else:
    bmkg_current = None
    bmkg_error = "Mode lokal: BMKG dinonaktifkan."
    online_data = None
    online_current = {}
    online_error = "Mode lokal: Open-Meteo dinonaktifkan."


# =====================================================
# 11–13. PERBANDINGAN TIGA SUMBER CUACA
# =====================================================

def text_safe(value):
    return escape(str(value if value is not None else "–"), quote=True)


def format_metric(value, digit=2):
    num = number_or_none(value)
    return "–" if num is None else f"{num:.{digit}f}"


def wind_ms(value):
    # Kedua API online pada konfigurasi lama menggunakan km/jam.
    num = number_or_none(value)
    return "–" if num is None else f"{num / 3.6:.3f}"


def forecast_card_time(value):
    # Tanggal lengkap tetap ditampilkan di status panel BMKG.
    if not value:
        return "–"
    try:
        dt = datetime.fromisoformat(str(value))
        if dt.tzinfo is not None:
            dt = dt.astimezone(ZoneInfo(TZ))
        return dt.strftime("%d/%m %H:%M")
    except (ValueError, TypeError):
        return str(value)


def source_panel(title, subtitle, header_class, accent, status, status_type,
                 stamp, rows, note):
    # HTML di-escape karena data cuaca berasal dari API eksternal.
    items = []
    for icon, name, value, unit, source in rows:
        val_class = " is-text" if not unit else ""
        items.append(
            f'<div class="aws-metric"><div class="aws-metric-icon">{text_safe(icon)}</div>'
            f'<div><div class="aws-metric-name">{text_safe(name)}</div>'
            f'<div class="aws-metric-value{val_class}">{text_safe(value)} '
            f'<span>{text_safe(unit)}</span></div>'
            f'<div class="aws-metric-source">{text_safe(source)}</div></div></div>'
        )
    st.markdown(
        f'<div class="aws-source-header {header_class}"><h3>{text_safe(title)}</h3>'
        f'<p>{text_safe(subtitle)}</p></div>'
        f'<div class="aws-source-status"><div class="status-badge {status_type}">'
        f'● {text_safe(status)}</div><small>{text_safe(stamp)}</small></div>'
        f'<div class="aws-source-metrics" style="--source-accent:{accent}">'
        + ''.join(items) + '</div>'
        + f'<div class="aws-source-note">{text_safe(note)}</div>',
        unsafe_allow_html=True
    )


@st.fragment(run_every="1s")
def local_iot():
    with st.container(key="iot-card"):
        data = {}
        status = "MENUNGGU DATA ESP32"
        status_type = "status-simulated"
        stamp = "Kolektor sedang mengambil sampel pertama."
        log_error = None
        try:
            state, _, _ = start_collector()
            with state["lock"]:
                latest, received, error, log_error = state["live"]
            if latest is None:
                if error is not None:
                    status = "ESP32 BELUM TERHUBUNG"
                    status_type = "status-error"
                    stamp = "Periksa WiFi AWS_ESP32 dan main_web.py."
            elif (datetime.now(ZoneInfo(TZ)) - received).total_seconds() > 3:
                status = "DATA ESP32 TERLAMBAT"
                status_type = "status-error"
                stamp = "Sampel terakhir lebih dari 3 detik."
            else:
                data = latest
                stamp = "Diterima: " + received.strftime("%H:%M:%S WIB")
                if any(data.get(k) is None for k in ("suhu", "kelembapan", "tekanan")):
                    status = "BME280 BELUM TERBACA"
                    status_type = "status-error"
                else:
                    status = "ESP32 TERHUBUNG – DATA AKTUAL"
                    status_type = "status-success"
        except (OSError, ValueError) as e:
            status = "KOLEKTOR BELUM AKTIF"
            status_type = "status-error"
            stamp = str(e)

        source_panel(
            "🌱 AWS LOKAL", "Sensor langsung • ESP32", "iot-header", "#29945e",
            status, status_type, stamp,
            [
                ("🌡️", "Suhu Udara", format_metric(data.get("suhu")), "°C", "BME280"),
                ("💧", "Kelembapan Udara", format_metric(data.get("kelembapan")), "%", "BME280"),
                ("🧭", "Tekanan Udara", format_metric(data.get("tekanan")), "hPa", "BME280"),
                ("🌧️", "Curah Hujan Kumulatif", format_metric(data.get("curah_hujan")), "mm", "Tipping Bucket"),
                ("🌬️", "Kecepatan Angin", format_metric(data.get("angin"), 3), "m/s", "Anemometer"),
                ("🔢", "Total Tip", format_metric(data.get("total_tip"), 0), "kali", "Tipping Bucket"),
            ],
            "Target pembaruan 1 detik. Curah hujan sejak ESP32 dinyalakan; konstanta hujan dan angin perlu divalidasi."
        )
        if log_error:
            st.warning("Sensor terbaca, tetapi CSV gagal disimpan: " + log_error)


def bmkg_panel():
    with st.container(key="bmkg-card"):
        b = bmkg_current or {}
        if bmkg_current:
            status, kind = "DATA BMKG DIMUAT", "status-success"
            stamp = "Prakiraan: " + str(b.get("local_datetime", "–")) + " WIB"
        elif not online_enabled:
            status, kind = "MODE OFFLINE", "status-simulated"
            stamp = "Aktifkan sumber online jika ada internet."
        else:
            status, kind = "DATA TIDAK TERSEDIA", "status-error"
            stamp = bmkg_error or "Periksa koneksi internet."
        source_panel(
            "🌦️ BMKG", "Prakiraan cuaca • Sumbersari", "bmkg-header", "#2879ad",
            status, kind, stamp,
            [
                ("🌡️", "Suhu Udara", format_metric(b.get("t")), "°C", "BMKG"),
                ("💧", "Kelembapan Udara", format_metric(b.get("hu")), "%", "BMKG"),
                ("🌤️", "Kondisi Cuaca", display_value(b.get("weather_desc"), "–"), "", "BMKG"),
                ("🧭", "Arah Angin", display_value(b.get("wd"), "–"), "", "BMKG"),
                ("🌬️", "Kecepatan Angin", wind_ms(b.get("ws")), "m/s", "BMKG"),
                ("🕒", "Waktu Prakiraan", forecast_card_time(b.get("local_datetime")), "", "BMKG"),
            ],
            "Data prakiraan, bukan pengukuran sensor lokal. Tidak tersedia tanpa internet."
        )


def openmeteo_panel():
    with st.container(key="openmeteo-card"):
        o = online_current or {}
        if online_data and o:
            status, kind = "DATA OPEN-METEO DIMUAT", "status-success"
            stamp = "Waktu data: " + str(o.get("time", "–")) + " WIB"
        elif not online_enabled:
            status, kind = "MODE OFFLINE", "status-simulated"
            stamp = "Aktifkan sumber online jika ada internet."
        else:
            status, kind = "DATA TIDAK TERSEDIA", "status-error"
            stamp = online_error or "Periksa koneksi internet."
        source_panel(
            "📱 APLIKASI CUACA PERANGKAT ELEKTRONIK", "Open-Meteo • Sumbersari", "openmeteo-header", "#7353a6",
            status, kind, stamp,
            [
                ("🌡️", "Suhu Udara", format_metric(o.get("temperature_2m")), "°C", "Open-Meteo"),
                ("💧", "Kelembapan Udara", format_metric(o.get("relative_humidity_2m")), "%", "Open-Meteo"),
                ("🌤️", "Kondisi Cuaca", weather_description(o["weather_code"]) if o.get("weather_code") is not None else "–", "", "Open-Meteo"),
                ("🌧️", "Curah Hujan", format_metric(o.get("precipitation")), "mm", "Open-Meteo"),
                ("🌬️", "Kecepatan Angin", wind_ms(o.get("wind_speed_10m")), "m/s", "Open-Meteo"),
                ("🧭", "Arah Angin", format_metric(o.get("wind_direction_10m"), 0), "°", "Open-Meteo"),
            ],
            "Informasi cuaca berbasis model. Curah hujan mengikuti interval data API, bukan kumulatif sensor lokal."
        )


# Tiga panel berdampingan di desktop. Semua tetap terlihat saat offline.
with st.container(key="weather-comparison"):
    st.markdown("### Perbandingan Sumber Data Cuaca")
    aws_col, bmkg_col, meteo_col = st.columns(3, gap="medium")
    with aws_col:
        local_iot()
    with bmkg_col:
        bmkg_panel()
    with meteo_col:
        openmeteo_panel()

# Grafik dipisahkan dari fragment panel lokal dan mengambil lebar penuh.
@st.fragment(run_every="1s")
def history_fragment():
    show_history()

history_fragment()


# =====================================================
# 14. SYSTEM INFORMATION
# =====================================================

with st.container(border=True):

    st.markdown("""
    <div class="system-information-header">
        <h3>⚙️ SISTEM INFORMASI</h3>
        <p>
            Informasi sumber data, perangkat, dan sistem
            pemantauan lingkungan
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("")

    col1, col2, col3 = st.columns(3, gap="medium")

    with col1:
        st.markdown("### 🌱 LOCAL IoT SYSTEM")
        st.caption("LOCAL SENSOR")

        st.markdown("""
        - **ESP32** — Mikrokontroler
        - **BME280** — Suhu, kelembapan, dan tekanan udara
        - **Tipping Bucket** — Curah hujan
        - **Anemometer** — Kecepatan angin
        """)

    with col2:
        st.markdown("### 🌦️ BMKG WEATHER SYSTEM")
        st.caption("WEATHER API")

        st.markdown("""
        - **Sumber:** API resmi BMKG
        - **Kode wilayah:** 35.09.21.1002
        - **Jenis data:** Prakiraan cuaca
        - **Lokasi:** Sumbersari, Jember
        - **Cache aplikasi:** 15 menit
        """)

    with col3:
        st.markdown("### 📱 OPEN-METEO SYSTEM")
        st.caption("ONLINE WEATHER")

        st.markdown("""
        - **Sumber:** Open-Meteo API
        - **Jenis data:** Cuaca berbasis model
        - **Lokasi:** Sumbersari, Jember
        - **Latitude:** -8.1708
        - **Longitude:** 113.7156
        - **Cache aplikasi:** 15 menit
        """)

# =====================================================
# 16. FOOTER
# =====================================================

st.markdown("""
<div class="footer">
    🌿 <b>SISTEM PEMANTAUAN CUACA</b>
    <br>
    TEP_C Universitas Jember
    <br>
    Sumbersari - Jember, Jawa Timur
    <br>
    Integrated Local IoT, BMKG & Open-Meteo
</div>
""", unsafe_allow_html=True)
