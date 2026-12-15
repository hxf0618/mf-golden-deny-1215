# Revision: halo plus ellipsis speech bubble kept as the denial gag;
# side-eye sells it better than any caption would.
"""Deny Everything: a golden retriever in exploded sofa-cushion fluff.

Pure standard library editorial cartoon. A tiny scanline rasterizer draws
bold shapes at 2x supersampling, box-downsamples for soft edges, and writes
a 1024x1024 PNG to /output/entry.png (./entry.png when /output is absent).
No PIL, no fonts, no external assets: the joke is told by the burst cushion,
the drift of fluff, the tilted halo, and one very calm side-eye.
"""
import math
import os
import random
import struct
import zlib

S = 2                      # supersampling factor
W = H = 1024 * S
buf = bytearray(W * H * 3)
rng = random.Random(1215)

INK = (43, 36, 48)
WALL_T, WALL_B = (250, 236, 205), (243, 214, 166)
FLOOR = (176, 122, 79)
FLOOR_D = (150, 100, 62)
RUG, RUG_D = (224, 122, 95), (199, 98, 76)
SOFA, SOFA_L, SOFA_D = (38, 128, 133), (58, 154, 158), (27, 99, 105)
CUSHION = (244, 183, 97)
GOLD, GOLD_L, GOLD_D = (232, 168, 76), (247, 205, 122), (196, 128, 48)
CREAM = (255, 243, 214)
FLUFF, FLUFF_S = (255, 252, 244), (226, 216, 196)
PINK = (244, 160, 140)
HALO = (250, 199, 64)


def span(y, x0, x1, c):
    y = int(y)
    if y < 0 or y >= H:
        return
    x0, x1 = max(0, int(x0)), min(W - 1, int(x1))
    if x1 < x0:
        return
    i = (y * W + x0) * 3
    buf[i:i + (x1 - x0 + 1) * 3] = bytes(c) * (x1 - x0 + 1)


def rect(x0, y0, x1, y1, c):
    for y in range(int(y0 * S), int(y1 * S) + 1):
        span(y, x0 * S, x1 * S, c)


def ellipse(cx, cy, rx, ry, c):
    for y in range(int((cy - ry) * S), int((cy + ry) * S) + 1):
        t = ((y / S) - cy) / ry
        if abs(t) <= 1:
            dx = rx * math.sqrt(1 - t * t)
            span(y, (cx - dx) * S, (cx + dx) * S, c)


