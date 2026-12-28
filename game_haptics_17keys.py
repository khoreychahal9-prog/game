import json
import math
import random
import time
from pathlib import Path

import hid
from haptics import Haptics
from gp2040ce_hostlighting.protocol import open_device, ADDRESSING_LIGHT, PIXEL_RGB
from gp2040ce_hostlighting.claim import LightsClaim

DURATION = 60.0
TARGET_LEDS = list(range(17))
MOTOR_MAP = {15: 0, 0: 1, 1: 2, 2: 4, 8: 5, 9: 6, 10: 7}
HAPTIC_EFFECT = 24
OFF = (0, 0, 0)
ACTIVE = (0, 255, 0)
N = len(TARGET_LEDS)


def mask(report):
    return int.from_bytes(bytes(report[:4]), 'little')


def bitrate(correct, incorrect, elapsed):
    return math.log2(N - 1) * max(correct - incorrect, 0) / elapsed if elapsed > 0 else 0.0


def main():
    mapping = json.loads(Path(__file__).with_name('button_mapping.json').read_text())
    masks = {led: mask(mapping[str(led)]) for led in TARGET_LEDS}
    if len(set(masks.values())) != N or any(m.bit_count() != 1 for m in masks.values()):
        raise RuntimeError('Invalid or duplicate button mapping')
    active_mask = sum(masks.values())
    gamepad = next((d for d in hid.enumerate(0x10C4, 0x82C0)
                    if d['usage_page'] == 1 and d['usage'] == 5), None)
    if gamepad is None:
        raise RuntimeError('C-AT controller not detected')
    controller = hid.device()
    lighting = None
    haptics = Haptics()
    connected = False
    try:
        controller.open_path(gamepad['path'])
        controller.set_nonblocking(0)
        connected = haptics.connect()
        if not connected:
            raise RuntimeError('QT Py haptic controller not detected')
        missing = set(MOTOR_MAP.values()) - set(haptics.scan())
        if missing:
            raise RuntimeError(f'Missing haptic channels: {sorted(missing)}')
        haptics.stop()
        lighting = open_device('')
        with LightsClaim(lighting, 'Reaction Game').take(True, False) as claim:
            lighting.fill(OFF, commit=True)
            led_state = dict.fromkeys(TARGET_LEDS, OFF)

            def lights(selected):
                changes = [(led, ACTIVE if led in selected else OFF) for led in TARGET_LEDS
                           if led_state[led] != (ACTIVE if led in selected else OFF)]
                if changes:
                    lighting.stage_entries(ADDRESSING_LIGHT, changes, PIXEL_RGB, commit=True)
                    led_state.update(changes)

            def cue(target):
                lights([target])
                if target in MOTOR_MAP:
                    haptics.command(f'REPEAT {MOTOR_MAP[target]} {HAPTIC_EFFECT}')
                else:
                    haptics.stop()

            def display(correct, incorrect, elapsed):
                total = correct + incorrect
                accuracy = 100 * correct / total if total else 0
                print(f'\rTime: {max(0, DURATION-elapsed):5.1f}s | Bit rate: {bitrate(correct, incorrect, elapsed):6.2f} bps | Correct: {correct:3d} | Incorrect: {incorrect:3d} | Accuracy: {accuracy:5.1f}%', end='', flush=True)

            try:
                print(f'\nREACTION GAME | {N} targets | {DURATION:.0f} seconds')
                print('Release buttons, then press any illuminated button to start. Ctrl+C to exit.')
                state = 'neutral'
                previous = 0
                correct = incorrect = 0
                last_renew = time.monotonic()
                last_display = 0.0
                start = None
                while True:
                    now = time.monotonic()
                    if start is not None and now >= start + DURATION:
                        break
                    if now - last_renew >= 0.5:
                        claim.renew()
                        if state == 'playing':
                            haptics.command('PING')
                        last_renew = time.monotonic()
                    report = controller.read(64, 5)
                    now = time.monotonic()
                    if start is not None and now >= start + DURATION:
                        break
                    if report and len(report) >= 4:
                        current = mask(report)
                        pressed = current & ~previous & active_mask
                        previous = current
                        if state == 'neutral' and not current & active_mask:
                            state = 'ready'
                            lights(TARGET_LEDS)
                        elif state == 'ready' and pressed:
                            target = random.choice(TARGET_LEDS)
                            start = time.monotonic()
                            state = 'playing'
                            cue(target)
                        elif state == 'playing' and pressed:
                            if pressed == masks[target]:
                                correct += 1
                            else:
                                incorrect += 1
                            if time.monotonic() < start + DURATION:
                                target = random.choice(TARGET_LEDS)
                                cue(target)
                    now = time.monotonic()
                    if start is not None and now - last_display >= 0.1:
                        display(correct, incorrect, min(DURATION, now-start))
                        last_display = now
                display(correct, incorrect, DURATION)
                print(f'\n\nFinal: N={N}, Sc={correct}, Si={incorrect}, B={bitrate(correct, incorrect, DURATION):.2f} bps')
            finally:
                try:
                    haptics.stop()
                finally:
                    lights([])
    finally:
        try:
            if connected:
                haptics.close()
        finally:
            try:
                controller.close()
            finally:
                if lighting is not None:
                    lighting.close()


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print('\nGame cancelled.')
