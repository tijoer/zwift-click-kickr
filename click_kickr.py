#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["bleak>=1.0"]
# ///
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 tijoer
"""Adjust the target power (ERG) of a Wahoo KICKR with a Zwift Click v2.

  Right: + or Y more watts, B fewer watts     Left: ▲ more, - fewer     Ctrl+C: quit
"""
import argparse
import asyncio
import functools
import math
import shutil
import signal
import struct
import sys
import termios
import textwrap
import time
import tty
from pathlib import Path

from bleak import BleakClient, BleakScanner

ZWIFT_COMPANY_ID = 0x094A
CLICK_V2_RIGHT, CLICK_V2_LEFT = 0x0A, 0x0B
CLICK_ASYNC = "00000002-19ca-4651-86e5-fa29dcdd09d1"
CLICK_WRITE = "00000003-19ca-4651-86e5-fa29dcdd09d1"
CLICK_INDICATE = "00000004-19ca-4651-86e5-fa29dcdd09d1"
CLICK_HELLO = b"RideOn\x02\x03"
MSG_BUTTONS = 0x23
BTN_PLUS = 0x1000
BTN_B = 0x0020
BTN_MINUS = 0x0100
BTN_UP = 0x0002
BTN_Y = 0x0040
BTN_A = 0x0010
MORE, LESS = BTN_PLUS | BTN_Y | BTN_UP, BTN_B | BTN_MINUS
PUCK_W, PUCK_H, PUCK_GAP = 21, 11, 12  # the gap fits one shared "unused" label
# (bit, glyph, column, row, label side)
LEFT_BUTTONS = ((BTN_UP, "▲", 10, 2, "l"), (0x0001, "◀", 6, 4, "l"), (0x0004, "▶", 14, 4, "r"),
                (0x0008, "▼", 10, 6, "l"), (BTN_MINUS, "−", 10, 8, "l"))
RIGHT_BUTTONS = ((BTN_Y, "Y", 10, 2, "r"), (0x0080, "Z", 6, 4, "l"), (BTN_A, "A", 14, 4, "r"),
                 (BTN_B, "B", 10, 6, "r"), (BTN_PLUS, "+", 10, 8, "r"))
KEEPALIVE = 15  # seconds between two keepalives to the KICKR and the left Click half
# On its own, the right half falls asleep 67 s after the last button press, even if it is sent keepalives.
LEFT_HINT = ("Left Click half not found. Without it, the right half falls asleep about 1 minute after the last button press. "
             "To wake it, press a button, wait for \"connected\", then press again. "
             "[Dismiss: Enter or A on the Click]")
LOGFILE = Path.home() / ".local/state/click-kickr.log"
LEFT_RETRY = 60  # seconds; search less often because scanning disturbs the other connections

FTMS_SERVICE = "00001826-0000-1000-8000-00805f9b34fb"
FTMS_CONTROL = "00002ad9-0000-1000-8000-00805f9b34fb"
POWER_MEASUREMENT = "00002a63-0000-1000-8000-00805f9b34fb"
OP_REQUEST_CONTROL, OP_RESET, OP_TARGET_POWER, OP_START = 0x00, 0x01, 0x05, 0x07


INVERSE = "\033[7m"
RESET, BOLD, DIM = "\033[0m", "\033[1m", "\033[2m"
RED, GREEN, YELLOW, CYAN = "\033[31m", "\033[32m", "\033[33m", "\033[36m"
DIGITS = {  # 3x5 pixels
    "0": "### #.# #.# #.# ###", "1": ".#. ##. .#. .#. ###", "2": "### ..# ### #.. ###",
    "3": "### ..# ### ..# ###", "4": "#.# #.# ### ..# ..#", "5": "### #.. ### ..# ###",
    "6": "### #.. ### #.# ###", "7": "### ..# ..# ..# ..#", "8": "### #.# ### #.# ###",
    "9": "### #.# ### ..# ###", "-": "... ... ### ... ...", " ": "... ... ... ... ...",
}


def big(text, scale):
    """Render text as large block digits, 5*scale rows high."""
    rows = []
    for y in range(5):
        pixels = ".".join(DIGITS[ch].split()[y] for ch in text)
        rows += ["".join(("█" if px == "#" else " ") * 2 * scale for px in pixels)] * scale
    return rows


