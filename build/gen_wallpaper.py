#!/usr/bin/env python3
"""Render the Neon District wallpaper.

Composition: the top two thirds stay quiet and dark so desktop icons and
widgets keep their contrast; all the detail sits in the lower third where a
layered skyline recedes into haze.

Depth is built the way a matte painter would: layers are drawn far to near and
a translucent haze veil is laid down *between* them, so distant towers lose
contrast and shift toward the sky colour while the nearest ones stay almost
black. The horizon light bar is drawn behind every building, never across them.
"""
import math, os, random, sys
import cairo
import numpy as np
from PIL import Image, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from palette import (rgbf, rgbt, mix, CYAN, MAGENTA, AMBER, VIOLET, ACID,
                     WALLPAPER_SEED, SKY_STOPS, GROUND, HAZE, FOG_BASE,
                     POOLS, HORIZON_STOPS, LAYER_COLOURS)

W, H = 3840, 2160
HORIZON = 0.700
random.seed(WALLPAPER_SEED)   # per-variant, so each theme gets its own skyline


def new_surface():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    return s, cairo.Context(s)


def to_rgba(surface):
    """cairo ARGB32 (premultiplied, BGRA byte order) -> float RGBA array."""
    surface.flush()
    stride = surface.get_stride()
    buf = np.frombuffer(surface.get_data(), dtype=np.uint8)
    buf = buf.reshape(H, stride // 4, 4)[:, :W, :].astype(np.float32)
    b, g, r, a = buf[..., 0], buf[..., 1], buf[..., 2], buf[..., 3]
    safe = np.where(a == 0, 1.0, a)
    return np.clip(np.dstack([r * 255.0 / safe, g * 255.0 / safe,
                              b * 255.0 / safe, a]), 0, 255)


def set_rgb(cr, hexcol, alpha=1.0):
    r, g, b = rgbf(hexcol)
    cr.set_source_rgba(r, g, b, alpha)


def emit(ctx, col, alpha, x, y, w, h):
    set_rgb(ctx, col, alpha)
    ctx.rectangle(x, y, w, h)
    ctx.fill()


# --------------------------------------------------------------------------
# sky
# --------------------------------------------------------------------------
scene_s, cr = new_surface()

sky = cairo.LinearGradient(0, 0, 0, H * HORIZON)
for _pos, _col in SKY_STOPS:
    sky.add_color_stop_rgb(_pos, *rgbf(_col))
cr.set_source(sky)
cr.rectangle(0, 0, W, H * HORIZON + 2)
cr.fill()
set_rgb(cr, GROUND)
cr.rectangle(0, H * HORIZON, W, H * (1 - HORIZON))
cr.fill()

for cx, cy, rad, col, alpha in POOLS:
    g = cairo.RadialGradient(W * cx, H * cy, 0, W * cx, H * cy, W * rad)
    r, gg, b = rgbf(col)
    g.add_color_stop_rgba(0.0, r, gg, b, alpha)
    g.add_color_stop_rgba(0.5, r, gg, b, alpha * 0.26)
    g.add_color_stop_rgba(1.0, r, gg, b, 0.0)
    cr.set_source(g)
    cr.rectangle(0, 0, W, H)
    cr.fill()

for _ in range(1600):
    x = random.random() * W
    y = (random.random() ** 1.8) * H * HORIZON
    fade = 1.0 - (y / (H * HORIZON)) ** 0.6
    set_rgb(cr, random.choice([CYAN, "#FFFFFF", "#FFFFFF", VIOLET]),
            random.uniform(0.05, 0.55) * fade)
    cr.arc(x, y, random.uniform(0.6, 1.8), 0, math.tau)
    cr.fill()

# dark orbital body, rim-lit from the glow below
ORB_X, ORB_Y, ORB_R = W * 0.805, H * 0.235, W * 0.082
og = cairo.RadialGradient(ORB_X - ORB_R * 0.3, ORB_Y - ORB_R * 0.3, 0,
                          ORB_X, ORB_Y, ORB_R)
og.add_color_stop_rgba(0.0, *rgbf("#04050C"), 1.0)
og.add_color_stop_rgba(0.7, *rgbf("#030409"), 1.0)
og.add_color_stop_rgba(1.0, *rgbf("#020306"), 1.0)
cr.set_source(og)
cr.arc(ORB_X, ORB_Y, ORB_R, 0, math.tau)
cr.fill()
for spread, width, alpha, col in [(0.48, 6.0, 0.09, CYAN),
                                  (0.36, 3.0, 0.26, CYAN),
                                  (0.24, 1.5, 0.55, "#BFF6FF")]:
    cr.set_line_width(width)
    set_rgb(cr, col, alpha)
    cr.arc(ORB_X, ORB_Y, ORB_R - width * 0.4,
           math.pi * (0.5 - spread), math.pi * (0.5 + spread))
    cr.stroke()
cr.set_line_width(1.2)
set_rgb(cr, MAGENTA, 0.18)
cr.arc(ORB_X, ORB_Y, ORB_R - 0.5, math.pi * 1.12, math.pi * 1.62)
cr.stroke()

# aerial light trails, high in the sky and well clear of the skyline
for _ in range(3):
    y0 = H * random.uniform(0.26, 0.52)
    x0 = random.uniform(-200, W * 0.5)
    ln = random.uniform(W * 0.3, W * 0.6)
    dy = random.uniform(-50, 50)
    tc = random.choice([CYAN, "#FFE9B0"])
    grad = cairo.LinearGradient(x0, y0, x0 + ln, y0 + dy)
    grad.add_color_stop_rgba(0.0, *rgbf(tc), 0.0)
    grad.add_color_stop_rgba(0.5, *rgbf(tc), 0.40)
    grad.add_color_stop_rgba(1.0, *rgbf(tc), 0.0)
    cr.set_source(grad)
    cr.set_line_width(random.uniform(1.0, 2.0))
    cr.move_to(x0, y0)
    cr.line_to(x0 + ln, y0 + dy)
    cr.stroke()

# --------------------------------------------------------------------------
# horizon light bar -- behind everything
# --------------------------------------------------------------------------
glow_bg_s, gbg = new_surface()
hb = cairo.LinearGradient(0, 0, W, 0)
for _pos, _col, _a in HORIZON_STOPS:
    hb.add_color_stop_rgba(_pos, *rgbf(_col), _a)
gbg.set_source(hb)
gbg.rectangle(0, H * 0.752 - 7, W, 14)
gbg.fill()

# --------------------------------------------------------------------------
# skyline, far -> near with a haze veil between layers
# --------------------------------------------------------------------------
glow_s, gc = new_surface()

LAYERS = [
    # base_y  min_h  max_h  colour     min_w max_w  win_p  detail veil
    (0.740,  0.020, 0.078, LAYER_COLOURS[0],  22,   72,   0.000, False, 0.34),
    (0.786,  0.038, 0.135, LAYER_COLOURS[1],  30,   96,   0.030, False, 0.28),
    (0.844,  0.055, 0.190, LAYER_COLOURS[2],  42,  140,   0.075, True,  0.22),
    (0.916,  0.072, 0.250, LAYER_COLOURS[3],  58,  190,   0.100, True,  0.15),
    (1.005,  0.090, 0.310, LAYER_COLOURS[4],  90,  300,   0.070, True,  0.00),
]

WINDOW_COLS = [AMBER] * 5 + [CYAN] * 3 + ["#FFE9B0"] * 2 + [MAGENTA]


def draw_building(ctx, x, bw, base_y, bh, col, detail):
    """Stacked-tier silhouette. Returns the y of the highest solid point."""
    top = base_y - bh
    set_rgb(ctx, col, 1.0)
    ctx.rectangle(x, top, bw, H - top)
    ctx.fill()

    if detail and random.random() < 0.30:      # short annex beside the tower
        aw = bw * random.uniform(0.25, 0.5)
        ah = bh * random.uniform(0.3, 0.65)
        ax = x - aw if random.random() < 0.5 else x + bw
        set_rgb(ctx, col, 1.0)
        ctx.rectangle(ax, base_y - ah, aw, H)
        ctx.fill()

    tiers = random.choice([0, 0, 1, 1, 2, 3]) if detail else random.choice([0, 0, 1])
    tw, ty = bw, top
    for _ in range(tiers):                     # ziggurat setbacks
        tw *= random.uniform(0.55, 0.8)
        th = bh * random.uniform(0.05, 0.14)
        tx = x + (bw - tw) / 2
        set_rgb(ctx, col, 1.0)
        ctx.rectangle(tx, ty - th, tw, th + 3)
        ctx.fill()
        ty -= th
    if random.random() < (0.35 if detail else 0.14):
        mast = random.uniform(bh * 0.08, bh * 0.30)
        set_rgb(ctx, col, 1.0)
        ctx.rectangle(x + bw / 2 - 2.5, ty - mast, 5, mast + 3)
        ctx.fill()
        ty -= mast
        lamp = random.choice([MAGENTA, "#FF3B5C", CYAN])
        emit(gc, lamp, 0.95, x + bw / 2 - 4.5, ty - 5, 9, 9)
    return top


city_s, cc = new_surface()
for li, (by, minh, maxh, col, minw, maxw, wp, detail, veil) in enumerate(LAYERS):
    base_y = H * by
    x = -random.uniform(0, 150)
    while x < W + 120:
        bw = random.uniform(minw, maxw)
        # a few landmark towers per layer keep the skyline from flat-lining
        scale = random.choice([0.5, 0.65, 0.8, 0.95, 1.0, 1.0, 1.1, 1.45])
        bh = H * random.uniform(minh, maxh) * scale
        top = draw_building(cc, x, bw, base_y, bh, col, detail)

        lit = random.choice([0.08, 0.25, 0.55, 1.0, 1.0, 1.4])
        if wp > 0:
            gx = x + 9
            while gx < x + bw - 11:
                gy = top + 16
                while gy < base_y - 14:
                    if random.random() < wp * lit:
                        wc = random.choice(WINDOW_COLS)
                        a = random.uniform(0.35, 1.0)
                        emit(cc, wc, a * 0.85, gx, gy, 6, 9)
                        if a > 0.78:
                            emit(gc, wc, (a - 0.5) * 0.9, gx, gy, 6, 9)
                    gy += 22
                gx += 15

        if li >= 2 and random.random() < 0.24:
            nc = random.choice([CYAN, MAGENTA, CYAN, AMBER, ACID])
            if random.random() < 0.6:
                sh = bh * random.uniform(0.14, 0.40)
                sx = x + random.uniform(7, max(8, bw - 15))
                sy = top + bh * random.uniform(0.08, 0.32)
                emit(cc, nc, 0.95, sx, sy, 5, sh)
                emit(gc, nc, 0.80, sx - 1, sy, 7, sh)
            else:
                sy = top + bh * random.uniform(0.12, 0.5)
                emit(cc, nc, 0.92, x + 6, sy, bw - 12, 4)
                emit(gc, nc, 0.75, x + 6, sy - 1, bw - 12, 6)

        x += bw + random.uniform(6, 30)

    if veil > 0:                               # atmospheric veil over this layer
        v = cairo.LinearGradient(0, H * (by - 0.30), 0, H * (by + 0.06))
        r, g, b = rgbf(HAZE)
        v.add_color_stop_rgba(0.0, r, g, b, veil * 0.45)
        v.add_color_stop_rgba(0.7, r, g, b, veil)
        v.add_color_stop_rgba(1.0, r, g, b, veil * 1.1)
        cc.set_source(v)
        cc.rectangle(0, 0, W, H)
        cc.fill()

# --------------------------------------------------------------------------
# composite
# --------------------------------------------------------------------------
def over(dst, src):
    a = src[..., 3:4] / 255.0
    return dst[..., :3] * (1 - a) + src[..., :3] * a


def bloom(glow_arr, spec):
    emis = glow_arr[..., :3] * (glow_arr[..., 3:4] / 255.0)
    acc = np.zeros_like(emis)
    for radius, weight in spec:
        b = Image.fromarray(np.clip(emis, 0, 255).astype(np.uint8), "RGB")
        acc += np.asarray(b.filter(ImageFilter.GaussianBlur(radius)),
                          dtype=np.float32) * weight
    return np.clip(acc, 0, 255)


def screen(dst, add):
    return 255.0 - (255.0 - dst) * (255.0 - add) / 255.0


glow_bg = to_rgba(glow_bg_s)
img = to_rgba(scene_s)[..., :3]
img = screen(img, bloom(glow_bg, [(8, 0.55), (40, 0.55), (150, 0.50), (380, 0.34)]))
img = over(np.dstack([img, np.full((H, W, 1), 255, np.float32)]), to_rgba(city_s))
# the same source scattered by the air in front of the skyline
img = screen(img, bloom(glow_bg, [(170, 0.42), (420, 0.34)]))
img = screen(img, bloom(to_rgba(glow_s), [(4, 0.55), (18, 0.45), (70, 0.35), (200, 0.20)]))

# ground fog pooled just above the skyline base
yy = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
fog = np.exp(-((yy - (HORIZON + 0.02)) ** 2) / (2 * 0.05 ** 2))
tint = np.array(rgbt(mix(FOG_BASE, CYAN, 0.12)), dtype=np.float32)
img = img * (1 - fog * 0.26) + tint * (fog * 0.26)

xx = np.linspace(-1, 1, W, dtype=np.float32)[None, :, None]
yv = np.linspace(-1, 1, H, dtype=np.float32)[:, None, None]
vig = 1.0 - 0.44 * np.clip((xx ** 2 * 0.72 + yv ** 2 * 0.95), 0, 1) ** 1.45
img *= vig

img *= 1.0 - 0.014 * (np.arange(H, dtype=np.float32)[:, None, None] % 3 == 0)
rng = np.random.default_rng(7)
img += rng.normal(0, 2.0, (H, W, 1)).astype(np.float32)
img += rng.normal(0, 0.9, (H, W, 3)).astype(np.float32)

# colour grade: lift shadows toward blue, gentle S-curve
n = np.clip(img, 0, 255) / 255.0
n = n + np.array([-0.004, 0.002, 0.016], np.float32) * (1.0 - n) ** 2
n = np.clip(n, 0, 1)
n = n * n * (3.0 - 2.0 * n) * 0.30 + n * 0.70
img = n * 255.0

out = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), "RGB")

dest = os.path.expanduser(sys.argv[1] if len(sys.argv) > 1 else ".")
os.makedirs(dest, exist_ok=True)
out.save(os.path.join(dest, "3840x2160.png"), optimize=True)
for w, h in [(2560, 1440), (1920, 1080), (1366, 768)]:
    out.resize((w, h), Image.LANCZOS).save(os.path.join(dest, f"{w}x{h}.png"), optimize=True)

dark = np.clip(np.asarray(out, dtype=np.float32) * (0.55 * vig), 0, 255).astype(np.uint8)
Image.fromarray(dark, "RGB").save(os.path.join(dest, "lockscreen-3840x2160.png"), optimize=True)
Image.fromarray(dark, "RGB").resize((1920, 1080), Image.LANCZOS).save(
    os.path.join(dest, "splash-1920x1080.png"), optimize=True)
out.resize((1280, 720), Image.LANCZOS).save(os.path.join(dest, "preview.png"), optimize=True)
print("wallpaper written to", dest)
