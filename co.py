import serial
import time

SERIAL_PORT= "/dev/serial0"
BAUD_RATE = 9600

co_serial = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=1)

print("sensor test")

try:
	while True:
		if co_serial.in_waiting >= 9:
			data = co_serial.read(9)
			if data[0] == 0xFF:
				co_concentration = data[4]*256 + data[5]
				print(f"CO Concenteration:  {co_concentration}  ppm")
		time.sleep(0.01)
except KeyboardInterrupt:
	print("\n stopped")
	co_serial.close()
