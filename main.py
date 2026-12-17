#!/usr/bin/env python3
"""World's Worst Alarm Clock: Wake the Cat.

One caption-free picture: a frantic, bell-less alarm clock stomping on the
belly of a giant blissfully asleep orange cat -- who is wearing the clock's
own twin bells as earmuffs. Pure PIL vector drawing, supersampled 2x.
"""
import math
import os
from PIL import Image, ImageDraw

S = 2                      # supersample factor
W = 1024 * S
OUT = (54, 36, 48)         # warm dark outline
NAVY = (27, 42, 82)
ORANGE = (244, 145, 52)
ORANGE_D = (214, 105, 32)
CREAM = (255, 238, 205)
PINK = (247, 140, 160)
RED = (222, 52, 58)
RED_D = (178, 34, 44)
TEAL = (31, 111, 107)


def sc(v):
    return v * S


def box(cx, cy, rx, ry):
    return [sc(cx - rx), sc(cy - ry), sc(cx + rx), sc(cy + ry)]


def smooth(pts, closed=True, n=14):
    """Catmull-Rom spline through pts -> dense point list (1024-space)."""
    p = list(pts)
    if closed:
        ext = [p[-1]] + p + [p[0], p[1]]
    else:
        ext = [p[0]] + p + [p[-1]]
    out = []
    for i in range(len(ext) - 3):
        p0, p1, p2, p3 = ext[i:i + 4]
        for j in range(n):
            t = j / n
            t2, t3 = t * t, t * t * t
            out.append(tuple(
                0.5 * ((2 * p1[k]) + (-p0[k] + p2[k]) * t
                       + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * t2
                       + (-p0[k] + 3 * p1[k] - 3 * p2[k] + p3[k]) * t3)
                for k in (0, 1)))
    if closed:
        out.append(out[0])
    return out


class Pen:
    def __init__(self, img):
        self.img = img
        self.d = ImageDraw.Draw(img, "RGBA")

    def ell(self, cx, cy, rx, ry, fill, outline=OUT, w=7):
        self.d.ellipse(box(cx, cy, rx, ry), fill=fill,
                       outline=outline, width=sc(w) if outline else 1)

    def blob(self, pts, fill, outline=OUT, w=7):
        sp = [(sc(x), sc(y)) for x, y in smooth(pts)]
        self.d.polygon(sp, fill=fill)
        if outline:
            self.d.line(sp, fill=outline, width=sc(w), joint="curve")

    def line(self, pts, fill, w=7, closed=False):
        sp = [(sc(x), sc(y)) for x, y in smooth(pts, closed=closed, n=10)]
        self.d.line(sp, fill=fill, width=sc(w), joint="curve")
        for x, y in (sp[0], sp[-1]):
            r = sc(w) / 2
            self.d.ellipse([x - r, y - r, x + r, y + r], fill=fill)

    def straight(self, p1, p2, fill, w=6):
        self.d.line([sc(p1[0]), sc(p1[1]), sc(p2[0]), sc(p2[1])],
                    fill=fill, width=sc(w))
        for x, y in (p1, p2):
            r = sc(w) / 2
            self.d.ellipse([sc(x) - r, sc(y) - r, sc(x) + r, sc(y) + r],
                           fill=fill)

    def arc(self, cx, cy, rx, ry, a0, a1, fill, w=7):
        self.d.arc(box(cx, cy, rx, ry), a0, a1, fill=fill, width=sc(w))

    def rot_ell(self, cx, cy, rx, ry, ang, fill, outline=OUT, w=7):
        lay = Image.new("RGBA", (sc(rx * 2 + 24), sc(ry * 2 + 24)), (0, 0, 0, 0))
        ld = ImageDraw.Draw(lay)
        ld.ellipse([sc(12), sc(12), sc(rx * 2 + 12), sc(ry * 2 + 12)],
                   fill=fill, outline=outline,
                   width=sc(w) if outline else 1)
        lay = lay.rotate(ang, expand=True, resample=Image.BICUBIC)
        self.img.alpha_composite(
            lay, (int(sc(cx) - lay.width / 2), int(sc(cy) - lay.height / 2)))
        self.d = ImageDraw.Draw(self.img, "RGBA")