@functools.cache
def puck_outline():
    """Rounded diamond made of Braille dots (2x4 per character)."""
    dots = ((0, 0, 1), (0, 1, 2), (0, 2, 4), (1, 0, 8), (1, 1, 16), (1, 2, 32), (0, 3, 64), (1, 3, 128))
    a, b = PUCK_W - 1.2, PUCK_H * 2 - 1.2

    def on_line(x, y):
        u, v = abs(x - PUCK_W + .5) / a, abs(y - PUCK_H * 2 + .5) / b
        return abs((u ** 1.35 + v ** 1.35) ** (1 / 1.35) - 1) * min(a, b) * .8 < .62

    grid = [[sum(bit for dx, dy, bit in dots if on_line(x * 2 + dx, y * 4 + dy))
             for x in range(PUCK_W)] for y in range(PUCK_H)]
    return [[chr(0x2800 + c) if c else " " for c in row] for row in grid]


def label(bit, step):
    return f"{step} W more" if bit & MORE else f"{step} W less" if bit & LESS else "unused"


def pads_width(step):
    return 2 * (len(label(BTN_B, step)) + 3 + PUCK_W) + PUCK_GAP


def pads(step, left_ok, right_ok, lit):
    """Both Click halves with their button functions; lit = bits of the buttons being pressed."""
    side_w = len(label(BTN_B, step)) + 3
    total = pads_width(step)
    grid = [[(" ", "")] * total for _ in range(PUCK_H)]
    for x0, ok, buttons in ((side_w, left_ok, LEFT_BUTTONS),
                            (side_w + PUCK_W + PUCK_GAP, right_ok, RIGHT_BUTTONS)):
        for y, row in enumerate(puck_outline()):
            for x, ch in enumerate(row):
                grid[y][x0 + x] = (ch, "" if ok else DIM)
        for bit, glyph, bx, y, side in buttons:
            color = DIM if not ok or not bit & (MORE | LESS) else GREEN if bit & MORE else YELLOW
            text, row, edge = label(bit, step), grid[y], x0 + bx
            if side == "r":
                line, start = range(edge + 2, x0 + PUCK_W + 2), x0 + PUCK_W + 3
            else:
                line, start = range(x0 - 2, edge - 1), x0 - 3 - len(text)
            for x in line:
                if row[x][0] == " ":
                    row[x] = ("─", color)
            for i, ch in enumerate(text):
                row[start + i] = (ch, color)
            if bit & lit:
                for dx, ch in ((-1, " "), (0, glyph), (1, " ")):
                    row[edge + dx] = (ch, BOLD + INVERSE + color.replace(DIM, ""))
            else:
                row[edge] = (glyph, BOLD + color if color != DIM else DIM)
    return ["".join(f"{c}{ch}{RESET}" if c else ch for ch, c in row) for row in grid]


def chart(samples, cols, rows):
    """Bars = measured power, line = target. samples: (target, actual or None) per second."""
    width = cols - 6
    per_col = max(1, math.ceil(len(samples) / width))
    columns = []
    for i in range(0, len(samples), per_col):
        part = samples[i:i + per_col]
        real = [p for _, p in part if p is not None]
        columns.append((part[-1][0], sum(real) / len(real) if real else 0))
    top = max([100] + [max(c) for c in columns])
    top = math.ceil(top * 1.1 / 50) * 50
    lines = []
    for row in range(rows):
        level = rows - 1 - row
        label = f"{round(top * (level + 1) / rows):>4} " if row % 3 == 0 else "     "
        line = []
        for target, real in columns:
            fill = real / top * rows - level
            if min(rows - 1, int(target / top * rows)) == level:
                line.append(f"{YELLOW}━{RESET}")
            elif fill <= 0:
                line.append(" ")
            else:
                line.append(f"{CYAN}{'▁▂▃▄▅▆▇█'[min(7, int(fill * 8))]}{RESET}")
        lines.append(f"{DIM}{label}│{RESET}" + "".join(line))
    lines.append(f"{DIM}   0 └{'─' * width}{RESET}")
    span = f"{width * per_col // 60} min" if width * per_col >= 60 else f"{width * per_col} s"
    lines.append(f"{DIM}      0{span:>{width - 1}}{RESET}")
    return lines


def pressed_buttons(data):
    """Bit mask of the pressed buttons, or None if this is not a button message."""
    if len(data) < 3 or data[0] != MSG_BUTTONS or data[1] != 0x08:
        return None
    value = shift = 0
    for byte in data[2:]:
        value |= (byte & 0x7F) << shift
        if not byte & 0x80:
            return ~value & 0xFFFFFFFF  # a 0 bit means pressed
        shift += 7
    return None


