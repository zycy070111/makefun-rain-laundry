#!/usr/bin/env python3
"""One Image: Rain Starts the Second the Laundry Goes Out.

Pure-stdlib, deterministic, hand-drawn vector-style scene rasterised
by this file's own code. Writes a single 1024x1024 PNG.
The joke, readable at thumbnail size: a bright sunny yard everywhere
except one huge dark storm cloud parked exactly over the clothesline,
raining only on the fresh laundry, while the owner -- last sock still
in hand -- looks up and realises the sky waited for this moment.
"""
import math
import os
import struct
import zlib

W = H = 1024
buf = bytearray(W * H * 3)


def set_px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i], buf[i + 1], buf[i + 2] = c


def blend_px(x, y, c, a):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i] = int(buf[i] * (1 - a) + c[0] * a)
        buf[i + 1] = int(buf[i + 1] * (1 - a) + c[1] * a)
        buf[i + 2] = int(buf[i + 2] * (1 - a) + c[2] * a)


def rect(x0, y0, x1, y1, c):
    x0, y0 = max(0, int(x0)), max(0, int(y0))
    x1, y1 = min(W - 1, int(x1)), min(H - 1, int(y1))
    row = bytes(c) * (x1 - x0 + 1)
    for y in range(y0, y1 + 1):
        i = (y * W + x0) * 3
        buf[i:i + len(row)] = row


def ellipse(cx, cy, rx, ry, c, alpha=1.0):
    for y in range(max(0, int(cy - ry)), min(H - 1, int(cy + ry)) + 1):
        dy = (y - cy) / ry
        if abs(dy) > 1:
            continue
        dx = rx * math.sqrt(1 - dy * dy)
        for x in range(max(0, int(cx - dx)), min(W - 1, int(cx + dx)) + 1):
            if alpha >= 1.0:
                set_px(x, y, c)
            else:
                blend_px(x, y, c, alpha)


def circle(cx, cy, r, c, alpha=1.0):
    ellipse(cx, cy, r, r, c, alpha)


def poly(points, c, alpha=1.0):
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    n = len(points)
    for y in range(max(0, int(min(ys))), min(H - 1, int(max(ys))) + 1):
        for x in range(max(0, int(min(xs))), min(W - 1, int(max(xs))) + 1):
            inside = False
            j = n - 1
            for i in range(n):
                xi, yi = points[i]
                xj, yj = points[j]
                if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
                    inside = not inside
                j = i
            if inside:
                if alpha >= 1.0:
                    set_px(x, y, c)
                else:
                    blend_px(x, y, c, alpha)


def line(x0, y0, x1, y1, width, c, alpha=1.0):
    r = width / 2.0
    minx, maxx = int(min(x0, x1) - r - 1), int(max(x0, x1) + r + 1)
    miny, maxy = int(min(y0, y1) - r - 1), int(max(y0, y1) + r + 1)
    dx, dy = x1 - x0, y1 - y0
    length2 = dx * dx + dy * dy or 1
    for y in range(max(0, miny), min(H - 1, maxy) + 1):
        for x in range(max(0, minx), min(W - 1, maxx) + 1):
            t = max(0.0, min(1.0, ((x - x0) * dx + (y - y0) * dy) / length2))
            px, py = x0 + t * dx, y0 + t * dy
            if (x - px) ** 2 + (y - py) ** 2 <= r * r:
                if alpha >= 1.0:
                    set_px(x, y, c)
                else:
                    blend_px(x, y, c, alpha)


def outline_ellipse(cx, cy, rx, ry, width, c):
    for y in range(max(0, int(cy - ry - width)), min(H - 1, int(cy + ry + width)) + 1):
        for x in range(max(0, int(cx - rx - width)), min(W - 1, int(cx + rx + width)) + 1):
            d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if 1.0 <= d <= ((rx + width) / rx) ** 2:
                # keep the band roughly even on the sides that matter
                if abs(math.sqrt(d) - 1.0) * min(rx, ry) <= width:
                    set_px(x, y, c)


# Palette -- bold, thumbnail-first
SKY_TOP = (64, 170, 255)
SKY_BOT = (190, 238, 255)
GRASS = (74, 190, 80)
GRASS_DARK = (46, 150, 58)
SUN = (255, 205, 40)
SUN_EDGE = (255, 160, 20)
CLOUD = (62, 68, 92)
CLOUD_DARK = (42, 47, 70)
CLOUD_LITE = (92, 100, 130)
RAIN = (40, 130, 255)
RAIN_LITE = (140, 205, 255)
SKIN = (255, 196, 150)
HAIR = (70, 42, 26)
INK = (30, 28, 40)
WHITE = (252, 252, 250)
RED = (235, 60, 70)
TEAL = (20, 180, 180)
YELLOW = (255, 200, 50)
PINK = (255, 130, 180)
PURPLE = (150, 90, 220)
WOOD = (140, 95, 55)
BASKET = (245, 170, 60)


