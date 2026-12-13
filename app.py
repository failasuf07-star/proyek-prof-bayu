
import streamlit as st
import requests
import base64
from html import escape
from pathlib import Path
from datetime import datetime, timedelta, timezone
import pandas as pd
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
TZ = "Asia/Jakarta"


# =====================================================
# 2. CSS DAN DESAIN WEBSITE
# =====================================================

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Plus+Jakarta+Sans:wght@500;600;700;800&display=swap');

/* GLOBAL */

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

.st-key-etp-card,
.st-key-iot-card,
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

    .st-key-etp-card,
.st-key-iot-card,
    .st-key-bmkg-card,
    .st-key-openmeteo-card {
        padding: 13px !important;
        border-radius: 17px !important;
    }
}


/* ETp: tema terang yang konsisten dengan kartu IoT */
.st-key-etp-card .etp-meta { color:#496759; font-size:13px; margin:4px 0 18px; }
.st-key-etp-card [data-testid="stExpander"] details,
.st-key-etp-card [data-testid="stExpander"] summary,
.st-key-etp-card [data-testid="stExpanderDetails"] { background:#ffffff !important; color:#234b33 !important; }
.st-key-etp-card [data-testid="stExpander"] summary { background:#edf6ef !important; padding:12px 16px !important; }
.st-key-etp-card [data-testid="stExpander"] summary * { color:#234b33 !important; }
.st-key-etp-card [data-testid="stExpander"] { border:1px solid #dfeae2 !important; }
.st-key-etp-card .weather-card { min-height:145px !important; }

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
# 4. DATA SENSOR IoT LOKAL - THINGSPEAK
# =====================================================

@st.cache_data(ttl=20, show_spinner=False)
def get_thingspeak():

    try:
        channel_id = st.secrets["THINGSPEAK_CHANNEL_ID"]
        read_api_key = st.secrets["THINGSPEAK_READ_API_KEY"]

        url = (
            f"https://api.thingspeak.com/channels/"
            f"{channel_id}/feeds/last.json"
        )

        response = requests.get(
            url,
            params={"api_key": read_api_key},
            timeout=10
        )

        response.raise_for_status()

        data = response.json()

        if not isinstance(data, dict) or not data.get("created_at"):
            return {}, None, "Data sensor belum tersedia."

        waktu_data = datetime.fromisoformat(
            data["created_at"].replace("Z", "+00:00")
        ).astimezone(ZoneInfo(TZ))

        return data, waktu_data, None

    except Exception:
        return {}, None, "Koneksi ThingSpeak belum berhasil."


def format_sensor(value, decimals=2):

    try:
        return f"{float(value):.{decimals}f}"

    except (ValueError, TypeError):
        return "-"


def get_sensor_values(data):

    return {
        "Kecepatan Angin": {
            "icon": "🌬️",
            "value": format_sensor(data.get("field5"), 3),
            "unit": "m/s",
            "device": "Anemometer"
        },
        "Suhu Udara": {
            "icon": "🌡️",
            "value": format_sensor(data.get("field1")),
            "unit": "°C",
            "device": "BME280"
        },
        "Kelembapan Udara": {
            "icon": "💧",
            "value": format_sensor(data.get("field2")),
            "unit": "%",
            "device": "BME280"
        },
        "Tekanan Udara": {
            "icon": "🧭",
            "value": format_sensor(data.get("field3")),
            "unit": "hPa",
            "device": "BME280"
        },
        "Curah Hujan": {
            "icon": "🌧️",
            "value": format_sensor(data.get("field4")),
            "unit": "mm",
            "device": "Ombrometer (Tipping Bucket)"
        },
        "Total Tip Ombro": {
            "icon": "💦",
            "value": format_sensor(data.get("field6"), 0),
            "unit": "kali",
            "device": "Ombrometer (Tipping Bucket)"
        },
        "Intensitas Cahaya": {"icon": "☀️", "value": format_sensor(data.get("field8"), 1), "unit": "%", "device": "LDR (cahaya relatif, bukan lux)"},
        "Kelembapan Tanah": {"icon": "🌱", "value": format_sensor(data.get("field7"), 1), "unit": "ADC", "device": "Soil moisture (belum dikalibrasi)"}
    }


# =====================================================
# 7. EVAPOTRANSPIRASI POTENSIAL - ROMANENKO
# =====================================================
# Samsuar, Mubarak & Lestari (2022), Jurnal Agritechno 15(2), 144.
# Kebijakan kualitas data aplikasi: satu jam valid jika >= 90 sampel
# berpasangan (50% dari 180 sampel/jam pada interval 20 detik).
# Hari lengkap jika seluruh 24 jam valid. Hari berjalan bersifat sementara.
ETP_MIN_SAMPLES_HOUR = 90


def romanenko(t_mean, rh_mean):
    return 0.00018 * (25 + t_mean) ** 2 * (100 - rh_mean)


def summarize_etp(feeds, day):
    tz = ZoneInfo(TZ)
    hours = {}
    seen = set()
    for row in feeds:
        try:
            stamp = datetime.fromisoformat(row['created_at'].replace('Z', '+00:00')).astimezone(tz)
            t = float(row['field1'])
            rh = float(row['field2'])
            if stamp.date() != day or not (-40 <= t <= 85 and 0 <= rh <= 100):
                continue
            if stamp in seen:
                continue
            seen.add(stamp)
            hours.setdefault(stamp.hour, []).append((t, rh))
        except (KeyError, TypeError, ValueError, AttributeError):
            continue
    valid = [values for values in hours.values() if len(values) >= ETP_MIN_SAMPLES_HOUR]
    if not valid:
        return dict(t=None, rh=None, etp=None, hours=0, samples=len(seen))
    # Bobot sama untuk setiap jam agar frekuensi kirim tidak membiaskan rata-rata.
    t = sum(sum(x[0] for x in v) / len(v) for v in valid) / len(valid)
    rh = sum(sum(x[1] for x in v) / len(v) for v in valid) / len(valid)
    return dict(t=t, rh=rh, etp=romanenko(t, rh), hours=len(valid), samples=len(seen))


@st.cache_data(ttl=300, show_spinner=False)
def get_etp_day(day_iso):
    try:
        tz = ZoneInfo(TZ)
        day = datetime.fromisoformat(day_iso).date()
        start = datetime.combine(day, datetime.min.time(), tzinfo=tz)
        end = min(start + timedelta(days=1), datetime.now(tz))
        url = f"https://api.thingspeak.com/channels/{st.secrets['THINGSPEAK_CHANNEL_ID']}/feeds.json"
        params = {'api_key': st.secrets['THINGSPEAK_READ_API_KEY'], 'results': 8000,
                  'start': start.astimezone(timezone.utc).strftime('%Y-%m-%d %H:%M:%S'),
                  'end': end.astimezone(timezone.utc).strftime('%Y-%m-%d %H:%M:%S')}
        response = requests.get(url, params=params, timeout=30)
        response.raise_for_status()
        feeds = response.json()['feeds']
        if not isinstance(feeds, list) or len(feeds) >= 8000:
            return None, 'Riwayat tidak lengkap atau mencapai batas API.'
        return summarize_etp(feeds, day), None
    except requests.Timeout:
        return None, 'Riwayat ThingSpeak: waktu tunggu habis.'
    except requests.HTTPError as exc:
        return None, f'Riwayat ThingSpeak: HTTP {exc.response.status_code}.' if exc.response is not None else 'Riwayat ThingSpeak: HTTP gagal.'
    except requests.RequestException:
        return None, 'Riwayat ThingSpeak: koneksi jaringan gagal.'
    except Exception:
        return None, 'Riwayat ThingSpeak: konfigurasi atau format data tidak valid.'


@st.fragment(run_every='20s')
def show_evapotranspirasi():
    today = datetime.now(ZoneInfo(TZ)).date()
    with st.container(key='etp-card'):
        monitoring_header('🌿 ANALISIS EVAPOTRANSPIRASI',
                          'Metode Romanenko • Data suhu dan kelembapan AWS lokal', 'iot-header')
        result, error = get_etp_day(today.isoformat())
        r = result or dict(t=None, rh=None, etp=None, hours=0, samples=0)
        label = 'Estimasi sementara hari ini'
        note = f"{today:%d-%m-%Y} WIB | {r['hours']}/24 jam valid | {r['samples']} sampel berpasangan."
        if r['etp'] is None:
            # Fallback transparan: pembacaan terakhir hanya ilustrasi laju harian,
            # bukan hasil rata-rata harian dan tidak masuk grafik riwayat.
            data, stamp, latest_error = get_thingspeak()
            try:
                t, rh = float(data['field1']), float(data['field2'])
                if not stamp or stamp.date() != today or not (-40 <= t <= 85 and 0 <= rh <= 100):
                    raise ValueError('invalid reading')
                r = dict(r, t=t, rh=rh, etp=romanenko(t, rh))
                label = 'Estimasi dari data terakhir'
                note += f" Menggunakan sampel {stamp:%H:%M:%S} WIB; bukan rata-rata harian."
            except (KeyError, ValueError, TypeError):
                label = 'Data ETp belum cukup'
        st.markdown(f'<div class="etp-meta">{label} · {note}</div>', unsafe_allow_html=True)
        cols = st.columns(2, gap='medium')
        cards = [
            ('💧', 'Evapotranspirasi Potensial', r['etp'], 'mm/hari'),
            ('🌱', 'Kehilangan Air Potensial', r['etp'], 'L/m²/hari'),
            ('🌡️', 'Suhu Udara (input ETp)', r['t'], '°C'),
            ('💨', 'Kelembapan Udara (input ETp)', r['rh'], '%'),
        ]
        for i, (icon, title, value, unit) in enumerate(cards):
            with cols[i % 2]:
                weather_card(icon, title, format_sensor(value), unit, '#29945e', 'AWS / Romanenko')
        message = error or ('Data hari berjalan belum mewakili satu hari penuh.' if r['hours'] < 24 else 'Seluruh 24 jam memenuhi kriteria aplikasi; hari berjalan masih sementara.')
        st.markdown(f'<div class="notice-box"><b>Informasi:</b> {message} ETp bukan kebutuhan irigasi aktual.</div>', unsafe_allow_html=True)
        with st.expander('📈 Riwayat ETp · 7 hari terakhir', expanded=False):
            if st.checkbox('Muat riwayat harian', key='etp_history'):
                rows = []
                for offset in range(7, 0, -1):
                    day = today - timedelta(days=offset)
                    hist, err = get_etp_day(day.isoformat())
                    rows.append({'Tanggal': day.isoformat(), 'ETp (mm/hari)': hist['etp'] if hist and hist['hours'] == 24 else None,
                                 'Jam valid': hist['hours'] if hist else None,
                                 'Status': err or ('Lengkap' if hist and hist['hours'] == 24 else 'Data tidak lengkap')})
                frame = pd.DataFrame(rows)
                if frame['ETp (mm/hari)'].notna().any():
                    st.bar_chart(frame.set_index('Tanggal')['ETp (mm/hari)'])
                else:
                    st.markdown('Belum ada hari dengan 24 jam valid.')
                st.dataframe(frame, hide_index=True, use_container_width=True)
        with st.expander('📚 Rumus dan referensi', expanded=False):
            st.latex(r'ET_p=0.00018(25+T_{mean})^2(100-RH)')
            st.markdown('Tmean: suhu rata-rata (°C). RH: kelembapan relatif rata-rata (%). '
                        'Satu mm setara 1 L/m². Kriteria aplikasi: minimal 90 sampel berpasangan per jam; '
                        'rata-rata antarjam berbobot sama dan 24 jam valid untuk riwayat harian.')
            st.markdown('Samsuar, Mubarak & Lestari (2022), Jurnal Agritechno 15(2), 141–148, hlm. 144. '
                        '[DOI: 10.20956/at.vi.935](https://doi.org/10.20956/at.vi.935).')


# =====================================================
# PRAKIRAAN CUACA BMKG (bukan observasi AWS)
# =====================================================
BMKG_CODE = "35.09.21.1002"
BMKG_URL = f"https://www.bmkg.go.id/publik/cuaca/{BMKG_CODE}"


def select_bmkg_forecast(payload, now):
    slots = []
    for group in payload["data"][0]["cuaca"]:
        for item in group:
            try:
                stamp = datetime.fromisoformat(item["utc_datetime"].replace("Z", "+00:00"))
                if stamp.tzinfo is None:
                    stamp = stamp.replace(tzinfo=timezone.utc)
                slots.append((stamp, item))
            except (ValueError, TypeError, KeyError, AttributeError):
                continue
    if not slots:
        raise ValueError("No forecast")
    stamp, item = min(slots, key=lambda pair: abs((pair[0] - now).total_seconds()))
    if abs((stamp - now).total_seconds()) > 3 * 3600:
        raise ValueError("No nearby forecast")
    return item, stamp.astimezone(ZoneInfo(TZ))


@st.cache_data(ttl=600, show_spinner=False)
def get_bmkg():
    try:
        response = requests.get(BMKG_URL, timeout=10, headers={"Accept": "application/json"})
        response.raise_for_status()
        return select_bmkg_forecast(response.json(), datetime.now(timezone.utc)) + (None,)
    except requests.RequestException:
        return {}, None, "Koneksi API BMKG belum berhasil."
    except (ValueError, TypeError, KeyError, IndexError, AttributeError):
        return {}, None, "Prakiraan BMKG untuk waktu terdekat belum tersedia."


def bmkg_text(value):
    return escape(str(value)) if value is not None and value != "" else "-"


def bmkg_wind(value):
    try:
        return format_sensor(float(value) / 3.6, 2)
    except (ValueError, TypeError):
        return "-"


@st.fragment(run_every="60s")
def show_bmkg():
    data, stamp, error = get_bmkg()
    with st.container(key="bmkg-card"):
        monitoring_header("🌦️ PRAKIRAAN CUACA BMKG",
                          "Sumbersari, Jember • Prakiraan waktu terdekat, bukan pengamatan sensor", "bmkg-header")
        if stamp:
            st.markdown(f'<div class="etp-meta">Waktu prakiraan: {stamp:%d-%m-%Y | %H:%M} WIB</div>', unsafe_allow_html=True)
        cards = [
            ("🌡️", "Suhu Udara", format_sensor(data.get("t"), 1), "°C"),
            ("💧", "Kelembapan Udara", format_sensor(data.get("hu"), 0), "%"),
            ("🌬️", "Kecepatan Angin", bmkg_wind(data.get("ws")), "m/s"),
            ("🧭", "Arah Datang Angin", bmkg_text(data.get("wd")), ""),
            ("☁️", "Tutupan Awan", format_sensor(data.get("tcc"), 0), "%"),
            ("👁️", "Jarak Pandang", bmkg_text(data.get("vs_text")), ""),
        ]
        cols = st.columns(3, gap="medium")
        for i, (icon, name, value, unit) in enumerate(cards):
            with cols[i % 3]:
                weather_card(icon, name, value, unit, "#3988bd", "BMKG")
        msg = error or ("Kondisi cuaca: " + bmkg_text(data.get("weather_desc")))
        st.markdown(f'<div class="notice-box"><b>Informasi:</b> {msg} Data ini merupakan prakiraan, bukan pengukuran AWS.</div>', unsafe_allow_html=True)
        st.markdown("Sumber: [BMKG – Badan Meteorologi, Klimatologi, dan Geofisika](https://www.bmkg.go.id/cuaca/prakiraan-cuaca/35.09.21.1002).")
        st.caption("Prakiraan diperiksa setiap 10 menit melalui cache aplikasi; waktu produksi mengikuti BMKG. Angin dikonversi dari km/jam ke m/s.")


# =====================================================
# 8. HEADER WEBSITE
# =====================================================

now = datetime.now(ZoneInfo(TZ))

st.markdown(f"""
<div class="hero">
    <h1>🌿 SISTEM PEMANTAUAN CUACA</h1>
    <p>Integrated IoT Sensor & Plant Monitoring Dashboard</p>
    <p>📍 Sumbersari, Kecamatan Sumbersari, Jember, Jawa Timur</p>
    <p>🕒 {now.strftime("%d %B %Y | %H:%M:%S WIB")}</p>
</div>
""", unsafe_allow_html=True)


# =====================================================
# 9. TOMBOL REFRESH
# =====================================================

refresh_col1, refresh_col2 = st.columns([4, 1])

with refresh_col2:
    if st.button("🔄 REFRESH DATA", use_container_width=True):

        get_thingspeak.clear()
        get_etp_day.clear()
        get_bmkg.clear()

        st.rerun()


# =====================================================
# 11. LOCAL IoT MONITORING - REAL TIME
# =====================================================

@st.fragment(run_every="20s")
def show_local_iot():

    thingspeak_data, waktu_data, error = get_thingspeak()

    sensor = get_sensor_values(thingspeak_data)

    with st.container(key="iot-card"):

        monitoring_header(
            "🌱 IoT LOKAL",
            "Pemantauan kondisi cuaca melalui perangkat AWS ESP32 dan ThingSpeak",
            "iot-header"
        )

        if thingspeak_data and waktu_data:

            waktu_sekarang = datetime.now(ZoneInfo(TZ))

            selisih = (
                waktu_sekarang - waktu_data
            ).total_seconds()

            if selisih <= 60:

                show_status(
                    "ESP32 ONLINE - DATA AKTUAL",
                    "status-success"
                )

            else:

                show_status(
                    "ESP32 OFFLINE - DATA TERAKHIR",
                    "status-error"
                )

            st.caption(
                "Pembaruan data terakhir: "
                + waktu_data.strftime(
                    "%d-%m-%Y | %H:%M:%S WIB"
                )
            )

        else:

            show_status(
                "ESP32 BELUM TERHUBUNG",
                "status-error"
            )

        cols = st.columns(3, gap="medium")

        for i, (name, data) in enumerate(sensor.items()):

            with cols[i % 3]:

                sensor_card(
                    data["icon"],
                    name,
                    data["value"],
                    data["unit"],
                    data["device"]
                )

        if error:

            st.markdown(f"""
            <div class="notice-box">
                ⚠️ <b>Informasi:</b> {error}
            </div>
            """, unsafe_allow_html=True)

        else:

            st.markdown("""
            <div class="notice-box">
                ℹ️ <b>Informasi:</b> Data berasal dari
                pengukuran sensor AWS ESP32 melalui
                ThingSpeak Cloud. Dashboard diperbarui
                secara otomatis setiap 20 detik.
            </div>
            """, unsafe_allow_html=True)


show_local_iot()
show_evapotranspirasi()
show_bmkg()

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
        - **Ombrometer (Tipping Bucket)** — Curah hujan dan total tip
        - **Anemometer** — Kecepatan angin
        """)

    with col2:
        st.markdown("### 🌱 PLANT MONITORING")
        st.markdown("- Sensor cahaya LDR — Field 8 (persen relatif, bukan lux)\n- Sensor kelembapan tanah — Field 7 (ADC mentah)")
    with col3:
        st.markdown("### ☁️ SISTEM IoT")
        st.markdown("- Sumber data: ThingSpeak dan prakiraan BMKG\n- Pembaruan otomatis AWS: 20 detik\n- Platform: Streamlit")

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
    Integrated Local IoT & Plant Monitoring
</div>
""", unsafe_allow_html=True)
