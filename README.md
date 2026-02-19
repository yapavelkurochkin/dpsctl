# DPSCTL – DPS5015 Command Line Control Tool

## General Description

`dpsctl` is a simple command-line utility for controlling a DPS5015 programmable DC power supply via its USB (Modbus RTU) interface.

It allows you to:

- Set output voltage (in millivolts)
- Set current limit (in milliamps)
- Turn output ON/OFF
- Read:
  - Configured voltage/current
  - Measured output voltage/current
  - Calculated output power (Watts)
  - Output ON/OFF status
- Monitor voltage, current, power and output status in real time

The tool communicates with the DPS5015 using Modbus RTU over a serial (usually USB-UART) connection.

## Dependencies

### Python Version

- Python 3.7 or newer recommended

### Required Python Packages

Install dependencies using pip:

```bash
pip install pyserial modbus-tk
```

### Required Modules

The following Python modules are used:

- `serial` (pyserial)
- `modbus_tk`
- `argparse`
- `time`
- `sys`

Additionally, the project includes `DPS5015.py` (Contains Modbus register definitions such as `U_SET`, `I_SET`, `U_OUT`, `I_OUT`, `ONOFF`.)

## Usage

```bash
usage: dpsctl.py [-h] [-p PORT] [-v SET_VOLTAGE] [-V] [-c SET_CURRENT] [-C] [-P] [-1] [-0] [-s] [-m] [-i INTERVAL]
```

Default serial port:

```
/dev/ttyUSB0
```

You can override it with:

```bash
-p /dev/ttyUSB1
```

## Examples

### Set Output Voltage

Set output voltage to 3.3V:

```bash
./dpsctl.py -v 3300
```

Set output voltage to 5V:

```bash
./dpsctl.py -v 5000
```

### Set Current Limit

Set current limit to 500mA:

```bash
./dpsctl.py -c 500
```

Set current limit to 1500mA:

```bash
./dpsctl.py -c 1500
```

### Turn Output ON / OFF

Turn output ON:

```bash
./dpsctl.py -1
```

Turn output OFF:

```bash
./dpsctl.py -0
```

You can combine with voltage/current settings:

```bash
./dpsctl.py -v 5000 -c 1000 -1
```

### Read Output Voltage

Print measured output voltage and configured voltage:

```bash
./dpsctl.py -V
```

Example output:

```
4998 / 5000 mV
```

Format:

```
measured_voltage / configured_voltage mV
```

### Read Output Current

Print measured output current and configured current limit:

```bash
./dpsctl.py -C
```

Example:

```
842 / 1000 mA
```

Format:

```
measured_current / configured_current mA
```

### Read Output Power

Print calculated output power in Watts:

```bash
./dpsctl.py -P
```

Example:

```
4.208 W
```

Power is calculated as:

```
P = Voltage(mV) × Current(mA) / 1,000,000
```

### Read Output Status

Check whether output is ON or OFF:

```bash
./dpsctl.py -s
ON
```

### Read Combined

```bash
./dpsctl.py -sVCP
0 / 3000 mV
0 / 1000 mA
0.000 W
OFF
```

### Monitor Mode (Live View)

Continuously monitor voltage, current, power and output state:

```bash
./dpsctl.py -m
```

Example output:

```
 Time     Voltage(mV)  Current(mA)  Power(W)   Output
-------------------------------------------------------------
14:22:01        4998          842    4.208    ON
14:22:02        5001          857    4.286    ON
14:22:03        4999          851    4.254    ON
```

Stop monitoring with:

```
Ctrl + C
```

### Change Monitor Interval

Default interval: 1 second

Set custom interval (e.g., 0.5 seconds):

```bash
./dpsctl.py -m -i 0.5
```

## Combined Example (Typical Bring-Up Flow)

```bash
./dpsctl.py -p /dev/ttyUSB0 -v 3300 -c 500 -1 -m
```

This will:

1. Set voltage to 3.3V
2. Set current limit to 500mA
3. Turn output ON
4. Start continuous monitoring

## Notes

- Voltage is specified in millivolts (mV)
- Current is specified in milliamps (mA)
- Power is displayed in Watts (W)
- No default voltage or current is set automatically
- Output ON/OFF can be used independently of voltage/current settings
- Communication is Modbus RTU over serial

