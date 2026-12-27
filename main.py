#!/usr/bin/env python3
"""Eight Arms, One Ramen Pot — a pure-stdlib flat illustration.

Draws a focused octopus ramen chef whose eight arms each do a different
kitchen job, and writes a deterministic 1024x1024 PNG.
Only the Python standard library is used (zlib + struct for PNG output).

Finisher note: every arm stays readable at thumbnail size - ladle, chopsticks,
served bowl, egg, nori, sauce bottle, bell and towel each read as one clear
silhouette against the warm amber kitchen. Stdlib only, deterministic.
"""
import math
import os
import struct
import zlib

W = H = 1024

# ---------------------------------------------------------------- palette
INK    = (62, 32, 54)      # dark plum outline
CORAL  = (244, 114, 106)   # octopus
CORAL_D = (214, 80, 84)
CORAL_L = (255, 160, 140)
CREAM  = (255, 243, 214)
WHITE  = (255, 252, 244)
RED    = (203, 52, 54)
AMBER  = (255, 176, 72)
GOLD   = (255, 205, 92)
WOOD   = (146, 84, 48)
WOOD_D = (104, 56, 34)
WOOD_L = (186, 116, 64)
INDIGO = (44, 62, 110)
TEAL   = (38, 128, 124)
GREEN  = (92, 168, 84)
NOODLE = (250, 214, 120)
BROTH  = (238, 154, 62)
NORI   = (34, 72, 58)
EGG_Y  = (255, 176, 40)
STEEL  = (120, 128, 140)
STEEL_D = (74, 80, 94)

buf = bytearray(W * H * 3)


def _set(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i:i + 3] = bytes(c)


def _blend(x, y, c, a):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i]     = int(buf[i]     * (1 - a) + c[0] * a)
        buf[i + 1] = int(buf[i + 1] * (1 - a) + c[1] * a)
        buf[i + 2] = int(buf[i + 2] * (1 - a) + c[2] * a)


def rect(x0, y0, x1, y1, c):
    x0, y0 = max(0, int(x0)), max(0, int(y0))
    x1, y1 = min(W - 1, int(x1)), min(H - 1, int(y1))
    row = bytes(c) * (x1 - x0 + 1)
    for y in range(y0, y1 + 1):
        i = (y * W + x0) * 3
        buf[i:i + len(row)] = row


def ellipse(cx, cy, rx, ry, c, a=1.0):
    for y in range(max(0, int(cy - ry)), min(H - 1, int(cy + ry)) + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        x0, x1 = max(0, int(cx - dx)), min(W - 1, int(cx + dx))
        if a >= 1.0:
            row = bytes(c) * (x1 - x0 + 1)
            i = (y * W + x0) * 3
            buf[i:i + len(row)] = row
        else:
            for x in range(x0, x1 + 1):
                _blend(x, y, c, a)


def circle(cx, cy, r, c, a=1.0):
    ellipse(cx, cy, r, r, c, a)


def ring(cx, cy, rx, ry, c, width=6):
    ellipse(cx, cy, rx, ry, c)
    ellipse(cx, cy, rx - width, ry - width, buf_bg_at(cx, cy))


def buf_bg_at(x, y):
    i = (int(y) * W + int(x)) * 3
    return tuple(buf[i:i + 3])


def poly(pts, c, a=1.0):
    ys = [p[1] for p in pts]
    for y in range(max(0, int(min(ys))), min(H - 1, int(max(ys))) + 1):
        xs = []
        n = len(pts)
        for i in range(n):
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            x0, x1 = max(0, int(xs[i])), min(W - 1, int(xs[i + 1]))
            if a >= 1.0:
                row = bytes(c) * (x1 - x0 + 1)
                j = (y * W + x0) * 3
                buf[j:j + len(row)] = row
            else:
                for x in range(x0, x1 + 1):
                    _blend(x, y, c, a)


def _seg(x0, y0, x1, y1, r, c, a):
    minx, maxx = int(min(x0, x1) - r - 1), int(max(x0, x1) + r + 1)
    miny, maxy = int(min(y0, y1) - r - 1), int(max(y0, y1) + r + 1)
    dx, dy = x1 - x0, y1 - y0
    L2 = dx * dx + dy * dy or 1.0
    for y in range(max(0, miny), min(H - 1, maxy) + 1):
        for x in range(max(0, minx), min(W - 1, maxx) + 1):
            t = max(0.0, min(1.0, ((x - x0) * dx + (y - y0) * dy) / L2))
            px, py = x0 + t * dx, y0 + t * dy
            if (x - px) ** 2 + (y - py) ** 2 <= r * r:
                if a >= 1.0:
                    _set(x, y, c)
                else:
                    _blend(x, y, c, a)


def line(pts, width, c, a=1.0):
    r = width / 2.0
    for i in range(len(pts) - 1):
        _seg(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], r, c, a)
    for p in pts:
        circle(p[0], p[1], r, c, a)