class App:
    def __init__(self, args, screen=False, logfile=None):
        self.args = args
        self.logfile = logfile
        self.screen = screen
        self.target = args.start
        self.changed = asyncio.Event()
        self.radio = asyncio.Lock()  # never scan and connect at the same time
        self.click_tried = asyncio.Event()  # Click first: connecting it disturbs the KICKR
        self.kickr_tried = asyncio.Event()  # left half last, it is optional
        self.held = {}
        self.kickr_ok = self.click_ok = self.left_ok = False
        self.power = None
        self.samples = []
        self.left_missing = self.hint_dismissed = False
        self.lit = {}  # button bit -> lit until
        self.messages = []

    def log(self, text):
        line = f"{time.strftime('%H:%M:%S')}  {text}"
        self.messages = (self.messages + [line])[-3:]
        if self.logfile:
            print(time.strftime("%Y-%m-%d"), line, file=self.logfile, flush=True)
        if self.screen:
            self.show()
        else:
            print(line, flush=True)

    def render(self, cols, rows):
        states = (("KICKR", self.kickr_ok), ("Click right", self.click_ok), ("Click left", self.left_ok))
        out = [" " + "   ".join(f"{GREEN}● {n}: connected{RESET}" if ok else f"{RED}○ {n}: searching{RESET}"
                                for n, ok in states)]
        if self.hint_visible():
            out += [f"{YELLOW} {line}{RESET}" for line in textwrap.wrap(LEFT_HINT, max(20, cols - 2))]
        out.append("")
        free = rows - len(out) + 2  # rows available without the hint
        step, width = self.args.step, pads_width(self.args.step)
        now, held = time.monotonic(), functools.reduce(int.__or__, self.held.values(), 0)
        lit = held | sum(bit for bit, until in self.lit.items() if until > now and not bit & held)
        pad = pads(step, self.left_ok, self.click_ok, lit) if cols >= width and free >= 21 else []
        # Draw the Click beside the numbers if they stay large or there is no room below
        beside = min((cols - width - 4) // 47, (free - 12) // 10, 4) if pad else 0
        if beside < 2 and free >= 30:
            beside = 0
        scale = max(1, beside or min((cols - 2) // 47, (free - (24 if pad else 10)) // 10, 4))
        digits = 22 * scale  # width of one number; keep the two numbers clearly apart if there is room
        half = digits + min(6 * scale, cols - 2 - 2 * digits - (width + 2 if beside > 0 else 0))
        actual = "--" if self.power is None else str(max(0, self.power))
        numbers = [f" {BOLD}{CYAN}{'ACTUAL (watts)':<{half}}{YELLOW}{'TARGET (watts)':<{digits}}{RESET}"]
        for a, b in zip(big(f"{actual:>3}", scale), big(f"{self.target:>3}", scale)):
            numbers.append(f" {CYAN}{a:<{half}}{YELLOW}{b:<{digits}}{RESET}")
        if beside > 0:
            height = max(len(numbers), len(pad))
            numbers += [" " * (half + digits + 1)] * (height - len(numbers))
            top = (height - len(pad)) // 2
            pad = [""] * top + pad + [""] * (height - len(pad) - top)
            out += [a + "  " + b for a, b in zip(numbers, pad)]
        else:
            out += numbers + pad
        if not pad:
            out.append(f" +/Y/▲ {step} W more   B/− {step} W less")
        m, sec = divmod(len(self.samples), 60)
        out.append(f" Time {m // 60}:{m % 60:02}:{sec:02}   {CYAN}█ Actual{RESET}  {YELLOW}━ Target{RESET}"
                   f"   {DIM}Ctrl+C to quit{RESET}")
        messages = self.messages[-3 if rows >= 36 else -1:]
        height = rows - len(out) - 2 - len(messages)
        if height >= 3 and cols >= 30:
            out += chart(self.samples, cols - 1, height)
        out += [f"{DIM} {m[:cols - 2]}{RESET}" for m in messages]
        return out[:rows]

    def hint_visible(self):
        return self.left_missing and not self.left_ok and not self.hint_dismissed

    def dismiss_hint(self):
        if self.hint_visible():
            self.hint_dismissed = True
            self.show()

    def on_key(self):
        if set(sys.stdin.buffer.raw.read(64) or b"") & set(b"\r\n "):
            self.dismiss_hint()

    def show(self):
        if self.screen:
            lines = self.render(*shutil.get_terminal_size())
            sys.stdout.write("\033[H" + "\r\n".join(f"{line}\033[K" for line in lines) + "\033[J")
            sys.stdout.flush()

    async def tick(self):
        while True:
            await asyncio.sleep(1)
            if self.samples or self.kickr_ok:  # time starts with the first KICKR connection
                self.samples.append((self.target, self.power))
            self.show()

    # --- Click ---
    def on_click(self, side, data):
        if self.args.debug:
            self.log(f"Click: {bytes(data).hex()}")
        now = pressed_buttons(data)
        if now is None:
            return
        new = now & ~self.held.get(side, 0)
        self.held[side] = now
        if new & BTN_A:
            self.dismiss_hint()
        step = self.args.step * (bool(new & MORE) - bool(new & LESS))
        if step:
            self.target = min(self.args.max, max(self.args.min, self.target + step))
            self.changed.set()
            self.log(f"Target power {self.target} W")
        for bit in (1 << i for i in range(16) if new >> i & 1):
            self.lit[bit] = time.monotonic() + 0.6
        if new:
            asyncio.get_running_loop().call_later(0.65, self.show)
        self.show()

    async def click_session(self, client, gone, side="right"):
        self.held[side] = 0
        await client.start_notify(CLICK_ASYNC, lambda _c, d: self.on_click(side, d))
        await client.start_notify(CLICK_INDICATE, lambda _c, d: self.on_click(side, d))
        await client.write_gatt_char(CLICK_WRITE, CLICK_HELLO, response=False)
        setattr(self, "click_ok" if side == "right" else "left_ok", True)
        self.log(f"Click {side} connected")
        while not gone.is_set():
            try:
                await asyncio.wait_for(gone.wait(), KEEPALIVE if side == "left" else None)
            except TimeoutError:
                await client.write_gatt_char(CLICK_WRITE, CLICK_HELLO, response=False)

    async def left_session(self, client, gone):
        await self.click_session(client, gone, "left")

    # --- KICKR ---
    def on_power(self, _char, data):
        self.power = struct.unpack_from("<h", data, 2)[0]

    async def kickr_session(self, client, gone):
        replies = asyncio.Queue()
        await client.start_notify(FTMS_CONTROL, lambda _c, d: replies.put_nowait(bytes(d)))

        async def command(op, payload=b""):
            while not replies.empty():
                replies.get_nowait()
            await client.write_gatt_char(FTMS_CONTROL, bytes([op]) + payload, response=True)
            while True:
                r = await asyncio.wait_for(replies.get(), 5)
                if len(r) >= 3 and r[0] == 0x80 and r[1] == op:
                    return r[2] == 1

        async def take_control():
            if not await command(OP_REQUEST_CONTROL):
                raise RuntimeError("KICKR refuses control (is another device controlling it?)")
            await command(OP_START)

        await take_control()
        await client.start_notify(POWER_MEASUREMENT, self.on_power)
        self.kickr_ok = True
        self.log(f"KICKR connected, target power {self.target} W")
        self.changed.set()
        gone_task = asyncio.create_task(gone.wait())
        try:
            while not gone.is_set():
                wait = asyncio.create_task(self.changed.wait())
                # Without a change, repeat the target as a keepalive; if there is no reply, reconnect
                await asyncio.wait({wait, gone_task}, timeout=KEEPALIVE, return_when=asyncio.FIRST_COMPLETED)
                wait.cancel()
                if gone.is_set():
                    break
                self.changed.clear()
                payload = struct.pack("<h", self.target)
                if not await command(OP_TARGET_POWER, payload):
                    await take_control()
                    if not await command(OP_TARGET_POWER, payload):
                        raise RuntimeError("KICKR rejects the target power")
        finally:
            self.power = None
            gone_task.cancel()
            if client.is_connected:
                try:
                    await command(OP_RESET)  # release control
                except Exception as e:
                    self.log(f"KICKR not released cleanly: {e!r}")

    # --- shared ---
    def mark_tried(self, flag):
        if flag == "click_ok":
            self.click_tried.set()
        elif flag == "kickr_ok":
            self.kickr_tried.set()

    async def keep_connected(self, name, match, session, flag):
        announced = False
        if flag == "kickr_ok":
            await self.click_tried.wait()
        elif flag == "left_ok":
            await self.kickr_tried.wait()
        while True:
            try:
                async with self.radio:
                    device = await BleakScanner.find_device_by_filter(match, timeout=5)
                    client = None
                    if device:
                        self.log(f"{name} found, connecting (can take up to 30 seconds)")
                        gone = asyncio.Event()
                        client = BleakClient(device, disconnected_callback=lambda _c, g=gone: g.set(), timeout=30)
                        await client.connect()
                        if client.is_connected:
                            gone.clear()  # ignore drops that happened while connecting
                self.mark_tried(flag)
                if flag == "left_ok" and not client:
                    self.left_missing = True
                if not client:
                    if not announced:
                        self.log(f"{name} not found, still searching (press a button or pedal to wake it)")
                        announced = True
                else:
                    since = time.monotonic()
                    try:
                        await session(client, gone)
                    finally:
                        setattr(self, flag, False)
                        m, sec = divmod(int(time.monotonic() - since), 60)
                        if flag == "left_ok":
                            self.left_missing = True
                        self.log(f"{name}: connection ended after {m}:{sec:02} min")
                        await client.disconnect()
                    self.log(f"{name} disconnected, reconnecting")
                    announced = False
            except TimeoutError:
                self.log(f"{name} does not respond, retrying")
            except Exception as e:
                self.log(f"{name}: {type(e).__name__} {e}, retrying")
            self.mark_tried(flag)
            await asyncio.sleep(LEFT_RETRY if flag == "left_ok" else 1)

    async def run(self):
        def is_click(side):
            return lambda _d, adv: adv.manufacturer_data.get(ZWIFT_COMPANY_ID, b"")[:1] == bytes([side])

        def is_kickr(d, adv):
            return FTMS_SERVICE in adv.service_uuids and (adv.local_name or d.name or "").startswith("KICKR")

        async with asyncio.TaskGroup() as tg:
            tg.create_task(self.keep_connected("KICKR", is_kickr, self.kickr_session, "kickr_ok"))
            tg.create_task(self.keep_connected("Click right", is_click(CLICK_V2_RIGHT), self.click_session, "click_ok"))
            tg.create_task(self.keep_connected("Click left", is_click(CLICK_V2_LEFT), self.left_session, "left_ok"))
            tg.create_task(self.tick())


async def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--start", type=int, default=120, help="target power at start in W (120)")
    p.add_argument("--step", type=int, default=5, help="watts per button press (5)")
    p.add_argument("--min", type=int, default=50, help="lower limit in W (50)")
    p.add_argument("--max", type=int, default=400, help="upper limit in W (400)")
    p.add_argument("--debug", action="store_true", help="show raw Click data (without the large display)")
    args = p.parse_args()
    if not 0 <= args.min <= args.start <= args.max <= 2000 or args.step < 1:
        p.error("must satisfy 0 <= min <= start <= max <= 2000 and step >= 1")
    LOGFILE.parent.mkdir(parents=True, exist_ok=True)
    app = App(args, screen=sys.stdout.isatty() and not args.debug, logfile=LOGFILE.open("a"))
    app.log("Program started")
    task = asyncio.create_task(app.run())
    for sig in (signal.SIGINT, signal.SIGTERM):
        asyncio.get_running_loop().add_signal_handler(sig, task.cancel)
    keyboard = termios.tcgetattr(sys.stdin) if app.screen and sys.stdin.isatty() else None
    if keyboard:
        tty.setcbreak(sys.stdin)  # read keys without Enter, Ctrl+C stays active
        asyncio.get_running_loop().add_reader(sys.stdin, app.on_key)
    if app.screen:
        sys.stdout.write("\033[?1049h\033[?25l")  # alternate screen, cursor off
        app.show()
    try:
        await task
    except asyncio.CancelledError:
        pass
    finally:
        if keyboard:
            asyncio.get_running_loop().remove_reader(sys.stdin)
            termios.tcsetattr(sys.stdin, termios.TCSADRAIN, keyboard)
        if app.screen:
            sys.stdout.write("\033[?25h\033[?1049l")
    real = [p for _, p in app.samples if p is not None]
    print(f"Finished after {len(app.samples) // 60} min"
          + (f", average {sum(real) / len(real):.0f} W" if real else ""))


if __name__ == "__main__":
    asyncio.run(main())
