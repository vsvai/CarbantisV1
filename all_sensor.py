import time
import serial
from smbus2 import SMBus
from adafruit_ads1x15.analog_in import AnalogIn
import adafruit_ads1x15.ads1115 as ADS
import busio
from datetime import datetime
import socket
import sys
import time

def check_internet(timeout=3):
    try:
        socket.setdefaulttimeout(timeout)
        socket.socket(socket.AF_INET, socket.SOCK_STREAM).connect(("8.8.8.8", 53))
        return True
    except Exception:
        return False


SERIAL_PORT = "/dev/serial0"
BAUD_RATE   = 9600

co_serial = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=1)

I2C_BUS  = 1
ACD10_I2C_ADDRESS = 0x2A

bus = SMBus(I2C_BUS)

i2c = busio.I2C(scl=3, sda=2)
ads = ADS.ADS1115(i2c)

ads.gain = 1

channels = [
		AnalogIn(ads, ADS.P0),
		AnalogIn(ads, ADS.P1),
		AnalogIn(ads, ADS.P2),
		AnalogIn(ads, ADS.P3)
	]

def calc_crc8(data):
	crc = 0xFF
	for byte in data:
		crc ^= byte
		for _ in range(8):
			if crc & 0x80:
				crc = ((crc << 1) ^ 0x31) & 0xFF
			else:
				crc = (crc << 1) & 0xFF
	return crc 

def read_acd10():
    command = [0x03, 0x00]
    crc = calc_crc8(command)

    try:
        bus.write_i2c_block_data(ACD10_I2C_ADDRESS, command[0], [command[1], crc])
    except Exception as e:
        print(f"I2C write error co2: {e}")
        return None, None

    time.sleep(0.02)

    try:
        data = bus.read_i2c_block_data(ACD10_I2C_ADDRESS, 0x00, 9)
    except Exception as e:
        print(f"I2C read error: {e}")
        return None, None

    # Validate CRCs (optional but recommended)
    if calc_crc8(data[0:2]) != data[2]:
        print("❌ CO2 CRC fail")
        return None, None

    if calc_crc8(data[3:5]) != data[5]:
        print("❌ Temp CRC fail")
        return None, None

    co2_ppm = (data[0] << 8) | data[1]
    temperature_raw = (data[3] << 8) | data[4]

    return co2_ppm, temperature_raw


if __name__ == "__main__":
	time.sleep(2)
	try:
		while True:

			now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
			print(f"Timestamp: {now} ,", end="")

			time.sleep(2)

			co2, temp_raw = read_acd10()

			print(f"co2:  {co2:06.4f} ,", end="")
			print(f"temp raw: {temp_raw:06.4f} ,", end="")
	
			co_concenteration = None
			try:
				if co_serial.in_waiting >= 9:
					data = co_serial.read(9)
					if data[0] == 0xFF:
						co_concenteration = data[4]*256 + data[5]

				print(f"co : {co_concenteration:06.4f} ,", end="")
			
			except Exception:
				co_concenteration = None

			#pm2.5 values print
			pm_value = None
			try:
				if pm_serial.in_waiting >= 32:
					data = pm_serial.read(32)

					if data[0] == 0x42 and data[1] == 0x4D:
						pm25_value = data[6] * 256 + data[7]

			except Exception:
				pm25_value = None

			      
			# Print value safely
			if pm_value is not None:
    				print(f"PM2.5: {pm_value:06.2f} µg/m³,", end="")
			#else:
    				#print("PM2.5: not found,", end="")

			print(f"Gas 1: {channels[0].voltage:06.4f} ,", end="")
			print(f"Gas 2: {channels[1].voltage:06.4f} ,", end="")
			#print(f"A2: {channels[2].voltage:06.4f} ,", end="")
			print(f"dust: {channels[3].voltage:06.4f} ,",)
			check_internet()
	except Execution as e:
		print(f"Error :{e}")
		sys.exit(1)