def curve(p0, p1, p2, n=24):
    pts = []
    for i in range(n + 1):
        t = i / n
        x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0]
        y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]
        pts.append((x, y))
    return pts


def outlined_ellipse(cx, cy, rx, ry, c, ow=7):
    ellipse(cx, cy, rx + ow, ry + ow, INK)
    ellipse(cx, cy, rx, ry, c)


def outlined_poly(pts, c, ow=10):
    line(pts + [pts[0]], ow, INK)
    poly(pts, c)


# ---------------------------------------------------------------- scene parts
def background():
    top, mid, bot = (255, 214, 150), (252, 168, 96), (214, 106, 66)
    for y in range(H):
        if y < 560:
            t = y / 560
            c = tuple(int(top[i] + (mid[i] - top[i]) * t) for i in range(3))
        else:
            t = (y - 560) / (H - 560)
            c = tuple(int(mid[i] + (bot[i] - mid[i]) * t) for i in range(3))
        rect(0, y, W - 1, y, c)
    # warm glow behind the chef
    for r, a in ((430, 0.10), (340, 0.12), (255, 0.14)):
        circle(512, 430, r, (255, 236, 180), a)
    # back wall panels
    for x in range(0, W, 128):
        rect(x, 150, x + 4, 720, (232, 140, 82))


def noren():
    # indigo curtain across the top with cream circles (no text)
    rect(0, 0, W - 1, 128, INDIGO)
    rect(0, 118, W - 1, 132, INK)
    for i in range(6):
        x = i * 176
        rect(x, 0, x + 8, 128, (34, 48, 88))
        circle(x + 88, 62, 34, CREAM)
        circle(x + 88, 62, 22, INDIGO)
        circle(x + 88, 62, 10, CREAM)
    # scalloped lower edge of each panel
    for i in range(6):
        x = i * 176
        ellipse(x + 88, 128, 84, 26, INDIGO)
        line(curve((x + 6, 128), (x + 88, 162), (x + 170, 128)), 7, INK)


def lantern(cx, cy, r, c):
    for rr, a in ((r * 2.1, 0.10), (r * 1.6, 0.13), (r * 1.25, 0.16)):
        circle(cx, cy, rr, (255, 220, 140), a)
    line([(cx, 120), (cx, cy - r - 14)], 6, INK)
    outlined_ellipse(cx, cy, r * 0.82, r, c, 6)
    for k in (-0.55, -0.28, 0, 0.28, 0.55):
        pts = curve((cx + k * r * 0.8, cy - r * 0.92),
                    (cx + k * r * 1.15, cy),
                    (cx + k * r * 0.8, cy + r * 0.92))
        line(pts, 4, (160, 60, 40), 0.55)
    rect(cx - 22, cy - r - 16, cx + 22, cy - r + 2, INK)
    rect(cx - 22, cy + r - 2, cx + 22, cy + r + 14, INK)
    line([(cx, cy + r + 14), (cx, cy + r + 44)], 5, RED)
    circle(cx, cy + r + 50, 8, RED)


