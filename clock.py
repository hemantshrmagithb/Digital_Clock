"""Pixel Lake — run with python3 clock.py. Click or press Space to switch formats."""

import math
import random
import tkinter as tk
from datetime import datetime

WIDTH, HEIGHT = 400, 240
WATER = 174
INK = "171333"
CREAM = "fff4d5"

# Each pair of hex digits is one row of an eight-pixel-wide numeral.
DIGITS = {
    "0": "3c7effe7c3c3c3c3e7ff7e3c",
    "1": "0c1c3c7c1c1c1c1c1c1c7e7e",
    "2": "7effc30303070e1c3870ffff",
    "3": "7effc303073e3e0703c3ff7e",
    "4": "060e1e3e76e6c6ffff060606",
    "5": "ffffc0c0feff070303c3ff7e",
    "6": "3e7fc0c0fcfec7c3c3e77e3c",
    "7": "ffff0303070e1c3830303030",
    "8": "7effc3c3e77e7ee7c3c3ff7e",
    "9": "3c7ee7c3c3e77f3f0303fe7c",
    ":": "000003030000000303000000",
}

# Five by seven lettering for the calendar.
LETTERS = {
    "A": "0e11111f111111", "B": "1e11111e11111e", "C": "0f10101010100f",
    "D": "1e11111111111e", "E": "1f10101e10101f", "F": "1f10101e101010",
    "G": "0f10101311110f", "H": "1111111f111111", "I": "0e04040404040e",
    "J": "0702020212120c", "K": "11121418141211", "L": "1010101010101f",
    "M": "111b1515111111", "N": "11191513111111", "O": "0e11111111110e",
    "P": "1e11111e101010", "Q": "0e11111115120d", "R": "1e11111e141211",
    "S": "0f10100e01011e", "T": "1f040404040404", "U": "1111111111110e",
    "V": "11111111110a04", "W": "1111111515150a", "X": "11110a040a1111",
    "Y": "11110a04040404", "Z": "1f01020408101f", " ": "00000000000000",
    "0": "0e11131519110e", "1": "040c040404040e", "2": "0e11010204081f",
    "3": "1e01010e01011e", "4": "02060a121f0202", "5": "1f10101e01011e",
    "6": "0e10101e11110e", "7": "1f010204080808", "8": "0e11110e11110e",
    "9": "0e11110f01010e", ",": "00000000000408",
}

DAYS = "Monday Tuesday Wednesday Thursday Friday Saturday Sunday".split()
MONTHS = ("January February March April May June July August September "
          "October November December").split()


def blend(a, b, amount):
    return bytes(round(x + (y - x) * amount)
                 for x, y in zip(bytes.fromhex(a), bytes.fromhex(b))).hex()


def gradient(stops, y):
    for (start, a), (end, b) in zip(stops, stops[1:]):
        if y <= end:
            return blend(a, b, (y - start) / (end - start))
    return stops[-1][1]


class Picture:
    """Draw at pixel-art resolution, then let Tk scale the finished scene."""

    def __init__(self):
        self.data = bytearray(WIDTH * HEIGHT * 3)

    def box(self, x, y, w, h, color):
        left, right = max(0, x), min(WIDTH, x + w)
        if right <= left:
            return
        line = bytes.fromhex(color) * (right - left)
        for row in range(max(y, 0), min(HEIGHT, y + h)):
            offset = 3 * (row * WIDTH + left)
            self.data[offset:offset + len(line)] = line

    def dot(self, x, y, color):
        self.box(x, y, 1, 1, color)

    def ppm(self):
        return f"P6\n{WIDTH} {HEIGHT}\n255\n".encode() + self.data

    def lettering(self, text, center, y, color, large=False):
        font, scale, gap = (DIGITS, 4, 7) if large else (LETTERS, 1, 2)
        widths = [2 if c == ":" else 8 if large else 5 for c in text]
        x = center - (sum(widths) * scale + gap * (len(text) - 1)) // 2
        for char, width in zip(text, widths):
            for row, bits in enumerate(bytes.fromhex(font[char])):
                for col in range(width):
                    if bits & (1 << (width - col - 1)):
                        self.box(x + col * scale, y + row * scale, scale, scale, color)
            x += width * scale + gap


