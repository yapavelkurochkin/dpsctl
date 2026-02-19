#!/usr/bin/env python3

import argparse
import sys
import time
import serial
import modbus_tk
import modbus_tk.defines as cst
from modbus_tk import modbus_rtu

import DPS5015

class DPSCTL:
    def __init__(self, port):
        #Connect to the slave
        #self.logger = modbus_tk.utils.create_logger("console")
        self.master = modbus_rtu.RtuMaster(
            serial.Serial(port=port, baudrate=9600, bytesize=8, parity='N', stopbits=1, xonxoff=0)
        )
        self.master.set_timeout(1.0)
        self.master.set_verbose(False)
        #self.logger.info("connected")

    def close(self):
        self.master.close()

    # -----------------------------
    # Setters
    # -----------------------------

    def set_voltage_mv(self, mv):
        self.master.execute(1, cst.WRITE_SINGLE_REGISTER, DPS5015.U_SET, output_value=int(mv/10))

    def set_current_limit_ma(self, ma):
        self.master.execute(1, cst.WRITE_SINGLE_REGISTER, DPS5015.I_SET, output_value=int(ma/10))

    def output_on(self, on):
        self.master.execute(1, cst.WRITE_SINGLE_REGISTER, DPS5015.ONOFF, output_value=on)

    # -----------------------------
    # Getters
    # -----------------------------

    def get_voltage_mv(self):
        rr = self.master.execute(1, cst.READ_HOLDING_REGISTERS, DPS5015.U_SET, 1)
        return rr[0] * 10

    def get_current_ma(self):
        rr = self.master.execute(1, cst.READ_HOLDING_REGISTERS, DPS5015.I_SET, 1)
        return rr[0] * 10

    def get_output_voltage_mv(self):
        rr = self.master.execute(1, cst.READ_HOLDING_REGISTERS, DPS5015.U_OUT, 1)
        return rr[0] * 10

    def get_output_current_ma(self):
        rr = self.master.execute(1, cst.READ_HOLDING_REGISTERS, DPS5015.I_OUT, 1)
        return rr[0] * 10

    def get_output_power_w(self):
        mv = self.get_output_voltage_mv()
        ma = self.get_output_current_ma()
        return (mv * ma) / 1000000.0

    def get_output_status(self):
        rr = self.master.execute(1, cst.READ_HOLDING_REGISTERS, DPS5015.ONOFF, 1)
        return bool(rr[0])


# -------------------------------------------------------------

def monitor_loop(dps, interval):
    print("Entering monitor mode (Ctrl+C to stop)")
    print(" Time     Voltage(mV)  Current(mA)  Power(W)   Output")
    print("-------------------------------------------------------------")

    try:
        while True:
            voltage = dps.get_voltage_mv()
            current = dps.get_output_current_ma()
            power   = dps.get_output_power_w() 
            status  = "ON" if dps.get_output_status() else "OFF"

            print(f"{time.strftime('%H:%M:%S')}  "
                  f"{voltage:10d}  "
                  f"{current:11d}  "
                  f"{power:8.3f}  "
                  f"{status}")

            time.sleep(interval)

    except KeyboardInterrupt:
        print("\nMonitor stopped.")


def main():
    parser = argparse.ArgumentParser(description="DPS5015 control tool")

    parser.add_argument("-p", "--port", default="/dev/ttyUSB0")

    parser.add_argument("-v", "--set-voltage", type=int)
    parser.add_argument("-V", "--get-voltage", action="store_true")

    parser.add_argument("-c", "--set-current", type=int)
    parser.add_argument("-C", "--get-current", action="store_true")

    parser.add_argument("-P", "--get-power", action="store_true")

    parser.add_argument("-1", "--on", action="store_true")
    parser.add_argument("-0", "--off", action="store_true")
    parser.add_argument("-s", "--status", action="store_true")

    parser.add_argument("-m", "--monitor", action="store_true")
    parser.add_argument("-i", "--interval", type=float, default=1.0)

    args = parser.parse_args()

    if args.on and args.off:
        print("Error: Cannot use --on and --off together.")
        sys.exit(1)

    try:
        dps = DPSCTL(args.port)

        if args.set_voltage is not None:
            dps.set_voltage_mv(args.set_voltage)
            print(f"Voltage set to {args.set_voltage} mV")

        if args.set_current is not None:
            dps.set_current_limit_ma(args.set_current)
            print(f"Current limit set to {args.set_current} mA")

        if args.on:
            dps.output_on(1)
            print("Output turned ON")

        if args.off:
            dps.output_on(0)
            print("Output turned OFF")

        if args.get_voltage:
            print(dps.get_output_voltage_mv(), "/", dps.get_voltage_mv(), "mV")

        if args.get_current:
            print(dps.get_output_current_ma(), "/", dps.get_current_ma(), "mA")

        if args.get_power:
            print(f"{dps.get_output_power_w():.3f}", "W")

        if args.status:
            print("ON" if dps.get_output_status() else "OFF")

        if args.monitor:
            monitor_loop(dps, args.interval)

        dps.close()

    except Exception as e:
        print("Error:", e)
        sys.exit(1)


if __name__ == "__main__":
    main()

