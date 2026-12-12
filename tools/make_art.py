#!/usr/bin/env python3
"""
Procedural placeholder art for REBOOT: Last Class Standing.

GUI masks (dialogue box, buttons, menus) live in tools/make_ui.py.

Every image in game/images and the custom GUI pieces are generated here so the
project runs out of the box. Swap any PNG for real art later - just keep the
same file name and size.

Usage:  python3 tools/make_art.py          (needs Pillow + numpy)
"""
import math
import os
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAME = os.path.join(ROOT, "game")
IMG = os.path.join(GAME, "images")
FONT_TITLE = os.path.join(GAME, "fonts", "Anton-Regular.ttf")

W, H = 1280, 720
SS = 2  # supersampling factor for smooth edges

# Mirrors game/theme.rpy (PINK #ff2e93, INK #0e0b12, CYAN #2ee6e6, PAPER #f3eee4).
PINK = (255, 46, 147)
PINK_DK = (122, 12, 70)
CYAN = (46, 230, 230)
INK = (14, 11, 18)
WHITE = (243, 238, 228)

random.seed(7)


def out(path, im):
    full = os.path.join(GAME, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    im.save(full, optimize=True)
    print("wrote", path, im.size)


def canvas(w, h, color=(0, 0, 0, 0)):
    im = Image.new("RGBA", (w * SS, h * SS), color)
    return im, ImageDraw.Draw(im)


def down(im):
    return im.resize((im.width // SS, im.height // SS), Image.LANCZOS)


def S(*v):
    """Scale coordinates for the supersampled canvas."""
    return [x * SS for x in v]


def halftone(w, h, color, cx, cy, radius, step=14, max_r=6.0, alpha=255):
    """Radial halftone dots that shrink away from (cx, cy)."""
    im, d = canvas(w, h)
    for y in range(0, h + step, step):
        off = (step // 2) if (y // step) % 2 else 0
        for x in range(-step, w + step, step):
            px = x + off
            dist = math.hypot(px - cx, y - cy)
            r = max_r * max(0.0, 1.0 - dist / radius)
            if r > 0.4:
                d.ellipse(S(px - r, y - r, px + r, y + r), fill=color + (alpha,))
    return down(im)


def vgradient(w, h, top, bottom):
    a = np.linspace(0, 1, h)[:, None, None]
    t = np.array(top, dtype=float)[None, None, :]
    b = np.array(bottom, dtype=float)[None, None, :]
    arr = (t * (1 - a) + b * a).repeat(w, axis=1)
    return Image.fromarray(arr.astype(np.uint8), "RGB").convert("RGBA")


def noise(im, amount=10):
    arr = np.array(im).astype(np.int16)
    n = np.random.default_rng(3).integers(-amount, amount + 1, arr.shape[:2])
    for c in range(3):
        arr[..., c] += n
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA")


def scanlines(im, alpha=28):
    ov, d = Image.new("RGBA", im.size, (0, 0, 0, 0)), None
    d = ImageDraw.Draw(ov)
    for y in range(0, im.height, 3):
        d.line([(0, y), (im.width, y)], fill=(0, 0, 0, alpha))
    return Image.alpha_composite(im, ov)


def vignette(im, strength=0.75):
    w, h = im.size
    y, x = np.ogrid[:h, :w]
    d = np.sqrt(((x - w / 2) / (w / 2)) ** 2 + ((y - h / 2) / (h / 2)) ** 2)
    a = np.clip((d - 0.55) / 0.9, 0, 1) * 255 * strength
    v = np.zeros((h, w, 4), np.uint8)
    v[..., 3] = a.astype(np.uint8)
    return Image.alpha_composite(im, Image.fromarray(v, "RGBA"))


# ---------------------------------------------------------------------------
# Main menu pieces
# ---------------------------------------------------------------------------

def mm_bg():
    im = vgradient(W, H, (18, 10, 16), (6, 6, 9))
    # faint diagonal hatching
    hatch, d = canvas(W, H)
    for x in range(-H, W + H, 26):
        d.line(S(x, 0, x + H, H), fill=(255, 255, 255, 10), width=2 * SS)
    im = Image.alpha_composite(im, down(hatch))
    im = Image.alpha_composite(im, halftone(W, H, PINK_DK, W * 0.95, H * 0.9, 900, step=16, max_r=7))
    im = Image.alpha_composite(im, halftone(W, H, (60, 60, 70), 0, 0, 600, step=16, max_r=5, alpha=120))
    im = scanlines(noise(im, 6))
    out("images/mm/bg.png", vignette(im, 0.8))


def mm_stripes():
    # 2560 wide so it can scroll by -1280 and loop seamlessly (period 80 px).
    w, h = 2560, 64
    im, d = canvas(w, h, PINK + (255,))
    for x in range(-h, w + h, 80):
        d.polygon(S(x, 0, x + 40, 0, x + 40 - h, h, x - h, h), fill=INK + (255,))
    out("images/mm/stripes.png", down(im))


TICKER_UNIT = 820  # px; main_menu.rpy scrolls the ticker by exactly this much


def mm_ticker():
    """Seamless text band: a fixed-width unit repeated 4 times (3280 px)."""
    font = ImageFont.truetype(FONT_TITLE, 22 * SS)
    unit = "LAST CLASS STANDING  ///  NO ONE GRADUATES ALONE  ///"
    gap = (TICKER_UNIT * SS - font.getlength(unit)) / 2
    assert gap > 0, "ticker text is wider than TICKER_UNIT"
    im, d = canvas(TICKER_UNIT * 4, 30, (0, 0, 0, 0))
    for i in range(4):
        d.text((i * TICKER_UNIT * SS + gap, 0), unit, font=font, fill=WHITE + (255,))
    out("images/mm/ticker.png", down(im))


def mm_emblem():
    size = 900
    im, d = canvas(size, size)
    c = size / 2
    # thick broken outer ring
    for start in (-80, 30, 140, 230):
        d.arc(S(40, 40, size - 40, size - 40), start, start + 85, fill=PINK + (255,), width=34 * SS)
    # tick ring
    for i in range(120):
        a = math.radians(i * 3)
        r1, r2 = c - 90, c - (110 if i % 5 else 140)
        d.line(S(c + r1 * math.cos(a), c + r1 * math.sin(a), c + r2 * math.cos(a), c + r2 * math.sin(a)),
               fill=WHITE + (200,), width=3 * SS)
    d.ellipse(S(170, 170, size - 170, size - 170), outline=WHITE + (160,), width=4 * SS)
    d.ellipse(S(250, 250, size - 250, size - 250), outline=PINK + (220,), width=14 * SS)
    # slash
    d.polygon(S(c - 40, 120, c + 60, 120, c + 40, size - 120, c - 60, size - 120), fill=WHITE + (235,))
    out("images/mm/emblem.png", down(im))


def mm_panel():
    """Slanted dark slab on the right that holds the menu."""
    im, d = canvas(W, H)
    x0 = 760
    d.polygon(S(x0, 0, W, 0, W, H, x0 - 180, H), fill=(8, 8, 10, 235))
    d.polygon(S(x0 - 14, 0, x0, 0, x0 - 180, H, x0 - 194, H), fill=PINK + (255,))
    d.polygon(S(x0 - 40, 0, x0 - 30, 0, x0 - 210, H, x0 - 220, H), fill=WHITE + (180,))
    out("images/mm/panel.png", down(im))


def mm_slash():
    """Big pink diagonal slash used for wipes / chapter cards."""
    im, d = canvas(W, H)
    d.polygon(S(W * 0.35, 0, W * 0.65, 0, W * 0.5, H, W * 0.2, H), fill=PINK + (255,))
    out("images/fx/slash.png", down(im))


def fx_flash_lines():
    """Radial speed lines for dramatic beats."""
    im, d = canvas(W, H)
    cx, cy = W / 2, H / 2
    rng = random.Random(11)
    for i in range(140):
        a = rng.uniform(0, math.tau)
        w = rng.uniform(0.004, 0.018)
        r0 = rng.uniform(260, 380)
        r1 = 1600
        pts = [
            (cx + r0 * math.cos(a), cy + r0 * math.sin(a)),
            (cx + r1 * math.cos(a - w), cy + r1 * math.sin(a - w)),
            (cx + r1 * math.cos(a + w), cy + r1 * math.sin(a + w)),
        ]
        d.polygon([v * SS for p in pts for v in p], fill=WHITE + (rng.randint(110, 230),))
    out("images/fx/speedlines.png", down(im))


# ---------------------------------------------------------------------------
# Story backgrounds
# ---------------------------------------------------------------------------

def bg_gate():
    im = vgradient(W, H, (22, 10, 36), (190, 40, 90))
    im = Image.alpha_composite(im, halftone(W, H, (255, 120, 160), W / 2, H * 0.62, 700, step=18, max_r=4, alpha=90))
    # blood-red sun
    sun, d = canvas(W, H)
    d.ellipse(S(W / 2 - 150, 250, W / 2 + 150, 550), fill=(255, 70, 110, 255))
    im = Image.alpha_composite(im, down(sun).filter(ImageFilter.GaussianBlur(2)))

    sil, d = canvas(W, H)
    black = (10, 6, 14, 255)
    # main academy body
    d.rectangle(S(220, 330, 1060, 720), fill=black)
    # the spire
    d.polygon(S(560, 330, 720, 330, 690, 120, 640, 40, 590, 120), fill=black)
    d.rectangle(S(600, 160, 680, 330), fill=black)
    # wings
    d.rectangle(S(90, 420, 260, 720), fill=black)
    d.rectangle(S(1020, 400, 1200, 720), fill=black)
    # lit windows (a few, uneven)
    rng = random.Random(5)
    for row in range(6):
        for col in range(14):
            if rng.random() < 0.28:
                x = 250 + col * 56
                y = 360 + row * 52
                d.rectangle(S(x, y, x + 22, y + 30), fill=(255, 190, 210, 255))
    d.ellipse(S(615, 190, 665, 240), fill=(255, 31, 107, 255))  # the spire's "eye"
    # gate & fence
    d.rectangle(S(0, 600, W, 612), fill=black)
    for x in range(0, W, 26):
        d.rectangle(S(x, 560, x + 7, 720), fill=black)
        d.polygon(S(x - 4, 562, x + 11, 562, x + 3.5, 540), fill=black)
    # gate pillars
    for x in (420, 830):
        d.rectangle(S(x, 470, x + 34, 720), fill=black)
        d.rectangle(S(x - 8, 460, x + 42, 476), fill=black)
    # ground
    d.rectangle(S(0, 690, W, 720), fill=black)
    im = Image.alpha_composite(im, down(sil))
    out("images/bg/gate.png", vignette(scanlines(noise(im, 6), 18), 0.7))


def bolt_plate(d, x0, y0, x1, y1, shade=(58, 58, 66)):
    d.rectangle(S(x0, y0, x1, y1), fill=shade + (255,), outline=(20, 20, 24, 255), width=3 * SS)
    d.line(S(x0 + 6, y0 + 6, x1 - 6, y0 + 6), fill=(110, 110, 122, 255), width=2 * SS)
    for bx in (x0 + 14, x1 - 14):
        for by in (y0 + 14, y1 - 14):
            d.ellipse(S(bx - 7, by - 7, bx + 7, by + 7), fill=(150, 150, 160, 255), outline=(25, 25, 30, 255), width=SS)


def bg_classroom():
    im = vgradient(W, H, (64, 40, 58), (24, 16, 24))
    d_im, d = canvas(W, H)
    # floor
    d.polygon(S(0, 470, W, 470, W, H, 0, H), fill=(42, 26, 34, 255))
    for i in range(-10, 22):
        x = W / 2 + i * 90
        d.line(S(W / 2 + i * 30, 470, x + (x - W / 2) * 1.6, H), fill=(28, 16, 22, 255), width=2 * SS)
    for y in (500, 540, 600, 680):
        d.line(S(0, y, W, y), fill=(28, 16, 22, 255), width=2 * SS)
    # baseboard
    d.rectangle(S(0, 455, W, 472), fill=(30, 18, 26, 255))
    # blackboard
    d.rectangle(S(380, 120, 900, 330), fill=(26, 42, 36, 255), outline=(70, 46, 30, 255), width=10 * SS)
    d.rectangle(S(390, 330, 890, 342), fill=(70, 46, 30, 255))
    # windows bolted shut
    for x0 in (40, 1000):
        d.rectangle(S(x0 - 8, 90, x0 + 248, 400), fill=(30, 30, 36, 255))
        bolt_plate(d, x0, 100, x0 + 240, 245)
        bolt_plate(d, x0, 250, x0 + 240, 392, (52, 52, 60))
        # a sliver of pink light leaking through
        d.line(S(x0, 247, x0 + 240, 247), fill=PINK + (200,), width=2 * SS)
    # wall monitor (top right of board)
    d.rectangle(S(930, 40, 1070, 120), fill=(14, 14, 16, 255), outline=(80, 80, 90, 255), width=4 * SS)
    d.line(S(1000, 20, 1000, 40), fill=(80, 80, 90, 255), width=4 * SS)
    # security camera
    d.polygon(S(300, 50, 350, 40, 356, 64, 306, 74), fill=(200, 200, 210, 255))
    d.ellipse(S(344, 48, 360, 64), fill=PINK + (255,))
    # desks (back to front)
    rows = [(470, 0.55), (530, 0.75), (610, 1.0)]
    for y, s in rows:
        n = 5 if s < 1 else 4
        span = 1000 * s
        for k in range(n):
            cx = W / 2 - span / 2 + span * (k + 0.5) / n
            dw, dh = 150 * s, 18 * s
            d.polygon(S(cx - dw / 2, y, cx + dw / 2, y, cx + dw / 2 + 12 * s, y + dh, cx - dw / 2 - 12 * s, y + dh),
                      fill=(150, 104, 80, 255))
            d.rectangle(S(cx - dw / 2 - 12 * s, y + dh, cx + dw / 2 + 12 * s, y + dh + 8 * s), fill=(96, 62, 48, 255))
            for lx in (cx - dw / 2 - 4 * s, cx + dw / 2 + 4 * s - 6 * s):
                d.rectangle(S(lx, y + dh + 8 * s, lx + 6 * s, y + dh + 90 * s), fill=(60, 60, 68, 255))
    im = Image.alpha_composite(im, down(d_im))
    # pink emergency light wash
    im = Image.alpha_composite(im, halftone(W, H, PINK, W / 2, 0, 900, step=20, max_r=3, alpha=60))
    out("images/bg/classroom.png", vignette(scanlines(noise(im, 8), 20), 0.85))


def bg_hall():
    im = vgradient(W, H, (30, 8, 22), (10, 6, 10))
    l, d = canvas(W, H)
    # stage
    d.rectangle(S(140, 430, 1140, 500), fill=(70, 30, 40, 255))
    d.rectangle(S(140, 500, 1140, 520), fill=(30, 12, 18, 255))
    # curtains
    for side in (0, 1):
        for i in range(8):
            x = (140 + i * 34) if side == 0 else (1140 - (i + 1) * 34)
            shade = 120 + (i % 2) * 30
            d.rectangle(S(x, 60, x + 34, 430), fill=(shade, 10, 40, 255))
    d.rectangle(S(120, 40, 1160, 80), fill=(150, 12, 52, 255))
    # giant screen
    d.rectangle(S(430, 110, 850, 360), fill=(12, 12, 14, 255), outline=(90, 90, 100, 255), width=6 * SS)
    # podium
    d.polygon(S(600, 360, 680, 360, 690, 430, 590, 430), fill=(40, 24, 30, 255))
    d.ellipse(S(628, 378, 652, 402), fill=PINK + (255,))
    grand_piano(d)
    # spotlight cones
    for cx in (360, 920):
        d.polygon(S(cx - 20, 0, cx + 20, 0, cx + 160, 430, cx - 160, 430), fill=(255, 220, 235, 14))
    # floor + crowd-free seats
    d.rectangle(S(0, 520, W, H), fill=(24, 12, 18, 255))
    for row in range(4):
        y = 560 + row * 42
        for x in range(-40 + row * 18, W, 64):
            d.rounded_rectangle(S(x, y, x + 52, y + 30), 6 * SS, fill=(60 - row * 6, 16, 28, 255))
    im = Image.alpha_composite(im, down(l))
    im = Image.alpha_composite(im, halftone(W, H, PINK, W / 2, H * 0.3, 700, step=18, max_r=3, alpha=50))
    out("images/bg/hall.png", vignette(scanlines(noise(im, 8), 20), 0.85))


def grand_piano(d, x=176, floor=492):
    """A grand piano in profile, lid closed, stage left (Kaede's route)."""
    body = (20, 17, 24, 255)
    rim = (92, 84, 104, 255)
    # bench
    d.rectangle(S(x - 42, floor - 40, x - 6, floor - 32), fill=body, outline=rim, width=SS)
    for lx in (x - 38, x - 12):
        d.rectangle(S(lx, floor - 32, lx + 4, floor), fill=body)
    # legs
    for lx in (x + 16, x + 176):
        d.polygon(S(lx, floor - 46, lx + 12, floor - 46, lx + 9, floor, lx + 3, floor), fill=body)
    # case: straight keyboard end on the left, curved tail on the right
    d.rounded_rectangle(S(x, floor - 74, x + 150, floor - 44), 4 * SS, fill=body)
    d.ellipse(S(x + 110, floor - 76, x + 214, floor - 42), fill=body)
    # closed lid edge + rim light
    d.line(S(x + 2, floor - 74, x + 170, floor - 74), fill=rim, width=2 * SS)
    d.arc(S(x + 110, floor - 76, x + 214, floor - 42), 270, 360, fill=rim, width=2 * SS)
    # keyboard lip and a hint of keys
    d.rectangle(S(x - 8, floor - 66, x + 4, floor - 56), fill=(225, 220, 210, 255))
    d.rectangle(S(x - 8, floor - 66, x + 4, floor - 63), fill=(30, 28, 34, 255))
    # music stand
    d.polygon(S(x + 18, floor - 74, x + 40, floor - 96, x + 46, floor - 94, x + 26, floor - 74), fill=body, outline=rim)


def figure_placeholder():
    """
    Full-body stand-in for a room figure ("bg character") without art: a white
    mannequin the game tints in the character's colour. 220x640, feet on the
    bottom edge, like the cut-out room figures from tools/cutout.py.
    """
    w, h = 220, 640
    k = 4
    m = Image.new("L", (w * k, h * k), 0)
    d = ImageDraw.Draw(m)

    def P(*v):
        return [c * k for c in v]

    cx = w / 2
    # head + hair volume
    d.ellipse(P(cx - 40, 16, cx + 40, 110), fill=255)
    d.ellipse(P(cx - 46, 8, cx + 46, 88), fill=255)
    # neck
    d.rectangle(P(cx - 11, 100, cx + 11, 138), fill=255)
    # torso: sloped shoulders -> waist -> hips
    d.polygon(P(cx - 14, 128, cx + 14, 128, cx + 46, 146, cx + 44, 200, cx + 30, 272,
                cx + 40, 326, cx - 40, 326, cx - 30, 272, cx - 44, 200, cx - 46, 146), fill=255)
    for s in (-1, 1):
        # shoulder cap
        d.ellipse(P(cx + s * 46 - 14, 138, cx + s * 46 + 14, 166), fill=255)
        # arm, hanging slightly away from the body
        d.polygon(P(cx + s * 46 - 9, 150, cx + s * 46 + 9, 150, cx + s * 58 + 7, 318, cx + s * 58 - 7, 318), fill=255)
        d.ellipse(P(cx + s * 58 - 10, 308, cx + s * 58 + 10, 338), fill=255)
    # hips
    d.polygon(P(cx - 40, 318, cx + 40, 318, cx + 44, 372, cx - 44, 372), fill=255)
    # legs with a gap
    for s in (-1, 1):
        xa = cx + s * 20
        d.polygon(P(xa - 18, 366, xa + 16, 366, xa + s * 3 + 9, 610, xa + s * 3 - 9, 610), fill=255)
        d.ellipse(P(xa + s * 7 - 17, 604, xa + s * 7 + 17, 638), fill=255)
    m = m.resize((w, h), Image.LANCZOS)

    # Shade: soft top-to-bottom falloff and a darker rim so the shape reads
    # once it's tinted.
    a = np.asarray(m).astype(np.float64) / 255.0
    eroded = np.asarray(m.filter(ImageFilter.MinFilter(7))).astype(np.float64) / 255.0
    grad = np.linspace(1.0, 0.82, h)[:, None]
    lum = np.clip(grad * (0.72 + 0.28 * eroded), 0, 1) * 255
    rgba = np.dstack([lum, lum, lum, a * 255]).astype(np.uint8)
    out("images/characters/_placeholder/figure.png", Image.fromarray(rgba, "RGBA"))


def contact_shadow():
    """Soft oval shadow that grounds a room figure's feet."""
    w, h = 256, 72
    y, x = np.ogrid[:h, :w]
    d = np.sqrt(((x - w / 2 + 0.5) / (w / 2)) ** 2 + ((y - h / 2 + 0.5) / (h / 2)) ** 2)
    a = np.clip(1.0 - d, 0, 1) ** 1.6 * 170
    rgba = np.zeros((h, w, 4), np.uint8)
    rgba[..., 3] = a.astype(np.uint8)
    out("images/fx/contact_shadow.png", Image.fromarray(rgba, "RGBA"))


def card_bg():
    """Background for the classmate introduction cards."""
    im = Image.new("RGBA", (W, H), INK + (255,))
    im = Image.alpha_composite(im, halftone(W, H, (60, 60, 70), W * 0.2, H * 0.5, 900, step=14, max_r=5))
    l, d = canvas(W, H)
    d.polygon(S(W * 0.52, 0, W, 0, W, H, W * 0.38, H), fill=PINK + (255,))
    d.polygon(S(W * 0.5, 0, W * 0.515, 0, W * 0.375, H, W * 0.36, H), fill=WHITE + (255,))
    im = Image.alpha_composite(im, down(l))
    im = Image.alpha_composite(im, halftone(W, H, (255, 255, 255), W, H, 900, step=14, max_r=5, alpha=70))
    out("images/bg/card.png", scanlines(im, 20))


# ---------------------------------------------------------------------------
# Characters (stylised silhouettes with a pink rim light)
# ---------------------------------------------------------------------------

def silhouette(name, hair, extra=None, body=(22, 20, 28)):
    w, h = 620, 720
    im, d = canvas(w, h)
    cx = w / 2
    fill = body + (255,)
    # shoulders / torso
    d.rounded_rectangle(S(cx - 210, 470, cx + 210, h + 40), 110 * SS, fill=fill)
    d.rectangle(S(cx - 48, 380, cx + 48, 490), fill=fill)  # neck
    d.ellipse(S(cx - 105, 180, cx + 105, 420), fill=fill)  # head
    hair(d, cx, fill)
    if extra:
        extra(d, cx, fill)
    sil = down(im)

    # rim light: offset alpha, keep only the outer sliver
    a = sil.split()[3]
    shifted = Image.new("L", a.size, 0)
    shifted.paste(a, (-6, -4))
    rim = Image.eval(Image.composite(Image.new("L", a.size, 0), a, shifted), lambda v: v)
    rim_layer = Image.new("RGBA", a.size, PINK + (0,))
    rim_layer.putalpha(Image.fromarray(np.clip(np.array(a, int) - np.array(shifted, int), 0, 255).astype(np.uint8)))
    sil = Image.alpha_composite(sil, rim_layer)

    # eyes: a single white glint each, gives them some presence
    e, d = canvas(w, h)
    for ex in (cx - 42, cx + 30):
        d.polygon(S(ex, 300, ex + 22, 296, ex + 20, 306, ex + 2, 309), fill=(255, 255, 255, 235))
    sil = Image.alpha_composite(sil, down(e))
    out(f"images/char/{name}.png", sil)


def hair_ponytail(d, cx, fill):
    d.chord(S(cx - 118, 160, cx + 118, 330), 180, 360, fill=fill)
    d.polygon(S(cx + 80, 210, cx + 160, 230, cx + 230, 420, cx + 190, 470, cx + 120, 300), fill=fill)
    d.polygon(S(cx - 110, 250, cx - 60, 230, cx - 120, 330), fill=fill)


def hair_spiky(d, cx, fill):
    pts = []
    for i in range(9):
        a = math.pi + i * math.pi / 8
        r = 150 if i % 2 else 115
        pts += [cx + r * math.cos(a), 270 + r * 0.9 * math.sin(a)]
    d.polygon(S(*pts), fill=fill)
    # bandana knot
    d.polygon(S(cx + 100, 240, cx + 170, 220, cx + 150, 270), fill=fill)


def hair_bob(d, cx, fill):
    d.chord(S(cx - 125, 165, cx + 125, 420), 160, 380, fill=fill)
    d.rectangle(S(cx - 125, 280, cx - 85, 400), fill=fill)
    d.rectangle(S(cx + 85, 280, cx + 125, 400), fill=fill)


def extra_headphones(d, cx, fill):
    d.arc(S(cx - 140, 150, cx + 140, 400), 190, 350, fill=fill, width=22 * SS)
    d.rounded_rectangle(S(cx - 160, 280, cx - 115, 360), 14 * SS, fill=fill)
    d.rounded_rectangle(S(cx + 115, 280, cx + 160, 360), 14 * SS, fill=fill)


def extra_foil(d, cx, fill):
    d.line(S(cx - 250, 720, cx + 260, 60), fill=fill, width=7 * SS)
    d.ellipse(S(cx - 260, 650, cx - 200, 710), fill=fill)


def extra_toque(d, cx, fill):
    d.rectangle(S(cx - 80, 130, cx + 80, 200), fill=fill)
    for ox in (-60, 0, 60):
        d.ellipse(S(cx + ox - 55, 70, cx + ox + 55, 170), fill=fill)


# ---------------------------------------------------------------------------
# PROCTOR - the academy's floating monitor-headed "headmaster"
# ---------------------------------------------------------------------------

def proctor(mood):
    w, h = 560, 620
    im, d = canvas(w, h)
    cx = w / 2
    # antennae
    d.line(S(cx - 40, 120, cx - 120, 20), fill=(200, 200, 210, 255), width=6 * SS)
    d.line(S(cx + 40, 120, cx + 130, 40), fill=(200, 200, 210, 255), width=6 * SS)
    d.ellipse(S(cx - 134, 6, cx - 106, 34), fill=PINK + (255,))
    d.ellipse(S(cx + 116, 26, cx + 144, 54), fill=WHITE + (255,))
    # casing
    d.rounded_rectangle(S(40, 110, w - 40, 470), 40 * SS, fill=(235, 235, 240, 255), outline=(20, 20, 24, 255), width=8 * SS)
    d.rounded_rectangle(S(80, 145, w - 80, 435), 26 * SS, fill=(10, 10, 14, 255))
    # crack across the casing
    d.line(S(w - 60, 120, w - 120, 190, w - 95, 230, w - 150, 290), fill=(20, 20, 24, 255), width=5 * SS, joint="curve")
    # neck + bowtie body
    d.rectangle(S(cx - 30, 470, cx + 30, 520), fill=(30, 30, 34, 255))
    d.polygon(S(cx, 540, cx - 90, 500, cx - 90, 580), fill=PINK + (255,))
    d.polygon(S(cx, 540, cx + 90, 500, cx + 90, 580), fill=PINK + (255,))
    d.ellipse(S(cx - 18, 522, cx + 18, 558), fill=(30, 30, 34, 255))

    ey, er = 260, 78
    if mood == "laugh":
        d.arc(S(cx - er, ey - 30, cx + er, ey + 90), 200, 340, fill=PINK + (255,), width=16 * SS)
        mouth_open = True
    elif mood == "angry":
        d.ellipse(S(cx - er, ey - er, cx + er, ey + er), fill=(255, 255, 255, 255))
        d.ellipse(S(cx - 40, ey - 30, cx + 40, ey + 50), fill=PINK + (255,))
        d.ellipse(S(cx - 16, ey - 6, cx + 16, ey + 26), fill=(0, 0, 0, 255))
        d.polygon(S(cx - er - 10, ey - er - 10, cx + er + 10, ey - 10, cx + er + 10, ey - er - 10), fill=(10, 10, 14, 255))
        mouth_open = False
    else:
        d.ellipse(S(cx - er, ey - er, cx + er, ey + er), fill=(255, 255, 255, 255))
        d.ellipse(S(cx - 44, ey - 44, cx + 44, ey + 44), fill=PINK + (255,))
        d.ellipse(S(cx - 20, ey - 20, cx + 20, ey + 20), fill=(0, 0, 0, 255))
        d.ellipse(S(cx - 34, ey - 34, cx - 18, ey - 18), fill=(255, 255, 255, 255))
        mouth_open = False
    # stitched grin
    pts = []
    for i in range(9):
        x = cx - 120 + i * 30
        y = 380 + (14 if i % 2 else 0) + (10 if mouth_open else 0)
        pts += [x, y - 8 * math.sin(i / 8 * math.pi) * (3 if mouth_open else 1)]
    d.line(S(*pts), fill=WHITE + (255,), width=6 * SS)
    for i in range(1, 8):
        x = cx - 120 + i * 30
        d.line(S(x, 362, x, 398 + (10 if mouth_open else 0)), fill=WHITE + (200,), width=3 * SS)

    sprite = down(im)
    out(f"images/proctor/{mood}.png", sprite)


def main():
    mm_bg()
    mm_stripes()
    mm_ticker()
    mm_emblem()
    mm_panel()
    mm_slash()
    fx_flash_lines()
    bg_gate()
    bg_classroom()
    bg_hall()
    card_bg()
    silhouette("mika", hair_ponytail, extra_foil, body=(26, 22, 34))
    silhouette("daichi", hair_spiky, extra_toque, body=(30, 24, 22))
    silhouette("noa", hair_bob, extra_headphones, body=(20, 24, 34))
    figure_placeholder()
    contact_shadow()
    for mood in ("normal", "laugh", "angry"):
        proctor(mood)
    mm_button_hover()
    fx_masks()


def mm_button_hover():
    """Pink slanted highlight that sits behind a hovered menu item."""
    w, h = 460, 58
    im, d = canvas(w, h)
    d.polygon(S(22, 0, w, 0, w - 22, h, 0, h), fill=PINK + (255,))
    d.polygon(S(0, h - 6, w - 22, h - 6, w - 24, h, 0, h), fill=WHITE + (255,))
    out("images/mm/button_hover.png", down(im))


def fx_masks():
    """Greyscale masks for ImageDissolve transitions."""
    # diagonal wipe (dark pixels dissolve first)
    x = np.linspace(0, 1, W)[None, :]
    y = np.linspace(0, 1, H)[:, None]
    diag = (x * 0.75 + (1 - y) * 0.25)
    Image.fromarray((diag / diag.max() * 255).astype(np.uint8), "L").save(os.path.join(GAME, "images/fx/wipe_diag.png"))
    # eyelid: centre line goes first, top/bottom last - used reversed to "close" eyes
    lid = np.abs(y - 0.5) * 2 * np.ones_like(x)
    Image.fromarray((lid * 255).astype(np.uint8), "L").save(os.path.join(GAME, "images/fx/eyelid.png"))
    print("wrote images/fx/wipe_diag.png, images/fx/eyelid.png")



if __name__ == "__main__":
    main()
