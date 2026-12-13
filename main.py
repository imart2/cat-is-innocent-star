"""One Image: The Cat Is Innocent — "It Fell On Its Own".

A deterministic, standard-library-only program that draws one 1024x1024
PNG: a decorated Christmas tree lies toppled diagonally across the room,
baubles scattered on the floorboards, while the cat sits in front of it
in a posture of perfect innocence — front paws together, eyes cast
sideways — wearing the tree's gold star crooked on its head and a strand
of tinsel round its neck like a scarf. No words; the star tells the story.

The scene is rasterised by hand at double resolution (filled polygons,
ellipses and thick strokes), box-downsampled for anti-aliased edges, and
encoded as a PNG with zlib/struct, so it runs anywhere Python does.
"""

import math
import os
import struct
import zlib

W = H = 1024
SS = 2
CW, CH = W * SS, H * SS

WALL = (246, 231, 205)
WALL_SHADE = (238, 218, 186)
FLOOR = (176, 118, 74)
FLOOR_DARK = (150, 98, 60)
SKIRT = (226, 204, 172)
PINE = (34, 110, 62)
PINE_DARK = (24, 86, 48)
PINE_LIGHT = (52, 138, 78)
TRUNK = (110, 72, 44)
RED = (206, 44, 54)
RED_DARK = (164, 30, 42)
GOLD = (246, 186, 52)
GOLD_DARK = (214, 148, 30)
BLUE = (64, 110, 196)
CREAM = (255, 246, 226)
CAT = (240, 150, 62)
CAT_DARK = (208, 112, 38)
CAT_LIGHT = (252, 196, 128)
PINK = (246, 150, 160)
INK = (46, 34, 40)
WHITE = (255, 255, 255)
SHADOW = (120, 84, 52)

canvas = bytearray(bytes(WALL) * (CW * CH))


def _put(x, y, color, alpha):
    if 0 <= x < CW and 0 <= y < CH:
        i = (y * CW + x) * 3
        if alpha >= 255:
            canvas[i:i + 3] = bytes(color)
        else:
            a = alpha / 255.0
            canvas[i] = int(canvas[i] * (1 - a) + color[0] * a)
            canvas[i + 1] = int(canvas[i + 1] * (1 - a) + color[1] * a)
            canvas[i + 2] = int(canvas[i + 2] * (1 - a) + color[2] * a)


def rect(x0, y0, x1, y1, color, alpha=255):
    for y in range(int(y0 * SS), int(y1 * SS)):
        for x in range(int(x0 * SS), int(x1 * SS)):
            _put(x, y, color, alpha)


def ellipse(cx, cy, rx, ry, color, alpha=255):
    for y in range(int((cy - ry) * SS), int((cy + ry) * SS) + 1):
        dy = (y / SS - cy) / ry
        if abs(dy) >= 1:
            continue
        half = rx * math.sqrt(1 - dy * dy)
        for x in range(int((cx - half) * SS), int((cx + half) * SS) + 1):
            _put(x, y, color, alpha)


def circle(cx, cy, r, color, alpha=255):
    ellipse(cx, cy, r, r, color, alpha)


def polygon(points, color, alpha=255):
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    n = len(points)
    for y in range(int(min(ys) * SS), int(max(ys) * SS) + 1):
        py = y / SS
        nodes = []
        for i in range(n):
            x0, y0 = points[i]
            x1, y1 = points[(i + 1) % n]
            if (y0 <= py < y1) or (y1 <= py < y0):
                nodes.append(x0 + (py - y0) * (x1 - x0) / (y1 - y0))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            for x in range(int(nodes[i] * SS), int(nodes[i + 1] * SS) + 1):
                _put(x, y, color, alpha)


def stroke(points, width, color, alpha=255):
    """Thick polyline: stamp circles along every segment."""
    r = width / 2.0
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * SS / 2))
        for s in range(steps + 1):
            t = s / steps
            circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, r, color, alpha)


def star(cx, cy, r_out, r_in, tilt_deg, color):
    pts = []
    for i in range(10):
        r = r_out if i % 2 == 0 else r_in
        ang = math.radians(tilt_deg - 90 + i * 36)
        pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    polygon(pts, color)
    return pts


def bauble(cx, cy, r, color):
    circle(cx, cy, r, color)
    circle(cx - r * 0.35, cy - r * 0.35, r * 0.28, WHITE, 200)
    rect(cx - r * 0.22, cy - r - 7, cx + r * 0.22, cy - r + 3, GOLD_DARK)