def shelf(x, y, w):
    rect(x - 8, y, x + w + 8, y + 14, WOOD_D)
    rect(x - 8, y, x + w + 8, y + 5, WOOD_L)
    jars = [(TEAL, 30, 52), (RED, 24, 40), (GOLD, 28, 58), (GREEN, 22, 38)]
    cx = x + 26
    for c, jw, jh in jars:
        if cx + jw > x + w:
            break
        rect(cx - jw // 2 - 4, y - jh - 4, cx + jw // 2 + 4, y, INK)
        rect(cx - jw // 2, y - jh, cx + jw // 2, y, c)
        rect(cx - jw // 2, y - jh, cx + jw // 2, y - jh + 10, CREAM)
        cx += jw + 34


def menu_board(x, y):
    rect(x - 6, y - 6, x + 118, y + 150, INK)
    rect(x, y, x + 112, y + 144, CREAM)
    rect(x, y, x + 112, y + 34, RED)
    circle(x + 56, y + 17, 11, CREAM)
    for i, wlen in enumerate((84, 62, 84, 48)):
        rect(x + 14, y + 52 + i * 24, x + 14 + wlen, y + 62 + i * 24, (150, 110, 90))
        circle(x + 96, y + 57 + i * 24, 7, AMBER)


def steam(cx, cy, scale=1.0, a=0.75):
    for dx, ph in ((-34, 0), (0, 18), (34, 6)):
        pts = []
        for i in range(25):
            t = i / 24
            pts.append((cx + dx * scale + 16 * scale * math.sin(t * 5.2 + ph),
                        cy - t * 120 * scale))
        line(pts, 13 * scale, WHITE, a * 0.55)
        line(pts, 7 * scale, WHITE, a)


def bowl(cx, cy, r, body=INDIGO, rim=RED):
    """A ramen bowl seen slightly from above; cy = centre of the rim ellipse."""
    # body
    pts = [(cx - r, cy), (cx + r, cy),
           (cx + r * 0.62, cy + r * 0.78), (cx - r * 0.62, cy + r * 0.78)]
    outlined_poly(pts, body, 11)
    ellipse(cx, cy + r * 0.80, r * 0.46, r * 0.13, body)
    line(curve((cx - r * 0.46, cy + r * 0.80), (cx, cy + r * 0.98),
               (cx + r * 0.46, cy + r * 0.80)), 7, INK)
    # rim + broth
    outlined_ellipse(cx, cy, r, r * 0.34, rim, 7)
    ellipse(cx, cy, r * 0.88, r * 0.27, BROTH)
    # noodle swirls
    for dx, dy, rr in ((-0.38, 0.02, 0.30), (0.05, 0.10, 0.34), (0.42, -0.02, 0.26)):
        ellipse(cx + dx * r, cy + dy * r, rr * r, rr * r * 0.42, NOODLE)
        ellipse(cx + dx * r, cy + dy * r, rr * r * 0.55, rr * r * 0.22, BROTH)
    # egg halves
    for dx in (-0.55, 0.58):
        ellipse(cx + dx * r, cy - r * 0.05, r * 0.20, r * 0.13, WHITE)
        ellipse(cx + dx * r, cy - r * 0.05, r * 0.11, r * 0.075, EGG_Y)
    # narutomaki swirl
    circle(cx + r * 0.18, cy - r * 0.13, r * 0.14, WHITE)
    pts = []
    for i in range(30):
        t = i / 29
        ang = t * 4.6 * math.pi
        rad = r * 0.11 * t
        pts.append((cx + r * 0.18 + rad * math.cos(ang),
                    cy - r * 0.13 + rad * math.sin(ang) * 0.8))
    line(pts, max(3, r * 0.045), (240, 110, 150))
    # nori sheet standing at the back
    outlined_poly([(cx - r * 0.78, cy - r * 0.10), (cx - r * 0.38, cy - r * 0.16),
                   (cx - r * 0.34, cy - r * 0.62), (cx - r * 0.74, cy - r * 0.56)],
                  NORI, 8)
    # green onions
    for dx, dy in ((-0.2, -0.12), (0.32, 0.12), (-0.05, 0.16), (0.62, 0.08)):
        circle(cx + dx * r, cy + dy * r, r * 0.055, GREEN)
        circle(cx + dx * r, cy + dy * r, r * 0.028, CREAM)


def arm(pts, width=52):
    """One octopus arm: dark outline pass, coral pass, pale suckers."""
    smooth = []
    for i in range(len(pts) - 1):
        p0 = pts[max(0, i - 1)]
        p1, p2 = pts[i], pts[i + 1]
        p3 = pts[min(len(pts) - 1, i + 2)]
        for j in range(14):
            t = j / 14
            x = 0.5 * ((2 * p1[0]) + (-p0[0] + p2[0]) * t +
                       (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t * t +
                       (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t ** 3)
            y = 0.5 * ((2 * p1[1]) + (-p0[1] + p2[1]) * t +
                       (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t * t +
                       (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t ** 3)
            smooth.append((x, y))
    smooth.append(pts[-1])
    line(smooth, width + 14, INK)
    line(smooth, width, CORAL)
    line([(x, y - width * 0.18) for x, y in smooth[::2]], width * 0.34, CORAL_L, 0.5)
    # suckers along the underside
    for i in range(10, len(smooth) - 4, 9):
        x, y = smooth[i]
        circle(x, y + width * 0.22, width * 0.13, CREAM, 0.9)
        circle(x, y + width * 0.22, width * 0.06, CORAL_D, 0.8)
    return smooth[-1]


def counter():
    rect(0, 724, W - 1, H - 1, WOOD)
    rect(0, 724, W - 1, 756, WOOD_L)
    rect(0, 724, W - 1, 734, INK)
    for y in (800, 872, 944):
        rect(0, y, W - 1, y + 6, WOOD_D)
    for x in range(60, W, 170):
        rect(x, 762, x + 5, H - 1, (122, 68, 40))
    # front banner strip with simple circles
    rect(0, 952, W - 1, H - 1, INDIGO)
    rect(0, 952, W - 1, 960, INK)
    for i in range(7):
        cx = 80 + i * 145
        circle(cx, 990, 22, CREAM)
        circle(cx, 990, 13, RED)
        circle(cx, 990, 6, CREAM)


def pot(cx, cy, r):
    outlined_poly([(cx - r, cy), (cx + r, cy),
                   (cx + r * 0.86, cy + r * 1.05), (cx - r * 0.86, cy + r * 1.05)],
                  STEEL, 12)
    rect(cx - r * 0.86, cy + r * 0.55, cx + r * 0.86, cy + r * 0.68, STEEL_D)
    outlined_ellipse(cx, cy, r, r * 0.30, STEEL_D, 7)
    ellipse(cx, cy, r * 0.88, r * 0.24, BROTH)
    for dx, dy in ((-0.4, 0), (0.1, 0.06), (0.45, -0.04)):
        ellipse(cx + dx * r, cy + dy * r, r * 0.24, r * 0.09, NOODLE)
    circle(cx - r - 14, cy + r * 0.3, 17, STEEL_D)
    circle(cx + r + 14, cy + r * 0.3, 17, STEEL_D)


def head():
    # body mass behind the counter
    outlined_ellipse(512, 640, 215, 165, CORAL, 8)
    # apron
    outlined_poly([(412, 560), (612, 560), (648, 760), (376, 760)], CREAM, 10)
    rect(412, 560, 612, 592, RED)
    # little ramen-bowl emblem on the apron
    outlined_poly([(462, 656), (562, 656), (538, 700), (486, 700)], INDIGO, 8)
    ellipse(512, 656, 50, 15, RED)
    ellipse(512, 656, 40, 10, BROTH)
    line(curve((486, 640), (500, 622), (492, 606)), 7, STEEL)
    line(curve((524, 640), (538, 622), (530, 606)), 7, STEEL)
    # head dome
    outlined_ellipse(512, 398, 198, 182, CORAL, 8)
    ellipse(448, 300, 96, 62, CORAL_L, 0.55)
    for dx, dy, r in ((-150, -60, 17), (158, -40, 14), (-128, 62, 12), (140, 78, 15)):
        circle(512 + dx, 398 + dy, r, CORAL_D, 0.45)
    # hachimaki headband: a thick arc hugging the forehead
    arc = []
    for i in range(41):
        t = i / 40
        ang = math.pi * (0.80 - 0.60 * t)
        arc.append((512 + 188 * math.cos(ang), 412 - 168 * math.sin(ang)))
    line(arc, 64, INK)
    line(arc, 46, WHITE)
    circle(512, 244, 24, RED)
    line(curve((492, 228), (512, 219), (532, 228)), 6, (255, 170, 150))
    # knot + two narrow ribbon tails streaming to the right
    outlined_poly([(658, 296), (782, 332), (766, 362), (664, 332)], WHITE, 8)
    outlined_poly([(662, 330), (776, 392), (748, 416), (668, 364)], WHITE, 8)
    line([(742, 324), (730, 354)], 10, RED)
    line([(736, 382), (716, 402)], 10, RED)
    circle(662, 322, 20, WHITE)
    line(curve((648, 310), (662, 322), (676, 310)), 6, INK)
    # determined brows, eyes glancing right (toward the noodles)
    line([(392, 420), (458, 442)], 15, INK)
    line([(566, 442), (632, 420)], 15, INK)
    for cx in (428, 596):
        outlined_ellipse(cx, 472, 34, 40, WHITE, 6)
        circle(cx + 15, 476, 17, INK)
        circle(cx + 21, 468, 6, WHITE)
    # small open focused mouth + cheeks
    outlined_ellipse(512, 548, 26, 31, (120, 40, 52), 6)
    ellipse(512, 562, 16, 13, (240, 120, 130))
    ellipse(384, 530, 34, 20, (255, 130, 120), 0.75)
    ellipse(640, 530, 34, 20, (255, 130, 120), 0.75)
    # sweat drops of effort
    for cx, cy in ((296, 420), (734, 430)):
        poly([(cx, cy - 26), (cx + 15, cy + 8), (cx - 15, cy + 8)], (140, 205, 240))
        circle(cx, cy + 8, 15, (140, 205, 240))
        circle(cx - 5, cy + 2, 5, WHITE)


def draw():
    background()
    noren()
    shelf(28, 486, 180)
    menu_board(30, 196)
    menu_board(882, 196)
    lantern(238, 252, 52, RED)
    lantern(786, 252, 52, AMBER)

    # ---- eight arms, back layer first -------------------------------------
    # (5) left arm up, holding a nori sheet high
    arm([(372, 540), (252, 462), (176, 384), (158, 322)], 50)
    # (2) right arm up with chopsticks lifting noodles
    arm([(652, 540), (752, 456), (812, 386), (824, 322)], 50)
    # (1) left arm arched over the big pot, ladling
    arm([(362, 606), (268, 536), (212, 552)], 54)
    head()
    # (6) right arm gripping a squeeze bottle over the served bowl
    arm([(650, 636), (742, 612), (768, 556)], 54)

    # ---- props held by the back arms --------------------------------------
    # nori sheet in arm 5's tip (tip peeks out below the sheet)
    outlined_poly([(96, 190), (204, 172), (220, 300), (112, 320)], NORI, 10)
    for i in range(4):
        line([(118 + i * 27, 198), (132 + i * 27, 308)], 5, (70, 120, 96))
    for cx, cy in ((140, 240), (176, 268), (152, 292)):
        circle(cx, cy, 5, (110, 160, 130))
    # bowl the noodles are lifted from, on a wall shelf at the right
    rect(792, 590, 972, 608, WOOD_L)
    line([(792, 590), (972, 590)], 6, INK)
    line([(792, 608), (972, 608)], 6, INK)
    poly([(816, 608), (842, 608), (816, 646)], WOOD_D)
    poly([(922, 608), (948, 608), (948, 646)], WOOD_D)
    bowl(882, 536, 88, TEAL, GOLD)
    # chopsticks + lifted noodles (arm 2)
    line([(824, 322), (902, 238)], 11, WOOD_D)
    line([(824, 322), (932, 284)], 11, WOOD_D)
    for i, dx in enumerate(range(-36, 42, 13)):
        pts = [(888 + dx, 266 + abs(dx) // 3)]
        for j in range(1, 13):
            t = j / 12
            pts.append((888 + dx + 9 * math.sin(t * 7 + i), 266 + t * 228))
        line(pts, 8, NOODLE)
    steam(882, 492, 0.7)

    # ---- counter + foreground ---------------------------------------------
    counter()
    # big pot on the left of the counter (arm 1 ladles it)
    pot(164, 652, 116)
    steam(140, 614, 0.95)
    line([(212, 552), (248, 636)], 13, WOOD_D)          # ladle handle
    outlined_ellipse(254, 652, 30, 20, STEEL_D, 6)      # ladle cup
    ellipse(254, 646, 22, 12, BROTH)

    # squeeze bottle (arm 6), inverted, sauce falling to the served bowl
    outlined_poly([(762, 462), (832, 462), (838, 564), (756, 564)], RED, 9)
    poly([(776, 564), (818, 564), (797, 606)], GOLD)
    circle(797, 612, 8, INK)
    rect(764, 492, 830, 526, CREAM)
    circle(797, 509, 11, RED)
    # (the sauce stream itself is drawn later, over the serving arm)

    # folded towel on the counter before the wiping arm arrives
    outlined_ellipse(768, 904, 96, 44, (120, 190, 220), 8)
    ellipse(768, 896, 76, 30, (160, 214, 238))
    for dx in (-48, -16, 16, 48):
        line(curve((768 + dx, 872), (768 + dx + 8, 900), (768 + dx, 928)), 6, WHITE)
    line([(596, 916), (672, 908)], 8, WHITE, 0.5)
    line([(616, 936), (700, 928)], 8, WHITE, 0.4)

    # ---- remaining four arms over the counter ------------------------------
    # (4) left arm cracking an egg over the left bowl
    arm([(392, 700), (304, 744), (268, 702)], 50)
    # (7) arm reaching across the front to ring the service bell
    arm([(452, 706), (336, 802), (216, 872), (142, 868)], 46)
    # (8) arm wiping the counter, tip pressed on the towel
    arm([(584, 724), (652, 820), (752, 886)], 52)
    # (3) right arm serving a finished bowl across the counter
    arm([(642, 692), (762, 724), (850, 718)], 54)

    # three steaming bowls on the counter
    bowl(292, 810, 106, INDIGO, RED)
    bowl(585, 848, 118, TEAL, GOLD)
    steam(292, 764, 0.85)
    steam(560, 800, 0.9)
    # served bowl in arm 3's tip, pushed toward the viewer
    bowl(882, 742, 100, RED, CREAM)
    steam(852, 700, 0.6)
    # sauce swirl from arm 6's bottle into the served bowl
    pts = [(797 + 13 * math.sin(i * 1.7), 622 + i * 11) for i in range(9)]
    line(pts, 6, (150, 70, 40))
    circle(802, 724, 7, (150, 70, 40))

    # egg being cracked (arm 4): two shell cups + falling yolk
    for sx, flip in ((240, -1), (298, 1)):
        pts = [(sx + flip * 34 * math.cos(math.pi * i / 10),
                668 + 30 * math.sin(math.pi * i / 10)) for i in range(11)]
        line(pts + [(sx - flip * 34, 668)], 8, INK)
        poly(pts + [(sx - flip * 34, 668)], WHITE)
        ellipse(sx, 668, 30, 9, (255, 226, 170))
    line([(269, 694), (269, 726)], 9, WHITE, 0.85)
    circle(269, 742, 17, EGG_Y)
    circle(263, 736, 6, (255, 220, 130))

    # service bell at the front-left corner (arm 7's tip taps its button)
    ellipse(118, 934, 58, 14, INK)
    outlined_ellipse(118, 908, 49, 34, GOLD, 7)
    rect(69, 908, 167, 922, GOLD)
    line([(69, 922), (167, 922)], 7, INK)
    line([(118, 878), (118, 866)], 8, INK)
    circle(118, 860, 12, RED)
    for ang in (-0.9, -0.45, 0.45, 0.9):
        x0 = 118 + 62 * math.sin(ang)
        y0 = 902 - 48 * math.cos(ang)
        line([(x0, y0), (118 + 82 * math.sin(ang), 902 - 66 * math.cos(ang))], 7, AMBER)

    # sparkle stars for energy
    for cx, cy in ((118, 560), (946, 660), (300, 196), (724, 182), (956, 904)):
        for dx, dy in ((-15, 0), (15, 0), (0, -15), (0, 15)):
            line([(cx, cy), (cx + dx, cy + dy)], 7, GOLD)


# ---------------------------------------------------------------- PNG output
def write_png(path):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += buf[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    draw()
    write_png(os.path.join(out_dir, "entry.png"))


if __name__ == "__main__":
    main()
