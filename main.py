
from machine import Pin, I2C
import bme280_float
import time
import math

# ==================================
# KONFIGURASI SISTEM
# ==================================

INTERVAL = 1000

# ==================================
# SENSOR BME280
# ==================================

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

# ==================================
# SENSOR ANEMOMETER
# ==================================

ANEMO_PIN = 27
JARI_JARI = 0.09
HITUNGAN_PER_PUTARAN = 18

anemo = Pin(
    ANEMO_PIN,
    Pin.IN,
    Pin.PULL_UP
)

total_pulsa = 0

def hitung_anemo(pin):
    global total_pulsa
    total_pulsa += 1

anemo.irq(
    trigger=Pin.IRQ_RISING | Pin.IRQ_FALLING,
    handler=hitung_anemo
)

# ==================================
# SENSOR OMBROMETER
# ==================================

OMBRO_PIN = 14
MM_PER_TIP = 0.70
DEBOUNCE = 100

ombro = Pin(
    OMBRO_PIN,
    Pin.IN,
    Pin.PULL_UP
)

total_tip = 0
tip_terakhir = time.ticks_add(
    time.ticks_ms(), -DEBOUNCE
)

def hitung_ombro(pin):
    global total_tip, tip_terakhir

    sekarang = time.ticks_ms()

    if time.ticks_diff(
        sekarang, tip_terakhir
    ) >= DEBOUNCE:

        total_tip += 1
        tip_terakhir = sekarang

ombro.irq(
    trigger=Pin.IRQ_FALLING,
    handler=hitung_ombro
)

# ==================================
# INFORMASI SISTEM
# ==================================

print("====================================")
print("     AUTOMATIC WEATHER STATION")
print("             ESP32 AWS")
print("====================================")
print("BME280      : P21 dan P22")
print("Anemometer  : P27")
print("Ombrometer  : P14")
print("Interval    : 1 detik")
print("====================================")

waktu_awal = time.ticks_ms()
pulsa_awal = total_pulsa
tip_awal = total_tip

# ==================================
# PROGRAM UTAMA
# ==================================

while True:

    while time.ticks_diff(
        time.ticks_ms(), waktu_awal
    ) < INTERVAL:
        time.sleep_ms(10)

    sekarang = time.ticks_ms()
    durasi = time.ticks_diff(
        sekarang, waktu_awal
    ) / 1000

    waktu_awal = sekarang

    # PEMBACAAN BME280

    suhu, tekanan, kelembapan = bme.values

    # PEMBACAAN ANEMOMETER

    pulsa_akhir = total_pulsa
    pulsa = pulsa_akhir - pulsa_awal
    pulsa_awal = pulsa_akhir

    frekuensi = pulsa / durasi

    rpm = (
        frekuensi * 60 /
        HITUNGAN_PER_PUTARAN
    )

    angin_ms = (
        2 * math.pi * JARI_JARI *
        rpm / 60
    )

    # PEMBACAAN OMBROMETER

    tip_akhir = total_tip
    tip_baru = tip_akhir - tip_awal
    tip_awal = tip_akhir

    hujan_interval = tip_baru * MM_PER_TIP
    curah_hujan = tip_akhir * MM_PER_TIP

    # TAMPILAN SERIAL

    print("====================================")
    print("     DATA PENGAMATAN CUACA")
    print("====================================")

    print("Suhu Udara      :", suhu)
    print("Kelembapan      :", kelembapan)
    print("Tekanan Udara   :", tekanan)

    print("------------------------------------")

    print("Kecepatan Angin : %.3f m/s" % angin_ms)
    print("RPM             : %.2f" % rpm)
    print("Jumlah Pulsa    :", pulsa)

    print("------------------------------------")

    print("Tip Baru        :", tip_baru)
    print("Total Tip       :", tip_akhir)
    print("Hujan Interval  : %.2f mm" % hujan_interval)
    print("Curah Hujan     : %.2f mm" % curah_hujan)

    print("====================================")