def background():
    for y in range(H):
        t = y / H
        c = tuple(int(SKY_TOP[i] * (1 - t) + SKY_BOT[i] * t) for i in range(3))
        rect(0, y, W - 1, y, c)
    # sunny grass, rolling horizon
    ellipse(512, 1180, 900, 330, GRASS)
    ellipse(150, 1120, 520, 260, GRASS_DARK, 0.35)
    ellipse(900, 1140, 520, 280, GRASS_DARK, 0.30)
    # a few cheerful flowers in the dry, sunny corners
    for fx, fy, fc in [(70, 920, PINK), (150, 970, YELLOW), (90, 990, WHITE),
                       (940, 930, PINK), (870, 975, YELLOW), (965, 985, WHITE),
                       (210, 935, WHITE), (820, 920, PINK)]:
        for a in range(5):
            ang = a * 2 * math.pi / 5
            circle(fx + 11 * math.cos(ang), fy + 11 * math.sin(ang), 9, fc)
        circle(fx, fy, 7, SUN_EDGE)


def sun_peeking():
    # smug sun, mostly hidden behind the cloud's right edge
    cx, cy, r = 862, 150, 92
    for a in range(12):
        ang = a * math.pi / 6 + 0.2
        line(cx + (r + 8) * math.cos(ang), cy + (r + 8) * math.sin(ang),
             cx + (r + 46) * math.cos(ang), cy + (r + 46) * math.sin(ang),
             16, SUN)
    circle(cx, cy, r, SUN)
    circle(cx, cy, r - 10, (255, 222, 90))
    # smug closed eye + grin on the visible sliver
    line(cx + 18, cy - 18, cx + 52, cy - 8, 8, INK)
    for t in range(21):
        ang = math.radians(15 + t * 6)
        circle(cx + 34 + 26 * math.cos(ang), cy + 6 + 22 * math.sin(ang), 5, INK)


def storm_cloud():
    # ONE huge dark cloud, parked exactly over the clothesline
    puffs = [(250, 215, 150, 105), (410, 165, 185, 130), (590, 160, 195, 135),
             (745, 205, 160, 110), (500, 240, 260, 115), (330, 265, 190, 90),
             (680, 265, 200, 92)]
    for cx, cy, rx, ry in puffs:
        ellipse(cx, cy + 16, rx, ry, CLOUD_DARK)
    for cx, cy, rx, ry in puffs:
        ellipse(cx, cy, rx, ry, CLOUD)
    for cx, cy, rx, ry in [(410, 140, 150, 85), (600, 135, 160, 90), (290, 195, 110, 65)]:
        ellipse(cx, cy, rx, ry, CLOUD_LITE, 0.55)
    # grumpy cloud eyebrows: it MEANT to do this
    line(400, 205, 485, 232, 17, CLOUD_DARK)
    line(625, 232, 710, 205, 17, CLOUD_DARK)
    circle(455, 262, 17, WHITE)
    circle(655, 262, 17, WHITE)
    circle(455, 268, 8, INK)
    circle(655, 268, 8, INK)


def clothesline():
    # poles
    for px in (128, 896):
        rect(px - 11, 330, px + 11, 880, WOOD)
        rect(px - 11, 330, px - 2, 880, (170, 120, 75))
        line(px - 52, 372, px + 52, 372, 14, WOOD)
        ellipse(px, 888, 62, 16, GRASS_DARK, 0.6)
    # two sagging lines
    for (x0, y0, x1, y1, sag) in [(128, 352, 896, 352, 34), (128, 402, 896, 402, 30)]:
        prev = None
        for i in range(65):
            t = i / 64
            x = x0 + (x1 - x0) * t
            y = y0 + (y1 - y0) * t + sag * 4 * t * (1 - t)
            if prev:
                line(prev[0], prev[1], x, y, 6, INK)
            prev = (x, y)


def pin(x, y, c=YELLOW):
    rect(x - 7, y - 16, x + 7, y + 22, c)
    rect(x - 7, y + 2, x + 7, y + 8, INK)


def shirt(cx, top, w, h, c, stripe=None):
    poly([(cx - w * 0.32, top), (cx + w * 0.32, top),
          (cx + w * 0.52, top + h * 0.30), (cx + w * 0.34, top + h * 0.42),
          (cx + w * 0.34, top + h), (cx - w * 0.34, top + h),
          (cx - w * 0.34, top + h * 0.42), (cx - w * 0.52, top + h * 0.30)], c)
    if stripe:
        rect(cx - w * 0.34, top + h * 0.62, cx + w * 0.34, top + h * 0.78, stripe)
    ellipse(cx, top + 4, w * 0.17, 15, SKY_BOT)  # collar notch (sky behind)


