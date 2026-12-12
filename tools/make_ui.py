#!/usr/bin/env python3
"""
UI masks for REBOOT: Last Class Standing (pop-art-noir GUI).

Every image written here is a *mask*: white shapes (sometimes with black
outlines) on transparency. Ren'Py tints them at runtime with the palette in
game/theme.rpy, so colours live in exactly one place. Change PINK there and the
whole UI follows - no need to re-run this script.

Writes into:
    game/gui/ui/*.png                       textbox, nameplate, buttons, menu bg ...
    game/images/fx/splat_*.png              ink / blood splatters
    game/images/fx/slash_band.png, slash_thin.png
    game/images/characters/_placeholder/silhouette.png

Usage:  python3 tools/make_ui.py           (needs Pillow + numpy)
"""
import math
import os
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAME = os.path.join(ROOT, "game")
SS = 3  # supersampling for clean edges

WHITE = (255, 255, 255, 255)
BLACK = (0, 0, 0, 255)


def out(path, im):
    full = os.path.join(GAME, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    # Masks are pure white (+ black) so most compress to almost nothing.
    im.save(full, optimize=True)
    print("wrote", path, im.size, os.path.getsize(full) // 1024, "KB")


def canvas(w, h):
    im = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im)


def down(im):
    return im.resize((im.width // SS, im.height // SS), Image.LANCZOS)


def S(pts):
    return [(x * SS, y * SS) for x, y in pts]


def shape(w, h, pts, fill=WHITE):
    im, d = canvas(w, h)
    d.polygon(S(pts), fill=fill)
    return down(im)


def outline(w, h, pts, width):
    """A solid outline of a polygon, drawn as (outer polygon - inset)."""
    im, d = canvas(w, h)
    d.polygon(S(pts), fill=BLACK)
    # erode the filled polygon to get the inner edge
    mask = Image.new("L", im.size, 0)
    ImageDraw.Draw(mask).polygon(S(pts), fill=255)
    inner = mask.filter(ImageFilter.MinFilter(width * SS * 2 + 1))
    im.putalpha(Image.fromarray(np.clip(np.array(mask, int) - np.array(inner, int), 0, 255).astype(np.uint8)))
    im = Image.composite(Image.new("RGBA", im.size, WHITE), Image.new("RGBA", im.size, (0, 0, 0, 0)), im.split()[3])
    return down(im)


def clip(im, mask_im):
    a = np.minimum(np.array(im.split()[3], int), np.array(mask_im.split()[3], int)).astype(np.uint8)
    res = im.copy()
    res.putalpha(Image.fromarray(a))
    return res


def halftone(w, h, cx, cy, radius, step=12, max_r=4.5):
    im, d = canvas(w, h)
    for y in range(0, h + step, step):
        off = step // 2 if (y // step) % 2 else 0
        for x in range(-step, w + step, step):
            px = x + off
            r = max_r * max(0.0, 1.0 - math.hypot(px - cx, y - cy) / radius)
            if r > 0.5:
                d.ellipse(S([(px - r, y - r), (px + r, y + r)]), fill=WHITE)
    return down(im)


# ---------------------------------------------------------------------------
# Dialogue box: an angular slab with a cut corner. Five layers:
#   tb_fill (INK), tb_dots (PINK halftone), tb_line (PAPER outline),
#   tb_shadow (PINK hard offset print), tb_accent (YELLOW corner + stripes)
# ---------------------------------------------------------------------------

TB_W, TB_H = 1280, 210
TB_PTS = [(34, 36), (1150, 22), (1262, 22), (1262, 150), (1232, 204), (16, 206)]


def textbox():
    out("gui/ui/tb_fill.png", shape(TB_W, TB_H, TB_PTS))
    out("gui/ui/tb_line.png", outline(TB_W, TB_H, TB_PTS, 4))
    shadow_pts = [(x + 10, y - 8) for x, y in TB_PTS]
    sh = shape(TB_W, TB_H, shadow_pts)
    sh = clip(sh, Image.new("RGBA", sh.size, WHITE))
    out("gui/ui/tb_shadow.png", sh)
    dots = clip(halftone(TB_W, TB_H, TB_W, TB_H, 720, step=11, max_r=4.0),
                shape(TB_W, TB_H, [(x, y) for x, y in TB_PTS]))
    out("gui/ui/tb_dots.png", dots)
    # yellow accent: little hazard stripes at bottom-right + corner wedge
    im, d = canvas(TB_W, TB_H)
    for i in range(7):
        x = 1050 + i * 22
        d.polygon(S([(x, 196), (x + 11, 196), (x + 5, 206), (x - 6, 206)]), fill=WHITE)
    d.polygon(S([(1196, 22), (1262, 22), (1262, 62)]), fill=WHITE)
    out("gui/ui/tb_accent.png", down(im))


# ---------------------------------------------------------------------------
# Name plate tab: white parallelogram (tinted per character) + black outline
# ---------------------------------------------------------------------------

NB_W, NB_H = 320, 56


def namebox():
    pts = [(26, 4), (NB_W - 4, 4), (NB_W - 26, NB_H - 4), (4, NB_H - 4)]
    out("gui/ui/nb_fill.png", shape(NB_W, NB_H, pts))
    line = outline(NB_W, NB_H, pts, 4)
    # outline in black, so it stays near-black whatever tint is applied
    arr = np.array(line)
    arr[..., :3] = 0
    out("gui/ui/nb_line.png", Image.fromarray(arr, "RGBA"))


# ---------------------------------------------------------------------------
# Generic slanted button pieces (choice menu, nav, chips, slots)
# ---------------------------------------------------------------------------

def slant(name, w, h, sl, line_w):
    pts = [(sl + 2, 2), (w - 2, 2), (w - sl - 2, h - 2), (2, h - 2)]
    out(f"gui/ui/{name}_fill.png", shape(w, h, pts))
    out(f"gui/ui/{name}_line.png", outline(w, h, pts, line_w))


def slot_card():
    w, h = 300, 236
    pts = [(2, 2), (w - 36, 2), (w - 2, 36), (w - 2, h - 2), (2, h - 2)]
    out("gui/ui/slot_fill.png", shape(w, h, pts))
    out("gui/ui/slot_line.png", outline(w, h, pts, 3))


def paper_card():
    """Off-white card with torn top and bottom edges (confirm dialog)."""
    w, h = 400, 240
    rnd = random.Random(11)
    top = [(0, 18)]
    x = 0
    while x < w:
        x += rnd.randint(8, 22)
        top.append((min(x, w), rnd.randint(4, 22)))
    bot = []
    x = w
    while x > 0:
        x -= rnd.randint(8, 22)
        bot.append((max(x, 0), h - rnd.randint(4, 22)))
    pts = top + [(w, 20), (w, h - 20)] + bot + [(0, h - 20)]
    out("gui/ui/paper_card.png", shape(w, h, pts))


def check_marks():
    w = 30
    dia = [(w / 2, 2), (w - 2, w / 2), (w / 2, w - 2), (2, w / 2)]
    out("gui/ui/check_fill.png", shape(w, w, dia))
    out("gui/ui/check_line.png", outline(w, w, dia, 3))


def slider_thumb():
    w, h = 28, 38
    pts = [(10, 2), (w - 2, 2), (w - 10, h - 2), (2, h - 2)]
    out("gui/ui/thumb_fill.png", shape(w, h, pts))
    line = outline(w, h, pts, 3)
    arr = np.array(line)
    arr[..., :3] = 0
    out("gui/ui/thumb_line.png", Image.fromarray(arr, "RGBA"))


def slider_track():
    """38 px tall, with a 12 px band in the middle (thumb overhangs it)."""
    im = Image.new("RGBA", (32, 38), (0, 0, 0, 0))
    ImageDraw.Draw(im).rectangle([0, 13, 31, 24], fill=WHITE)
    out("gui/ui/track.png", im)


def ctc_arrow():
    w, h = 30, 26
    pts = [(2, 2), (w - 2, 2), (w / 2, h - 2)]
    out("gui/ui/ctc_fill.png", shape(w, h, pts))


def halftone_tile():
    """256x256 seamless dot tile (32 px cells); tiled with Frame(tile=True).
    Big enough that a full screen is only ~15 tiles."""
    size, cell, r = 256, 32, 4
    im, d = canvas(size, size)
    for cy in range(0, size + cell, cell):
        for cx in range(0, size + cell, cell):
            for ox, oy in ((0, 0), (cell // 2, cell // 2)):
                x, y = cx + ox, cy + oy
                if r == 4 and (ox, oy) == (0, 0):
                    rr = 3
                else:
                    rr = r
                d.ellipse(S([(x - rr, y - rr), (x + rr, y + rr)]), fill=WHITE)
    out("gui/ui/halftone_tile.png", down(im))


# ---------------------------------------------------------------------------
# Game-menu backdrop: a diagonal pink slab with a torn paper edge
# ---------------------------------------------------------------------------

def menu_backdrop():
    W, H = 1280, 720
    slab = [(0, 0), (420, 0), (330, H), (0, H)]
    out("gui/ui/menu_slab.png", shape(W, H, slab))
    # torn paper strip just outside the slab's right edge
    rnd = random.Random(5)
    pts_out, pts_in = [], []
    steps = 60
    for i in range(steps + 1):
        t = i / steps
        y = t * H
        x = 420 + (330 - 420) * t
        pts_out.append((x + 22 + rnd.uniform(-9, 9), y))
        pts_in.append((x - 4, y))
    out("gui/ui/menu_torn.png", shape(W, H, pts_out + pts_in[::-1]))
    # big soft-edged halftone sweep for the dark side (bottom-right)
    out("gui/ui/menu_dots.png", halftone(W, H, W, H, 900, step=16, max_r=5.5))
    # thin diagonal accent rule
    out("gui/ui/menu_rule.png", shape(W, H, [(1000, 0), (1006, 0), (894, H), (888, H)]))


# ---------------------------------------------------------------------------
# FX: ink splatters, slash bands
# ---------------------------------------------------------------------------

def splat(name, seed, w=1000, h=640):
    rnd = random.Random(seed)
    im, d = canvas(w, h)
    cx, cy = w / 2, h / 2
    # core blob
    for _ in range(26):
        r = rnd.uniform(60, 150)
        ox, oy = rnd.gauss(0, 70), rnd.gauss(0, 45)
        d.ellipse(S([(cx + ox - r, cy + oy - r * 0.8), (cx + ox + r, cy + oy + r * 0.8)]), fill=WHITE)
    # spikes / streaks shooting outwards
    for _ in range(34):
        a = rnd.uniform(0, math.tau)
        L = rnd.uniform(160, 470)
        wdt = rnd.uniform(6, 22)
        x0, y0 = cx + math.cos(a) * 90, cy + math.sin(a) * 60
        x1, y1 = cx + math.cos(a) * L, cy + math.sin(a) * L * 0.62
        nx, ny = -math.sin(a) * wdt, math.cos(a) * wdt
        d.polygon(S([(x0 + nx, y0 + ny), (x1, y1), (x0 - nx, y0 - ny)]), fill=WHITE)
        rr = wdt * rnd.uniform(0.5, 1.1)
        d.ellipse(S([(x1 - rr, y1 - rr), (x1 + rr, y1 + rr)]), fill=WHITE)
    # droplets
    for _ in range(90):
        a = rnd.uniform(0, math.tau)
        L = rnd.uniform(180, 520)
        r = rnd.uniform(2, 11)
        x, y = cx + math.cos(a) * L, cy + math.sin(a) * L * 0.62
        d.ellipse(S([(x - r, y - r), (x + r, y + r)]), fill=WHITE)
    out(f"images/fx/{name}.png", down(im))


def slash_bands():
    # main band: 2200 wide, 300 px slant (see pink_slash in transitions.rpy)
    out("images/fx/slash_band.png", shape(2200, 720, [(300, 0), (2200, 0), (1900, 720), (0, 720)]))
    out("images/fx/slash_thin.png", shape(420, 720, [(300, 0), (420, 0), (120, 720), (0, 720)]))


def silhouette():
    """Flat bust silhouette used when a character sprite file is missing."""
    w, h = 520, 700
    im, d = canvas(w, h)
    cx = w / 2
    body = [(cx - 220, h), (cx - 196, 560), (cx - 120, 500), (cx - 52, 486), (cx - 44, 420),
            (cx + 44, 420), (cx + 52, 486), (cx + 120, 500), (cx + 196, 560), (cx + 220, h)]
    d.polygon(S(body), fill=WHITE)
    d.ellipse(S([(cx - 100, 210), (cx + 100, 450)]), fill=WHITE)
    # angular hair cap so it reads as "anime cast member", not a mannequin
    hair = [(cx - 128, 360), (cx - 118, 230), (cx - 70, 168), (cx + 10, 150), (cx + 90, 172),
            (cx + 130, 236), (cx + 126, 360), (cx + 96, 290), (cx + 40, 250), (cx - 20, 292),
            (cx - 70, 262), (cx - 100, 312)]
    d.polygon(S(hair), fill=WHITE)
    sil = down(im)
    # thick black outline around the whole thing
    a = sil.split()[3]
    grown = a.filter(ImageFilter.MaxFilter(11))
    base = Image.new("RGBA", sil.size, BLACK)
    base.putalpha(grown)
    res = Image.alpha_composite(base, sil)
    out("images/characters/_placeholder/silhouette.png", res)


def main():
    textbox()
    namebox()
    slant("choice", 800, 66, 30, 4)
    slant("nav", 340, 56, 22, 3)
    slant("chip", 160, 44, 14, 3)
    slot_card()
    paper_card()
    check_marks()
    slider_thumb()
    slider_track()
    ctc_arrow()
    halftone_tile()
    menu_backdrop()
    splat("splat_a", 3)
    splat("splat_b", 21)
    slash_bands()
    silhouette()


if __name__ == "__main__":
    main()
