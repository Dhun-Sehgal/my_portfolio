"""Draws every pixel-art asset used by the site.

Run:  python tools/make_art.py
Everything is original and generated from code, so colours and shapes can be
changed here and re-exported. Output goes to frontend/public/art/.
"""
from pathlib import Path
import math, random
import numpy as np
from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parent.parent / "frontend/public/art"
for d in ("", "covers", "icons"):
    (OUT / d).mkdir(parents=True, exist_ok=True)

INK, DEEP, INDIGO = "#1d1238", "#2c1a5e", "#432a8c"
VIOLET, LAV, PALE = "#6d45d9", "#b79cff", "#e9e1ff"
BLUE, CYAN, PINK, PEACH = "#3f6bff", "#55dff0", "#ff8fc7", "#ffb59a"
BUTTER, MINT, WHITE = "#ffe27a", "#7fe8b5", "#fffaff"

BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0


def rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def new(w, h, c=None):
    return Image.new("RGBA", (w, h), (0, 0, 0, 0) if c is None else rgb(c) + (255,))


def save(im, name):
    im.save(OUT / name)


def ramp_pick(ramp, v, x, y, dither=0.8):
    """Pick a colour from a dark-to-light ramp, ordered-dithered between steps."""
    p = max(0, min(0.9999, v)) * (len(ramp) - 1)
    i = int(p)
    return rgb(ramp[min(len(ramp) - 1, i + (p - i > 0.5 + (BAYER[y % 4, x % 4] - 0.5) * dither))])


def balls(im, circles, ramp, light=(0.55, -0.75), wrap=None, dither=0.7, outline=None):
    """Clusters of shaded spheres: clouds, foliage, planets."""
    px = im.load()
    W, H = im.size
    hit = set()
    ll = math.hypot(*light)
    lx, ly = light[0] / ll, light[1] / ll
    for cx, cy, r in circles:
        for y in range(max(0, int(cy - r)), min(H, int(cy + r) + 1)):
            for x in range(int(cx - r), int(cx + r) + 1):
                dx, dy = (x + .5 - cx) / r, (y + .5 - cy) / r
                if dx * dx + dy * dy > 1:
                    continue
                X = x % wrap if wrap else x
                if not 0 <= X < W:
                    continue
                v = 0.5 + 0.5 * (dx * lx + dy * ly)
                px[X, y] = ramp_pick(ramp, v, x, y, dither) + (255,)
                hit.add((X, y))
    if outline:
        for x, y in hit:
            for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                X, Y = x + a, y + b
                if 0 <= X < W and 0 <= Y < H and (X, Y) not in hit:
                    px[X, Y] = rgb(outline) + (255,)
    return hit


def gradient(im, stops, dither=1.0):
    px = im.load()
    W, H = im.size
    for y in range(H):
        t = y / (H - 1)
        for k in range(len(stops) - 1):
            if stops[k][0] <= t <= stops[k + 1][0]:
                f = (t - stops[k][0]) / (stops[k + 1][0] - stops[k][0])
                break
        for x in range(W):
            c = stops[k + 1][1] if f > 0.5 + (BAYER[y % 4, x % 4] - .5) * dither else stops[k][1]
            px[x, y] = rgb(c) + (255,)


def star(d, x, y, c, big=False):
    d.point((x, y), c)
    if big:
        d.point([(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)], c)


# ---------------------------------------------------------------- skies
def skies():
    R = random.Random(4)
    im = new(480, 340)
    gradient(im, [(0, "#1b1040"), (.16, "#24155a"), (.32, "#352079"), (.47, "#4f2fa6"),
                  (.60, "#7a48cc"), (.71, "#9c52cc"), (.81, "#ec86c9"), (.90, "#ffab9f"), (1, "#ffd59a")])
    d = ImageDraw.Draw(im)
    for _ in range(120):
        y = int(R.random() ** 1.7 * 190)
        star(d, R.randrange(480), y, R.choice([LAV, WHITE, "#8b6fe0", "#8b6fe0", CYAN]), R.random() < .07)
    save(im, "sky-dawn.png")

    im = new(480, 260)
    d = ImageDraw.Draw(im)
    for _ in range(46):
        star(d, R.randrange(2, 478), R.randrange(2, 258), R.choice(["#5b43a8", "#5b43a8", "#8b6fe0", LAV, CYAN]), R.random() < .1)
    save(im, "stars.png")

    # Alpha masks: any section can dissolve into the next section's colour.
    m = new(16, 24)
    px = m.load()
    B8 = np.block([[4 * BAYER * 16, 4 * BAYER * 16 + 2], [4 * BAYER * 16 + 3, 4 * BAYER * 16 + 1]]) / 64
    for y in range(24):
        for x in range(16):
            if (y + .5) / 24 > B8[y % 8, x % 8]:
                px[x, y] = (0, 0, 0, 255)
    save(m, "dither-mask.png")


# ---------------------------------------------------------------- clouds
def cloud_strip(name, w, h, base, ramp, seed, rmin, rmax, n, fill):
    R = random.Random(seed)
    im = new(w, h)
    cs = []
    for i in range(n):
        x = i * w / n + R.uniform(-6, 6)
        r = R.uniform(rmin, rmax) * (1.25 if math.sin(i * 1.7) > .5 else .85)
        cs.append((x, base + R.uniform(-4, 8), r))
    cs.sort(key=lambda c: c[1])
    balls(im, cs, ramp, light=(.45, -.9), wrap=w)
    d = ImageDraw.Draw(im)
    px = im.load()
    for x in range(w):  # solid colour below, so it melts into the section under it
        for y in range(h):
            if y > base + 6 and (px[x, y][3] == 0 or y > base + 10 + 4 * math.sin(x / 9)):
                px[x, y] = rgb(fill) + (255,)
            elif y > base and px[x, y][3] and BAYER[y % 4, x % 4] < (y - base) / 16:
                px[x, y] = rgb(fill) + (255,)
    save(im, name)


def cloud(name, w, h, circles, ramp):
    im = new(w, h)
    balls(im, circles, ramp, light=(.4, -.9))
    d = ImageDraw.Draw(im)
    cut = max(c[1] for c in circles) + 3
    d.rectangle([0, cut, w, h], fill=(0, 0, 0, 0))
    save(im.crop(im.getbbox()), name)


def clouds():
    cloud_strip("clouds-back.png", 480, 90, 46, ["#9a5fd0", "#c07fdc", "#e79ad3", "#ffb9b6", "#ffd9b0"], 3, 14, 26, 24, "#c07fdc")
    cloud_strip("clouds-front.png", 480, 90, 48, ["#b99cf0", "#cdb6fb", PALE, "#fbeeff", WHITE], 9, 13, 24, 26, PALE)
    cloud_strip("clouds-night.png", 480, 70, 40, ["#2a1c62", "#33246f", "#40307f", "#5a43a3"], 12, 12, 20, 26, "#2a1c62")
    day = ["#c3b2f7", "#d9cdfd", "#f3ecff", WHITE]
    cloud("cloud-1.png", 90, 40, [(20, 26, 10), (70, 26, 9), (34, 20, 13), (54, 18, 15), (45, 26, 11)], day)
    cloud("cloud-2.png", 70, 30, [(14, 20, 7), (52, 20, 7), (26, 16, 10), (40, 17, 9)], day)
    warm = ["#e69bb4", "#ffb9a6", "#ffd3b0", "#fff0cf"]
    cloud("cloud-3.png", 90, 40, [(18, 26, 9), (72, 26, 8), (32, 22, 11), (52, 17, 15)], warm)