def room():
    rect(0, 0, W, 768, WALL)
    rect(0, 0, W, 120, WALL_SHADE, 90)
    rect(0, 736, W, 772, SKIRT)
    rect(0, 772, W, H, FLOOR)
    for i, y in enumerate(range(812, H, 54)):
        rect(0, y, W, y + 5, FLOOR_DARK, 160)
    for x in range(90, W, 230):
        rect(x, 772, x + 5, H, FLOOR_DARK, 110)
    # a plain round rug under the scene
    ellipse(512, 912, 470, 96, (198, 70, 66))
    ellipse(512, 912, 428, 82, (214, 92, 84))
    ellipse(512, 912, 372, 66, (198, 70, 66))


def fallen_tree():
    """The tree lies diagonally: stand at lower left, tip upper right."""
    base = (150, 726)
    tip = (668, 238)
    dx, dy = tip[0] - base[0], tip[1] - base[1]
    length = math.hypot(dx, dy)
    ux, uy = dx / length, dy / length      # along the trunk
    px, py = -uy, ux                        # across the trunk

    def at(t, off=0.0):
        return (base[0] + dx * t + px * off, base[1] + dy * t + py * off)

    ellipse(400, 800, 360, 44, SHADOW, 70)
    # trunk, sticking out of the lowest branches
    stroke([at(-0.06), at(0.30)], 34, TRUNK)
    # tipped-over stand, legs in the air
    sx, sy = at(-0.10)
    stroke([(sx - 66, sy + 44), (sx + 30, sy - 30)], 20, RED_DARK)
    stroke([(sx - 20, sy + 70), (sx + 52, sy - 6)], 20, RED)
    circle(sx, sy + 6, 26, RED_DARK)

    # layered foliage tiers, widest at the base
    tiers = [(0.06, 238, PINE_DARK), (0.24, 208, PINE), (0.42, 172, PINE_DARK),
             (0.58, 138, PINE), (0.72, 104, PINE_DARK), (0.84, 72, PINE)]
    for t, half, color in tiers:
        apex = at(t + 0.30)
        left = at(t, -half)
        right = at(t, half)
        # scalloped lower edge: two side points pulled toward the base
        polygon([apex, right, at(t - 0.05, half * 0.45), at(t - 0.02, 0),
                 at(t - 0.05, -half * 0.45), left], color)
    # lighter needles along the top edge of each tier
    for t, half, _ in tiers:
        stroke([at(t + 0.26, -half * 0.18), at(t + 0.05, -half * 0.82)],
               13, PINE_LIGHT, 170)

    # tinsel garland sagging in soft swags down the fallen tree
    garland = []
    for i in range(49):
        t = 0.08 + i * 0.018
        half = 218 - i * 3.6
        garland.append(at(t, half * math.sin(i / 48 * math.pi * 5)))
    stroke(garland, 11, GOLD)
    stroke(garland, 4, GOLD_DARK)

    # ornaments still hanging on
    spots = [(0.16, -120, RED, 27), (0.20, 96, BLUE, 24), (0.34, -70, GOLD, 25),
             (0.38, 130, RED, 26), (0.52, -96, BLUE, 23), (0.56, 62, GOLD, 22),
             (0.68, -44, RED, 21), (0.74, 40, BLUE, 19), (0.86, -16, RED, 17)]
    for t, off, color, r in spots:
        x, y = at(t, off)
        bauble(x, y, r, color)
    # the empty socket at the very tip, where the star used to be
    tx, ty = at(1.02)
    stroke([at(0.97), (tx, ty)], 9, GOLD_DARK)
    circle(tx, ty, 10, GOLD_DARK)

    # escaped baubles on the floorboards
    bauble(238, 856, 30, BLUE)
    bauble(356, 902, 26, GOLD)
    bauble(140, 916, 24, RED)
    bauble(478, 848, 22, RED)


