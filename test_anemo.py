
from machine import Pin
import time
import math

# KONFIGURASI PIN
ANEMO_PIN = 27
anemo = Pin(ANEMO_PIN, Pin.IN, Pin.PULL_UP)

# KONFIGURASI SENSOR
INTERVAL = 1000
JARI_JARI = 0.09
HITUNGAN_PER_PUTARAN = 18

total_pulsa = 0

# INTERRUPT SENSOR
def hitung_pulsa(pin):
    global total_pulsa
    total_pulsa += 1

anemo.irq(
    trigger=Pin.IRQ_RISING | Pin.IRQ_FALLING,
    handler=hitung_pulsa
)

print("================================")
print("     TEST ANEMOMETER ESP32")
print("================================")
print("Pin Signal : GPIO 27")
print("VCC        : 5V")
print("Interval   : 1 detik")
print("Mode       : CHANGE")
print("================================")

waktu_awal = time.ticks_ms()
pulsa_awal = total_pulsa

while True:

    sampel_high = 0
    sampel_low = 0

    # Pengambilan data selama 1 detik
    while time.ticks_diff(
        time.ticks_ms(), waktu_awal
    ) < INTERVAL:

        if anemo.value() == 1:
            sampel_high += 1
        else:
            sampel_low += 1

        time.sleep_ms(1)

    sekarang = time.ticks_ms()
    pulsa_akhir = total_pulsa

    durasi = time.ticks_diff(
        sekarang, waktu_awal
    ) / 1000

    pulsa = pulsa_akhir - pulsa_awal

    waktu_awal = sekarang
    pulsa_awal = pulsa_akhir

    # PERHITUNGAN
    frekuensi = pulsa / durasi
    rpm = frekuensi * 60 / HITUNGAN_PER_PUTARAN
    angin_ms = 2 * math.pi * JARI_JARI * rpm / 60

    # TAMPILAN SERIAL
    print("================================")
    print("Durasi       : %.2f detik" % durasi)
    print("Signal       :", anemo.value())
    print("Sampel HIGH  :", sampel_high)
    print("Sampel LOW   :", sampel_low)
    print("Jumlah Pulsa :", pulsa)
    print("Total Pulsa  :", pulsa_akhir)
    print("Frekuensi    : %.2f Hz" % frekuensi)
    print("RPM          : %.2f" % rpm)
    print("Angin        : %.3f m/s" % angin_ms)
    print("================================")