def background(p):
    top, bot = (23, 34, 72), (52, 66, 118)
    for y in range(W):
        t = y / W
        p.d.line([0, y, W, y], fill=tuple(
            int(top[i] + (bot[i] - top[i]) * t) for i in range(3)))
    # stars
    for x, y, r in [(90, 90, 5), (210, 60, 4), (520, 80, 5), (640, 140, 4),
                    (120, 230, 4), (700, 60, 4), (460, 170, 3), (60, 360, 4)]:
        p.ell(x, y, r, r, (255, 244, 200, 220), outline=None)
    # arched window, top right, with crescent moon
    p.blob([(792, 330), (792, 150), (830, 78), (888, 52), (946, 78),
            (984, 150), (984, 330)], (16, 24, 56), outline=(120, 90, 60), w=10)
    p.ell(905, 150, 46, 46, (255, 231, 160), outline=None)
    p.ell(930, 138, 42, 42, (16, 24, 56), outline=None)
    for x, y, r in [(838, 110, 4), (850, 210, 3), (950, 250, 4), (830, 290, 3)]:
        p.ell(x, y, r, r, (255, 244, 200), outline=None)
    p.straight((888, 60), (888, 330), (120, 90, 60), w=8)
    p.straight((792, 215), (984, 215), (120, 90, 60), w=8)
    # floor + rug
    p.d.rectangle([0, sc(772), W, W], fill=(101, 66, 46))
    p.d.line([0, sc(772), W, sc(772)], fill=(76, 48, 34), width=sc(6))
    p.ell(512, 884, 478, 126, TEAL, outline=(20, 74, 71), w=8)
    p.ell(512, 884, 420, 98, None, outline=(64, 160, 152), w=6)
    p.ell(512, 884, 330, 70, None, outline=(64, 160, 152, 160), w=5)


