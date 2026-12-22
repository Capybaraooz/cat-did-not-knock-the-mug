#!/usr/bin/env python3
"""The Cat Clearly Did Not Knock Over That Mug.

A grey tabby sits primly with a tilted halo and wide innocent eyes
looking the other way, beside a tipped-over coffee mug and a spreading
coffee puddle -- while brown pawprints in the spill lead straight
from the mug to its neatly placed front paws.
Drawn with the Python standard library only; writes /output/entry.png.
"""
import math
import os
import struct
import zlib

W = H = 1024
img = bytearray(W * H * 3)

INK = (52, 40, 34)
WALL = (250, 238, 214)
WALL_SHADE = (242, 222, 188)
FLOOR = (176, 124, 84)
FLOOR_DARK = (154, 104, 68)
RUG = (94, 150, 150)
RUG_IN = (112, 168, 166)
GREY = (158, 164, 176)
GREY_DARK = (116, 124, 140)
GREY_LIGHT = (196, 202, 212)
CREAM = (250, 246, 238)
PINK = (240, 150, 160)
GOLD = (250, 200, 70)
COFFEE = (96, 58, 32)
COFFEE_LIGHT = (128, 84, 46)
MUG = (214, 64, 60)
MUG_DARK = (172, 42, 44)
MUG_IN = (120, 30, 32)
GREEN = (90, 160, 100)
WOOD = (122, 79, 50)


def span(y, x1, x2, color):
    if y < 0 or y >= H:
        return
    x1 = max(0, int(round(x1)))
    x2 = min(W - 1, int(round(x2)))
    if x2 < x1:
        return
    row = y * W * 3
    img[row + x1 * 3: row + (x2 + 1) * 3] = bytes(color) * (x2 - x1 + 1)


def rect(x1, y1, x2, y2, color):
    for y in range(int(y1), int(y2) + 1):
        span(y, x1, x2, color)


def ellipse(cx, cy, rx, ry, color):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        span(y, cx - dx, cx + dx, color)


def ring(cx, cy, rx, ry, thick, color):
    for y in range(int(cy - ry - thick), int(cy + ry + thick) + 1):
        for x in range(int(cx - rx - thick), int(cx + rx + thick) + 1):
            v = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if 1.0 <= v <= (1 + thick / min(rx, ry)) ** 2 and 0 <= x < W and 0 <= y < H:
                i = (y * W + x) * 3
                img[i:i + 3] = bytes(color)


def line(x1, y1, x2, y2, thick, color):
    steps = int(max(abs(x2 - x1), abs(y2 - y1))) + 1
    for s in range(steps + 1):
        t = s / steps
        ellipse(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, thick, thick, color)


def triangle(p1, p2, p3, color):
    ys = [p1[1], p2[1], p3[1]]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        xs = []
        for (ax, ay), (bx, by) in ((p1, p2), (p2, p3), (p3, p1)):
            if ay == by:
                continue
            if min(ay, by) <= y <= max(ay, by):
                xs.append(ax + (bx - ax) * (y - ay) / (by - ay))
        if len(xs) >= 2:
            span(y, min(xs), max(xs), color)


def pawprint(cx, cy, s, color):
    ellipse(cx, cy, 16 * s, 12 * s, color)
    for dx, dy in ((-20, -14), (-7, -20), (7, -20), (20, -14)):
        ellipse(cx + dx * s, cy + dy * s, 6 * s, 8 * s, color)


