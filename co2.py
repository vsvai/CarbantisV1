import time
from smbus2 import SMBus

I2C_BUS = 1
ACD10_I2C_ADDRESS = 0x2A

bus = SMBus(I2C_BUS)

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
		print(f"I2C write error : {e}")
		return None, None

	time.sleep(0.01)
	
	try:
		data = bus.read_i2c_block_data(ACD10_I2C_ADDRESS, 0x00, 9)
	except Exception as e:
		print(f"I2C read error: {e}")
		return None, None

	if len(data) < 9:
		print("Not enough data recived.")
		return None, None
	
	if calc_crc8(data[0:2]) != data[2]:
		print("CRC error on CO2 high bytes.")
		return None, None

	if calc_crc8(data[3:5]) != data[5]:
		print("CRC error on CO2 low bytes.")
		return None, None

	if calc_crc8(data[6:8]) != data[8]:
		print("CRC error on temperature bytes.")
		return None, None

	co2_ppm = (
			(data[0] << 24)
			| (data[1] << 16)
			| (data[3] << 8)
			| data[4]
		)

	temperature_raw = (data[6] << 8) | data[7]

	return co2_ppm, temperature_raw


if __name__ == "__main__":
	print("co2 sensor data")
	time.sleep(2)
	
	while True:
		co2, tem_raw = read_acd10()
		
		if co2 is not None:
			print(f"CO2 : {co2} ppm | Temp (raw): {tem_raw}")
		else:
			print("failed to read data")

		time.sleep(1)