def poly(pts, c):
    ys = [p[1] for p in pts]
    for y in range(int(min(ys) * S), int(max(ys) * S) + 1):
        yy = y / S
        xs = []
        for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]):
            if (y1 <= yy < y2) or (y2 <= yy < y1):
                xs.append(x1 + (yy - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for a, b in zip(xs[::2], xs[1::2]):
            span(y, a * S, b * S, c)


def rrect(x0, y0, x1, y1, r, c):
    rect(x0 + r, y0, x1 - r, y1, c)
    rect(x0, y0 + r, x1, y1 - r, c)
    for cx, cy in [(x0 + r, y0 + r), (x1 - r, y0 + r),
                    (x0 + r, y1 - r), (x1 - r, y1 - r)]:
        ellipse(cx, cy, r, r, c)


def rot_ellipse(cx, cy, rx, ry, deg, c):
    a = math.radians(deg)
    pts = []
    for i in range(56):
        t = 2 * math.pi * i / 56
        x, y = rx * math.cos(t), ry * math.sin(t)
        pts.append((cx + x * math.cos(a) - y * math.sin(a),
                    cy + x * math.sin(a) + y * math.cos(a)))
    poly(pts, c)


def line(pts, w, c):
    """Thick polyline: stamp circles along each segment."""
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        n = max(2, int(math.hypot(x2 - x1, y2 - y1) / (w / 3)))
        for i in range(n + 1):
            t = i / n
            ellipse(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, w / 2, w / 2, c)


def arc(cx, cy, rx, ry, a0, a1, w, c):
    pts = [(cx + rx * math.cos(math.radians(a)),
            cy + ry * math.sin(math.radians(a)))
           for a in range(int(a0), int(a1) + 1, 4)]
    line(pts, w, c)


def outlined_ellipse(cx, cy, rx, ry, c, o=5):
    ellipse(cx, cy, rx + o, ry + o, INK)
    ellipse(cx, cy, rx, ry, c)


def outlined_rrect(x0, y0, x1, y1, r, c, o=5):
    rrect(x0 - o, y0 - o, x1 + o, y1 + o, r + o, INK)
    rrect(x0, y0, x1, y1, r, c)


def puff(cx, cy, r):
    """One cloud of cushion stuffing: shadowed white lobes."""
    cx += rng.uniform(-0.08, 0.08) * r
    cy += rng.uniform(-0.08, 0.08) * r
    for dx, dy, rr in [(-0.55, 0.15, 0.62), (0.55, 0.15, 0.62),
                       (0, -0.3, 0.72), (-0.25, 0.35, 0.55),
                       (0.3, 0.35, 0.55)]:
        ellipse(cx + dx * r, cy + dy * r + 3, rr * r, rr * r * 0.82, FLUFF_S)
    for dx, dy, rr in [(-0.55, 0.1, 0.62), (0.55, 0.1, 0.62),
                       (0, -0.35, 0.72), (-0.25, 0.3, 0.55),
                       (0.3, 0.3, 0.55)]:
        ellipse(cx + dx * r, cy + dy * r, rr * r, rr * r * 0.82, FLUFF)


def background():
    for y in range(0, 812 * S):
        t = y / (812 * S)
        c = tuple(int(WALL_T[i] + (WALL_B[i] - WALL_T[i]) * t)
                  for i in range(3))
        span(y, 0, W - 1, c)
    rect(0, 812, 1024, 1024, FLOOR)
    for x in range(60, 1024, 128):          # floorboards
        line([(x, 816), (x - 40, 1024)], 4, FLOOR_D)
    line([(0, 812), (1024, 812)], 6, FLOOR_D)
    ellipse(512, 912, 448, 96, RUG_D)       # rug
    ellipse(512, 906, 432, 88, RUG)
    ellipse(512, 906, 360, 64, (233, 140, 108))
    # Crooked picture of a bone: even the wall felt it.
    rot_ellipse(168, 168, 92, 72, -9, INK)
    rot_ellipse(168, 168, 82, 62, -9, (255, 248, 230))
    line([(128, 190), (205, 148)], 17, CUSHION)
    for cx, cy in [(122, 182), (134, 200), (200, 140), (212, 158)]:
        ellipse(cx, cy, 15, 15, CUSHION)


def sofa():
    for x in (168, 824):                    # legs
        rect(x, 782, x + 30, 838, (90, 58, 40))
    outlined_rrect(118, 318, 906, 660, 70, SOFA)          # back
    for x0 in (150, 392, 634):                            # back cushions
        outlined_rrect(x0, 348, x0 + 240, 612, 46, SOFA_L, 4)
    outlined_rrect(118, 622, 906, 800, 40, SOFA_D)        # seat base
    # Surviving seat cushions, left and right of the crime scene.
    outlined_rrect(196, 596, 392, 700, 34, SOFA_L, 4)
    outlined_rrect(632, 596, 828, 700, 34, SOFA_L, 4)
    # The exploded middle cushion: dark crater, torn flaps flying open.
    ellipse(512, 662, 196, 72, INK)
    ellipse(512, 658, 186, 64, (74, 52, 48))
    for pts in [[(348, 640), (300, 566), (392, 606)],
                [(676, 640), (728, 560), (634, 604)],
                [(420, 706), (392, 772), (478, 724)],
                [(604, 706), (638, 770), (548, 724)]]:
        poly([(x, y + 5) for x, y in pts], INK)
        poly(pts, SOFA_L)
    # Arms on top, plump and innocent.
    outlined_rrect(84, 462, 224, 792, 62, SOFA)
    outlined_rrect(800, 462, 940, 792, 62, SOFA)
    ellipse(154, 512, 52, 34, SOFA_L)
    ellipse(870, 512, 52, 34, SOFA_L)
    # A throw pillow that survived, barely.
    for rr, cc in [(66, INK), (58, CUSHION)]:
        a = math.radians(-14)
        pts = []
        for dx, dy in [(-rr, -rr * 0.85), (rr, -rr * 0.85),
                       (rr, rr * 0.85), (-rr, rr * 0.85)]:
            pts.append((262 + dx * math.cos(a) - dy * math.sin(a),
                        560 + dx * math.sin(a) + dy * math.cos(a)))
        poly(pts, cc)
    ellipse(262, 560, 8, 8, RUG_D)


def dog():
    # Tail curling out of the wreckage, wagging at nobody in particular.
    arc(660, 690, 96, 62, -30, 130, 44, INK)
    arc(660, 690, 96, 62, -30, 130, 34, GOLD)
    arc(660, 690, 96, 62, 60, 130, 34, GOLD_L)
    # Haunches planted squarely in the crater.
    outlined_ellipse(398, 668, 92, 82, GOLD)
    outlined_ellipse(626, 668, 92, 82, GOLD)
    # Chest up, proud as a statue.
    poly([(428, 470), (596, 470), (640, 712), (384, 712)], INK)
    poly([(436, 478), (588, 478), (628, 704), (396, 704)], GOLD)
    ellipse(512, 596, 62, 108, GOLD_L)      # cream chest blaze
    # Front legs straight down into the fluff, paws neatly together.
    for x in (452, 540):
        outlined_rrect(x, 596, x + 34, 738, 16, GOLD_L, 4)
        outlined_ellipse(x + 17, 744, 34, 20, GOLD_L, 4)
        line([(x + 6, 736), (x + 6, 750)], 4, GOLD_D)
        line([(x + 28, 736), (x + 28, 750)], 4, GOLD_D)
    # Ears: long, floppy, unbothered.
    rot_ellipse(372, 402, 52, 118, 14, INK)
    rot_ellipse(372, 402, 44, 110, 14, GOLD_D)
    rot_ellipse(652, 402, 52, 118, -14, INK)
    rot_ellipse(652, 402, 44, 110, -14, GOLD_D)
    # Head held high.
    outlined_ellipse(512, 368, 152, 138, GOLD, 6)
    ellipse(512, 300, 108, 62, GOLD_L)      # sunny forehead
    ellipse(408, 448, 34, 20, PINK)         # blush: pure innocence
    ellipse(616, 448, 34, 20, PINK)
    # Muzzle, nose, and the smallest possible smug smile.
    outlined_ellipse(512, 442, 86, 60, CREAM, 4)
    outlined_ellipse(512, 412, 34, 24, INK, 0)
    ellipse(500, 404, 11, 7, (120, 110, 125))
    line([(512, 434), (512, 452)], 6, INK)
    line([(478, 462), (522, 466)], 6, INK)  # flat, unimpressed
    arc(522, 452, 26, 16, 25, 95, 6, INK)   # right corner lifts: smug
    # Side-eye: pupils slid hard left, lids half lowered. Who, me?
    for cx in (448, 576):
        outlined_ellipse(cx, 356, 27, 30, (255, 255, 255), 4)
        ellipse(cx - 12, 360, 13, 16, INK)
        ellipse(cx - 16, 352, 5, 6, (255, 255, 255))
        ellipse(cx, 338, 29, 20, GOLD)             # heavy lid, half-mast
        arc(cx, 340, 28, 22, 15, 165, 6, INK)      # lid line
        arc(cx, 330, 34, 20, 195, 345, 7, GOLD_D)  # raised brow
    # One piece of evidence stuck to the forehead.
    puff(588, 252, 30)
    # Tilted halo: the denial, made visible.
    arc(512, 196, 74, 20, 0, 360, 15, INK)
    arc(512, 196, 74, 20, 0, 360, 9, HALO)


def fluff_storm():
    # Torn cushion flaps still flapping open either side of the dog.
    for pts in [[(356, 700), (292, 622), (398, 648)],
                [(668, 700), (734, 618), (628, 646)]]:
        poly([(x, y + 5) for x, y in pts], INK)
        poly(pts, SOFA_L)
    # Zigzag of the burst seam across the sofa front.
    line([(408, 786), (448, 766), (488, 788), (528, 766),
          (568, 788), (608, 768)], 6, INK)
    # Stuffing mound the dog is enthroned on.
    for cx, cy, r in [(386, 730, 52), (464, 752, 58), (556, 754, 58),
                      (634, 730, 52), (512, 730, 54)]:
        puff(cx, cy, r)
    # Paws planted on top of the evidence, neatly together.
    for x in (452, 540):
        outlined_ellipse(x + 17, 724, 32, 18, GOLD, 4)
        line([(x + 8, 718), (x + 8, 728)], 4, GOLD_D)
        line([(x + 26, 718), (x + 26, 728)], 4, GOLD_D)
    # Drifts on arms, seat and floor; a trail leading away.
    for cx, cy, r in [(150, 492, 40), (876, 486, 44), (268, 668, 46),
                      (758, 662, 50), (180, 846, 58), (330, 892, 66),
                      (700, 884, 70), (856, 842, 54), (512, 930, 60),
                      (96, 760, 40), (928, 756, 42)]:
        puff(cx, cy, r)
    # Airborne fluff still settling, with little motion arcs.
    for _ in range(46):
        cx = rng.uniform(70, 954)
        cy = rng.uniform(120, 640)
        if 350 < cx < 674 and 210 < cy < 540:
            continue                        # keep the face clear
        puff(cx, cy, rng.uniform(11, 26))
    for cx, cy in [(250, 300), (770, 330), (310, 470), (724, 500)]:
        arc(cx, cy, 34, 14, 200, 330, 5, (196, 160, 110))
    # Speech bubble: three dots. That is the whole statement.
    poly([(668, 268), (724, 196), (756, 262)], INK)
    poly([(676, 262), (728, 206), (748, 256)], (255, 255, 255))
    outlined_ellipse(806, 168, 104, 72, (255, 255, 255), 5)
    for i, cx in enumerate((756, 806, 856)):
        ellipse(cx, 168 + (6 if i == 1 else 0), 11, 11, INK)


def downsample():
    out = bytearray(1024 * 1024 * 3)
    for y in range(1024):
        r0, r1 = (2 * y) * W * 3, (2 * y + 1) * W * 3
        o = y * 1024 * 3
        for x in range(1024):
            i0, i1 = r0 + 6 * x, r1 + 6 * x
            j = o + 3 * x
            out[j] = (buf[i0] + buf[i0 + 3] + buf[i1] + buf[i1 + 3]) >> 2
            out[j + 1] = (buf[i0 + 1] + buf[i0 + 4] +
                          buf[i1 + 1] + buf[i1 + 4]) >> 2
            out[j + 2] = (buf[i0 + 2] + buf[i0 + 5] +
                          buf[i1 + 2] + buf[i1 + 5]) >> 2
    return out


def write_png(path, pixels):
    raw = b"".join(b"\x00" + bytes(pixels[y * 3072:(y + 1) * 3072])
                   for y in range(1024))

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data +
                struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n" +
           chunk(b"IHDR", struct.pack(">IIBBBBB", 1024, 1024, 8, 2, 0, 0, 0)) +
           chunk(b"IDAT", zlib.compress(raw, 6)) +
           chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    background()
    sofa()
    dog()
    fluff_storm()
    out = "/output/entry.png"
    try:
        os.makedirs("/output", exist_ok=True)
    except OSError:
        out = "entry.png"
    size = write_png(out, downsample())
    print(f"wrote 1024x1024 PNG ({size} bytes) to {out}")


if __name__ == "__main__":
    main()
