
import hid

VENDOR_ID = 0x10C4
PRODUCT_ID = 0x82C0

devices = hid.enumerate(VENDOR_ID, PRODUCT_ID)

gamepad = next(
    (
        d for d in devices
        if d["usage_page"] == 1 and d["usage"] == 5
    ),
    None
)

if gamepad is None:
    raise RuntimeError("Gamepad interface not found")

device = hid.device()
device.open_path(gamepad["path"])

print("Controller connected!")
print("Press and release buttons. Ctrl+C to exit.")

previous = None

try:
    while True:
        report = device.read(64, 100)

        if report and report != previous:
            print(" ".join(f"{byte:02X}" for byte in report))
            previous = report

except KeyboardInterrupt:
    print("\nExiting...")

finally:
    device.close()