def cat(p):
    # lavender pillow squashed under the cat's cheek, polka-dotted
    p.rot_ell(216, 726, 168, 66, -7, (150, 138, 205))
    for x, y in [(120, 712), (196, 742), (282, 716), (330, 744), (158, 752)]:
        p.ell(x, y, 11, 11, (196, 188, 232), outline=None)
    # tail curling round the front, striped (outline pass under colour pass)
    tail = [(868, 660), (936, 748), (918, 848), (806, 902), (692, 896)]
    p.line(tail, OUT, w=74)
    p.line(tail, ORANGE, w=60)
    for x, y, a in [(922, 786, 24), (884, 856, 52), (800, 892, 80)]:
        p.rot_ell(x, y, 13, 30, a, ORANGE_D, outline=None)
    p.ell(692, 896, 30, 30, CREAM, w=6)  # cream tail tip
    # body: big sprawled blob + head
    p.ell(598, 656, 356, 196, ORANGE)
    p.ell(298, 552, 188, 178, ORANGE)
    # ears (tips peek above the bell earmuffs)
    p.blob([(168, 452), (150, 330), (238, 398)], ORANGE)
    p.blob([(188, 428), (178, 362), (222, 402)], PINK, outline=None)
    p.blob([(428, 452), (452, 330), (362, 398)], ORANGE)
    p.blob([(408, 428), (424, 362), (380, 402)], PINK, outline=None)
    # belly
    p.rot_ell(612, 700, 292, 142, 6, CREAM, w=6)
    # one front paw draped possessively over the belly, toes curled
    p.rot_ell(512, 686, 82, 42, 24, ORANGE)
    p.rot_ell(488, 708, 50, 30, 24, CREAM, w=6)
    for dx in (-24, 0, 24):
        p.straight((488 + dx, 688), (482 + dx, 718), OUT, w=5)
    # belly jiggle arcs where the clock is stomping
    for rr in (64, 100):
        p.arc(648, 586, rr, rr // 2, 25, 155, (232, 196, 150), w=7)
    # tabby stripes on back + head
    for x, y, a in [(520, 486, -18), (620, 468, -8), (722, 482, 6),
                    (812, 524, 20)]:
        p.rot_ell(x, y, 16, 44, a, ORANGE_D, outline=None)
    for x in (258, 298, 338):
        p.rot_ell(x, 408, 11, 30, 0, ORANGE_D, outline=None)
    # muzzle, nose, mouth, tongue
    p.ell(298, 626, 96, 62, CREAM, outline=None)
    p.blob([(276, 596), (320, 596), (298, 620)], (232, 92, 116))
    p.arc(272, 614, 27, 22, 15, 165, OUT, w=6)
    p.arc(324, 614, 27, 22, 15, 165, OUT, w=6)
    p.blob([(284, 648), (312, 648), (310, 682), (286, 682)], PINK)
    # blissfully closed eyes + brows
    p.arc(222, 540, 42, 34, 20, 160, OUT, w=10)
    p.arc(374, 540, 42, 34, 20, 160, OUT, w=10)
    # blush + whiskers
    p.ell(176, 618, 34, 20, (247, 140, 160, 150), outline=None)
    p.ell(420, 618, 34, 20, (247, 140, 160, 150), outline=None)
    for dy, tilt in [(-16, -14), (2, 0), (20, 14)]:
        p.straight((196, 612 + dy), (92, 612 + dy + tilt), (255, 250, 238), w=5)
        p.straight((400, 612 + dy), (504, 612 + dy + tilt), (255, 250, 238), w=5)
    # front paws tucked, hind paw out
    p.rot_ell(452, 806, 92, 46, -14, ORANGE)
    p.rot_ell(470, 818, 62, 34, -14, CREAM, w=6)
    for dx in (-26, 0, 26):
        p.straight((470 + dx, 796), (470 + dx - 6, 826), OUT, w=5)
    p.rot_ell(856, 796, 96, 50, 12, ORANGE)
    p.rot_ell(872, 806, 64, 36, 12, CREAM, w=6)
    for dx in (-26, 0, 26):
        p.straight((872 + dx, 786), (872 + dx + 6, 816), OUT, w=5)


def bell_earmuffs(p):
    # band over the head
    p.arc(298, 520, 196, 196, 195, 345, RED_D, w=20)
    p.arc(298, 520, 196, 196, 195, 345, RED, w=12)
    for cx, cy in [(126, 468), (470, 468)]:
        # true bell silhouette: round dome flaring to a wide skirt,
        # lifted clear of the cat's blissfully closed eyes
        p.blob([(cx - 32, cy - 68), (cx + 32, cy - 68), (cx + 54, cy - 16),
                (cx + 66, cy + 42), (cx + 72, cy + 58), (cx - 72, cy + 58),
                (cx - 66, cy + 42), (cx - 54, cy - 16)], RED)
        p.ell(cx - 24, cy - 32, 16, 28, (255, 150, 150, 170), outline=None)
        p.ell(cx, cy + 58, 72, 16, RED_D)           # flared bell rim
        p.ell(cx, cy + 72, 13, 13, (255, 205, 80))  # clapper ball
        p.ell(cx, cy - 74, 12, 12, (255, 205, 80))  # top knob


def clock(p):
    cx, cy, r = 648, 392, 108
    # shadow / belly dent
    p.ell(cx, cy + r + 58, 118, 30, (214, 105, 32, 120), outline=None)
    # legs: one planted, one stomping up
    p.line([(cx - 44, cy + 92), (cx - 58, cy + 150)], OUT, w=17)
    p.ell(cx - 66, cy + 162, 40, 19, NAVY)
    p.line([(cx + 46, cy + 88), (cx + 96, cy + 118), (cx + 88, cy + 158)],
           OUT, w=17)
    p.rot_ell(cx + 92, cy + 172, 40, 19, -18, NAVY)
    for dx in (-16, 16):
        p.arc(cx + 92 + dx, cy + 196, 26, 16, 200, 340, OUT, w=6)
    # arms: left reaching for its stolen bell, right waving frantically
    p.line([(cx - 96, cy + 6), (cx - 156, cy - 30), (cx - 182, cy + 6)],
           OUT, w=17)
    p.ell(cx - 188, cy + 12, 27, 27, CREAM)  # mitten hand grabbing at the bell
    p.arc(cx - 188, cy + 12, 16, 16, 120, 300, OUT, w=5)
    p.line([(cx + 96, cy - 4), (cx + 140, cy - 58), (cx + 118, cy - 116)],
           OUT, w=17)
    for a in (-140, -100, -60):
        p.straight((cx + 118, cy - 124),
                   (cx + 118 + 32 * math.cos(math.radians(a)),
                    cy - 124 + 32 * math.sin(math.radians(a))), OUT, w=10)
    p.ell(cx + 118, cy - 124, 25, 25, CREAM)
    # body + face
    p.ell(cx, cy, r, r, RED)
    p.ell(cx - 38, cy - 52, 30, 20, (255, 150, 150, 150), outline=None)
    p.ell(cx, cy, r - 24, r - 24, CREAM, w=6)
    for k in range(12):                              # tick marks, no numerals
        a = math.radians(k * 30)
        r1, r2 = r - 40, r - 30
        p.straight((cx + r1 * math.cos(a), cy + r1 * math.sin(a)),
                   (cx + r2 * math.cos(a), cy + r2 * math.sin(a)), OUT, w=6)
    # empty spring stalks where the bells used to be
    for sx, lean in [(cx - 72, -1), (cx + 72, 1)]:
        pts = [(sx, cy - 88)]
        for i in range(1, 6):
            pts.append((sx + lean * (10 if i % 2 else -4), cy - 88 - i * 13))
        p.line(pts, (150, 160, 180), w=8)
        p.ell(pts[-1][0], pts[-1][1] - 8, 13, 13, (255, 205, 80))
    # the alarm hammer still flails between the empty stalks, hitting air
    p.line([(cx, cy - 104), (cx - 30, cy - 146)], (150, 160, 180), w=9)
    p.ell(cx - 40, cy - 156, 21, 21, (255, 205, 80))
    # panicked face: bulging eyes glancing at the cat, screaming mouth
    for ex in (cx - 34, cx + 34):
        p.ell(ex, cy - 34, 25, 29, (255, 255, 255), w=6)
        p.ell(ex - 9, cy - 26, 10, 12, OUT, outline=None)
        p.ell(ex - 12, cy - 31, 4, 4, (255, 255, 255), outline=None)
    p.line([(cx - 58, cy - 76), (cx - 34, cy - 64), (cx - 12, cy - 78)], OUT, w=8)
    p.line([(cx + 58, cy - 76), (cx + 34, cy - 64), (cx + 12, cy - 78)], OUT, w=8)
    p.ell(cx, cy + 42, 34, 42, (120, 30, 40))
    p.ell(cx, cy + 66, 22, 16, PINK, outline=None)
    p.blob([(cx - 26, cy + 6), (cx - 4, cy + 6), (cx - 15, cy + 26)],
           (255, 255, 255), outline=None)
    p.blob([(cx + 4, cy + 6), (cx + 26, cy + 6), (cx + 15, cy + 26)],
           (255, 255, 255), outline=None)
    # sweat drops flying off (teardrops, not pills)
    for x, y, a in [(cx - 126, cy - 96, -28), (cx + 152, cy - 52, 30),
                    (cx - 146, cy - 28, -52)]:
        p.blob([(x, y - 24), (x + 14, y + 8), (x + 8, y + 20),
                (x - 8, y + 20), (x - 14, y + 8)], (130, 200, 245), w=5)
    # rattle lines: the whole clock is shaking with effort
    for x, y, a in [(cx + 124, cy + 46, 20), (cx + 118, cy + 92, 40)]:
        p.straight((x, y), (x + 30 * math.cos(math.radians(a)),
                            y + 30 * math.sin(math.radians(a))),
                   (255, 220, 130), w=8)


def sleep_bubbles(p):
    for x, y, r in [(330, 292, 17), (392, 224, 25), (468, 146, 35)]:
        p.ell(x, y, r, r, (190, 220, 255, 90), outline=(200, 228, 255), w=5)
        p.ell(x - r // 3, y - r // 3, max(4, r // 4), max(4, r // 4),
              (255, 255, 255, 200), outline=None)


def main():
    img = Image.new("RGBA", (W, W), NAVY + (255,))
    p = Pen(img)
    background(p)
    cat(p)
    bell_earmuffs(p)
    clock(p)
    sleep_bubbles(p)
    img = img.convert("RGB").resize((1024, 1024), Image.LANCZOS)
    targets = []
    if os.path.isdir("/output"):
        targets.append("/output/entry.png")
    targets.append(os.path.join("out", "entry.png"))
    for t in targets:
        try:
            os.makedirs(os.path.dirname(t) or ".", exist_ok=True)
            img.save(t, "PNG", optimize=True)
        except OSError:
            pass


if __name__ == "__main__":
    main()
