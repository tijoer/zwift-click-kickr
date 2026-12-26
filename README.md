# zwift-click-kickr

Adjust the target power of a Wahoo KICKR CORE 2 with a Zwift Click v2, straight from a Linux PC and without Zwift.
A Garmin watch records the ride in the meantime.

![Terminal display: connection status at the top, actual and target power in large digits, the button layout of both Click halves and the power chart](docs/display.svg)

*Example with simulated values. The chart shows actual and target power over the whole ride. The on-screen text is
currently German only: "Ist" is actual power, "Ziel" is target power, "mehr" is more, "weniger" is less and "frei"
means unassigned.*

> [!NOTE]
> **This project is vibe coded.** The code and documentation were written by an AI (Claude Code) following my
> instructions, and I have not reviewed the code line by line. It controls real training hardware, so use it at your
> own risk. See [Status](#status) for what has been tested on real devices.

## Requirements

- Linux with Bluetooth (BlueZ)
- [uv](https://docs.astral.sh/uv/), which fetches Python and the `bleak` library on first start
- Wahoo KICKR CORE 2 and Zwift Click v2; the right half is enough
- For recording, a Garmin watch paired with the KICKR (a Forerunner 970 in my case)

## Getting started

### 1. Prepare the ride on the watch

1. Close Zwift and the Wahoo app so they don't occupy the trainer.
2. Pedal briefly to wake up the KICKR.
3. Open the **Bike Indoor** activity on the watch and wait until the trainer is connected.
4. Open the activity menu and set a power once under **Smart Trainer Options → Set Power**, for example 120 W.
   Menu names may differ slightly depending on the watch and its software version.
5. Start recording.

The value on the watch is only the starting point. **Don't change the power on the watch after that**, and don't start
a workout there, or the watch and the script will overwrite each other.

### 2. Start the script

Press a button on the Click to wake it up, then run:

```sh
./click_kickr.py
```

Wait until **Kickr** and **Click rechts** (right half) turn green. This usually takes 20 to 40 seconds. From then on
the script's target power applies, 120 W by default.

### 3. Control the power with the Click

| Half | 5 W more | 5 W less |
|---|---|---|
| Right | **+** or **Y** | **B** |
| Left | **▲** | **−** |

Each press counts once, even if you hold the button. The KICKR adjusts its resistance to hold the target power
regardless of your cadence (ERG mode).

### 4. Finish

Stop and save the recording on the watch, then quit the script with **Ctrl+C**. It releases the trainer and prints the
duration and average power.

## If the left half is missing

If the script can't find the left half, a message at the top of the window explains why the right half falls asleep
without it. Dismiss it with **Enter**, **Space** or **A** on the Click. It stays hidden until the next start.

On its own, the right half goes to sleep 67 seconds after the last button press. Press a button to wake it, wait until
it is connected, then press again to change the power. The KICKR holds the last target in the meantime. According to
[MaximumTrainer](https://github.com/MaximumTrainer/MaximumTrainer_Redux/pull/307), the right half stays awake when both
halves are connected. I could not test this because my left half does not work.

## Options

| Option | Meaning | Default |
|---|---|---|
| `--start` | Target power at start, in W | 120 |
| `--step` | Watts per button press | 5 |
| `--min` | Lower limit in W | 50 |
| `--max` | Upper limit in W | 400 |
| `--debug` | Show raw Click data instead of the large display | off |

Example: `./click_kickr.py --start 150 --max 300`

## Troubleshooting

| Problem | Solution |
|---|---|
| Click is not found | Press a button a few times. If that doesn't help, take the battery out briefly. |
| Click disconnects after about a minute | See [If the left half is missing](#if-the-left-half-is-missing). |
| KICKR is not found | Start pedaling. Check whether Zwift, the Wahoo app or a second instance of the script is using it. |
| Connecting takes a long time | Try switching off Bluetooth headphones, which share the same adapter. |
| Power jumps around | Check whether the watch is sending a workout or its own target power. |
| The Click is not displayed | Enlarge the window. The drawing needs at least 80 × 23 characters. |

Connections and dropouts are logged in `~/.local/state/click-kickr.log`.

## Status

- **Tested on real devices:** the KICKR, and the right half with **+** and **B**.
- **Only tested in simulation:** the left half, the **Y** button, the message about the missing left half and the
  periodic keepalive for the KICKR.
- **Known limitation:** BikeControl reports that the left half drops out after about a minute unless it is regularly
  unlocked through Zwift. This script does not work around that.
- The Click was running firmware 1.0.1. Newer versions may change the protocol.

## How it works

The Click and the KICKR don't talk to each other. The script translates between them.

**Click → PC:** Bluetooth Low Energy with Zwift's own unpublished format. The Click is identified by manufacturer ID
`0x094A` and type `0x0A` (right) or `0x0B` (left). The PC sends `RideOn` followed by `02 03`, after which the Click
reports its buttons:

```
23 08 ff df ff ff 0f
|  |  +- button state as a varint, one bit per button (0 = pressed), here: +
|  +---- protobuf field 1
+------- message type "buttons"
```

**PC → KICKR:** the open Bluetooth standard FTMS. The script requests control (`00`), starts (`07`) and sends the
target power (`05` followed by the watts as a 16-bit number). On exit it resets control (`01`).

## License and credits

This project is released under the [MIT License](LICENSE).

It uses [bleak](https://github.com/hbldh/bleak) and, through it,
[dbus-fast](https://github.com/Bluetooth-Devices/dbus-fast), both MIT licensed. Most of the knowledge about the Click
protocol comes from [BikeControl](https://github.com/OpenBikeControl/bikecontrol). License texts and all sources are
listed in [THIRD_PARTY.md](THIRD_PARTY.md).

This project is not affiliated with Zwift, Wahoo or Garmin.