# ---------------------------------------------------------------- planet + small islands
def planet():
    im = new(92, 64)
    d = ImageDraw.Draw(im)
    def ring(front):
        for a in range(0, 3600):
            t = a / 10 * math.pi / 180
            if (math.sin(t) > 0) != front:
                continue
            for r, c in ((40, CYAN), (39, CYAN), (38, "#3fa9e6"), (36, LAV), (35, LAV), (34, "#8f76e8")):
                x, y = r * math.cos(t), r * .26 * math.sin(t)
                X, Y = x * .95 + y * .3, -x * .3 + y * .95
                im.putpixel((int(46 + X), int(32 + Y)), rgb(c) + (255,))
    ring(False)
    ramp = ["#6b2f94", "#9a45b4", "#d765b8", "#ff8fb5", "#ffc0a6", "#ffe3b8"]
    px = im.load()
    for y in range(64):
        for x in range(92):
            dx, dy = (x + .5 - 46) / 22, (y + .5 - 32) / 22
            if dx * dx + dy * dy <= 1:
                band = .07 * math.sin((dy + dx * .3) * 11)
                px[x, y] = ramp_pick(ramp, .5 + .5 * (dx * .6 - dy * .75) + band, x, y, .7) + (255,)
    ring(True)
    save(im, "planet.png")


ROCK = ["#2f1f6b", "#412b8a", "#5a3eab", "#7a57c9", "#a577dd", "#e39bd6"]


