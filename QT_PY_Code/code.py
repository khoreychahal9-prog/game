
import board
import time
import usb_cdc


# ==========================
# Hardware configuration
# ==========================

MUX_ADDRESS = 0x70
DRIVER_ADDRESS = 0x2D

REG_EFFECT = 0x04
REG_CONTROL = 0x0C

EFFECT_SHARP_CLICK = 1
EFFECT_INSTANT_CLICK = 4
EFFECT_FLASH_STRIKE = 24

DEFAULT_EFFECT = EFFECT_FLASH_STRIKE

CHANNEL_COUNT = 8


# ==========================
# Hardware abstraction
# ==========================

class HapticController:

    def __init__(self, i2c):

        self.i2c = i2c
        self.channels = []
        self.active_channel = None

    def lock(self):

        while not self.i2c.try_lock():
            time.sleep(0.001)

    def select_channel(self, channel):

        if not 0 <= channel < CHANNEL_COUNT:
            raise ValueError("Invalid channel")

        self.i2c.writeto(
            MUX_ADDRESS,
            bytes([1 << channel])
        )

    def deselect(self):

        self.i2c.writeto(
            MUX_ADDRESS,
            b"\x00"
        )

    def write_register(self, register, value):

        self.i2c.writeto(
            DRIVER_ADDRESS,
            bytes([register, value])
        )

    def initialize(self):

        self.channels = []

        if self.i2c is None:
            return []

        self.lock()


        try:

            if MUX_ADDRESS not in self.i2c.scan():
                return []

            for channel in range(CHANNEL_COUNT):

                self.select_channel(channel)

                if DRIVER_ADDRESS in self.i2c.scan():

                    self.write_register(REG_CONTROL, 0)
                    self.write_register(
                        REG_EFFECT,
                        DEFAULT_EFFECT
                    )

                    self.channels.append(channel)

            self.deselect()

        finally:

            self.i2c.unlock()

        return self.channels

    def vibrate(self, channel, effect=DEFAULT_EFFECT):

        if channel not in self.channels:
            raise ValueError("Channel not detected")

        self.lock()

        try:

            # Stop previous motor before starting another.

            if self.active_channel is not None:

                self.select_channel(self.active_channel)
                self.write_register(REG_CONTROL, 0)

            self.select_channel(channel)

            self.write_register(REG_EFFECT, effect)
            self.write_register(REG_CONTROL, 1)

            self.active_channel = channel

            self.deselect()

        finally:

            self.i2c.unlock()

    def stop_all(self):

        if self.i2c is None:
            return

        self.lock()

        try:

            for channel in self.channels:

                self.select_channel(channel)
                self.write_register(REG_CONTROL, 0)

            if self.channels:
                self.deselect()

            self.active_channel = None

        finally:

            self.i2c.unlock()


# ==========================
# Initialization
# ==========================
try:
    i2c = board.STEMMA_I2C()
except RuntimeError as error:
    print("I2C unavailable:", error)
    i2c = None

haptics = HapticController(i2c)

try:
    haptics.initialize()
except Exception as error:
    print("Initialization error:", error)

serial = usb_cdc.data

serial.timeout = 0
serial.write_timeout = 0.1

print("Haptic controller ready")
print("Detected channels:", haptics.channels)


# ==========================
# USB command protocol
# ==========================

def respond(message):

    serial.write(
        (message + "\n").encode("utf-8")
    )


def handle_command(command):

    parts = command.split()

    if not parts:
        return

    action = parts[0].upper()

    if action == "PING":

        respond("HAPTIC_READY_V1")

    elif action == "SCAN":

        haptics.stop_all()
        channels = haptics.initialize()

        respond(
            "CHANNELS " +
            ",".join(str(c) for c in channels)
        )

    elif action == "VIBRATE":

        channel = int(parts[1])

        effect = (
            int(parts[2])
            if len(parts) > 2
            else DEFAULT_EFFECT
        )

        if effect not in (
            EFFECT_SHARP_CLICK,
            EFFECT_INSTANT_CLICK,
            EFFECT_FLASH_STRIKE
        ):
            raise ValueError("Unsupported effect")

        haptics.vibrate(channel, effect)

        respond("OK")

    elif action == "STOP":

        haptics.stop_all()
        respond("OK")

    else:

        respond("ERROR Unknown command")


# ==========================
# Main firmware loop
# ==========================

buffer = bytearray()

while True:

    if serial.in_waiting:

        incoming = serial.read(serial.in_waiting)

        if incoming:

            for byte in incoming:

                if byte == 10:

                    try:

                        command = buffer.decode().strip()
                        handle_command(command)

                    except Exception as error:

                        respond("ERROR " + str(error))

                    buffer = bytearray()

                elif byte != 13:

                    buffer.append(byte)

                    if len(buffer) > 128:
                        buffer = bytearray()

    time.sleep(0.001)
