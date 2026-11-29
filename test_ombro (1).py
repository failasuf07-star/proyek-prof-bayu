
from machine import Pin
import time

# Konfigurasi pin ombrometer
ombro = Pin(14, Pin.IN, Pin.PULL_UP)

# Kalibrasi berdasarkan seller
MM_PER_TIP = 0.70

jumlah_tip = 0
terakhir = None

# Fungsi interrupt
def hitung_tip(pin):
    global jumlah_tip, terakhir

    sekarang = time.ticks_ms()

    if terakhir is None or time.ticks_diff(
        sekarang, terakhir
    ) >= 100:

        jumlah_tip += 1
        terakhir = sekarang

# Deteksi perubahan HIGH ke LOW
ombro.irq(
    trigger=Pin.IRQ_FALLING,
    handler=hitung_tip
)

print("AWS ESP32")
print("OMBROMETER TIPPING BUCKET")
print("GPIO 14")
print("Resolusi 0.70 mm/tip")

while True:

    tip = jumlah_tip
    curah_hujan = tip * MM_PER_TIP

    print("==========================")
    print("Signal      :", ombro.value())
    print("Jumlah Tip  :", tip, "kali")
    print("Curah Hujan : %.2f mm" % curah_hujan)
    print("==========================")

    time.sleep(1)