def rock_body(im, cx, top, half, depth, seed):
    """Faceted underside: Voronoi cells give irregular chiselled planes."""
    R = random.Random(seed)
    px = im.load()
    n = [R.uniform(-1, 1) for _ in range(80)]
    cells = [(R.uniform(cx - half, cx + half), R.uniform(top - 4, top + depth + 6), R.uniform(-1, 1))
             for _ in range(int(half * depth / 95) + 6)]
    for x in range(int(cx - half), int(cx + half) + 1):
        u = (x - cx) / half
        if abs(u) >= 1:
            continue
        jag = n[int((x + 400) // 9) % 80] * depth * .13 + abs((x % 9) - 4) * -.9
        dd = max(4, (1 - abs(u) ** 1.35) * depth + jag + 5)
        for y in range(top, min(im.height, int(top + dd))):
            near = sorted(((x - a) ** 2 * 1.7 + (y - b) ** 2 * .7 + (x - a) * (y - b) * .5, a, c) for a, b, c in cells)[:2]
            _, ax, c = near[0]
            v = .44 + .24 * u + .17 * c + .10 * (x > ax) - .30 * (y - top) / dd
            if near[1][0] - near[0][0] < 9:  # lit or shaded edge between planes
                v += .16 if near[1][1] < ax else -.12
            px[x, y] = ramp_pick(ROCK, v, x, y, .45) + (255,)


def grass(im, cx, top, half, seed, thick=7):
    R = random.Random(seed)
    px = im.load()
    for x in range(int(cx - half), int(cx + half) + 1):
        u = (x - cx) / half
        crown = int(round(thick * (1 - u * u) ** .5))
        drip = 2 + (R.random() < .45) * R.randint(1, 4)
        for y in range(top - crown, top + drip):
            if y < top - crown + 1:
                c = "#c9ffd6"
            elif y < top - 1:
                c = MINT if (BAYER[y % 4, x % 4] > .28 + .3 * (u < -.3)) else "#5fd6a8"
            else:
                c = "#38a894" if y < top + 1 else "#2b7f86"
            px[x, y] = rgb(c) + (255,)


def pine(d, x, y, h, c1="#38a894", c2="#5fd6a8"):
    d.rectangle([x, y - 2, x, y], fill="#5b2f6b")
    for i in range(h):
        w = (i % 4) + i // 4
        d.line([x - w, y - h - 2 + i, x + w, y - h - 2 + i], fill=c1)
        if w:
            d.line([x + 1, y - h - 2 + i, x + w, y - h - 2 + i], fill=c2)


def small_islands():
    im = new(84, 64)
    rock_body(im, 42, 26, 36, 32, 5)
    grass(im, 42, 26, 37, 2, 5)
    d = ImageDraw.Draw(im)
    pine(d, 26, 22, 14); pine(d, 34, 21, 10); pine(d, 60, 22, 12)
    save(im, "island-a.png")
    im = new(56, 44)
    rock_body(im, 28, 18, 22, 22, 11)
    grass(im, 28, 18, 23, 8, 4)
    d = ImageDraw.Draw(im)
    d.rectangle([20, 6, 21, 14], fill=INDIGO); d.polygon([(22, 6), (30, 8), (22, 11)], fill=PINK)
    pine(d, 36, 15, 9)
    save(im, "island-b.png")


# ---------------------------------------------------------------- hero island
def hero():
    W, H = 250, 214
    base = new(W, H)
    rock_body(base, 124, 124, 104, 70, 21)
    grass(base, 124, 124, 106, 6, 12)
    d = ImageDraw.Draw(base)
    R = random.Random(8)
    # flowers + tufts
    for _ in range(34):
        x = R.randrange(30, 218); u = (x - 124) / 106
        y = 124 - int(9 * (1 - u * u) ** .5 * R.random()) - 1
        d.point((x, y), R.choice([PINK, BUTTER, WHITE, "#38a894", "#38a894"]))
    # blossom tree (left)
    for i in range(34):
        w = 3 + (i > 26) * (i - 26) // 2
        x0 = 58 + int(3 * math.sin(i / 9))
        d.line([x0 - w, 86 + i, x0 + w, 86 + i], fill="#5b2f6b")
        d.line([x0 + 1, 86 + i, x0 + w, 86 + i], fill="#8a4a86")
    d.line([58, 92, 44, 78], fill="#5b2f6b", width=3)
    d.line([60, 90, 76, 76], fill="#8a4a86", width=3)
    leaf = ["#8a3aa8", "#b84fc0", "#e56dc0", "#ff8fc7", "#ffb6d3", "#ffe0e2"]
    balls(base, [(36, 74, 15), (82, 72, 14), (50, 80, 14), (68, 80, 13), (44, 56, 17), (74, 56, 17), (60, 44, 19), (58, 64, 17)], leaf, dither=.6)
    d = ImageDraw.Draw(base)
    for _ in range(26):  # leaf clusters
        x, y = R.randrange(26, 92), R.randrange(32, 88)
        if base.getpixel((x, y))[3] and base.getpixel((x, y + 2))[3]:
            c = R.choice(["#ffe0e2", "#ffb6d3", "#b84fc0"])
            d.point([(x, y), (x + 1, y), (x + 1, y + 1)], c)
    # easel with a sketch
    ex, ey = 92, 88
    d.line([ex + 2, ey + 30, ex + 8, ey - 3], fill="#7b4a5e", width=2)
    d.line([ex + 22, ey + 30, ex + 16, ey - 3], fill="#a5684f", width=2)
    d.rectangle([ex, ey, ex + 24, ey + 20], fill=INK)
    d.rectangle([ex + 1, ey + 1, ex + 23, ey + 19], fill="#fff4dc")
    d.line([(ex + 3, ey + 15), (ex + 9, ey + 7), (ex + 13, ey + 12), (ex + 17, ey + 5), (ex + 21, ey + 15)], fill=VIOLET)
    d.ellipse([ex + 4, ey + 3, ex + 7, ey + 6], outline=PINK)
    d.line([ex + 3, ey + 17, ex + 16, ey + 17], fill="#c9a9b8")
    d.rectangle([ex - 1, ey + 21, ex + 25, ey + 22], fill="#a5684f")
    d.point([(ex + 4, ey + 20), (ex + 5, ey + 20)], CYAN); d.point([(ex + 8, ey + 20), (ex + 9, ey + 20)], PINK)
    # desk
    dx, dy = 128, 100
    d.rectangle([dx, dy, dx + 62, dy + 3], fill="#e09a6c"); d.line([dx, dy, dx + 62, dy], fill="#ffd0a0")
    d.line([dx, dy + 4, dx + 62, dy + 4], fill="#7b4a5e")
    for x in (dx + 2, dx + 57):
        d.rectangle([x, dy + 5, x + 3, dy + 20], fill="#a5684f"); d.line([x, dy + 5, x, dy + 20], fill="#7b4a5e")
    d.rectangle([dx + 43, dy + 5, dx + 56, dy + 14], fill="#a5684f"); d.line([dx + 48, dy + 9, dx + 51, dy + 9], fill=BUTTER)
    # monitor
    mx, my = 137, 64
    d.rectangle([mx + 17, my + 31, mx + 27, my + 35], fill="#8f76e8")
    d.rectangle([mx - 1, my - 1, mx + 45, my + 32], fill=INK)
    d.rectangle([mx, my, mx + 44, my + 31], fill="#d9cdfd"); d.line([mx, my, mx + 44, my], fill=WHITE)
    d.rectangle([mx, my + 28, mx + 44, my + 31], fill=LAV); d.point([(mx + 40, my + 30), (mx + 41, my + 30)], MINT)
    d.rectangle([mx + 3, my + 3, mx + 41, my + 26], fill="#231457")
    # mug, books
    d.rectangle([dx + 54, dy - 6, dx + 58, dy - 1], fill=CYAN); d.rectangle([dx + 59, dy - 5, dx + 60, dy - 3], outline=CYAN)
    d.rectangle([dx + 1, dy - 3, dx + 8, dy - 1], fill=BLUE); d.rectangle([dx + 2, dy - 6, dx + 8, dy - 4], fill=PINK)
    # chair + person from behind (hood up in lavender, dark hair)
    cx = 159
    d.rectangle([cx - 1, 118, cx + 1, 124], fill=INK); d.line([cx - 7, 125, cx + 7, 125], fill=INK)
    d.rectangle([cx - 10, 114, cx + 10, 118], fill=INDIGO)
    d.rectangle([cx - 11, 97, cx + 11, 113], fill=VIOLET); d.rectangle([cx + 7, 97, cx + 11, 113], fill="#8a63ee")
    d.rectangle([cx - 14, 101, cx - 10, 107], fill="#573bb0"); d.rectangle([cx + 10, 101, cx + 14, 107], fill="#8a63ee")
    d.rectangle([cx - 8, 103, cx + 8, 115], fill="#33205f"); d.line([cx - 7, 104, cx + 7, 104], fill="#5a4090")
    hair = ["#20102f", "#341a45", "#4e2a5e", "#7a4778"]
    balls(base, [(cx, 92, 9)], hair, dither=.4)
    d = ImageDraw.Draw(base)
    d.rectangle([cx - 8, 92, cx + 8, 104], fill="#2a153b")
    for x in range(cx - 8, cx + 9, 3):
        d.line([x, 93, x, 104 + (x % 2)], fill="#4e2a5e" if x > cx else "#3a1f4d")
    d.arc([cx - 11, 81, cx + 11, 101], 180, 360, fill=CYAN); d.rectangle([cx - 12, 89, cx - 9, 95], fill=CYAN); d.rectangle([cx + 9, 89, cx + 12, 95], fill="#a6f3fa")
    # telescope
    tx = 208
    d.line([tx, 104, tx - 6, 120], fill="#a5684f", width=2); d.line([tx, 104, tx + 6, 119], fill="#7b4a5e", width=2); d.line([tx, 104, tx, 121], fill="#7b4a5e")
    for i in range(24):
        w = 2 + (i > 9) + (i > 18)
        x, y = tx - 9 + i, 109 - int(i * .75)
        d.line([x, y - w, x, y + w], fill="#8f76e8"); d.point((x, y - w), WHITE); d.line([x, y + 1, x, y + w], fill=VIOLET)
        if i in (9, 18, 23): d.line([x, y - w, x, y + w], fill=BUTTER)
    # lamp post
    lx = 116 + 80
    pts = [(R.randint(5, 37), 0) for _ in range(20)]
    sheet = new(W * 4, H)
    for f in range(4):
        im = base.copy(); d = ImageDraw.Draw(im); px = im.load()
        # stream spills off the left edge
        for y in range(121, 196):
            wob = int(1.2 * math.sin(y / 11))
            fade = (y - 160) / 36
            for x in range(27 + wob, 35 + wob):
                if y > 160 and BAYER[y % 4, x % 4] < fade: continue
                k = (x * 5 + y - f * 4 * 1) % 16
                c = "#a6f3fa" if k < 4 else (WHITE if k == 5 and x % 3 == 0 else CYAN if x > 28 + wob else BLUE)
                px[x, y] = rgb(c) + (255,)
        # screen: scatter plot with a trend line
        S = random.Random(5)
        ox, oy = mx + 6, my + 24
        d.line([ox, my + 5, ox, oy], fill="#6d5bb8"); d.line([ox, oy, ox + 32, oy], fill="#6d5bb8")
        for i in range(22):
            x = S.randint(2, 31); y = int(2 + x * .5 + S.uniform(-4, 4))
            if (i + f) % 9: d.point((ox + x, oy - max(1, min(18, y))), PINK if i % 3 else BUTTER)
        d.line([ox + 1, oy - 2, ox + 31, oy - 17], fill=CYAN)
        # petals drifting
        for i in range(5):
            x = (92 + i * 9 + f * 2) % 130; y = 92 + (i * 13 + f * 3) % 34
            if not px[x, y][3] or i % 2: d.point((x, y), "#ffb6d3")
        sheet.paste(im, (W * f, 0))
    save(sheet, "hero-island.png")


# ---------------------------------------------------------------- landing site
def landing():
    W, H = 640, 150
    R = random.Random(31)
    far = new(W, H); px = far.load()
    for x in range(W):
        t = x / W * 2 * math.pi
        h = 60 + 20 * math.sin(2 * t + 1) + 13 * math.sin(5 * t) + 6 * abs(math.sin(11 * t + .4)) + 3 * math.sin(23 * t)
        for y in range(int(H - h), H):
            e = y - (H - h)
            v = .85 - e / 40 + .15 * math.sin(x / 5 + y / 3)
            px[x, y] = ramp_pick(["#2c1c68", "#35237a", "#4a33a0", "#6a4cc4"], v, x, y, .6) + (255,)
    save(far, "hills-far.png")
    near = new(W, H); px = near.load()
    def ground(x):
        t = x / W * 2 * math.pi
        return 40 + 8 * math.sin(t + .5) + 4 * math.sin(3 * t)
    for x in range(W):
        h = ground(x)
        for y in range(int(H - h), H):
            e = int(y - (H - h))
            c = "#5fd6a8" if e < 1 else "#2f8f92" if e < 3 + (x * 7 % 5) // 2 else None
            if c is None:
                c = "#1f3f6f" if BAYER[y % 4, x % 4] > (e - 4) / 14 else "#1b2553"
                if e > 20: c = "#1b2553" if BAYER[y % 4, x % 4] > (e - 20) / 16 else "#1a1440"
            px[x, y] = rgb(c) + (255,)
    d = ImageDraw.Draw(near)
    for _ in range(46):
        x = R.randrange(12, W - 12)
        if 380 < x < 520: continue
        pine(d, x, int(H - ground(x)) + 1, R.choice([12, 16, 20, 26, 30]), "#1e4a78", "#2f8f92")
    for _ in range(60):
        x = R.randrange(4, W - 4); d.point((x, int(H - ground(x)) + R.randrange(3, 22)), R.choice([CYAN, PINK, BUTTER, "#2f8f92"]))
    save(near, "hills-near.png")

    im = new(96, 62); d = ImageDraw.Draw(im)
    for x0, x1 in ((26, 16), (70, 80), (48, 48)):
        d.line([x0, 40, x1, 58], fill=LAV, width=2); d.line([x1 - 4, 59, x1 + 4, 59], fill=WHITE)
    glass = ["#3fa9e6", CYAN, "#a6f3fa", WHITE]
    balls(im, [(48, 22, 17)], glass, light=(-.5, -.8), dither=.5)
    px = im.load()
    for y in range(22, 46):
        for x in range(96):
            u, v = (x + .5 - 48) / 45, (y - 33) / 11
            if u * u + v * v <= 1:
                px[x, y] = ramp_pick(["#432a8c", VIOLET, "#8f76e8", LAV, "#d9cdfd", WHITE], .62 - .3 * v - .25 * u, x, y, .5) + (255,)
    for i, x in enumerate(range(12, 90, 12)):
        c = [BUTTER, PINK, CYAN][i % 3]
        y = 34 + int(4 * (1 - ((x - 48) / 45) ** 2))
        d.rectangle([x - 1, y, x + 2, y + 2], fill=c); d.point((x - 1, y), WHITE)
    save(im, "ship.png")


# ---------------------------------------------------------------- project covers (160x90)
def scene(bg1, bg2, seed=1):
    im = new(160, 90)
    gradient(im, [(0, bg1), (1, bg2)])
    return im, ImageDraw.Draw(im)


def window(d, x, y, w, h, bar=VIOLET, fill="#fffaff"):
    d.rectangle([x + 3, y + 3, x + w + 3, y + h + 3], fill=INK)
    d.rectangle([x, y, x + w, y + h], fill=INK)
    d.rectangle([x + 1, y + 1, x + w - 1, y + h - 1], fill=fill)
    d.rectangle([x + 1, y + 1, x + w - 1, y + 7], fill=bar)
    for i, c in enumerate((PINK, BUTTER, MINT)):
        d.rectangle([x + w - 6 - i * 5, y + 3, x + w - 4 - i * 5, y + 5], fill=c)


def covers():
    # 1 Data Detective: spreadsheet under a magnifier that reveals a chart
    im, d = scene("#5a3ec8", "#8a63ee")
    window(d, 16, 12, 92, 64, BLUE)
    R = random.Random(2)
    for r in range(8):
        for c in range(6):
            x, y = 21 + c * 14, 23 + r * 6
            col = LAV if r == 0 else "#d9cdfd"
            if (r, c) in ((2, 1), (5, 3), (6, 0)): col = PINK
            d.rectangle([x, y, x + R.randint(6, 11), y + 3], fill=col)
    lens = Image.new("L", im.size, 0); ImageDraw.Draw(lens).ellipse([78, 24, 132, 78], fill=255)
    inner = new(160, 90, "#231457"); di = ImageDraw.Draw(inner)
    for i, (h, c) in enumerate(((12, CYAN), (20, MINT), (16, CYAN), (30, BUTTER), (24, PINK), (36, CYAN))):
        di.rectangle([87 + i * 6, 70 - h, 90 + i * 6, 70], fill=c)
    di.line([84, 71, 126, 71], fill=LAV)
    im.paste(inner, (0, 0), lens)
    d = ImageDraw.Draw(im)
    d.line([124, 70, 142, 84], fill=INK, width=9); d.line([125, 70, 142, 83], fill=BUTTER, width=5)
    d.ellipse([75, 21, 135, 81], outline=INK, width=2); d.ellipse([77, 23, 133, 79], outline=BUTTER, width=3)
    d.arc([84, 30, 126, 72], 190, 235, fill=WHITE, width=2)
    save(im, "covers/data-detective.png")

    # 2 ECG: heart and trace
    im, d = scene("#1f1550", "#39207a")
    for x in range(0, 160, 10): d.line([x, 0, x, 90], fill="#3a2a80")
    for y in range(0, 90, 10): d.line([0, y, 160, y], fill="#3a2a80")
    px = im.load(); ramp = ["#a83279", "#e0528f", "#ff7fae", "#ffb3c4", WHITE]
    for y in range(90):
        for x in range(160):
            u, v = (x - 80) / 27, -(y - 43) / 27
            f = (u * u + v * v - 1) ** 3 - u * u * v ** 3
            if f < .06: px[x, y] = rgb(INK) + (255,)
            if f < 0: px[x, y] = ramp_pick(ramp, .5 + .32 * u * .6 + .42 * v, x, y, .6) + (255,)
    d = ImageDraw.Draw(im)
    pts = [(0, 52), (28, 52), (33, 47), (38, 52), (44, 52), (48, 60), (54, 18), (61, 72), (66, 52), (76, 52), (84, 45), (92, 52), (104, 52), (108, 58), (114, 22), (121, 70), (126, 52), (160, 52)]
    d.line([(x, y + 2) for x, y in pts], fill=INK, width=4); d.line(pts, fill=CYAN, width=2)
    save(im, "covers/ecg.png")

    # 3 Comments sorted into four trays
    im, d = scene("#ffb59a", "#ffd9b0")
    for i, c in enumerate((MINT, BUTTER, PEACH, PINK)):
        x = 12 + i * 36
        d.rectangle([x, 62, x + 27, 82], fill=INK); d.rectangle([x + 1, 63, x + 26, 81], fill=c); d.rectangle([x + 4, 66, x + 23, 69], fill=INK)
    def bubble(x, y, w, h, c, lines, tail=4):
        d.rectangle([x + 2, y + 2, x + w + 2, y + h + 2], fill=INK)
        d.rectangle([x, y, x + w, y + h], fill=INK); d.rectangle([x + 1, y + 1, x + w - 1, y + h - 1], fill=c)
        d.polygon([(x + tail, y + h), (x + tail, y + h + 6), (x + tail + 6, y + h)], fill=INK); d.polygon([(x + tail + 1, y + h - 1), (x + tail + 1, y + h + 3), (x + tail + 4, y + h - 1)], fill=c)
        for i, l in enumerate(lines): d.rectangle([x + 4, y + 4 + i * 4, x + 4 + l, y + 5 + i * 4], fill=VIOLET)
    bubble(12, 10, 42, 22, WHITE, (32, 26, 18, 30)); bubble(64, 6, 34, 16, MINT, (24, 16, 20)); bubble(108, 12, 40, 20, WHITE, (30, 22, 28))
    bubble(20, 42, 20, 11, MINT, (12, 8)); bubble(60, 36, 22, 14, BUTTER, (12, 14)); bubble(92, 46, 16, 9, PEACH, (8,)); bubble(127, 44, 18, 11, PINK, (10, 6))
    save(im, "covers/comments.png")

    # 4 MCQ: five options, three ranked
    im, d = scene("#8ceaf4", "#c9f6e4")
    window(d, 26, 8, 108, 72, VIOLET)
    d.rectangle([32, 20, 116, 21], fill=INK); d.rectangle([32, 24, 92, 25], fill=INK)
    for i, (c, l) in enumerate(((MINT, 60), (PALE, 48), (BUTTER, 66), (PALE, 40), (PEACH, 54))):
        y = 30 + i * 10
        d.rectangle([32, y, 126, y + 7], fill=c); d.rectangle([34, y + 2, 37, y + 5], fill=VIOLET); d.rectangle([42, y + 3, 42 + l, y + 4], fill=INK)
    for y, n in ((30, 3), (50, 2), (70, 1)):
        for k in range(n): d.rectangle([122 - k * 4, y + 2, 124 - k * 4, y + 5], fill=INK)
    d.line([(118, 24), (128, 36), (148, 12)], fill=INK, width=8); d.line([(119, 24), (128, 34), (147, 13)], fill=MINT, width=4)
    save(im, "covers/mcq.png")

    # 5 Parking lot from above
    im = new(160, 90, "#4a4d9c"); d = ImageDraw.Draw(im)
    for _ in range(260): d.point((R.randrange(160), R.randrange(90)), "#53579f")
    for x in range(8, 160, 14): d.rectangle([x, 44, x + 7, 45], fill=BUTTER)
    def car(x, y, c, hi, up=True):
        d.rectangle([x + 2, y + 2, x + 16, y + 27], fill="#33357a")
        d.rectangle([x, y + 1, x + 14, y + 25], fill=c); d.rectangle([x + 1, y, x + 13, y + 26], fill=c); d.rectangle([x + 11, y + 2, x + 13, y + 24], fill=hi)
        d.rectangle([x + 2, y + (7 if up else 5), x + 12, y + 10], fill="#231457"); d.rectangle([x + 2, y + 18, x + 12, y + 21], fill="#231457")
        d.point([(x + 2, y + 1), (x + 12, y + 1)], BUTTER)
    for i in range(8):
        for y in (0, 58): d.rectangle([4 + i * 21, y, 5 + i * 21, y + 32], fill="#d9cdfd")
    car(8, 3, PINK, "#ffc0dc"); car(50, 3, CYAN, "#b9f5fb"); car(71, 3, BUTTER, "#fff3bd"); car(134, 3, LAV, "#ddd0ff")
    car(8, 61, MINT, "#c9ffd6"); car(29, 61, PEACH, "#ffd9c8"); car(92, 61, PINK, "#ffc0dc"); car(113, 61, BLUE, "#7d9bff")
    for x, y in ((92, 5), (50, 63)):
        d.rectangle([x, y, x + 14, y + 22], outline=MINT); d.rectangle([x + 4, y + 6, x + 5, y + 16], fill=MINT); d.rectangle([x + 4, y + 6, x + 9, y + 11], outline=MINT); d.line([x + 10, y + 7, x + 10, y + 10], fill=MINT)
    save(im, "covers/parking.png")

    # 6 Trek: ridge, trail and camp
    im = new(160, 90); gradient(im, [(0, "#6a7dff"), (.45, "#a9b8ff"), (.8, "#ffd3c4"), (1, "#ffe9b8")])
    px = im.load()
    def ridge(peaks, ramp, snow=None):
        for x in range(160):
            top = min(py + abs(x - pxx) * s + 1.5 * math.sin(x * .9) for pxx, py, s in peaks)
            pk = min(peaks, key=lambda p: p[1] + abs(x - p[0]) * p[2])
            for y in range(max(0, int(top)), 90):
                v = .72 if x > pk[0] + 2 * math.sin(y / 3) else .25
                c = ramp_pick(ramp, v - (y - top) / 260, x, y, .5)
                if snow and y < pk[1] + 11 + 3 * math.sin(x * 1.3): c = rgb(WHITE if x > pk[0] else "#c9c0ff")
                px[x, y] = c + (255,)
    ridge([(112, 14, .8), (40, 28, .7), (150, 34, .7)], ["#5a3eab", "#7a57c9", "#a98be8", "#d0a9ea"], True)
    ridge([(74, 48, .42), (10, 52, .5), (140, 56, .4)], ["#1f6f86", "#38a894", "#5fd6a8", "#a8f3c4"])
    d = ImageDraw.Draw(im)
    trail = [(70, 90), (84, 82), (72, 75), (82, 68), (74, 61), (76, 52)]
    for i, w in enumerate((5, 4, 3, 2, 2)): d.line([trail[i], trail[i + 1]], fill="#ffe9b8", width=w)
    d.line([76, 38, 76, 50], fill=INK); d.polygon([(77, 38), (86, 41), (77, 44)], fill=PINK)
    d.polygon([(108, 82), (122, 62), (136, 82)], fill=INK); d.polygon([(110, 81), (122, 64), (126, 81)], fill=PEACH); d.polygon([(127, 81), (123, 65), (134, 81)], fill="#e5787f"); d.polygon([(115, 81), (120, 70), (121, 81)], fill=INK)
    for x, h in ((16, 20), (26, 14), (148, 18), (40, 10)): pine(d, x, 84, h, "#1f5f7e", "#2f8f92")
    save(im, "covers/trek.png")


# ---------------------------------------------------------------- 16x16 icons
def icons():
    K = INK
    def ic(name, fn):
        im = new(16, 16); d = ImageDraw.Draw(im)
        fn(d, lambda x, y, x2, y2, c: d.rectangle([x, y, x2, y2], fill=c), lambda pts, c: d.point(pts, c), lambda pts, c, w=1: d.line(pts, fill=c, width=w))
        save(im, f"icons/{name}.png")

    def snake(d, r, p, l):
        r(3, 1, 11, 5, K); r(4, 2, 10, 4, BLUE); r(8, 4, 12, 9, K); r(9, 3, 11, 8, BLUE); r(3, 6, 11, 10, K); r(4, 7, 11, 9, BLUE)
        r(3, 7, 6, 14, K); r(4, 8, 6, 13, BUTTER); r(4, 11, 13, 15, K); r(5, 12, 12, 14, BUTTER); r(10, 10, 13, 13, K); r(11, 11, 12, 13, BUTTER)
        p([(5, 3)], WHITE); p([(2, 4), (1, 3), (1, 5)], PINK)
    def db(d, r, p, l, c=CYAN, hi="#b9f5fb", y0=1):
        r(2, y0 + 1, 13, 13, K); r(3, y0, 12, 14, K); r(3, y0 + 1, 12, 13, c); r(4, y0 + 1, 11, 2 + y0, hi)
        for y in (y0 + 4, y0 + 8): r(3, y, 12, y, K)
        for y in (y0 + 6, y0 + 10): p([(10, y), (11, y)], WHITE)
    def panda(d, r, p, l):
        r(1, 1, 5, 5, K); r(10, 1, 14, 5, K); r(3, 2, 12, 14, K); r(2, 4, 13, 12, K); r(4, 3, 11, 13, WHITE); r(3, 5, 12, 11, WHITE)
        r(4, 6, 6, 9, K); r(9, 6, 11, 9, K); p([(5, 7), (10, 7)], WHITE); r(7, 10, 8, 10, K); p([(6, 12), (9, 12)], PINK)
    def cubes(d, r, p, l):
        for x, y, c in ((5, 1, CYAN), (1, 8, BLUE), (9, 8, LAV)):
            r(x, y, x + 6, y + 6, K); r(x + 1, y + 1, x + 5, y + 5, c); r(x + 1, y + 1, x + 5, y + 1, WHITE); r(x + 3, y + 2, x + 3, y + 5, K); r(x + 1, y + 3, x + 5, y + 3, K)
    def sheet(d, r, p, l):
        r(1, 1, 14, 14, K); r(2, 2, 13, 13, WHITE); r(2, 2, 13, 4, MINT); r(2, 5, 4, 13, "#c9ffd6")
        for y in (5, 8, 11): r(2, y, 13, y, "#38a894")
        for x in (5, 9): r(x, 2, x, 13, "#38a894")
    def linechart(d, r, p, l):
        r(0, 0, 15, 15, K); r(1, 1, 14, 14, WHITE); l([(3, 3), (3, 12), (12, 12)], LAV); l([(4, 10), (6, 7), (8, 9), (12, 3)], BLUE, 2); r(12, 2, 13, 3, PINK); r(5, 6, 6, 7, PINK)
    def heat(d, r, p, l):
        r(1, 1, 14, 14, K); cs = [DEEP, VIOLET, CYAN, MINT, BUTTER, PINK]
        for i in range(4):
            for j in range(4): r(2 + i * 3, 2 + j * 3, 4 + i * 3 - (i < 3) * 0, 4 + j * 3, cs[(5 - abs(i - j) * 2 + (i * j) % 2) % 6])
    def boundary(d, r, p, l):
        r(1, 1, 14, 14, K); r(2, 2, 13, 13, "#231457")
        for y in range(2, 14): r(2, y, 13 - (y - 2) if y < 13 else 2, y, "#3b2b8c")
        for x, y in ((4, 4), (7, 3), (4, 8)): r(x, y, x + 1, y + 1, BUTTER)
        for x, y in ((11, 7), (8, 11), (11, 11)): r(x, y, x + 1, y + 1, CYAN)
        l([(3, 13), (13, 3)], WHITE)
    def boost(d, r, p, l):
        d.polygon([(10, 0), (2, 8), (7, 8), (4, 15), (13, 6), (8, 6)], fill=BUTTER, outline=K); l([(9, 2), (5, 7)], WHITE)
        r(0, 1, 4, 5, K); r(1, 2, 3, 4, MINT); r(11, 10, 15, 14, K); r(12, 11, 14, 13, MINT)
    def gear(d, r, p, l):
        r(6, 0, 9, 15, K); r(0, 6, 15, 9, K); r(2, 2, 13, 13, K); r(7, 1, 8, 14, LAV); r(1, 7, 14, 8, LAV); r(3, 3, 12, 12, LAV); r(3, 3, 12, 4, PALE); r(5, 5, 10, 10, K); r(6, 6, 9, 9, BUTTER)
    def gauge(d, r, p, l):
        r(1, 1, 14, 14, K); r(2, 2, 7, 7, MINT); r(8, 2, 13, 7, PALE); r(2, 8, 7, 13, PALE); r(8, 8, 13, 13, MINT); l([(3, 5), (4, 6), (6, 3)], K); l([(9, 11), (10, 12), (12, 9)], K); l([(10, 4), (11, 5)], PINK); l([(11, 4), (10, 5)], PINK); l([(4, 10), (5, 11)], PINK); l([(5, 10), (4, 11)], PINK)
    def folds(d, r, p, l):
        for j in range(4):
            y = 1 + j * 4 - (j > 2) * 0
            r(0, y - 1, 15, y + 2, K)
            for i in range(4): r(1 + i * 4 - (i > 2) * 0, y, 3 + i * 4 - (i == 3), y + 1, PINK if i == 3 - j else LAV)
    def flame(d, r, p, l):
        d.polygon([(8, 0), (3, 7), (2, 11), (5, 15), (10, 15), (13, 11), (12, 6), (10, 8)], fill=PEACH, outline=K); d.polygon([(8, 7), (5, 11), (6, 14), (9, 14), (10, 11)], fill=BUTTER); p([(11, 3)], PINK); r(10, 2, 11, 3, PINK)
    def layers(d, r, p, l):
        a = [(1, 3), (1, 11)]; b = [(6, 0), (6, 6), (6, 12)]; c = [(12, 3), (12, 10)]
        for A, B in ((a, b), (b, c)):
            for q in A:
                for s in B: l([(q[0] + 1, q[1] + 1), (s[0] + 1, s[1] + 1)], "#8f76e8")
        for g, col in ((a, CYAN), (b, PEACH), (c, MINT)):
            for x, y in g: r(x, y, x + 3, y + 3, K); r(x + 1, y + 1, x + 2, y + 2, col)
    def attention(d, r, p, l):
        for i, x in enumerate((1, 5, 9, 13)): l([(x + 1, 12), (8, 4)], [PINK, CYAN, BUTTER, MINT][i], 1)
        r(5, 1, 10, 5, K); r(6, 2, 9, 4, BUTTER)
        for x in (0, 4, 8, 12): r(x, 11, x + 3, 14, K); r(x + 1, 12, x + 2, 13, LAV)
    def atom(d, r, p, l):
        d.ellipse([0, 5, 15, 10], outline=BLUE); d.ellipse([5, 0, 10, 15], outline=BLUE); d.ellipse([3, 3, 12, 12], outline=CYAN); r(6, 6, 9, 9, K); r(7, 7, 8, 8, PINK)
    def flask(d, r, p, l):
        r(5, 0, 10, 2, K); r(6, 1, 9, 1, WHITE); d.polygon([(6, 2), (9, 2), (9, 6), (14, 13), (12, 15), (3, 15), (1, 13), (6, 6)], fill=WHITE, outline=K); d.polygon([(4, 10), (11, 10), (13, 13), (11, 14), (4, 14), (2, 13)], fill=MINT); p([(6, 12), (9, 11), (8, 8), (7, 6)], "#38a894")
    def chevrons(d, r, p, l):
        r(4, 0, 15, 10, K); r(5, 1, 14, 2, MINT); r(5, 3, 14, 9, WHITE); r(0, 5, 11, 15, K); r(1, 6, 10, 7, PEACH); r(1, 8, 10, 14, WHITE); r(2, 10, 4, 12, MINT); r(6, 10, 9, 10, VIOLET); r(6, 12, 8, 12, VIOLET)
    def branch(d, r, p, l):
        r(3, 3, 5, 13, K); r(4, 3, 4, 13, PEACH); l([(5, 9), (10, 9), (11, 7)], K, 3); l([(5, 9), (10, 9), (11, 7)], PEACH)
        for x, y, c in ((2, 0, PINK), (2, 11, PINK), (9, 3, BUTTER)): r(x, y, x + 4, y + 4, K); r(x + 1, y + 1, x + 3, y + 3, c)
    def repo(d, r, p, l):
        r(2, 1, 13, 14, K); r(3, 2, 12, 11, LAV); r(3, 2, 4, 11, VIOLET); r(3, 12, 12, 13, WHITE); r(6, 11, 8, 15, PINK); r(7, 4, 11, 4, WHITE); r(7, 6, 10, 6, WHITE)
    def feather(d, r, p, l):
        db(d, r, p, l, BLUE, "#9db4ff"); d.polygon([(15, 0), (8, 5), (6, 12), (12, 9)], fill=WHITE, outline=K); l([(4, 15), (12, 4)], VIOLET)
    def sql(d, r, p, l): db(d, r, p, l)
    def blocks(d, r, p, l):
        r(5, 0, 10, 5, K); r(6, 1, 9, 4, BUTTER); r(0, 10, 5, 15, K); r(1, 11, 4, 14, PINK); r(10, 10, 15, 15, K); r(11, 11, 14, 14, CYAN); l([(7, 6), (7, 8), (2, 8), (2, 9)], K); l([(8, 8), (13, 8), (13, 9)], K)
    def brain(d, r, p, l):
        r(3, 1, 12, 13, K); r(1, 3, 14, 11, K); r(3, 2, 12, 12, PINK); r(2, 4, 13, 10, PINK); r(7, 1, 8, 13, K)
        for pts in ([(4, 4), (5, 4), (5, 6)], [(3, 8), (5, 8), (5, 10)], [(11, 4), (10, 4), (10, 6)], [(12, 8), (10, 8), (10, 10)]): l(pts, "#a83279")
        r(4, 14, 11, 14, K)
    def spark(d, r, p, l):
        d.polygon([(6, 1), (8, 6), (13, 8), (8, 10), (6, 15), (4, 10), (0, 8), (4, 6)], fill=BUTTER, outline=K); r(12, 0, 13, 5, CYAN); r(10, 2, 15, 3, CYAN); r(12, 12, 13, 14, PINK); r(11, 13, 14, 13, PINK)
    def chip(d, r, p, l):
        for i in (4, 7, 10): r(i, 0, i + 1, 15, K); r(0, i, 15, i + 1, K)
        r(2, 2, 13, 13, K); r(3, 3, 12, 12, VIOLET); r(5, 5, 10, 10, CYAN); r(6, 6, 7, 7, WHITE)
    def code(d, r, p, l):
        r(0, 1, 15, 14, K); r(1, 2, 14, 3, PINK); r(1, 4, 14, 13, "#231457"); l([(3, 6), (5, 8), (3, 10)], CYAN); r(7, 10, 10, 10, BUTTER)
    def cap(d, r, p, l):
        d.polygon([(8, 1), (15, 5), (8, 9), (0, 5)], fill=VIOLET, outline=K); r(3, 7, 12, 12, K); r(4, 8, 11, 11, LAV); d.polygon([(8, 2), (13, 5), (8, 8), (2, 5)], fill=VIOLET); r(14, 5, 14, 11, BUTTER); r(13, 11, 15, 13, BUTTER)
    def trophy(d, r, p, l):
        r(0, 2, 15, 6, K); r(1, 3, 14, 5, "#e0a93a"); r(3, 0, 12, 8, K); r(4, 1, 11, 7, BUTTER); r(5, 1, 5, 6, WHITE); r(5, 8, 10, 9, K); r(7, 9, 8, 12, K); r(4, 12, 11, 15, K); r(5, 13, 10, 14, VIOLET)
    def scroll(d, r, p, l):
        r(2, 0, 13, 15, K); r(3, 1, 12, 14, "#fff4dc"); r(1, 0, 14, 3, K); r(2, 1, 13, 2, PEACH)
        for y, w in ((5, 10), (7, 9), (9, 10), (11, 7)): r(5, y, w, y, VIOLET)
    def people(d, r, p, l):
        r(9, 1, 14, 6, K); r(10, 2, 13, 5, "#b9f5fb"); r(8, 8, 15, 14, K); r(9, 9, 14, 13, CYAN)
        r(2, 2, 8, 8, K); r(3, 3, 7, 7, "#ffd9ec"); r(0, 9, 10, 15, K); r(1, 10, 9, 14, PINK)
        p([(4, 5), (6, 5)], K); p([(12, 4)], K); r(4, 10, 6, 11, WHITE)
    def pencil(d, r, p, l):
        l([(3, 12), (12, 3)], K, 6); l([(4, 11), (11, 4)], BUTTER, 3); r(11, 1, 14, 4, PINK); r(1, 13, 3, 15, K)
    def mail(d, r, p, l):
        r(0, 2, 15, 13, K); r(1, 3, 14, 12, WHITE); l([(1, 3), (7, 8), (8, 8), (14, 3)], VIOLET, 1); l([(2, 3), (7, 7), (8, 7), (13, 3)], PINK); r(1, 12, 14, 12, LAV)
    def shield(d, r, p, l):
        d.polygon([(8, 0), (14, 3), (14, 8), (8, 15), (1, 8), (1, 3)], fill=BLUE, outline=K); l([(5, 7), (7, 9), (11, 5)], WHITE, 2)
    for k, f in dict(python=snake, sql=sql, pandas=panda, numpy=cubes, excel=sheet, matplotlib=linechart, seaborn=heat, sklearn=boundary, lightgbm=boost, features=gear, evaluation=gauge, folds=folds, pytorch=flame, tensorflow=layers, transformers=attention, react=atom, flask=flask, vue=chevrons, git=branch, github=repo, sqlite=feather, dsa=blocks, brain=brain, spark=spark, chip=chip, code=code, education=cap, trophy=trophy, scroll=scroll, people=people, pencil=pencil, shield=shield, mail=mail).items():
        ic(k, f)


# ---------------------------------------------------------------- about picture: one line, half chart, half drawing
def portrait():
    im = new(120, 96, "#231457"); d = ImageDraw.Draw(im); R = random.Random(12)
    for x in range(0, 60, 10): d.line([x, 0, x, 96], fill="#33226f")
    for y in range(6, 96, 10): d.line([0, y, 59, y], fill="#33226f")
    d.rectangle([60, 0, 120, 96], fill="#fff4dc")
    for y in range(10, 96, 9): d.line([62, y, 119, y], fill="#f3e2cc")
    line = [(4, 74), (14, 62), (22, 66), (32, 46), (42, 52), (60, 30)]
    hill = [(60, 30), (68, 18), (76, 34), (84, 26), (100, 56), (108, 48), (119, 64)]
    for _ in range(34):
        x = R.randint(5, 57); y = int(76 - x * .75 + R.uniform(-15, 15)); d.rectangle([x, y, x + 1, y + 1], fill=R.choice([PINK, BUTTER, MINT]))
    d.line(line, fill=CYAN, width=2)
    for x, y in line[1:-1]: d.rectangle([x - 1, y - 1, x + 2, y + 2], fill=WHITE)
    d.line(hill, fill=VIOLET, width=2)
    for i in range(7): d.line([66 + i * 2, 24 + i * 2, 62 + i * 2, 34 + i * 4], fill=LAV)
    for i in range(5): d.line([88 + i * 3, 38 + i * 5, 84 + i * 3, 48 + i * 5], fill=LAV)
    d.ellipse([96, 12, 108, 24], outline=PINK); d.ellipse([97, 13, 107, 23], outline=PEACH)
    for x in (70, 78, 90, 104): d.line([x, 84, x, 74], fill=VIOLET); d.line([x - 3, 80, x, 72], fill="#38a894"); d.line([x + 3, 80, x, 72], fill="#38a894")
    d.line([62, 85, 114, 85], fill=VIOLET)
    d.line([59, 0, 59, 96], fill=INK, width=2)
    d.line([(64, 34), (84, 62)], fill=INK, width=9); d.line([(66, 37), (84, 62)], fill=BUTTER, width=5); d.line([(67, 36), (85, 61)], fill="#fff3bd", width=1)
    d.line([(80, 56), (85, 63)], fill=PINK, width=6); d.polygon([(60, 28), (62, 38), (69, 34)], fill=INK); d.polygon([(61, 30), (63, 37), (68, 34)], fill="#ffd0a0"); d.rectangle([60, 28, 62, 31], fill=INK)
    save(im, "portrait.png")


# ---------------------------------------------------------------- alien companion
FACES = ["happy", "curious", "confused", "surprised", "excited", "sleepy", "relaxed"]


def alien():
    """Sprite sheet. Rows: each expression, then its blink. Columns: 9 look directions."""
    W, H = 28, 30
    sheet = new(W * 9, H * len(FACES) * 2)
    skin = ["#6d4cc4", "#8f6fe6", "#b79cff", "#d3c2ff", "#efe7ff"]
    for fi, face in enumerate(FACES):
        for blink in (0, 1):
            for look in range(9):
                lx, ly = look % 3 - 1, look // 3 - 1
                im = new(W, H); d = ImageDraw.Draw(im)
                # antennae: pose carries a lot of the expression
                tips = {"happy": ((6, 3), (21, 3)), "relaxed": ((6, 4), (21, 4)), "curious": ((9, 2), (24, 5)), "confused": ((4, 6), (17, 2)),
                        "surprised": ((8, 1), (19, 1)), "excited": ((5, 2), (22, 2)), "sleepy": ((3, 9), (24, 9))}[face]
                for (tx, ty), bx in zip(tips, (10, 17)):
                    d.line([bx, 9, (bx + tx) // 2 + (1 if tx < bx else 0), ty + 2, tx, ty + 1], fill=INK, width=3)
                    d.line([bx, 9, (bx + tx) // 2 + (1 if tx < bx else 0), ty + 2, tx, ty + 1], fill="#b79cff", width=1)
                    d.rectangle([tx - 1, ty - 1, tx + 2, ty + 2], fill=INK); glow = "#3fa9e6" if face == "sleepy" else CYAN
                    d.rectangle([tx, ty, tx + 1, ty + 1], fill=glow); d.point((tx, ty), WHITE)
                # suit
                up = face in ("excited", "surprised")
                d.rectangle([9, 21, 18, 28], fill=INK); d.rectangle([10, 21, 17, 27], fill=WHITE); d.rectangle([10, 21, 11, 27], fill="#cdb6fb")
                d.rectangle([10, 24, 17, 24], fill=CYAN); d.rectangle([13, 23, 14, 25], fill=VIOLET); d.rectangle([13, 28, 14, 28], fill=(0, 0, 0, 0))
                for x, s in ((7, 1), (19, -1)):
                    y = 18 if up else 22
                    d.rectangle([x - 1, y - 1, x + 2, y + 3], fill=INK); d.rectangle([x, y, x + 1, y + 2], fill=WHITE); d.rectangle([x, y if up else y + 2, x + 1, y if up else y + 2], fill="#b79cff")
                balls(im, [(14, 14, 9.6), (9.5, 15, 6), (18.5, 15, 6)], skin, light=(.35, -.9), dither=.5, outline=INK)
                # smooth the seams between the head's spheres
                px = im.load()
                for y in range(5, 24):
                    for x in range(3, 26):
                        u, v = (x + .5 - 14) / 11, (y + .5 - 14.5) / 9.4
                        if u * u + v * v <= .93: px[x, y] = ramp_pick(skin, .56 + .18 * u - .46 * v, x, y, .5) + (255,)
                d = ImageDraw.Draw(im)
                shut = blink or face == "sleepy"
                big = {"surprised": (6, 7), "relaxed": (5, 5)}.get(face, (5, 6))
                for side, ex in ((0, 7), (1, 16)):
                    w, h = big; ey = 11
                    if face == "curious" and side: h, ey = 7, 10
                    if face == "confused": w, h, ey = ((5, 6, 10) if side else (4, 4, 13))
                    if face == "surprised": ex, ey = ex - (side == 0), 10
                    if face == "relaxed": ey = 12
                    if face == "excited":
                        d.line([(ex, 14), (ex + 2, 11), (ex + 4, 14)], fill=INK, width=1); d.line([(ex, 15), (ex + 2, 12), (ex + 4, 15)], fill=INK, width=1)
                        continue
                    if shut:
                        d.line([ex, 14, ex + 4, 14], fill=INK); d.point([(ex, 13), (ex + 4, 13)] if face != "sleepy" else [(ex, 13), (ex + 4, 13), (ex + 2, 15)], INK)
                        continue
                    d.rectangle([ex, ey, ex + w - 1, ey + h - 1], fill=INK)
                    d.point([(ex, ey), (ex + w - 1, ey), (ex, ey + h - 1), (ex + w - 1, ey + h - 1)], "#d3c2ff" if ey < 13 else "#b79cff")
                    d.rectangle([ex + 1, ey, ex + w - 2, ey + h - 1], fill=WHITE); d.rectangle([ex, ey + 1, ex + w - 1, ey + h - 2], fill=WHITE)
                    if face == "relaxed": d.line([ex, ey, ex + w - 1, ey], fill="#8f6fe6"); d.line([ex, ey + 1, ex + w - 1, ey + 1], fill="#b79cff")
                    pw, ph = (2, 2) if face == "surprised" or h == 4 else (3, 3) if face == "relaxed" else (3, 4)
                    pxx = ex + (w - pw) // 2 + lx; pyy = min(ey + h - ph, max(ey + 2 * (face == "relaxed"), ey + (h - ph) // 2 + ly))
                    d.rectangle([pxx, pyy, pxx + pw - 1, pyy + ph - 1], fill=INK)
                    if pw == 3: d.point((pxx + 1, pyy + 2), "#3f6bff"); d.point((pxx, pyy), WHITE); d.point((pxx + 1, pyy + 3), CYAN)
                if face in ("happy", "excited", "relaxed"): d.rectangle([5, 17, 6, 17], fill=PINK); d.rectangle([21, 17, 22, 17], fill=PINK)
                if face == "happy": d.line([(12, 18), (13, 19), (14, 19), (15, 18)], fill=INK)
                if face == "relaxed": d.line([(13, 19), (14, 19)], fill=INK); d.point([(12, 18), (15, 18)], INK)
                if face == "curious": d.line([(13, 19), (15, 19)], fill=INK); d.line([16, 8, 20, 8], fill=INK)
                if face == "confused": d.point([(11, 19), (12, 18), (13, 19), (14, 18), (15, 19), (16, 18)], INK); d.line([(7, 11), (10, 10)], fill=INK)
                if face == "surprised": d.rectangle([12, 18, 15, 21], fill=INK); d.rectangle([13, 19, 14, 20], fill="#e56dc0")
                if face == "excited": d.rectangle([11, 17, 16, 20], fill=INK); d.rectangle([12, 19, 15, 20], fill=PINK); d.line([12, 17, 15, 17], fill=WHITE)
                if face == "sleepy": d.rectangle([13, 19, 14, 19], fill=INK)
                sheet.paste(im, (look * W, (fi * 2 + blink) * H))
                if face == "happy" and not blink and look == 4: im.crop((1, 0, 27, 26)).resize((104, 104), 0).save(OUT / "favicon.png")
    save(sheet, "alien.png")


if __name__ == "__main__":
    portrait(); alien(); skies(); clouds(); planet(); small_islands(); hero(); landing(); covers(); icons()
    print("art written to", OUT)
