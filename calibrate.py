
import hid
import json
import time

from gp2040ce_hostlighting.protocol import (
    open_device,
    ADDRESSING_LIGHT,
    PIXEL_RGB,
)
from gp2040ce_hostlighting.claim import LightsClaim

NEUTRAL = [0, 0, 0, 0, 8, 128, 128, 128, 128]

devices = hid.enumerate(0x10C4, 0x82C0)

gamepad = next(
    d for d in devices
    if d["usage_page"] == 1 and d["usage"] == 5
)

controller = hid.device()
controller.open_path(gamepad["path"])

lighting = open_device("")
mapping = {}

try:
    with LightsClaim(
        lighting,
        "Calibration"
    ).take(True, False) as claim:

        for led in range(18):

            lighting.fill((0, 0, 0), commit=True)

            lighting.stage_entries(
                ADDRESSING_LIGHT,
                [(led, (0, 255, 0))],
                PIXEL_RGB,
                commit=True
            )

            print(f"\nPress illuminated button {led}")

            last_renew = time.monotonic()

            while True:
                report = controller.read(64, 100)

                if time.monotonic() - last_renew >= 0.5:
                    claim.renew()
                    last_renew = time.monotonic()

                if report == NEUTRAL:
                    break

            while True:
                report = controller.read(64, 100)

                if time.monotonic() - last_renew >= 0.5:
                    claim.renew()
                    last_renew = time.monotonic()

                if report and report != NEUTRAL:
                    mapping[led] = report
                    print(f"LED {led}: {report}")
                    break

    with open("button_mapping.json", "w") as f:
        json.dump(mapping, f, indent=4)

    print("\nCalibration complete!")

finally:
    controller.close()
    lighting.close()
