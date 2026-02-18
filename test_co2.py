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

def acd10_start():
    # Start continuous measurement (pressure compensation = 0)
    # Command: 0x00 0x10, Arg: 0x00 0x00 + CRC
    arg = [0x00, 0x00]
    crc = calc_crc8(arg)
    bus.write_i2c_block_data(ACD10_I2C_ADDRESS, 0x00, [0x10, arg[0], arg[1], crc])
    time.sleep(0.1)

def read_acd10():
    # Read measurement command (no CRC required for this command)
    bus.write_i2c_block_data(ACD10_I2C_ADDRESS, 0x03, [0x00])
    time.sleep(0.02)

    data = bus.read_i2c_block_data(ACD10_I2C_ADDRESS, 0x00, 9)

    print("RAW:", data)

    # CRC checks
    if calc_crc8(data[0:2]) != data[2]:
        print("❌ CO2 CRC FAIL")
        return None, None
    if calc_crc8(data[3:5]) != data[5]:
        print("❌ TEMP CRC FAIL")
        return None, None

    co2_ppm = (data[0] << 8) | data[1]
    temp_raw = (data[3] << 8) | data[4]

    return co2_ppm, temp_raw

if __name__ == "__main__":
    print("Starting ACD10 CO2 test...")
    time.sleep(2)

    acd10_start()
    print("Warming up sensor (30 sec)...")
    time.sleep(30)

    while True:
        try:
            co2, temp_raw = read_acd10()

            if co2 is None or co2 < 300 or co2 > 5000:
                print("❌ Invalid CO2 reading")
            else:
                print(f"CO2: {co2} ppm | Temp raw: {temp_raw}")

            time.sleep(2)

        except KeyboardInterrupt:
            print("\nStopped.")
            break

