import time
import board
import busio
from adafruit_ads1x15.analog_in import AnalogIn
import adafruit_ads1x15.ads1115 as ADS

#i2c = busio.I2C(board.SCL, board.SDA)
i2c = busio.I2C(scl=3, sda=2)
ads = ADS.ADS1115(i2c)

ads.gain = 1

channels = [
	AnalogIn(ads, ADS.P0),
	AnalogIn(ads, ADS.P1),
	AnalogIn(ads, ADS.P2),
	AnalogIn(ads, ADS.P3)
]

try:
	while True:
		#print("------ ADS1115 readings ------")
		#for i, ch in enumerate(channels):
			#print(f"A{i}: {ch.value} ({ch.voltage:.4f} V)")

		print(
			f"A0:{channels[0].voltage:06.4f} "
			f"A1:{channels[1].voltage:06.4f} "
			f"A2:{channels[2].voltage:06.4f} "
			f"A3:{channels[3].voltage:06.4f} "
			)
		
		time.sleep(1)

except KeyboardInterrupt:
	print("Stopped")
	
