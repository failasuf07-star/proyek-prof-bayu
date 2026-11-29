
from machine import Pin, I2C
import bme280_float
import time

# Konfigurasi pin BME280
i2c = I2C(0, sda=Pin(21), scl=Pin(22), freq=100000)

# Inisialisasi sensor
bme = bme280_float.BME280(i2c=i2c, address=0x76)

print("SISTEM AWS ESP32")
print("Sensor BME280 aktif")

while True:
    suhu, tekanan, kelembapan = bme.values

    print("==========================")
    print("Suhu Udara    :", suhu)
    print("Kelembapan    :", kelembapan)
    print("Tekanan Udara :", tekanan)
    print("==========================")

    time.sleep(2)