def cat():
    """Sitting primly in front of the wreckage, denying everything."""
    cx = 712
    ellipse(cx, 918, 196, 40, SHADOW, 80)

    # tail curled round the side, tip resting by a red bauble
    stroke([(cx + 128, 856), (cx + 196, 884), (cx + 188, 928),
            (cx + 96, 946), (cx + 6, 940)], 40, CAT)
    stroke([(cx + 178, 900), (cx + 182, 930)], 40, CAT_DARK)
    stroke([(cx + 120, 938), (cx + 84, 942)], 40, CAT_DARK)

    # haunches and upright body
    ellipse(cx - 108, 830, 82, 96, CAT)
    ellipse(cx + 108, 830, 82, 96, CAT)
    ellipse(cx, 726, 148, 186, CAT)
    ellipse(cx, 762, 92, 138, CREAM)          # chest
    for off in (-118, 118):                    # flank stripes
        stroke([(cx + off, 680), (cx + off * 0.82, 724)], 15, CAT_DARK)
        stroke([(cx + off, 756), (cx + off * 0.84, 798)], 15, CAT_DARK)

    # front legs straight down, paws together — the picture of innocence
    for off in (-44, 44):
        ellipse(cx + off, 842, 34, 92, CAT_LIGHT)
        ellipse(cx + off, 924, 42, 26, CREAM)
        stroke([(cx + off - 14, 916), (cx + off - 14, 934)], 5, CAT_DARK)
        stroke([(cx + off + 14, 916), (cx + off + 14, 934)], 5, CAT_DARK)
    bauble(cx - 128, 930, 27, RED)              # one bauble by the paw

    # tinsel worn as a scarf, trailing back toward the tree
    trail = [(cx - 118 + i * -14, 596 + 58 * math.sin(i / 12 * math.pi)
              - i * 2) for i in range(13)]
    stroke(trail, 13, GOLD)
    stroke(trail, 5, GOLD_DARK)
    ellipse(cx, 584, 118, 42, GOLD)
    ellipse(cx, 576, 118, 38, CAT)              # neck over the top of it
    stroke([(cx - 112, 596), (cx - 60, 622), (cx, 628), (cx + 64, 620),
            (cx + 112, 594)], 17, GOLD)
    stroke([(cx + 78, 612), (cx + 96, 700), (cx + 84, 772)], 15, GOLD)
    stroke([(cx + 78, 612), (cx + 96, 700), (cx + 84, 772)], 5, GOLD_DARK)

    # head, held high
    for side in (-1, 1):                        # ears
        polygon([(cx + side * 46, 392), (cx + side * 122, 300),
                 (cx + side * 128, 438)], CAT)
        polygon([(cx + side * 66, 392), (cx + side * 108, 330),
                 (cx + side * 110, 424)], PINK)
    circle(cx, 478, 132, CAT)
    ellipse(cx, 532, 84, 62, CREAM)             # muzzle
    for off in (-44, 0, 44):                    # forehead stripes
        stroke([(cx + off, 356), (cx + off, 398)], 14, CAT_DARK)
    for side in (-1, 1):                        # cheek stripes
        stroke([(cx + side * 128, 492), (cx + side * 92, 504)], 12, CAT_DARK)
        stroke([(cx + side * 124, 536), (cx + side * 90, 540)], 12, CAT_DARK)

    # wide innocent eyes, cast sideways away from the tree
    for side in (-1, 1):
        ex = cx + side * 56
        ellipse(ex, 472, 34, 40, WHITE)
        circle(ex - 15, 462, 17, INK)
        circle(ex - 21, 454, 6, WHITE)
        stroke([(ex - 30, 414), (ex + 28, 406)], 9, CAT_DARK)  # raised brows

    polygon([(cx - 15, 524), (cx + 15, 524), (cx, 542)], PINK)  # nose
    stroke([(cx, 542), (cx, 554)], 6, INK)
    stroke([(cx, 554), (cx - 20, 566), (cx - 38, 556)], 6, INK)  # tiny mouth
    stroke([(cx, 554), (cx + 20, 566), (cx + 38, 556)], 6, INK)
    for side in (-1, 1):                        # whiskers
        for dy in (-16, 2, 20):
            stroke([(cx + side * 62, 536 + dy),
                    (cx + side * 168, 528 + dy * 2)], 5, WHITE, 220)

    # the tree's star, crooked on its head — the whole alibi, undone
    star(cx + 62, 322, 76, 32, 24, GOLD)
    star(cx + 62, 322, 58, 24, 24, (252, 204, 92))
    circle(cx + 62, 322, 13, GOLD_DARK)


def draw():
    room()
    fallen_tree()
    cat()


def downsample():
    out = bytearray(W * H * 3)
    for y in range(H):
        for x in range(W):
            i = (y * W + x) * 3
            for c in range(3):
                total = 0
                for dy in range(SS):
                    row = ((y * SS + dy) * CW + x * SS) * 3 + c
                    for dx in range(SS):
                        total += canvas[row + dx * 3]
                out[i + c] = total // (SS * SS)
    return bytes(out)


def write_png(path, rgb):
    raw = b"".join(b"\x00" + rgb[y * W * 3:(y + 1) * W * 3]
                   for y in range(H))

    def chunk(kind, data):
        return (struct.pack(">I", len(data)) + kind + data
                + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as fh:
        fh.write(png)
    return len(png)


def main():
    draw()
    rgb = downsample()
    os.makedirs("/output", exist_ok=True)
    size = write_png("/output/entry.png", rgb)
    assert size <= 1_048_576, "entry.png over the 1 MiB gate"


if __name__ == "__main__":
    main()
