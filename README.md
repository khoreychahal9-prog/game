# Reaction Game

## How to Play

This game is designed to be played exclusively on the custom controller. The project instructions permit mailing in a controller, but I could not find a mailing address. I have contacted recruiting and am awaiting a response during the holiday period. If the address has not been provided by the time you review this submission, please contact me at [khoreychahal9@gmail.com](mailto:khoreychahal9@gmail.com) and I will arrange shipment promptly.

1. Connect the USB hub to your computer, with both the controller and QT Py connected to the hub.
2. On Windows, double-click `run.bat`. On Apple Silicon macOS, open Terminal in the project directory and execute `./run.sh`. No separate Python installation is required for the bundled executables.
3. Position your hands as shown below.

   <img src="media/hand_placement.jpg" width="600" alt="Recommended hand placement">

4. Initially, all controller LEDs should be off. Press any button to illuminate the active buttons.
5. Press any button again to begin the 60-second session. Press the illuminated target button as quickly and accurately as possible. Seven of the targets also provide vibration feedback.
6. A live bitrate is displayed in the terminal throughout the session. You do not need to look at the terminal while playing.
7. At the end of the session, the controller lights flash and the terminal displays the final results.

## Ideation

Starting with the bitrate formula provided in the project description, my objective was to maximize the number of correct responses per unit of time while minimizing incorrect responses.

I initially considered a conventional eight-target center-out task, in which one of eight targets is highlighted and the participant selects it using a mouse. However, moving the mouse introduces physical travel time that could reduce the achievable bitrate.

I broke the human-to-computer communication process into three stages:

1. **Stimulus perception:** The participant receives information identifying the target.
2. **Cognitive processing:** The participant determines which action corresponds to that target.
3. **Motor execution:** The participant physically performs the action.

My goal was to reduce latency at each stage while preserving accuracy.

I noticed that most of my initial ideas, including different typing games, all relied on visual input as the stimulus. But then I thought about the constraints of the project: human beings have five commonly recognized senses, and nothing in the project required me to restrict myself to just one of them. So why limit myself to visual input? I figured there was an opportunity to explore other ways of presenting information to the user, as well as different ways for the user to communicate that information back to the computer.

After running through a few ideas, I landed on combining haptic feedback with LEDs. I figured that delivering a vibration directly to the finger associated with the correct button could help reduce both the thinking step and the physical execution step. Rather than having to look at a target, figure out which finger corresponds to it, and then move that finger, the user could potentially feel which finger they needed to move.

I selected a leverless fighting-game controller because its buttons are designed for rapid, repeated inputs. The C-AT also supports replaceable firmware and individually addressable RGB lighting, making it suitable for host-controlled visual feedback.

### Selecting the Number of Targets

My initial prototype used N = 8, with four fingers on each hand: the thumb, index, middle, and ring fingers. I excluded the pinky because its movement is relatively coupled to the ring finger, which I hypothesized could increase accidental inputs.

During informal self-testing, I achieved approximately 6–7 bps with the eight-target configuration. After enabling additional buttons, my observed bitrate increased to over 9 bps, exceeding the highest bitrate reported in the study referenced in the project description, based on my comparison with that study.

Initially, I expected the fixed hand position of the eight-target design to outweigh the mathematical benefit of a larger target set. I anticipated that additional hand movement would increase response time and errors. However, my preliminary results favored the larger configuration, so I selected N = 17 for the final implementation.

These results are exploratory rather than statistically validated. Nevertheless, they provided a practical basis for selecting the final design within the available development time.

### Scoring

The game selects each target independently and uniformly at random from 17 possible targets, with replacement. The bitrate is calculated using the provided formula:

`B = log2(N - 1) × max(Sc - Si, 0) / T`

where `Sc` is the number of correct responses, `Si` is the number of incorrect responses, and `T` is elapsed time in seconds. With N = 17, each net correct response contributes four bits. The session lasts 60 seconds.

## Limitations and Workarounds

### Partial Haptic Coverage

You might notice that the controller design with the haptics is… interesting. I wanted to explain a little about how it ended up this way.

When I first came up with the eight-target design, I didn't have any of the hardware you see in this project: the controller, the haptic modules, the QT Py, the multiplexer, or even the cables. I had to order everything from scratch, and since I only had a week to complete the project and that week fell over Christmas, shipping was a bit slow.

By the time the parts arrived and I was able to test the different configurations, I realized that N = 17 performed better than my original N = 8 design. Unfortunately, I didn't have enough time to order additional hardware and redesign the assembly to provide haptic feedback on all 17 buttons. I went with a middle ground instead: seven buttons use both haptics and LEDs, while the remaining ten use LEDs only.

If you're wondering why there are seven haptic modules instead of eight, the multiplexer does support eight channels, but the connector housings on the cables were a little too wide to fit all eight side by side on the board. I was only able to connect seven.

### Mechanical Integration

Another thing you may have noticed is that the cable management for the haptics leaves a lot to be desired. I tried my best to organize and secure the wiring using the little enclosure, so that it is at least manageable and doesn't interfere with gameplay. Given the time constraints, I prioritized getting the hardware working reliably over making the assembly look polished. With more time, I would have liked to design a cleaner mounting and cable-management solution.

<img src="media/assembled_controller.jpg" width="600" alt="Assembled controller and haptic electronics">

### Testing Limitations