def draw():
    # room: wall, skirting, floor boards, rug
    rect(0, 0, W - 1, 640, WALL)
    rect(0, 600, W - 1, 640, WALL_SHADE)
    rect(0, 640, W - 1, H - 1, FLOOR)
    for x in range(60, W, 170):
        line(x, 648, x - 70, H - 1, 3, FLOOR_DARK)
    ellipse(512, 880, 470, 128, RUG)
    ellipse(512, 880, 410, 104, RUG_IN)
    # window light patch + picture frame on wall
    rect(96, 96, 330, 360, WOOD)
    rect(116, 116, 310, 340, (196, 226, 235))
    ellipse(250, 180, 42, 42, GOLD)
    triangle((116, 340), (210, 230), (310, 340), GREEN)

    # coffee spill first (under cat paws and mug)
    ellipse(700, 862, 250, 62, COFFEE)
    ellipse(640, 848, 180, 46, COFFEE_LIGHT)
    ellipse(880, 910, 90, 26, COFFEE)
    ellipse(520, 906, 70, 20, COFFEE)
    for cx, cy, r in ((905, 845, 14), (455, 858, 11), (815, 942, 16), (600, 936, 10)):
        ellipse(cx, cy, r, r * 0.55, COFFEE)

    # tail curling around the cat's left side, tip up innocently
    for t in range(0, 101):
        a = math.radians(200 - t * 1.55)
        x = 330 + 185 * math.cos(a)
        y = 800 + 105 * math.sin(a)
        ellipse(x, y, 34, 30, GREY)
    ellipse(168, 712, 34, 44, GREY)
    ellipse(168, 682, 30, 26, GREY_LIGHT)
    for i in range(3):
        line(140, 730 + i * 34, 196, 742 + i * 34, 7, GREY_DARK)

    # body: sitting upright, prim
    ellipse(392, 690, 168, 215, GREY)
    ellipse(392, 724, 104, 158, CREAM)
    # haunches
    ellipse(268, 812, 86, 96, GREY)
    ellipse(516, 812, 86, 96, GREY)
    # front legs straight down, paws together
    rect(336, 700, 384, 884, GREY)
    rect(402, 700, 450, 884, GREY)
    ellipse(360, 892, 40, 24, GREY_LIGHT)
    ellipse(426, 892, 40, 24, GREY_LIGHT)
    line(393, 720, 393, 868, 4, GREY_DARK)
    for px in (346, 360, 374, 412, 426, 440):
        line(px, 884, px, 902, 3, GREY_DARK)
    # chest stripes
    for i, y in enumerate((560, 596, 632)):
        line(338, y, 368, y + 10, 7, GREY_DARK)
        line(446, y, 416, y + 10, 7, GREY_DARK)

    # head
    triangle((268, 420), (292, 268), (392, 356), GREY)   # left ear
    triangle((516, 420), (492, 268), (392, 356), GREY)   # right ear
    triangle((292, 396), (306, 306), (362, 362), PINK)
    triangle((492, 396), (478, 306), (422, 362), PINK)
    ellipse(392, 452, 158, 138, GREY)
    ellipse(392, 512, 96, 72, CREAM)                     # muzzle
    # forehead stripes
    for dx in (-52, 0, 52):
        line(392 + dx, 330, 392 + dx, 378, 9, GREY_DARK)
    # wide innocent eyes looking up and away from the mug (to the left)
    for cx in (330, 454):
        ellipse(cx, 448, 34, 40, CREAM)
        ellipse(cx - 16, 430, 15, 20, INK)
        ellipse(cx - 21, 422, 6, 8, CREAM)
    # raised brows
    line(300, 384, 356, 374, 6, GREY_DARK)
    line(428, 374, 484, 384, 6, GREY_DARK)
    # nose + small prim mouth, whistling dot
    triangle((378, 500), (406, 500), (392, 518), PINK)
    line(392, 518, 392, 532, 4, INK)
    ring(392, 548, 13, 13, 5, INK)
    # whiskers
    for dy in (-16, 0, 16):
        line(300, 508 + dy, 196, 496 + dy * 2, 3, GREY_DARK)
        line(484, 508 + dy, 588, 496 + dy * 2, 3, GREY_DARK)
    # tilted halo: stacked ellipse outlines for a rounded band
    for dy in range(-7, 8):
        ring(392, 252 + dy, 96, 24, 2, GOLD)

    # tipped mug on its side, mouth facing the spill (right)
    # body: horizontal cylinder
    rect(640, 742, 812, 856, MUG)
    ellipse(640, 799, 34, 57, MUG_DARK)                  # base
    ellipse(640, 799, 20, 40, MUG)
    ellipse(812, 799, 36, 57, MUG_DARK)                  # rim
    ellipse(812, 799, 24, 44, MUG_IN)
    ellipse(812, 806, 18, 34, COFFEE)                   # coffee inside rim
    rect(640, 742, 812, 766, MUG_DARK)                   # shading band
    # handle sticking up
    ring(706, 714, 44, 38, 14, MUG)
    ellipse(706, 714, 29, 23, WALL)
    # white stripe + heart on mug
    rect(724, 766, 744, 856, CREAM)
    ellipse(676, 800, 15, 15, CREAM)
    ellipse(700, 800, 15, 15, CREAM)
    triangle((663, 806), (713, 806), (688, 842), CREAM)
    # coffee pouring lip to puddle
    triangle((820, 820), (884, 884), (812, 856), COFFEE)

    # damning pawprints: from mug, through spill, to the cat's paws
    pawprint(600, 866, 1.05, COFFEE)
    pawprint(540, 908, 1.0, COFFEE)
    pawprint(482, 880, 0.95, COFFEE)
    ellipse(392, 900, 30, 10, COFFEE_LIGHT)              # wet print under paws

    # motion lines by mug: it *just* fell
    for x, y in ((620, 690), (660, 664), (760, 660)):
        line(x, y, x - 26, y - 40, 6, GREY_DARK)


def write_png(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += img[y * W * 3:(y + 1) * W * 3]

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


def main():
    draw()
    os.makedirs("/output", exist_ok=True)
    write_png("/output/entry.png")
    os.chmod("/output/entry.png", 0o644)
    print("wrote /output/entry.png")


if __name__ == "__main__":
    main()
