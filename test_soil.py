
from machine import Pin, ADC
import time

# Konfigurasi pin
soil = ADC(Pin(34))
soil.atten(ADC.ATTN_11DB)
soil.width(ADC.WIDTH_12BIT)

digital = Pin(32, Pin.IN)

print("SOIL MOISTURE SENSOR")
print("Sensor mulai membaca")

while True:
    adc = soil.read()
    status = digital.value()

    print("==========================")
    print("Nilai ADC :", adc)
    print("Digital   :", status)
    print("==========================")

    time.sleep(1)
