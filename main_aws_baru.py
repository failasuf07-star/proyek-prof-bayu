print("DEBUG 1: PROGRAM AWS DIMULAI")
from machine import Pin, I2C, ADC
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

from config import SSID, PASSWORD, CHANNEL_ID, WRITE_API_KEY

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

# Kalibrasi LDR
ADC_GELAP = 4095.0
ADC_TERANG = 2370.3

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

# Soil Moisture Analog
soil = ADC(Pin(34))
soil.atten(ADC.ATTN_11DB)
soil.width(ADC.WIDTH_12BIT)

# Soil Moisture Digital
soil_digital = Pin(32, Pin.IN)

# Sensor LDR
ldr = ADC(Pin(35))
ldr.atten(ADC.ATTN_11DB)
ldr.width(ADC.WIDTH_12BIT)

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
# 4. KONEKSI WIFI
# ==========================================

ap = network.WLAN(network.AP_IF)
ap.active(False)

wifi = network.WLAN(network.STA_IF)
wifi.active(True)


def koneksi_wifi():

    if wifi.isconnected():
        return True

    if not SSID:
        print("SSID belum diisi")
        return False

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
# 5. PEMBACAAN BME280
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
# 6. PEMBACAAN SOIL MOISTURE
# ==========================================

def baca_soil():

    try:

        total = 0

        for i in range(10):

            total += soil.read()
            time.sleep_ms(10)

        adc_soil = total / 10

        digital = soil_digital.value()

        return round(adc_soil, 1), digital

    except Exception as e:

        print("Soil Moisture Error:", e)

        return None, None


# ==========================================
# 7. PEMBACAAN SENSOR LDR
# ==========================================

def baca_ldr():

    try:

        total = 0

        for i in range(10):

            total += ldr.read()
            time.sleep_ms(10)

        adc_ldr = total / 10

        cahaya = (
            (ADC_GELAP - adc_ldr) /
            (ADC_GELAP - ADC_TERANG)
        ) * 100

        cahaya = max(0, min(100, cahaya))

        if cahaya < 25:

            status = "GELAP"

        elif cahaya < 50:

            status = "REDUP"

        elif cahaya < 75:

            status = "TERANG"

        else:

            status = "SANGAT TERANG"

        return (
            round(adc_ldr, 1),
            round(cahaya, 1),
            status
        )

    except Exception as e:

        print("LDR Error:", e)

        return None, None, "ERROR"


# ==========================================
# 8. PENGIRIMAN DATA THINGSPEAK
# ==========================================

def kirim_thingspeak(data):

    if (
        not WRITE_API_KEY
        or WRITE_API_KEY == "MASUKKAN_WRITE_API_KEY"
    ):

        print("Write API Key belum diisi")
        return False

    if not koneksi_wifi():

        return False

    fields = (

        data["suhu"],          # Field 1
        data["kelembapan"],    # Field 2
        data["tekanan"],       # Field 3
        data["curah_hujan"],   # Field 4
        data["angin"],         # Field 5
        data["total_tip"],     # Field 6
        data["soil_adc"],      # Field 7
        data["cahaya"]         # Field 8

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
# 9. INFORMASI SISTEM
# ==========================================

print("================================")
print("   AUTOMATIC WEATHER STATION")
print("     ESP32 + THINGSPEAK")
print("================================")

print("BME280        : GPIO21 dan GPIO22")
print("Anemometer    : GPIO27")
print("Ombrometer    : GPIO14")
print("Soil Analog   : GPIO34")
print("Soil Digital  : GPIO32")
print("Sensor LDR    : GPIO35")

print("Channel ID    :", CHANNEL_ID)
print("Interval kirim: 20 detik")
print("================================")

koneksi_wifi()

waktu_sensor = time.ticks_ms()
waktu_kirim = time.ticks_ms()

pulsa_awal = total_pulsa

data = None

# ==========================================
# 10. PROGRAM UTAMA
# ==========================================

while True:

    sekarang = time.ticks_ms()

    if time.ticks_diff(
        sekarang, waktu_sensor
    ) >= INTERVAL_SENSOR:

        durasi = time.ticks_diff(
            sekarang, waktu_sensor
        ) / 1000

        waktu_sensor = sekarang

        # ----------------------------------
        # ANEMOMETER
        # ----------------------------------

        pulsa_akhir = total_pulsa

        pulsa = pulsa_akhir - pulsa_awal

        pulsa_awal = pulsa_akhir

        rpm = (
            pulsa / durasi
        ) * 60 / HITUNGAN_PER_PUTARAN

        angin = (
            2 * math.pi *
            JARI_JARI * rpm / 60
        )

        # ----------------------------------
        # BME280
        # ----------------------------------

        suhu, kelembapan, tekanan = baca_bme()

        # ----------------------------------
        # OMBROMETER
        # ----------------------------------

        tip = total_tip

        curah_hujan = tip * MM_PER_TIP

        # ----------------------------------
        # SOIL MOISTURE
        # ----------------------------------

        adc_soil, digital_soil = baca_soil()

        # ----------------------------------
        # LDR
        # ----------------------------------

        adc_ldr, cahaya, status_cahaya = baca_ldr()

        # ----------------------------------
        # DATA SELURUH SENSOR
        # ----------------------------------

        data = {

            "angin": round(angin, 3),

            "suhu": suhu,

            "kelembapan": kelembapan,

            "tekanan": tekanan,

            "curah_hujan": round(curah_hujan, 2),

            "total_tip": tip,

            "soil_adc": adc_soil,

            "soil_digital": digital_soil,

            "ldr_adc": adc_ldr,

            "cahaya": cahaya,

            "status_cahaya": status_cahaya

        }

        # ----------------------------------
        # TAMPILAN SERIAL MONITOR
        # ----------------------------------

        print("================================")
        print("     DATA PENGAMATAN AWS")
        print("================================")

        print("Kecepatan Angin :", data["angin"], "m/s")
        print("RPM Anemometer  :", round(rpm, 2))

        print("Suhu Udara      :", suhu, "C")
        print("Kelembapan Udara:", kelembapan, "%")
        print("Tekanan Udara   :", tekanan, "hPa")

        print("Curah Hujan     :", data["curah_hujan"], "mm")
        print("Total Tip Ombro :", tip, "kali")

        print("--------------------------------")

        print("Soil ADC        :", adc_soil)
        print("Soil Digital    :", digital_soil)

        print("LDR ADC         :", adc_ldr)
        print("Cahaya Relatif  :", cahaya, "%")
        print("Status Cahaya   :", status_cahaya)

        print("--------------------------------")

        print("WiFi Terhubung  :", wifi.isconnected())

        print("================================")

    # --------------------------------------
    # PENGIRIMAN DATA SETIAP 20 DETIK
    # --------------------------------------

    if data is not None and time.ticks_diff(
        sekarang, waktu_kirim
    ) >= INTERVAL_KIRIM:

        print("Mengirim data ke ThingSpeak...")

        kirim_thingspeak(data)

        waktu_kirim = time.ticks_ms()

    time.sleep_ms(20)