I also would have liked to test my prototypes with other people to see which designs performed better. However, most of the people I know were away for the holidays, so I ended up doing most of the testing myself. I recognize that I may have developed some familiarity with the controller as I moved between iterations, and that practice could have carried over and skewed my results. My own preferences may also have influenced the results, so I would consider these preliminary observations rather than definitive evidence that one design is better for everyone.

## Alternative Designs Considered

### Piano-Tile-Style Interface

The original eight-target prototype included three feedback mechanisms: vibration, per-button RGB lighting, and an on-screen piano-tile-style interface.

[Watch the prototype demonstration](media/piano_tiles_prototype.mp4)

I thought this idea would be useful because it would allow for multiple play styles based on each user's strengths and weaknesses. The project description outlined the strengths of the individual panel members, which I thought presented an interesting opportunity: I could engineer the project not just around the human body in general, but also around the specific people who would actually be playing the game. Since the final score is based on the panel's average bitrate, accommodating different play styles could be beneficial.

For example, Calvin, given his typing speed, might primarily rely on the vibrations and the on-screen UI. In the original piano-tile-style concept, seeing upcoming targets might help him prepare his movements sooner. Emma, on the other hand, might find more success looking directly at the LEDs and feeling the vibrations, since mapping an on-screen cue to a physical button could introduce additional cognitive overhead and potentially lead to more mistakes. I wanted to give each participant the flexibility to use whichever combination of cues worked best for them. These were hypotheses about how the panel might interact with the design, rather than preferences I had actually measured.

However, during self-testing, I found that translating the on-screen cue into a physical button press introduced additional cognitive overhead. My bitrate decreased, and I naturally reverted to looking directly at the controller. I therefore removed the gameplay UI while retaining terminal-based scoring.

The controller's LED's have different brightness levels, and another design I prototypes was to have the upcoming buttons light up but of a dimmer brightness to try to increase speed by allowing the user to see the upcoming buttons. However, in testing, I found this to be a bit distracting and led to slower responses and lower bit rates which is why I avoided this design.

### Randomized Typing Game

I also considered a typing game with N = 26. Given Calvin's reported typing speed of approximately 200 WPM, this could potentially improve the panel's average bitrate.

However, conventional typing performance benefits from familiar words, recurring letter combinations, and learned motor sequences. The project requires independent random targets, eliminating those linguistic patterns. I hypothesized that the performance advantage of a fast conventional typist might therefore be smaller in a randomized typing task. I chose not to optimize the design around one participant's reported typing speed.

### Auditory Feedback

I briefly considered using distinct pitches to identify targets. However, pitch discrimination and musical experience vary between individuals, and learning a pitch-to-button mapping could introduce additional cognitive overhead. I prioritized spatially localized visual and tactile feedback instead.

## What I Would Do With More Time

I would investigate full haptic coverage, improve mechanical integration, and conduct a randomized, counterbalanced within-subject experiment with multiple participants. I would compare:

- Different values of N and button layouts.
- Visual-only, tactile-only, and combined feedback.
- On-screen versus controller-localized stimuli.
- Response latency, error rate, and final bitrate.

Counterbalancing the order of conditions would help reduce practice and fatigue effects. Statistical analysis of paired participant results would provide stronger evidence for selecting the optimal configuration.

## Technical Details

### Hardware

| Component | Quantity |
| --- | ---: |
| Haute42 COSMOX C-AT leverless controller | 1 |
| Adafruit QT Py RP2040 microcontroller board | 1 |
| I2C multiplexer | 1 |
| Gravity-to-Qwiic I2C adapter and cable | 1 set |
| Haptic driver/actuator modules | 8 purchased, 7 installed |
| USB hub | 1 |

### System Architecture

![System architecture](media/system_architecture.png)

### Controller Communication

I originally planned to modify the controller firmware to support individual LED control. Shortly before the controller arrived, a GP2040-CE firmware update introduced the host-lighting functionality I needed. I leveraged this existing functionality rather than duplicating it in custom firmware.

The Python host application uses HIDAPI to read binary input reports from the controller instead of relying on conventional keyboard events. Bitmask operations identify individual button states and state transitions detect button presses. The GP2040-CE Host Lighting Protocol provides host-controlled RGB illumination.

### Haptic Firmware

The QT Py RP2040 runs custom CircuitPython firmware, available in [`QT_Py_Code/code.py`](QT_Py_Code/code.py). It receives commands from the host application over USB serial and communicates with the haptic driver modules over I2C.

The modules share the same I2C address. The multiplexer isolates them on separate channels, allowing the microcontroller to select and address each module independently through a single I2C bus. Seven channels are populated in the final assembly.

The firmware supports repeated vibration while a target is active and a host-heartbeat watchdog to stop vibration if communication is interrupted.

### Runtime Workflow

1. [`game_haptics_17keys.py`](game_haptics_17keys.py) selects a target uniformly at random.
2. The host sends a lighting command to the controller to illuminate the selected button.
3. If the target has a haptic module, the host sends a USB serial command to the QT Py.
4. The QT Py selects the appropriate I2C multiplexer channel and commands the corresponding driver to actuate the motor.
5. The host reads the controller's HID input reports and evaluates the participant's response.
6. Upon a correct response, the host stops the previous feedback and selects the next target.
7. The host updates the running bitrate and displays the final results after 60 seconds.

### Distribution

The host application is packaged with PyInstaller into standalone executables for Windows x64 and Apple Silicon macOS. Both platforms have been tested with the physical hardware. Intel macOS and Linux builds have not been validated.
