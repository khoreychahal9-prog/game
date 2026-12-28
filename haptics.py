
import serial
import time

from serial.tools import list_ports


class Haptics:

    def __init__(self):
        self.connection = None

    def connect(self):

        for port in list_ports.comports():

            if port.vid != 0x239A:
                continue

            connection = None

            try:

                connection = serial.Serial(
                    port.device,
                    baudrate=115200,
                    timeout=2.0,
                    write_timeout=0.2
                )

                time.sleep(0.15)

                connection.reset_input_buffer()
                connection.write(b"PING\n")

                deadline = time.monotonic() + 0.6

                while time.monotonic() < deadline:

                    response = (
                        connection.readline()
                        .decode(errors="replace")
                        .strip()
                    )

                    if response == "HAPTIC_READY_V1":

                        self.connection = connection

                        print(
                            "Haptic controller detected:",
                            port.device
                        )

                        return True

            except (serial.SerialException, OSError):
                pass

            if connection is not None:
                connection.close()

        return False

    def command(self, message):

        if self.connection is None:
            raise RuntimeError("Haptics not connected")

        self.connection.write(
            (message + "\n").encode()
        )

        response = (
            self.connection.readline()
            .decode(errors="replace")
            .strip()
        )

        if not response:
            raise RuntimeError("Haptic response timeout")

        if response.startswith("ERROR"):
            raise RuntimeError(response)

        return response

    def scan(self):

        response = self.command("SCAN")

        if not response.startswith("CHANNELS"):
            raise RuntimeError(response)

        channels = response[len("CHANNELS"):].strip()

        return (
            [int(c) for c in channels.split(",")]
            if channels else []
        )

    def vibrate(self, channel, effect=24):

        return self.command(
            f"VIBRATE {channel} {effect}"
        )

    def stop(self):

        if self.connection is not None:
            self.command("STOP")

    def close(self):

        if self.connection is not None:

            try:
                self.stop()
            finally:
                self.connection.close()
                self.connection = None
