
from machine import Pin, ADC
import time

# Konfigurasi sensor LDR
ldr = ADC(Pin(35))
ldr.atten(ADC.ATTN_11DB)
ldr.width(ADC.WIDTH_12BIT)

# Hasil kalibrasi
ADC_GELAP = 4047.2
ADC_TERANG = 3325.7

print("=== SENSOR CAHAYA AWS ===")

while True:

    # Rata-rata 10 pembacaan ADC
    data = []

    for i in range(10):
        data.append(ldr.read())
        time.sleep_ms(20)

    adc = sum(data) / len(data)

    # Pembacaan tegangan
    tegangan = ldr.read_uv() / 1000000

    # Persentase cahaya relatif
    cahaya = (
        (ADC_GELAP - adc) /
        (ADC_GELAP - ADC_TERANG)
    ) * 100

    cahaya = max(0, min(100, cahaya))

    # Kategori cahaya
    if cahaya < 25:
        status = "GELAP"
    elif cahaya < 50:
        status = "REDUP"
    elif cahaya < 75:
        status = "TERANG"
    else:
        status = "SANGAT TERANG"

    print("ADC       :", round(adc, 1))
    print("Tegangan  :", round(tegangan, 3), "V")
    print("Cahaya    :", round(cahaya, 1), "%")
    print("Status    :", status)
    print("--------------------------")

    time.sleep(1)
