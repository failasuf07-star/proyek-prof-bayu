from machine import Pin, I2C
import bme280_float
import network
import socket
import time
import math
import json

# Konfigurasi yang telah diuji
INTERVAL = 1000
MM_PER_TIP = 0.70
HITUNGAN_PER_PUTARAN = 18  # sementara, perlu validasi CHANGE
JARI_JARI = 0.09
DEBOUNCE = 100

SSID = "AWS_ESP32"
PASSWORD = "12345678"  # ganti jika diperlukan

i2c = I2C(0, sda=Pin(21), scl=Pin(22), freq=100000)
bme = bme280_float.BME280(i2c=i2c, address=0x76)
anemo = Pin(27, Pin.IN, Pin.PULL_UP)
ombro = Pin(14, Pin.IN, Pin.PULL_UP)
total_pulsa = 0
total_tip = 0
tip_terakhir = time.ticks_add(time.ticks_ms(), -DEBOUNCE)

def hitung_anemo(pin):
    global total_pulsa
    total_pulsa += 1

def hitung_ombro(pin):
    global total_tip, tip_terakhir
    sekarang = time.ticks_ms()
    if time.ticks_diff(sekarang, tip_terakhir) >= DEBOUNCE:
        total_tip += 1
        tip_terakhir = sekarang

# Aktifkan AP
ap = network.WLAN(network.AP_IF)
ap.active(True)
ap.config(essid=SSID, password=PASSWORD,
          authmode=network.AUTH_WPA_WPA2_PSK)
ip = ap.ifconfig()[0]

# Mulai API HTTP lokal
server = socket.socket()
server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
server.bind(("0.0.0.0", 80))
server.listen(3)
server.settimeout(0.05)

def balas(client, status, data):
    body = json.dumps(data).encode("utf-8")
    header = ("HTTP/1.1 %s\r\n"
              "Content-Type: application/json\r\n"
              "Cache-Control: no-store\r\n"
              "Content-Length: %d\r\n"
              "Connection: close\r\n\r\n") % (status, len(body))
    client.write(header.encode("utf-8"))
    client.write(body)

def baca_bme():
    try:
        t, p, h = bme.values
        return (float(t.replace("C", "")),
                float(h.replace("%", "")),
                float(p.replace("hPa", "")))
    except Exception as e:
        print("BME280 gagal dibaca:", e)
        return None, None, None

print("WIFI ESP32 AKTIF:", SSID)
print("API: http://" + ip + "/data")

# Mulai penghitung ketika sistem siap
anemo.irq(trigger=Pin.IRQ_RISING | Pin.IRQ_FALLING,
          handler=hitung_anemo)
ombro.irq(trigger=Pin.IRQ_FALLING, handler=hitung_ombro)
awal = time.ticks_ms()
pulsa_awal = total_pulsa
tip_awal = total_tip
data = None

try:
    while True:
        sekarang = time.ticks_ms()
        if time.ticks_diff(sekarang, awal) >= INTERVAL:
            p_akhir = total_pulsa
            t_akhir = total_tip
            durasi = time.ticks_diff(sekarang, awal) / 1000
            pulsa = p_akhir - pulsa_awal
            tip_baru = t_akhir - tip_awal
            awal = sekarang
            pulsa_awal = p_akhir
            tip_awal = t_akhir

            rpm = (pulsa / durasi) * 60 / HITUNGAN_PER_PUTARAN
            angin = 2 * math.pi * JARI_JARI * rpm / 60
            suhu, kelembapan, tekanan = baca_bme()

            data = {
                "suhu": suhu,
                "kelembapan": kelembapan,
                "tekanan": tekanan,
                "angin": round(angin, 3),
                "rpm": round(rpm, 2),
                "total_tip": t_akhir,
                "tip_baru": tip_baru,
                "hujan_interval": round(tip_baru * MM_PER_TIP, 2),
                "curah_hujan": round(t_akhir * MM_PER_TIP, 2),
                "durasi": durasi
            }
            print(data)

        # Tunggu request sebentar agar pembacaan sensor tetap berjalan
        try:
            client, addr = server.accept()
        except OSError:
            continue

        try:
            client.settimeout(0.2)
            request = client.recv(1024)
            bagian = request.split(b" ", 2)
            if len(bagian) >= 2 and bagian[0] == b"GET":
                if bagian[1] in (b"/data", b"/"):
                    if data is None:
                        balas(client, "503 Service Unavailable",
                              {"error": "Menunggu sampel pertama"})
                    else:
                        balas(client, "200 OK", data)
                else:
                    balas(client, "404 Not Found", {"error": "Not found"})
        except OSError:
            pass
        finally:
            client.close()
finally:
    anemo.irq(handler=None)
    ombro.irq(handler=None)
    server.close()