def pants(cx, top, w, h, c):
    poly([(cx - w / 2, top), (cx + w / 2, top), (cx + w / 2, top + h),
          (cx + w * 0.10, top + h), (cx, top + h * 0.45),
          (cx - w * 0.10, top + h), (cx - w / 2, top + h)], c)
    rect(cx - w / 2, top, cx + w / 2, top + 20, tuple(max(0, v - 45) for v in c))


def sock(cx, top, c, flip=1):
    rect(cx - 20, top, cx + 20, top + 86, c)
    ellipse(cx + flip * 22, top + 92, 42, 24, c)
    rect(cx - 20, top, cx + 20, top + 16, WHITE)


def laundry():
    # back line (y~370 with sag): big white shirt gets the hero splash
    shirt(300, 378, 215, 205, WHITE)
    pants(512, 386, 150, 225, (55, 95, 200))
    shirt(715, 378, 205, 195, TEAL, stripe=WHITE)
    # front line: towel, dress-ish pink top, socks
    rect(185, 432, 320, 610, YELLOW)
    rect(185, 432, 320, 462, RED)
    rect(185, 565, 320, 595, RED)
    shirt(800, 428, 180, 180, PINK, stripe=WHITE)
    sock(395, 448, RED)
    sock(455, 452, PURPLE, flip=-1)
    sock(610, 452, YELLOW)
    # clothespins along both lines
    for x, y in [(238, 380), (362, 380), (452, 388), (572, 388), (652, 380), (778, 380),
                 (205, 434), (300, 434), (395, 450), (455, 454), (610, 454),
                 (742, 430), (858, 430)]:
        pin(x, y)
    # wet dark blotches where the rain has already landed
    ellipse(300, 500, 58, 44, (175, 205, 235), 0.85)
    ellipse(512, 520, 52, 66, (35, 65, 150), 0.8)
    ellipse(252, 560, 52, 40, (225, 170, 40), 0.8)
    ellipse(800, 530, 48, 42, (225, 95, 145), 0.85)


def raindrop(x, y, s=1.0, c=RAIN):
    poly([(x, y - 34 * s), (x - 15 * s, y + 8 * s), (x + 15 * s, y + 8 * s)], c)
    circle(x, y + 8 * s, 15 * s, c)
    circle(x - 5 * s, y + 4 * s, 5 * s, RAIN_LITE)


def splash(x, y, s=1.0):
    # upward droplet crown only -- a full radial burst reads as a
    # snowflake at thumbnail size, a crown reads as a splash
    for dx, dy, r in [(-38, -14, 7), (-24, -30, 8), (-8, -40, 7),
                      (10, -42, 8), (26, -30, 7), (40, -13, 6)]:
        line(x + dx * 0.35 * s, y - 4 * s, x + dx * s, y + dy * s, 6 * s, RAIN)
        circle(x + dx * s, y + dy * s, r * s, RAIN_LITE)
    ellipse(x, y, 24 * s, 11 * s, RAIN)
    ellipse(x, y - 3 * s, 15 * s, 7 * s, RAIN_LITE)


def rain_curtain():
    # translucent wet curtain with hard-ish side edges: inside it pours,
    # one step outside it is a perfect sunny day
    for y in range(330, 706):
        for x in range(185, 841):
            edge = min(x - 185, 840 - x, 60) / 60.0
            blend_px(x, y, RAIN_LITE, 0.16 * edge)


def rain():
    # rain falls ONLY in a curtain under the cloud, onto the laundry.
    # The sunny corners stay bone dry -- that is the whole joke.
    drops = [
        (215, 360, 1.0), (300, 330, 1.25), (385, 375, 0.9), (470, 335, 1.15),
        (555, 370, 0.95), (640, 330, 1.2), (725, 375, 0.9), (805, 345, 1.05),
        (255, 470, 0.9), (350, 500, 1.1), (440, 465, 0.85), (530, 505, 1.0),
        (620, 470, 0.9), (705, 500, 1.1), (790, 465, 0.85),
        (300, 640, 0.9), (430, 660, 1.0), (580, 645, 0.9), (710, 660, 1.0),
        (190, 555, 0.8), (835, 560, 0.8),
    ]
    for x, y, s in drops:
        raindrop(x, y, s)
    # slanted streaks inside the curtain
    for x, y in [(240, 410), (420, 420), (600, 415), (760, 420),
                 (320, 580), (500, 590), (680, 580)]:
        line(x, y, x - 18, y + 62, 8, RAIN_LITE, 0.9)
    # hero splashes: on the white shirt, and (in owner()) on the nose
    splash(300, 492, 1.25)
    splash(715, 480, 0.95)
    splash(252, 548, 0.9)
    # drips already falling off the hems: the laundry is losing
    for x, y in [(262, 612), (338, 612), (480, 640), (548, 640),
                 (680, 602), (752, 602), (800, 638), (215, 642)]:
        raindrop(x, y, 0.62)