def sky(pic, rng):
    stops = [(0, "11143d"), (50, "302568"), (96, "614394"),
             (125, "b565a2"), (149, "fc9298"), (174, "ffcf9c")]
    for y in range(WATER):
        color = gradient(stops, y)
        pic.box(0, y, WIDTH, 1, color)
        # A soft halo behind the crescent.
        if y < 80:
            for x in range(300, 395):
                dist = math.hypot(x - 347, y - 34)
                if dist < 43:
                    pic.dot(x, y, blend(color, "fa97d5", 0.44 * (1 - dist / 43) ** 2))
    for y in range(-14, 15):
        for x in range(-14, 15):
            if x*x + y*y <= 196 and (x-6)**2 + (y+5)**2 > 169:
                pic.dot(347 + x, 34 + y, "ffe6aa" if x*x + y*y > 165 else CREAM)
    for _ in range(260):
        x, y = rng.randrange(WIDTH), rng.randrange(128)
        if (x - 347)**2 + (y - 34)**2 < 320 or (62 < x < 355 and 37 < y < 116):
            continue
        pic.dot(x, y, rng.choice(["9382c7", "7968ae", "ffd5c9", "ad9ddf"]))
    # Streaks of sunset through banks of clouds.
    for cx, cy, length in [(0, 84, 45), (390, 94, 57), (70, 124, 64),
                           (285, 126, 49), (164, 145, 67), (374, 117, 42)]:
        for _ in range(24):
            dx = rng.randint(-length, length)
            dy = rng.randint(0, int(10 * (1 - abs(dx) / length)))
            color = blend(gradient(stops, cy - dy), "ff99bf", 0.12 + 0.27 * (1 - dy / 10))
            pic.box(cx + dx, cy - dy, rng.randrange(5, 23), rng.randrange(1, 4), color)
        pic.box(cx - length // 2, cy + 4, length, 1, blend(gradient(stops, cy), "ffadab", .55))


def mountain(pic, rng, points, dark, light, snow=None):
    for (a, top), (b, bottom) in zip(points, points[1:]):
        noise = 0
        for x in range(a, b):
            noise = .72 * noise + rng.uniform(-1.4, 1.4)
            y = round(top + (bottom - top) * (x - a) / (b - a) + noise)
            pic.box(x, y, 1, WATER - y, dark)
            if bottom > top:
                pic.box(x, y, 1, min(WATER - y, (b - x) * 2), light)
            if snow and y < 139:
                depth = int((139 - y) * rng.uniform(.18, .65))
                pic.box(x, y, 1, depth, snow[bottom > top])


def pine(pic, rng, x, base, h, color, rim=None):
    trunk = max(1, h // 22)
    pic.box(x, base - h, 1, h, color)
    pic.box(x - trunk // 2, base - h * 3 // 4, trunk, h * 3 // 4, color)
    for row in range(2, int(h * .92)):
        spread = row * .22 * (.55 + .45 * ((row * 7 / h) % 1))
        left = int(spread * rng.uniform(.75, 1.2))
        right = int(spread * rng.uniform(.75, 1.2))
        y = base - h + row
        pic.box(x - left, y, left + right + 1, 1, color)
        if rim and rng.random() < .6:
            pic.box(x - left, y, max(1, left // 3), 1, rim)


def landscape(pic, rng):
    mountain(pic, rng, [(0,127),(58,146),(111,119),(135,139),(148,134),(196,156),
                         (225,145),(233,148),(276,120),(310,145),(400,115)],
             "965899", "c379ad", ("d88db4", "ffc0b6"))
    mountain(pic, rng, [(0,119),(29,134),(52,111),(65,124),(73,121),(102,149),
                         (119,142),(177,167),(217,155),(233,157),(257,146),
                         (274,150),(312,117),(330,135),(362,109),(400,134)],
             "513d81", "7c539a", ("946baf", "e69abb"))
    for layer, color in enumerate(["392f6a", "242152"]):
        for x in range(WIDTH):
            distance = abs(x - 202) / 202
            y = int(171 + layer * 3 - distance * (34 - layer * 8)
                    + 3 * math.sin(x / 20 + layer * 4))
            pic.box(x, y, 1, WATER - y, color)
            if rng.random() < .56:
                pine(pic, rng, x, y + 1, rng.randint(3, 6 + int(12 * distance)), color)
    stops = [(WATER, "fe99a0"), (182, "b76aa2"), (200, "694a98"), (239, "242054")]
    for y in range(WATER, HEIGHT):
        color = gradient(stops, y)
        pic.box(0, y, WIDTH, 1, color)
        edge = int(130 - (y - WATER) * 2.4 + rng.randrange(-14, 14))
        for x in (0, WIDTH - edge):
            pic.box(x, y, edge, 1, blend(color, "392e76", .7))
        for _ in range(13):
            pic.box(rng.randrange(WIDTH), y, rng.randrange(2, 24), 1,
                    blend(color, rng.choice(["241c55", "ffb5c3"]), rng.uniform(.08, .35)))


def cabin(pic):
    # Gabled front, horizontal timber siding and warm window panes.
    pic.box(292, 173, 46, 21, "552443")
    for y in range(175, 194, 3):
        pic.box(292, y, 46, 1, "331a38")
    pic.box(293, 173, 21, 21, "934051")
    pic.box(320, 155, 5, 11, INK)
    pic.box(319, 155, 7, 2, "462049")
    for i in range(16):
        pic.box(303 - i, 159 + i, 26 + i * 2, 1, "291940")
        pic.box(303 - i, 159 + i, 1 + i * 2, 1, "782f4b")
        pic.box(301 - i, 159 + i, 3, 2, INK)
        pic.box(303 + i, 159 + i, 3, 2, INK)
        pic.box(326 + i, 159 + i, 2, 1, "a04d67")
    pic.box(301, 168, 5, 5, "ffaf54")
    pic.box(303, 168, 1, 5, "753049")
    pic.box(304, 179, 8, 15, "361932")
    pic.box(306, 181, 4, 6, "ffac4d")
    for x in [295, 318, 329]:
        pic.box(x - 1, 178, 9, 11, "301532")
        pic.box(x, 179, 7, 8, "ff9946")
        pic.box(x, 181, 7, 5, "ffdf81")
        pic.box(x + 3, 179, 1, 8, "a83e39")
        pic.box(x, 182, 7, 1, "a83e39")
    pic.box(288, 193, 56, 3, INK)


def shoreline(pic, rng):
    for x in range(241, WIDTH):
        high = min(205, int(202 - (x - 245) * .18 + 2 * math.sin(x / 8)))
        pic.box(x, high, 1, 205 - high + rng.randrange(3), INK)
    for x, h in [(274,26),(283,44),(340,48),(352,63),(362,49),(379,96),(395,81)]:
        pine(pic, rng, x, 196, h, INK, "452353")
    cabin(pic)
    for x, h in [(258,13),(271,24),(345,31),(356,41),(387,76),(399,104)]:
        pine(pic, rng, x, 203, h, "100f2a", "321b44")
    for x in range(WIDTH):
        y = int(209 + x * .21 + 3 * math.sin(x / 11)) if x < 200 else int(221 + (400 - x) * .16)
        pic.box(x, y - rng.randrange(4), 1, 260 - y, "100e28")
    for x, h in [(4,125),(24,93),(44,66),(54,47),(72,36),(89,24),(372,37),(396,63)]:
        pine(pic, rng, x, 228, h, "100e28", "392052")


def background():
    pic = Picture()
    rng = random.Random(24)
    sky(pic, rng)
    landscape(pic, rng)
    shoreline(pic, rng)
    return pic.data


def frame(backdrop, now, twelve_hour=False):
    pic = Picture()
    pic.data[:] = backdrop
    tick = int(now.timestamp())
    for i, (x, y) in enumerate([(29,52),(78,28),(127,15),(260,23),(310,34),
                                (378,60),(47,104),(239,117),(363,12),(369,80)]):
        size = (1, 2, 1, 0, 0, 1)[(tick + i) % 6]
        pic.box(x - size, y, 2 * size + 1, 1, "ffcdcd")
        pic.box(x, y - size, 1, 2 * size + 1, "ffcdcd")
        pic.dot(x, y, CREAM)
    rng = random.Random(42)
    for i in range(68):
        depth = rng.randrange(61)
        x = 197 + rng.randint(-13 - depth // 2, 13 + depth // 2)
        x += round(3 * math.sin(tick * .6 + i))
        pic.box(x, WATER + depth, rng.randrange(2, 12), 1,
                blend("ffcb94", "87529a", depth / 65))
    for i in range(25):
        x = rng.randint(290, 334) + round(2 * math.cos(tick + i))
        pic.box(x, rng.randrange(208, 228), rng.randrange(2, 8), 1,
                rng.choice(["e5826a", "a75070", "ffac65"]))
    time = now.strftime("%I:%M:%S" if twelve_hour else "%H:%M:%S")
    date = f"{DAYS[now.weekday()]}, {now.day:02} {MONTHS[now.month-1]} {now.year}".upper()
    pic.lettering(time, 200, 48, "281850", True)
    pic.lettering(time, 200, 46, "db88a0", True)
    pic.lettering(time, 200, 44, CREAM, True)
    if twelve_hour:
        pic.lettering("AM" if now.hour < 12 else "PM", 344, 85, CREAM)
    pic.lettering(date, 200, 107, "45235e")
    pic.lettering(date, 200, 106, "ffe3da")
    return pic


def main():
    root = tk.Tk()
    root.title("Pixel Lake  •  Digital Clock")
    root.resizable(False, False)
    display = tk.Label(root, borderwidth=0, highlightthickness=0, bg="#11143d")
    display.pack()
    backdrop = background()
    twelve_hour = False
    timer = None

    def update_time():
        nonlocal timer
        now = datetime.now()
        picture = frame(backdrop, now, twelve_hour)
        display.image = tk.PhotoImage(data=picture.ppm(), format="PPM").zoom(2)
        display.configure(image=display.image)
        # Schedule against the next wall-clock second, including time spent drawing.
        remaining = int(now.timestamp()) + 1 - datetime.now().timestamp()
        timer = root.after(max(1, math.ceil(remaining * 1000)), update_time)

    def toggle_format(event):
        nonlocal twelve_hour
        twelve_hour = not twelve_hour
        root.after_cancel(timer)
        update_time()

    root.bind("<space>", toggle_format)
    display.bind("<Button-1>", toggle_format)
    update_time()
    root.mainloop()


if __name__ == "__main__":
    main()
