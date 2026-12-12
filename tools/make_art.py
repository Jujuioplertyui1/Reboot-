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
# Story backgrounds now come from tools/make_bgs.py (rooms in perspective, with
# their stand points, hotspots and doors written to images/bg/layout.json).
# ---------------------------------------------------------------------------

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
    mm_slash()
    fx_flash_lines()
    card_bg()
    silhouette("mika", hair_ponytail, extra_foil, body=(26, 22, 34))
    silhouette("daichi", hair_spiky, extra_toque, body=(30, 24, 22))
    silhouette("noa", hair_bob, extra_headphones, body=(20, 24, 34))
    figure_placeholder()
    contact_shadow()
    for mood in ("normal", "laugh", "angry"):
        proctor(mood)
    fx_masks()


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
