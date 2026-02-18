import serial
import time

ser = serial.Serial(
			port="/dev/serial0",
			baudrate = 9600,
			timeout = 1
		)

time.sleep(2)

print("reading uart")

while True:
	if ser.in_waiting>0:
		data = ser.read(9)
		if data[0] == 0xFF:
			conc = data[4]*256 + data[5]
			print(f"Data: {conc}")
