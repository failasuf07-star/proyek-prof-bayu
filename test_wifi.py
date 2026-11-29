
import network
import time

SSID = "AWS_ESP32"
PASSWORD = "12345678"

ap = network.WLAN(network.AP_IF)
ap.active(True)

ap.config(
    essid=SSID,
    password=PASSWORD,
    authmode=network.AUTH_WPA_WPA2_PSK
)

while not ap.active():
    time.sleep_ms(100)

print("================================")
print("WIFI ESP32 AKTIF")
print("Nama WiFi :", SSID)
print("IP Address:", ap.ifconfig()[0])
print("================================")

while True:
    time.sleep(1)
