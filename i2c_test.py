from smbus2 import SMBus

bus = SMBus(1)
print("Scanning I2C bus...")
devices = []

for address in range(0x03, 0x78):
	try:
		bus.read_byte(address)
		devices.append(hex(address))

	except:
		pass

if devices:
	print("Found I2C devices at: ", devices)
else:
	print("No I2C devices found.")