def owner():
    cx = 512
    # legs + shoes (behind basket)
    rect(cx - 72, 845, cx - 18, 955, (60, 70, 110))
    rect(cx + 18, 845, cx + 72, 955, (60, 70, 110))
    ellipse(cx - 52, 962, 48, 18, RED)
    ellipse(cx + 52, 962, 48, 18, RED)
    # torso: orange tee
    poly([(cx - 105, 690), (cx + 105, 690), (cx + 88, 870), (cx - 88, 870)], (255, 130, 40))
    rect(cx - 92, 800, cx + 92, 828, (230, 100, 25))
    # left arm down, right arm raised holding the LAST sock + pin:
    # the laundry literally just finished going out.
    line(cx - 95, 715, cx - 168, 815, 46, SKIN)
    circle(cx - 172, 822, 27, SKIN)
    line(cx + 95, 710, cx + 205, 585, 46, SKIN)
    circle(cx + 212, 578, 28, SKIN)
    sock(cx + 228, 478, RED)          # the last sock, mid-pin
    pin(cx + 228, 472, TEAL)
    # head, tilted up at the cloud
    ellipse(cx, 600, 98, 108, SKIN)
    ellipse(cx - 98, 605, 20, 30, SKIN)   # ears
    ellipse(cx + 98, 605, 20, 30, SKIN)
    # hair cap, swept back
    ellipse(cx, 522, 102, 62, HAIR)
    ellipse(cx - 70, 555, 42, 48, HAIR)
    ellipse(cx + 70, 555, 42, 48, HAIR)
    ellipse(cx, 545, 88, 52, SKIN)        # face opening under hairline
    # shocked realization: huge eyes looking UP, raised brows, O mouth
    line(cx - 72, 552, cx - 28, 538, 11, HAIR)
    line(cx + 28, 538, cx + 72, 552, 11, HAIR)
    ellipse(cx - 46, 585, 27, 34, WHITE)
    ellipse(cx + 46, 585, 27, 34, WHITE)
    circle(cx - 46, 568, 12, INK)         # pupils jammed upward
    circle(cx + 46, 568, 12, INK)
    circle(cx - 50, 562, 4, WHITE)
    circle(cx + 42, 562, 4, WHITE)
    ellipse(cx, 625, 13, 17, (240, 165, 115))   # nose
    ellipse(cx, 672, 24, 30, (120, 45, 45))     # open O mouth
    ellipse(cx, 684, 15, 14, (215, 95, 105))
    ellipse(cx - 72, 640, 20, 12, PINK, 0.55)    # cheeks
    ellipse(cx + 72, 640, 20, 12, PINK, 0.55)
    # one fat drop has just landed square on the nose
    raindrop(cx + 16, 598, 0.62)
    splash(cx + 2, 632, 0.55)
    # empty laundry basket at the feet: job done, sky's turn.
    # Kept low and narrow so legs and shoes still read around it.
    poly([(cx - 128, 932), (cx + 128, 932), (cx + 102, 1012), (cx - 102, 1012)], BASKET)
    rect(cx - 136, 916, cx + 136, 940, (215, 140, 40))
    for i in range(-3, 4):
        line(cx + i * 33, 944, cx + i * 27, 1006, 8, (215, 140, 40))
    line(cx - 118, 974, cx + 118, 974, 8, (215, 140, 40))


def draw():
    background()
    sun_peeking()
    clothesline()
    rain_curtain()
    laundry()
    storm_cloud()   # cloud overlaps line tops, sits over everything
    rain()
    owner()


def png_bytes():
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += buf[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    draw()
    data = png_bytes()
    targets = []
    env_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if env_dir:
        targets.append(os.path.join(env_dir, "entry.png"))
    targets.append("/output/entry.png")
    targets.append(os.path.join(os.getcwd(), "entry.png"))
    targets.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png"))
    written = 0
    seen = set()
    for path in targets:
        if path in seen:
            continue
        seen.add(path)
        try:
            parent = os.path.dirname(path)
            if parent:
                os.makedirs(parent, exist_ok=True)
            with open(path, "wb") as fh:
                fh.write(data)
            written += 1
        except OSError:
            pass
    if written == 0:
        raise SystemExit("could not write entry.png anywhere")
    print("wrote entry.png (%d bytes) to %d target(s)" % (len(data), written))


if __name__ == "__main__":
    main()
