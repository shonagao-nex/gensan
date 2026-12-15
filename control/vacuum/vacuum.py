import argparse
import datetime
import sys
import time
from pathlib import Path

import serial


READ_INTERVAL = 30  # seconds
SERIAL_PORT = "/dev/serial/by-id/usb-Prolific_Technology_Inc._USB-Serial_Controller-if00-port0"


def main(filename=None):
    try:
        if filename is None:
            log_dir = Path(__file__).resolve().parent / "logs"
            log_dir.mkdir(exist_ok=True)
            filename = log_dir / f"{datetime.datetime.now():%Y%m%d_%H%M%S}.log"

        with serial.Serial(SERIAL_PORT, timeout=0.5) as ser, open(filename, "a") as log:
            while True:
                ser.write(b"$PRD\r")
                response = ser.readline()
                timestamp = datetime.datetime.now().strftime("%Y/%m/%d %H:%M:%S")

                if not response:
                    print(f"{timestamp} WARNING: No response from the gauge.", file=sys.stderr)
                else:
                    try:
                        pressure = float(response.decode()[3:-1])
                    except ValueError:
                        print(f"{timestamp} WARNING: Invalid gauge response: {response!r}", file=sys.stderr)
                    else:
                        output = f"{timestamp}  {pressure:.2e} Pa"
                        log.write(output + "\n")
                        log.flush()
                        print(output)

                time.sleep(READ_INTERVAL)
    except KeyboardInterrupt:
        print("Program interrupted by user, shutting down...")
        return 0
    except serial.SerialException as error:
        print(f"ERROR: Serial communication on {SERIAL_PORT} failed: {error}", file=sys.stderr)
        return 1
    except OSError as error:
        print(f"ERROR: Could not save the vacuum log: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Log vacuum pressure from a serial gauge.")
    parser.add_argument("filename", nargs="?", help="log file (default: a timestamped file under logs/)")
    args = parser.parse_args()
    sys.exit(main(args.filename))
