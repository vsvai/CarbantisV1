import time
import board
import busio
import RPi.GPIO as GPIO
from adafruit_ads1x15.ads1115 import ADS1115
from adafruit_ads1x15.analog_in import AnalogIn
import adafruit_ads1x15.ads1115 as ADS

# Setup I2C
#i2c = busio.I2C(board.SCL, board.SDA)
i2c = busio.I2C(scl=3, sda=2)

# Setup ADS1115
ads = ADS.ADS1115(i2c)
ads.gain = 1  # +/- 4.096V range

# Setup ADC channel (A0)
chan = AnalogIn(ads, ADS.P3)

# LED pin setup for GP2Y10
LED_PIN = 23
GPIO.setmode(GPIO.BCM)
GPIO.setup(LED_PIN, GPIO.OUT)

def get_dust_density():
    # LED pulse per datasheet
    GPIO.output(LED_PIN, GPIO.HIGH)
    time.sleep(0.00028)  # 280 µs

    voltage = chan.voltage  # Read analog voltage
    time.sleep(0.00004)  # 40 µs
    GPIO.output(LED_PIN, GPIO.LOW)
    time.sleep(0.00968)  # Wait 9.68 ms
    #return voltage
    # Convert voltage to dust density (datasheet-based)
    dust_density = (voltage - 0.6) * 1000 / 0.5  # µg/m³
    return max(0.0, dust_density)

try:
    while True:
        density = get_dust_density()
        print(f"Dust Density: {density:.2f} µg/m³")
        time.sleep(1)

except KeyboardInterrupt:
    print("Exiting...")
finally:
    GPIO.cleanup()
