
from machine import Pin, I2C
import bme280_float
import network
import time
import math

try:
    import requests
except ImportError:
    import urequests as requests

# ==========================================
# 1. KONFIGURASI WIFI DAN THINGSPEAK
# ==========================================

SSID = "Family 5"
PASSWORD = "5limaanggota"

CHANNEL_ID = 3601639
WRITE_API_KEY = "LTQ7CMLPTNPA81QQ"

THINGSPEAK_URL = "https://api.thingspeak.com/update"

INTERVAL_SENSOR = 1000
INTERVAL_KIRIM = 20000

# ==========================================
# 2. KONFIGURASI SENSOR
# ==========================================

MM_PER_TIP = 0.70
HITUNGAN_PER_PUTARAN = 18
JARI_JARI = 0.09
DEBOUNCE = 100

# BME280
i2c = I2C(
    0,
    sda=Pin(21),
    scl=Pin(22),
    freq=100000
)

bme = bme280_float.BME280(
    i2c=i2c,
    address=0x76
)

# Anemometer
anemo = Pin(27, Pin.IN, Pin.PULL_UP)

# Ombrometer
ombro = Pin(14, Pin.IN, Pin.PULL_UP)

total_pulsa = 0
total_tip = 0

tip_terakhir = time.ticks_add(
    time.ticks_ms(), -DEBOUNCE
)

# ==========================================
# 3. INTERRUPT SENSOR
# ==========================================

def hitung_anemo(pin):
    global total_pulsa
    total_pulsa += 1


def hitung_ombro(pin):
    global total_tip, tip_terakhir

    sekarang = time.ticks_ms()

    if time.ticks_diff(
        sekarang, tip_terakhir
    ) >= DEBOUNCE:

        total_tip += 1
        tip_terakhir = sekarang


anemo.irq(
    trigger=Pin.IRQ_RISING | Pin.IRQ_FALLING,
    handler=hitung_anemo
)

ombro.irq(
    trigger=Pin.IRQ_FALLING,
    handler=hitung_ombro
)

# ==========================================
# 4. KONEKSI WIFI INTERNET
# ==========================================

ap = network.WLAN(network.AP_IF)
ap.active(False)

wifi = network.WLAN(network.STA_IF)
wifi.active(True)


def koneksi_wifi():

    if wifi.isconnected():
        return True

    print("Menghubungkan WiFi:", SSID)

    try:
        wifi.connect(SSID, PASSWORD)

        for i in range(30):

            if wifi.isconnected():
                print("WIFI BERHASIL TERHUBUNG")
                print("IP:", wifi.ifconfig()[0])
                return True

            time.sleep(1)

    except Exception as e:
        print("WiFi Error:", e)

    print("WiFi gagal terhubung")
    return False


# ==========================================
# 5. PEMBACAAN SENSOR BME280
# ==========================================

def baca_bme():

    try:
        t, p, h = bme.values

        suhu = float(t.replace("C", ""))
        tekanan = float(p.replace("hPa", ""))
        kelembapan = float(h.replace("%", ""))

        return suhu, kelembapan, tekanan

    except Exception as e:

        print("BME280 Error:", e)

        return None, None, None


# ==========================================
# 6. PENGIRIMAN DATA THINGSPEAK
# ==========================================

def kirim_thingspeak(data):

    if not koneksi_wifi():
        return False

    fields = (
        data["suhu"],
        data["kelembapan"],
        data["tekanan"],
        data["curah_hujan"],
        data["angin"],
        data["total_tip"]
    )

    body = "api_key=" + WRITE_API_KEY

    for i, nilai in enumerate(fields):

        if nilai is not None:

            body += "&field{}={}".format(
                i + 1, nilai
            )

    response = None

    try:

        response = requests.post(
            THINGSPEAK_URL,
            data=body,
            headers={
                "Content-Type":
                "application/x-www-form-urlencoded"
            },
            timeout=10
        )

        hasil = response.text.strip()

        if (
            response.status_code == 200
            and hasil.isdigit()
            and int(hasil) > 0
        ):

            print("================================")
            print("DATA THINGSPEAK BERHASIL DIKIRIM")
            print("Channel ID:", CHANNEL_ID)
            print("Entry ID  :", hasil)
            print("================================")

            return True

        else:

            print("DATA GAGAL DIKIRIM")
            print("HTTP Status:", response.status_code)
            print("Respons:", hasil)

            return False

    except Exception as e:

        print("ThingSpeak Error:", e)
        return False

    finally:

        if response is not None:
            response.close()


# ==========================================
# 7. INFORMASI SISTEM
# ==========================================

print("================================")
print("   AUTOMATIC WEATHER STATION")
print("     ESP32 + THINGSPEAK")
print("================================")
print("BME280     : GPIO 21 dan 22")
print("Anemometer : GPIO 27")
print("Ombrometer : GPIO 14")
print("Channel ID :", CHANNEL_ID)
print("Interval kirim : 20 detik")
print("================================")

koneksi_wifi()

waktu_sensor = time.ticks_ms()
waktu_kirim = time.ticks_ms()

pulsa_awal = total_pulsa

data = None

# ==========================================
# 8. PROGRAM UTAMA
# ==========================================

while True:

    sekarang = time.ticks_ms()

    # Pembacaan sensor sekitar setiap 1 detik

    if time.ticks_diff(
        sekarang, waktu_sensor
    ) >= INTERVAL_SENSOR:

        durasi = time.ticks_diff(
            sekarang, waktu_sensor
        ) / 1000

        waktu_sensor = sekarang

        # Anemometer

        pulsa_akhir = total_pulsa
        pulsa = pulsa_akhir - pulsa_awal
        pulsa_awal = pulsa_akhir

        rpm = (
            pulsa / durasi
        ) * 60 / HITUNGAN_PER_PUTARAN

        angin = (
            2 * math.pi * JARI_JARI * rpm / 60
        )

        # BME280

        suhu, kelembapan, tekanan = baca_bme()

        # Ombrometer

        tip = total_tip
        curah_hujan = tip * MM_PER_TIP

        # Data sensor

        data = {
            "angin": round(angin, 3),
            "suhu": suhu,
            "kelembapan": kelembapan,
            "tekanan": tekanan,
            "curah_hujan": round(curah_hujan, 2),
            "total_tip": tip
        }

        print("================================")
        print("DATA PENGAMATAN AWS")
        print("================================")
        print("Kecepatan Angin :", data["angin"], "m/s")
        print("Suhu Udara      :", suhu, "C")
        print("Kelembapan      :", kelembapan, "%")
        print("Tekanan Udara   :", tekanan, "hPa")
        print("Curah Hujan     :", data["curah_hujan"], "mm")
        print("Total Tip Ombro :", tip, "kali")

    # Pengiriman data setiap 20 detik

    if data is not None and time.ticks_diff(
        sekarang, waktu_kirim
    ) >= INTERVAL_KIRIM:

        print("Mengirim data ke ThingSpeak...")

        kirim_thingspeak(data)

        waktu_kirim = time.ticks_ms()

    time.sleep_ms(20)
