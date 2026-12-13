#!/usr/bin/env python3
"""
Backgrounds for REBOOT: Last Class Standing, drawn in real perspective.

Every room is built from boxes and wall panels in metres and projected through
one camera (eye height 1.55 m, looking straight ahead). Because the floor in
the picture is a real floor, the game can stand people on it at the right size
(game/bgchars.rpy), and the doors you click are exactly where they're drawn.

Writes:
    game/images/bg/<room>.png       the backgrounds (1280x720)
    game/images/title/*.png         layers for the animated title screen
    game/images/bg/layout.json      per room: horizon, where people stand,
                                    clickable things and doors, as screen
                                    rectangles. Read by the game at startup.

Rooms: lobby (the ground-floor hall every door leads off), classroom, hall
(auditorium), dorm, cafeteria, library, gym, garden, gate.

Usage:  python3 tools/make_bgs.py [room ...]     (needs Pillow + numpy)

Painted rooms: a room listed in PAINTED (near the bottom) uses a real
painting from art/source/bg/ instead of being drawn here, scaled to 1280x720,
with its layout measured on the painting by hand. The auditorium is one: the
piano room, plus a second version with Kaede at the piano (bg hall_kaede) that
the game swaps in whenever she's there. To add another painting, put it in
art/source/bg/ and give it an entry in PAINTED.
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAME = os.path.join(ROOT, "game")
FONT_SIGN = os.path.join(GAME, "fonts", "Anton-Regular.ttf")
FONT_UI = os.path.join(GAME, "fonts", "Barlow-Bold.ttf")

W, H = 1280, 720
SS = 2                      # supersampling
EYE = 1.55                  # camera height (m)
PERSON = 1.65               # height of a standing person (m)
ZN = 0.6                    # near clipping plane

PINK = (255, 46, 147)
CYAN = (46, 230, 230)
PAPER = (243, 238, 228)
INK = (14, 11, 18)
YELLOW = (255, 225, 74)

LAYOUT = {}


# ---------------------------------------------------------------------------
# small colour helpers
# ---------------------------------------------------------------------------

def rgba(c, a=255):
    if len(c) == 4:
        return tuple(int(v) for v in c)
    return (int(c[0]), int(c[1]), int(c[2]), a)


def mul(c, k):
    return tuple(max(0, min(255, int(v * k))) for v in c[:3])


def mix(a, b, t):
    return tuple(int(a[i] * (1 - t) + b[i] * t) for i in range(3))


def font(path, px):
    return ImageFont.truetype(path, max(6, int(px)))


# ---------------------------------------------------------------------------
# the room: camera, drawing, lighting
# ---------------------------------------------------------------------------

class Room(object):

    def __init__(self, name, horizon=300, f=860.0, ambient=(0.55, 0.5, 0.62), bg=(20, 14, 24)):
        self.name = name
        self.hz = horizon
        self.f = f
        self.ambient = np.array(ambient, dtype=np.float32)
        self.img = Image.new("RGBA", (W * SS, H * SS), rgba(bg))
        self.d = ImageDraw.Draw(self.img)
        self.glow = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))
        self.gd = ImageDraw.Draw(self.glow)
        self.floor_mask = Image.new("L", (W * SS, H * SS), 0)
        self.fm = ImageDraw.Draw(self.floor_mask)
        self.ao = Image.new("L", (W, H), 0)
        self.aod = ImageDraw.Draw(self.ao)
        self.lights = np.zeros((H, W, 3), dtype=np.float32)
        self.occ = []           # furniture in front of people: (z_near, x0, y0, x1, y1)
        self.data = {"horizon": horizon, "k": round(PERSON / EYE, 4), "stands": [], "spots": {}, "exits": {}, "fav": {}}
        self.reflect = None

    # -- projection ----------------------------------------------------------

    def P(self, X, Y, Z):
        return (W / 2 + self.f * X / Z, self.hz + self.f * (EYE - Y) / Z)

    def clip(self, pts):
        """Clip a 3D polygon to Z >= ZN (Sutherland-Hodgman, one plane)."""
        res = []
        n = len(pts)
        for i in range(n):
            a, b = pts[i], pts[(i + 1) % n]
            ia, ib = a[2] >= ZN, b[2] >= ZN
            if ia:
                res.append(a)
            if ia != ib:
                t = (ZN - a[2]) / (b[2] - a[2])
                res.append(tuple(a[k] + (b[k] - a[k]) * t for k in range(3)))
        return res

    def proj(self, pts):
        pts = self.clip(pts)
        if len(pts) < 3:
            return None
        return [self.P(*p) for p in pts]

    @staticmethod
    def S(sp):
        return [(x * SS, y * SS) for x, y in sp]

    def bbox(self, pts3):
        sp = [self.P(*p) for p in pts3 if p[2] >= ZN]
        xs = [p[0] for p in sp]
        ys = [p[1] for p in sp]
        return min(xs), min(ys), max(xs), max(ys)

    # -- drawing -------------------------------------------------------------

    def poly(self, pts3, fill, glow=None, floor=False, outline=None, width=1):
        sp = self.proj(pts3)
        if sp is None:
            return None
        s = self.S(sp)
        if fill is not None:
            self.d.polygon(s, fill=rgba(fill))
        if outline is not None:
            self.d.line(s + [s[0]], fill=rgba(outline), width=max(1, int(width * SS)))
        if glow is not None:
            self.gd.polygon(s, fill=rgba(glow))
        if floor:
            self.fm.polygon(s, fill=255)
        return sp

    def back(self, x0, x1, y0, y1, z, fill, **kw):
        return self.poly([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], fill, **kw)

    def side(self, x, z0, z1, y0, y1, fill, **kw):
        return self.poly([(x, y0, z0), (x, y0, z1), (x, y1, z1), (x, y1, z0)], fill, **kw)

    def flat(self, x0, x1, z0, z1, y, fill, **kw):
        return self.poly([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], fill, **kw)

    def line3(self, a, b, color, width=1.0, glow=False):
        pts = self.clip([a, b, b])
        if len(pts) < 2:
            return
        p0, p1 = self.P(*pts[0]), self.P(*pts[1])
        self.d.line(self.S([p0, p1]), fill=rgba(color), width=max(1, int(width * SS)))
        if glow:
            self.gd.line(self.S([p0, p1]), fill=rgba(color), width=max(1, int(width * SS)))

    def box(self, x0, x1, y0, y1, z0, z1, c, top=None, side=None, front=None, occ=True, glow=None, ao=True):
        """A solid box. Draws the faces the camera can see."""
        top = top or mul(c, 1.22)
        side = side or mul(c, 0.72)
        front = front or c
        if y1 < EYE:
            self.flat(x0, x1, z0, z1, y1, top, glow=glow)
        if y0 > EYE:
            self.flat(x0, x1, z0, z1, y0, mul(c, 0.5))
        if x0 > 0:
            self.side(x0, z0, z1, y0, y1, side, glow=glow)
        if x1 < 0:
            self.side(x1, z0, z1, y0, y1, side, glow=glow)
        self.back(x0, x1, y0, y1, z0, front, glow=glow)
        if occ:
            bx = self.bbox([(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)])
            self.occ.append((z0, ) + bx)
        if ao and y0 <= 0.01:
            self.footprint(x0, x1, z0, z1)

    def footprint(self, x0, x1, z0, z1, pad=0.12, a=150):
        sp = self.proj([(x0 - pad, 0, z0 - pad), (x1 + pad, 0, z0 - pad), (x1 + pad, 0, z1 + pad), (x0 - pad, 0, z1 + pad)])
        if sp:
            self.aod.polygon(sp, fill=a)

    def seam(self, a, b, width=10, a_=170):
        """Darken a corner where two surfaces meet (ambient occlusion)."""
        pts = self.clip([a, b, b])
        if len(pts) >= 2:
            self.aod.line([self.P(*pts[0]), self.P(*pts[1])], fill=a_, width=width)

    def text(self, s, X, Y, Z, h_m, fill, path=FONT_SIGN, glow=False, anchor="mm"):
        px = self.f / Z * h_m * SS
        fnt = font(path, px)
        x, y = self.P(X, Y, Z)
        self.d.text((x * SS, y * SS), s, font=fnt, fill=rgba(fill), anchor=anchor)
        if glow:
            self.gd.text((x * SS, y * SS), s, font=fnt, fill=rgba(fill), anchor=anchor)

    def sign(self, s, X, Y, Z, h_m, bg, fg, w_m=None, border=None, glow=None, out=0.0):
        """A plate facing the camera, centred at (X, Y, Z), with text on it."""
        k = self.f / Z
        fnt = font(FONT_SIGN, h_m * 0.66 * k * SS)
        tw = self.d.textlength(s, font=fnt) / SS / k
        w = w_m or (tw + h_m * 0.9)
        x0, x1, y0, y1 = X - w / 2, X + w / 2, Y - h_m / 2, Y + h_m / 2
        if out:
            # the plate's edge, sticking out from a side wall
            self.box(x0, x1, y0, y1, Z, Z + out, mul(bg, 0.6), occ=False, ao=False)
        self.back(x0 - 0.03, x1 + 0.03, y0 - 0.03, y1 + 0.03, Z, border or mul(bg, 0.5))
        self.back(x0, x1, y0, y1, Z, bg, glow=glow)
        self.text(s, X, Y + h_m * 0.02, Z, h_m * 0.66, fg, glow=bool(glow))
        return (x0, x1, y0, y1)

    # -- lights (screen space, 1x) -------------------------------------------

    def _radial(self, cx, cy, rx, ry, color, power, gamma=1.8):
        x0, x1 = int(max(0, cx - rx)), int(min(W, cx + rx + 1))
        y0, y1 = int(max(0, cy - ry)), int(min(H, cy + ry + 1))
        if x1 <= x0 or y1 <= y0:
            return
        yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
        d = np.sqrt(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2)
        v = np.clip(1.0 - d, 0, 1) ** gamma * power
        self.lights[y0:y1, x0:x1] += v[..., None] * (np.array(color, np.float32) / 255.0)

    def pool(self, X, Z, r, color, power=0.6, Y=0.0):
        """A pool of light on the floor (or a surface at height Y)."""
        cx, cy = self.P(X, Y, Z)
        rx = self.f * r / Z
        ry = rx * max(0.08, abs(EYE - Y) / Z) * 1.15
        self._radial(cx, cy, rx, ry, color, power)

    def bulb(self, X, Y, Z, r, color, power=0.6):
        """A round light falling off in all directions on screen."""
        cx, cy = self.P(X, Y, Z)
        rx = self.f * r / Z
        self._radial(cx, cy, rx, rx, color, power)

    def wash(self, cx, cy, rx, ry, color, power=0.5):
        self._radial(cx, cy, rx, ry, color, power)

    def cone(self, top, bottom_l, bottom_r, color, alpha=70, blur=18):
        """A visible beam of light (screen points)."""
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dd = ImageDraw.Draw(lay)
        dd.polygon([top, bottom_l, bottom_r], fill=rgba(color, alpha))
        lay = lay.filter(ImageFilter.GaussianBlur(blur))
        self._beams = getattr(self, "_beams", [])
        self._beams.append(lay)

    # -- standing people -----------------------------------------------------

    def person_rect(self, X, Z, Y=0.0):
        k = self.f / Z
        x, y = self.P(X, Y, Z)
        return x - 0.3 * k, y - PERSON * k, x + 0.3 * k, y

    def blocked(self, X, Z, Y=0.0):
        """Is a person standing here hidden behind furniture that's nearer?"""
        px0, py0, px1, py1 = self.person_rect(X, Z, Y)
        area = (px1 - px0) * (py1 - py0)
        for zn, x0, y0, x1, y1 in self.occ:
            if zn >= Z - 0.05:
                continue
            ix = max(0, min(px1, x1) - max(px0, x0))
            iy = max(0, min(py1, y1) - max(py0, y0))
            if ix * iy > area * 0.04:
                return True
        return False

    def stand(self, X, Z, Y=0.0, key=None, force=False):
        """Record a place someone can stand. Y > 0 = on a stage / step."""
        if not force and self.blocked(X, Z, Y):
            print("  ! %s: stand (%.2f, %.2f) is hidden behind furniture" % (self.name, X, Z))
        x, y = self.P(X, Y, Z)
        e = [int(round(x)), int(round(y))]
        if Y > 0.0:
            e.append(int(round(self.f * PERSON / Z)))
        if key:
            self.data["fav"][key] = e
        else:
            self.data["stands"].append(e)
        return e

    def spot(self, sid, pts3, kind="spots", pad=4, **extra):
        x0, y0, x1, y1 = self.bbox(pts3)
        x0, y0 = max(0, x0 - pad), max(0, y0 - pad)
        x1, y1 = min(W, x1 + pad), min(H, y1 + pad)
        if x1 - x0 < 24 or y1 - y0 < 24:
            print("  ! %s: %s is off screen" % (self.name, sid))
        r = [int(x0), int(y0), int(x1 - x0), int(y1 - y0)]
        if extra:
            self.data[kind][sid] = dict(rect=r, **extra)
        else:
            self.data[kind][sid] = r
        return r

    def spot_back(self, sid, x0, x1, y0, y1, z, **kw):
        return self.spot(sid, [(x0, y0, z), (x1, y1, z)], **kw)

    def spot_side(self, sid, x, z0, z1, y0, y1, **kw):
        return self.spot(sid, [(x, y0, z0), (x, y1, z0), (x, y0, z1), (x, y1, z1)], **kw)

    # -- finishing -----------------------------------------------------------

    def render(self, grade=(1.0, 1.0, 1.0), grain=5, vignette=0.55, dots=0.0, bloom=1.0, path=None):
        base = np.asarray(self.img.resize((W, H), Image.LANCZOS).convert("RGB"), dtype=np.float32) / 255.0

        ao = np.asarray(self.ao.filter(ImageFilter.GaussianBlur(7)), dtype=np.float32) / 255.0
        base *= (1.0 - 0.55 * ao)[..., None]

        light = self.ambient[None, None, :] + self.lights
        lit = base * light

        for lay in getattr(self, "_beams", []):
            a = np.asarray(lay, dtype=np.float32) / 255.0
            lit = lit + a[..., :3] * a[..., 3:4]

        if self.reflect is not None:
            ys, strength = self.reflect
            mask = np.asarray(self.floor_mask.resize((W, H), Image.BILINEAR), dtype=np.float32) / 255.0
            src = np.zeros_like(lit)
            for y in range(ys, H):
                sy = 2 * ys - y
                if sy >= 0:
                    src[y] = lit[sy]
            src_im = Image.fromarray((np.clip(src, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(5))
            src = np.asarray(src_im, dtype=np.float32) / 255.0
            fade = np.clip(1.0 - (np.arange(H) - ys) / 260.0, 0, 1)[:, None] ** 1.5
            a = (mask * fade * strength)[..., None]
            lit = lit * (1 - a) + np.maximum(lit, src) * a

        # emissive things stay bright, then bloom
        g = self.glow.resize((W, H), Image.LANCZOS)
        ga = np.asarray(g, dtype=np.float32) / 255.0
        lit = lit * (1 - ga[..., 3:4]) + ga[..., :3] * ga[..., 3:4]
        for r, k in ((6, 0.55), (26, 0.65)):
            b = np.asarray(g.filter(ImageFilter.GaussianBlur(r)), dtype=np.float32) / 255.0
            lit = lit + b[..., :3] * b[..., 3:4] * k * bloom

        lit = lit * np.array(grade, np.float32)[None, None, :]

        # lift the blacks a touch toward ink-violet so nothing is dead black
        lit = lit * 0.94 + np.array([0.035, 0.022, 0.045], np.float32)

        if dots:
            lit = halftone_overlay(lit, dots)

        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        dd = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
        v = 1.0 - vignette * np.clip((dd - 0.45) / 1.0, 0, 1) ** 1.6
        lit = lit * v[..., None]

        rng = np.random.default_rng(11)
        lit = lit + rng.normal(0, grain / 255.0, (H, W, 1)).astype(np.float32)

        out = Image.fromarray((np.clip(lit, 0, 1) * 255).astype(np.uint8), "RGB")
        save(path or "images/bg/%s.png" % self.name, out)
        LAYOUT[self.name] = self.data
        return out


def halftone_overlay(lit, strength, step=9):
    """Print dots in the darkest areas: the game's pop-art texture."""
    lum = lit.mean(axis=2)
    lay = Image.new("L", (W * SS, H * SS), 0)
    d = ImageDraw.Draw(lay)
    for y in range(0, H, step):
        off = step // 2 if (y // step) % 2 else 0
        for x in range(-step, W + step, step):
            px = x + off
            if 0 <= px < W and lum[y, px] < 0.22:
                r = (0.22 - lum[y, px]) / 0.22 * 1.8 + 0.3
                d.ellipse([(px - r) * SS, (y - r) * SS, (px + r) * SS, (y + r) * SS], fill=255)
    a = np.asarray(lay.resize((W, H), Image.LANCZOS), dtype=np.float32) / 255.0 * strength
    pink = np.array(PINK, np.float32) / 255.0
    return lit * (1 - a[..., None]) + (lit * 0.4 + pink * 0.35) * a[..., None]


def save(path, im):
    full = os.path.join(GAME, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    im.save(full, optimize=True)
    print("wrote", path)


# ---------------------------------------------------------------------------
# shared pieces
# ---------------------------------------------------------------------------

def shell(r, hw, depth, height, wall, floor, ceil, wall_side=None, near=ZN):
    """Floor, ceiling and three walls of a box room."""
    wall_side = wall_side or mul(wall, 0.86)
    r.flat(-hw, hw, near, depth, 0, floor, floor=True)
    r.flat(-hw, hw, near, depth, height, ceil)
    r.side(-hw, near, depth, 0, height, wall_side)
    r.side(hw, near, depth, 0, height, mul(wall_side, 0.94))
    r.back(-hw, hw, 0, height, depth, wall)
    for a, b in (((-hw, 0, near), (-hw, 0, depth)), ((hw, 0, near), (hw, 0, depth)),
                 ((-hw, 0, depth), (hw, 0, depth))):
        r.seam(a, b, 14, 190)
    for a, b in (((-hw, 0, depth), (-hw, height, depth)), ((hw, 0, depth), (hw, height, depth))):
        r.seam(a, b, 18, 120)


def baseboard(r, hw, depth, h, color, near=ZN):
    r.side(-hw + 0.001, near, depth, 0, h, color)
    r.side(hw - 0.001, near, depth, 0, h, color)
    r.back(-hw, hw, 0, h, depth - 0.001, color)


def wainscot(r, hw, depth, h, color, rail, near=ZN):
    r.side(-hw + 0.002, near, depth, 0, h, color)
    r.side(hw - 0.002, near, depth, 0, h, mul(color, 0.94))
    r.back(-hw, hw, 0, h, depth - 0.002, color)
    r.side(-hw + 0.003, near, depth, h - 0.05, h, rail)
    r.side(hw - 0.003, near, depth, h - 0.05, h, rail)
    r.back(-hw, hw, h - 0.05, h, depth - 0.003, rail)


def tiles(r, x0, x1, z0, z1, step, color, width=1.2, along=True, across=True, y=0.0):
    if along:
        x = x0
        while x <= x1 + 1e-6:
            r.line3((x, y, z0), (x, y, z1), color, width)
            x += step
    if across:
        z = z0
        while z <= z1 + 1e-6:
            r.line3((x0, y, z), (x1, y, z), color, width)
            z += step


def checker(r, x0, x1, z0, z1, step, a, b, y=0.0):
    xi = 0
    x = x0
    while x < x1 - 1e-6:
        zi = 0
        z = z0
        while z < z1 - 1e-6:
            r.flat(x, min(x1, x + step), z, min(z1, z + step), y, a if (xi + zi) % 2 == 0 else b, floor=True)
            z += step
            zi += 1
        x += step
        xi += 1


def door_back(r, x0, x1, z, h=2.15, color=(86, 46, 62), frame=(30, 18, 26), double=False, window=True,
              glass=None, handle=(214, 196, 160)):
    """A door in the back wall (or any wall facing the camera)."""
    r.back(x0 - 0.09, x1 + 0.09, 0, h + 0.09, z - 0.005, frame)
    if glass:
        r.back(x0, x1, 0, h, z - 0.01, glass, glow=glass)
    else:
        r.back(x0, x1, 0, h, z - 0.01, color)
    panels = 2 if double else 1
    pw = (x1 - x0) / panels
    for i in range(panels):
        a, b = x0 + i * pw, x0 + (i + 1) * pw
        if double:
            r.line3((b, 0, z - 0.012), (b, h, z - 0.012), frame, 2.0)
        if glass:
            for k in (0.33, 0.66):
                r.line3((a, h * k, z - 0.012), (b, h * k, z - 0.012), mul(frame, 1.5), 2.0)
            continue
        r.back(a + pw * 0.16, b - pw * 0.16, h * 0.08, h * 0.42, z - 0.012, mul(color, 0.85))
        if window:
            r.back(a + pw * 0.22, b - pw * 0.22, h * 0.55, h * 0.86, z - 0.012, (24, 18, 30))
            r.back(a + pw * 0.22, a + pw * 0.3, h * 0.55, h * 0.86, z - 0.013, (60, 52, 76))
        else:
            r.back(a + pw * 0.16, b - pw * 0.16, h * 0.5, h * 0.9, z - 0.012, mul(color, 0.85))
        hx = (b - pw * 0.12) if (i == 0) else (a + pw * 0.12)
        r.back(hx - 0.04, hx + 0.04, 0.95, 1.07, z - 0.014, handle)


def door_side(r, x, z0, z1, h=2.15, color=(86, 46, 62), frame=(30, 18, 26), window=True, opening=None):
    """A door in a side wall. `opening` draws an open doorway with that
    colour (a corridor beyond) instead of a closed door."""
    sgn = -1 if x < 0 else 1
    r.side(x - sgn * 0.004, z0 - 0.12, z1 + 0.12, 0, h + 0.12, frame)
    if opening:
        r.side(x - sgn * 0.006, z0, z1, 0, h, opening)
        return
    r.side(x - sgn * 0.006, z0, z1, 0, h, color)
    zw = z1 - z0
    r.side(x - sgn * 0.008, z0 + zw * 0.15, z1 - zw * 0.15, h * 0.08, h * 0.42, mul(color, 0.84))
    if window:
        r.side(x - sgn * 0.008, z0 + zw * 0.22, z1 - zw * 0.22, h * 0.56, h * 0.86, (26, 20, 32))
    hz_ = z0 + zw * 0.86
    r.side(x - sgn * 0.01, hz_ - 0.03, hz_ + 0.03, 0.95, 1.07, (214, 196, 160))


def wall_sign_out(r, x, z, text, y=2.55, w=0.95, h=0.3, bg=PAPER, fg=INK):
    """A room plate sticking out from a side wall, facing the camera (like a
    Japanese school's classroom signs)."""
    sgn = -1 if x < 0 else 1
    cx = x - sgn * (w / 2 + 0.02)
    r.line3((x, y + h / 2 + 0.02, z), (cx, y + h / 2 + 0.02, z), (60, 60, 68), 2)
    r.sign(text, cx, y, z, h, bg, fg, w_m=w, out=0.03)


def bolted_plate(r, x0, x1, y0, y1, z=None, x=None, z0=None, z1=None, shade=(60, 60, 70)):
    """A steel plate bolted over a window: on the back wall (z) or a side wall (x)."""
    if z is not None:
        r.back(x0, x1, y0, y1, z, shade)
        r.back(x0 + 0.02, x1 - 0.02, y1 - 0.06, y1 - 0.02, z - 0.001, mul(shade, 1.35))
        for bx in (x0 + 0.07, x1 - 0.07):
            for by in (y0 + 0.07, y1 - 0.07):
                r.back(bx - 0.025, bx + 0.025, by - 0.025, by + 0.025, z - 0.002, (150, 150, 160))
    else:
        r.side(x, z0, z1, y0, y1, shade)
        r.side(x, z0 + 0.02, z1 - 0.02, y1 - 0.06, y1 - 0.02, mul(shade, 1.35))
        for bz in (z0 + 0.08, z1 - 0.08):
            for by in (y0 + 0.07, y1 - 0.07):
                r.side(x, bz - 0.03, bz + 0.03, by - 0.025, by + 0.025, (150, 150, 160))


def camera(r, x, y, z, flip=False):
    s = -1 if flip else 1
    r.box(x - 0.04, x + 0.04, y - 0.2, y, z - 0.04, z + 0.04, (70, 70, 80), occ=False, ao=False)
    r.box(min(x, x + s * 0.32), max(x, x + s * 0.32), y - 0.3, y - 0.14, z - 0.2, z + 0.06, (210, 208, 214), occ=False, ao=False)
    lx = x + s * 0.3
    r.back(lx - 0.035, lx + 0.035, y - 0.26, y - 0.19, z - 0.21, PINK, glow=PINK)


def monitor(r, x0, x1, y0, y1, z, on=False):
    r.back(x0 - 0.05, x1 + 0.05, y0 - 0.05, y1 + 0.05, z - 0.01, (40, 38, 46))
    if on:
        r.back(x0, x1, y0, y1, z - 0.02, (60, 18, 44), glow=(120, 30, 80))
    else:
        r.back(x0, x1, y0, y1, z - 0.02, (12, 10, 16))
        r.poly([(x0 + (x1 - x0) * 0.1, y1 - 0.02, z - 0.021), (x0 + (x1 - x0) * 0.35, y1 - 0.02, z - 0.021),
                (x0 + (x1 - x0) * 0.15, y0 + 0.02, z - 0.021), (x0 + 0.01, y0 + 0.02, z - 0.021)], (32, 28, 40))
    r.back((x0 + x1) / 2 - 0.02, (x0 + x1) / 2 + 0.02, y0 - 0.05, y0 - 0.03, z - 0.022, PINK, glow=PINK)


def neon_strip(r, x0, x1, z0, z1, y, color=PINK, w=0.06):
    r.flat(x0 - w, x1 + w, z0, z1, y - 0.005, color, glow=color)


def plant(r, x, z, s=1.0):
    r.box(x - 0.2 * s, x + 0.2 * s, 0, 0.42 * s, z - 0.2 * s, z + 0.2 * s, (66, 44, 52))
    for i, (dx, dy, rr) in enumerate(((0, 0.9, 0.36), (-0.2, 0.72, 0.28), (0.22, 0.76, 0.27), (0.05, 1.12, 0.24))):
        cx, cy = r.P(x + dx * s, dy * s, z - 0.25)
        rad = r.f * rr * s / (z - 0.25)
        col = mix((26, 70, 52), (46, 110, 72), i / 3.0)
        r.d.ellipse([(cx - rad) * SS, (cy - rad * 0.85) * SS, (cx + rad) * SS, (cy + rad * 0.85) * SS], fill=rgba(col))
    bx = r.bbox([(x - 0.4 * s, 0, z - 0.3), (x + 0.4 * s, 1.4 * s, z - 0.3)])
    r.occ.append((z - 0.3,) + bx)


def chair(r, x, z, c=(70, 56, 64), facing=1):
    r.box(x - 0.22, x + 0.22, 0.42, 0.47, z - 0.2, z + 0.2, c, occ=False)
    for lx in (x - 0.19, x + 0.19):
        for lz in (z - 0.17, z + 0.17):
            r.box(lx - 0.02, lx + 0.02, 0, 0.42, lz - 0.02, lz + 0.02, (50, 50, 58), occ=False, ao=False)
    bz = z + 0.2 if facing > 0 else z - 0.22
    r.box(x - 0.22, x + 0.22, 0.47, 0.9, bz, bz + 0.03, c)
    r.footprint(x - 0.22, x + 0.22, z - 0.2, z + 0.2, pad=0.05, a=90)


def desk(r, x, z, top=(176, 128, 92), legs=(56, 56, 64)):
    for lx in (x - 0.3, x + 0.3):
        for lz in (z - 0.2, z + 0.2):
            r.box(lx - 0.02, lx + 0.02, 0, 0.72, lz - 0.02, lz + 0.02, legs, occ=False, ao=False)
    r.box(x - 0.3, x + 0.3, 0.5, 0.56, z - 0.2, z + 0.2, (44, 42, 50), occ=False, ao=False)
    r.box(x - 0.34, x + 0.34, 0.72, 0.76, z - 0.23, z + 0.23, top)
    r.footprint(x - 0.34, x + 0.34, z - 0.23, z + 0.23, pad=0.06, a=110)


def books_row(r, x0, x1, y0, y1, z, seed):
    rng = np.random.default_rng(seed)
    cols = [(150, 40, 70), (50, 70, 120), (180, 140, 70), (40, 100, 80), (120, 60, 140), (200, 190, 170), (90, 30, 40), (60, 120, 150)]
    x = x0
    while x < x1 - 0.03:
        w = rng.uniform(0.035, 0.075)
        hh = rng.uniform(0.7, 0.98) * (y1 - y0)
        c = cols[rng.integers(len(cols))]
        c = mul(c, rng.uniform(0.75, 1.05))
        r.back(x, min(x1, x + w), y0, y0 + hh, z, c)
        x += w + 0.004


def books_side(r, x, z0, z1, y0, y1, seed):
    rng = np.random.default_rng(seed)
    cols = [(150, 40, 70), (50, 70, 120), (180, 140, 70), (40, 100, 80), (120, 60, 140), (200, 190, 170), (90, 30, 40)]
    z = z0
    while z < z1 - 0.03:
        w = rng.uniform(0.04, 0.08)
        hh = rng.uniform(0.7, 0.97) * (y1 - y0)
        c = mul(cols[rng.integers(len(cols))], rng.uniform(0.7, 1.0))
        r.side(x, z, min(z1, z + w), y0, y0 + hh, c)
        z += w + 0.006


def circle3(cx, cz, rad, y, n=48, a0=0.0, a1=2 * math.pi):
    return [(cx + rad * math.cos(a0 + (a1 - a0) * i / n), y, cz + rad * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]

def grand_piano(r, kx, kz, y0, length=1.9, width=1.45, color=(18, 16, 22)):
    """A grand piano seen from the side: keyboard end at x = kx (facing +x,
    toward stage centre), the curved tail pointing -x. Returns its bounds."""
    L, Wd = length, width
    outline = [(0, 0), (0.92, 0), (1.0, 0.08), (1.0, 0.3), (0.8, 0.5), (0.55, 0.78), (0.28, 0.95), (0.12, 1.0), (0, 1.0)]
    pts = [(kx - u * L, kz + v * Wd) for u, v in outline]
    hb, ht = y0 + 0.62, y0 + 0.98
    # legs
    for u, v in ((0.08, 0.1), (0.08, 0.9), (0.85, 0.2)):
        x, z = kx - u * L, kz + v * Wd
        r.box(x - 0.05, x + 0.05, y0, hb, z - 0.05, z + 0.05, (14, 12, 18), occ=False, ao=False)
    # the case: side bands, far ones first
    segs = []
    for i in range(len(pts)):
        a, b = pts[i], pts[(i + 1) % len(pts)]
        segs.append(((a[1] + b[1]) / 2, a, b))
    for _, a, b in sorted(segs, reverse=True):
        r.poly([(a[0], hb, a[1]), (b[0], hb, b[1]), (b[0], ht, b[1]), (a[0], ht, a[1])], mul(color, 1.5))
    r.poly([(x, ht, z) for x, z in pts], mul(color, 2.0))
    # keys at the keyboard end
    r.box(kx, kx + 0.28, ht - 0.12, ht - 0.06, kz + 0.06, kz + Wd - 0.06, (236, 232, 222), top=(246, 244, 236), occ=False, ao=False)
    for k in range(14):
        z = kz + 0.12 + k * (Wd - 0.24) / 14
        if k % 7 in (2, 6):
            continue
        r.box(kx + 0.1, kx + 0.28, ht - 0.06, ht - 0.03, z, z + 0.05, (20, 18, 24), occ=False, ao=False)
    # the lid, propped open toward the audience
    hinge = [(kx - 0.05 * L, kz), (kx - 0.92 * L, kz)]
    r.poly([(hinge[0][0], ht, hinge[0][1]), (hinge[1][0], ht, hinge[1][1]),
            (kx - 0.75 * L, ht + 0.85, kz + 0.55 * Wd), (kx - 0.2 * L, ht + 1.05, kz + 0.6 * Wd)], mul(color, 2.6))
    r.line3((kx - 0.5 * L, ht, kz + 0.3), (kx - 0.48 * L, ht + 0.9, kz + 0.45 * Wd), (120, 120, 130), 1.4)
    # bench
    r.box(kx + 0.45, kx + 0.85, y0, y0 + 0.48, kz + 0.35, kz + Wd - 0.35, (20, 18, 24), top=(40, 34, 44), occ=False)
    r.footprint(kx - L, kx + 0.9, kz, kz + Wd, pad=0.1, a=120)
    return (kx - L, kx + 0.85, kz, kz + Wd, y0, ht + 1.05)


# ---------------------------------------------------------------------------
# rooms
# ---------------------------------------------------------------------------

def room_lobby():
    """The ground-floor hall. Every door leads somewhere; this is the hub."""
    r = Room("lobby", horizon=300, f=860, ambient=(0.86, 0.78, 0.94))
    hw, D, HT = 4.6, 8.6, 4.0
    wall = (88, 56, 86)
    shell(r, hw, D, HT, wall, (44, 32, 46), (26, 18, 30))
    checker(r, -hw, hw, 1.0, D, 0.9, (54, 40, 58), (32, 24, 38))
    wainscot(r, hw, D, 1.0, (60, 36, 58), (140, 100, 80))
    r.reflect = (int(r.P(0, 0, D)[1]), 0.34)

    for x in (-hw + 0.22, hw - 0.22):
        r.box(x - 0.22, x + 0.22, 0, HT, D - 0.44, D, (104, 70, 98))

    backs = [("library", "LIBRARY", -4.0, -3.0, 2.15, (92, 60, 44), False, None),
             ("garden", "GARDEN", -2.6, -1.3, 2.3, None, True, (70, 150, 124)),
             ("hall", "AUDITORIUM", -0.85, 0.85, 2.6, (140, 30, 58), True, None),
             ("cafeteria", "CAFETERIA", 1.3, 2.3, 2.15, (104, 62, 50), False, None),
             ("gym", "GYM", 2.75, 4.0, 2.3, (58, 72, 104), True, None)]
    for rid, label, x0, x1, h, col, dbl, glass in backs:
        door_back(r, x0, x1, D, h=h, color=col or (80, 50, 60), double=dbl, glass=glass, window=not dbl)
        if glass:
            r.bulb((x0 + x1) / 2, 1.0, D - 0.1, 1.4, (60, 210, 160), 0.4)
            for i in range(7):
                cx = x0 + 0.12 + i * (x1 - x0 - 0.24) / 6
                r.back(cx - 0.05, cx + 0.05, 0.08, 0.36 + (i % 3) * 0.16, D - 0.011, (30, 90, 56))
        r.sign(label, (x0 + x1) / 2, h + 0.32, D - 0.02, 0.24, (24, 16, 28), PAPER, border=PINK)
        r.spot_back(rid, x0 - 0.08, x1 + 0.08, 0, h + 0.46, D, kind="exits", label=label)

    monitor(r, -0.75, 0.75, 3.15, 3.8, D)
    neon_strip(r, -1.1, 1.1, D - 0.02, D - 0.01, 3.02)
    r.bulb(0, 2.9, D - 0.2, 2.4, PINK, 0.3)

    door_side(r, -hw, 6.4, 7.5, color=(104, 64, 76))
    wall_sign_out(r, -hw, 6.3, "CLASS 1-A", y=2.55, w=0.85, h=0.26)
    r.spot_side("classroom", -hw, 6.2, 7.7, 0, 2.85, kind="exits", label="CLASS 1-A")
    door_side(r, hw, 6.2, 7.7, h=2.45, opening=(20, 14, 24))
    r.side(hw - 0.01, 6.35, 7.55, 2.18, 2.23, PINK, glow=PINK)
    wall_sign_out(r, hw, 6.1, "DORMITORY", y=2.8, w=1.05, h=0.26)
    r.spot_side("dorm", hw, 6.0, 7.9, 0, 3.05, kind="exits", label="DORMITORY")

    for x in (-2.0, 2.0):
        neon_strip(r, x, x, 2.0, D - 0.5, HT, PINK, w=0.04)
    camera(r, -hw + 0.12, HT - 0.08, D - 0.6)
    camera(r, hw - 0.12, HT - 0.08, 4.0, flip=True)

    for x in (-2.0, 2.0):
        for z in (3.5, 5.5, 7.5):
            r.pool(x, z, 2.0, (255, 120, 190), 0.3)
    r.pool(0, 6.5, 4.0, (210, 150, 230), 0.3)
    r.wash(640, 260, 640, 240, (130, 70, 130), 0.22)
    r.render(grade=(1.02, 0.97, 1.06), dots=0.2)


def room_classroom():
    """Class 1-A: blackboard ahead, bolted windows on the left, door on the right."""
    r = Room("classroom", horizon=300, f=860, ambient=(0.84, 0.8, 0.94))
    hw, D, HT = 4.2, 10.0, 3.2
    wall = (96, 74, 92)
    shell(r, hw, D, HT, wall, (66, 48, 52), (40, 34, 44))
    # wooden floor boards running back
    tiles(r, -hw, hw, 1.0, D, 0.32, (54, 38, 42), 1.0, across=False)
    wainscot(r, hw, D, 0.9, (76, 54, 64), (130, 96, 80))

    # blackboard
    r.back(-2.7, 2.7, 0.9, 2.2, D - 0.01, (110, 80, 50))
    r.back(-2.6, 2.6, 0.98, 2.12, D - 0.02, (30, 64, 52))
    r.box(-2.6, 2.6, 0.9, 0.95, D - 0.12, D - 0.02, (150, 112, 72), occ=False, ao=False)
    # faint chalk ghosts of erased writing
    for i, (x0, x1, y) in enumerate(((-2.2, -0.4, 1.9), (-2.2, 0.9, 1.7), (-2.0, 1.6, 1.5), (0.6, 2.2, 1.25))):
        r.line3((x0, y, D - 0.025), (x1, y, D - 0.025), (62, 96, 84), 2.2)
    r.spot_back("board", -2.7, 2.7, 0.9, 2.2, D)

    # monitor high on the back wall, camera in the corner
    monitor(r, 3.0, 4.4, 2.3, 3.0, D)
    r.spot_back("monitor", 2.95, 4.45, 2.25, 3.05, D)
    camera(r, -hw + 0.12, HT - 0.06, D - 0.3)
    r.spot("camera", [(-hw + 0.1, HT - 0.4, D - 0.5), (-hw + 0.5, HT, D - 0.1)], pad=14)

    # teacher's podium
    r.box(-0.7, 0.7, 0, 1.05, D - 1.6, D - 1.0, (120, 84, 62))
    r.box(-0.75, 0.75, 1.05, 1.1, D - 1.65, D - 0.95, (150, 110, 80))

    # bolted windows on the left wall
    for z0, z1, sid in ((5.9, 7.6, "windows"), (8.0, 9.6, "light")):
        r.side(-hw + 0.005, z0 - 0.08, z1 + 0.08, 0.85, 2.65, (40, 32, 44))
        bolted_plate(r, 0, 0, 0.92, 1.74, x=-hw + 0.01, z0=z0, z1=z1, shade=(66, 66, 76))
        bolted_plate(r, 0, 0, 1.8, 2.58, x=-hw + 0.01, z0=z0, z1=z1, shade=(58, 58, 68))
        if sid == "light":
            # pink light leaking through the gap between the plates
            r.side(-hw + 0.012, z0 + 0.05, z1 - 0.05, 1.75, 1.79, (255, 120, 190), glow=PINK)
            r.wash(*r.P(-hw, 1.77, (z0 + z1) / 2), 160, 40, PINK, 0.5)
        r.spot_side(sid, -hw, z0, z1, 0.9, 2.6)

    # door on the right wall
    door_side(r, hw, 7.3, 8.5)
    wall_sign_out(r, hw, 7.2, "CLASS 1-A", y=2.55)
    r.spot_side("door", hw, 7.1, 8.7, 0, 2.3, kind="exits", label="GROUND FLOOR")

    # desks: the back row of the class is right in front of you; the rest
    # have been shoved against the walls, leaving the floor open
    for x in (-3.1, -1.8, 1.8, 3.1):
        desk(r, x, 3.95, top=(190, 140, 100) if x == 1.8 else (176, 128, 92))
        chair(r, x, 3.5, facing=-1)
    for z in (5.0, 6.2):
        for x in (-3.65, 3.65):
            desk(r, x, z)
    r.spot("desk", [(1.42, 0.5, 3.75), (2.18, 0.8, 3.75), (1.42, 0.5, 4.2)], pad=10)

    # ceiling lights
    for z in (3.5, 6.0, 8.5):
        for x in (-2.2, 2.2):
            r.flat(x - 0.6, x + 0.6, z - 0.1, z + 0.1, HT - 0.01, (230, 230, 240), glow=(200, 200, 230))
            r.pool(x, z, 2.8, (200, 200, 235), 0.22)
    r.wash(640, 330, 520, 200, (180, 180, 220), 0.12)

    # where people stand: up front by the board and down the middle aisle
    for X, Z in ((0.0, 6.4), (-1.7, 7.3), (1.7, 7.5), (-2.7, 8.6), (2.8, 8.8)):
        r.stand(X, Z)
    r.render(grade=(1.0, 0.98, 1.04), dots=0.2)


def room_hall():
    """The auditorium: the stage and its big screen ahead, the open floor in
    front of the stage where everyone gathers, rows of seats either side."""
    r = Room("hall", horizon=300, f=860, ambient=(0.8, 0.68, 0.78))
    hw, D, HT = 7.5, 11.2, 7.0
    shell(r, hw, D, HT, (70, 26, 40), (64, 40, 40), (16, 10, 16), wall_side=(60, 24, 38))
    tiles(r, -hw, hw, 1.0, 7.0, 0.22, (50, 30, 32), 1.0, across=False)
    r.flat(-1.2, 1.2, ZN, 7.0, 0.004, (110, 24, 46))          # the aisle carpet
    r.reflect = (int(r.P(0, 0, 7.0)[1]), 0.18)

    SF, SH = 7.0, 1.0            # stage front, stage height
    # curtains
    r.back(-6.0, 6.0, SH, 6.2, D - 0.02, (130, 18, 44))
    for i in range(25):
        x = -6.0 + i * 0.5
        r.back(x, x + 0.22, SH, 6.2, D - 0.03, (166, 28, 58))
        r.back(x + 0.22, x + 0.3, SH, 6.2, D - 0.03, (96, 12, 32))
    r.back(-6.0, 6.0, 5.7, 6.2, D - 0.04, (180, 34, 66))
    # the stage
    r.box(-6.3, 6.3, 0, SH, SF, D, (92, 52, 48), top=(118, 74, 58), front=(56, 24, 32))
    tiles(r, -6.3, 6.3, SF, D, 0.3, (98, 60, 50), 1.0, across=False, y=SH + 0.001)
    r.back(-6.3, 6.3, SH - 0.05, SH, SF - 0.001, (210, 168, 92))
    for i in range(13):                                         # footlights
        x = -6.0 + i * 1.0
        r.back(x - 0.08, x + 0.08, SH - 0.16, SH - 0.1, SF - 0.002, (255, 220, 170), glow=(255, 200, 150))
    for i in range(3):                                          # steps, stage right
        r.box(5.0, 6.2, 0, SH * (i + 1) / 4, SF - 0.9 + i * 0.3, SF, (70, 34, 40))
    # proscenium arch
    r.back(-hw, -6.3, 0, HT, SF - 0.01, (92, 28, 46))
    r.back(6.3, hw, 0, HT, SF - 0.01, (92, 28, 46))
    r.back(-hw, hw, 6.0, HT, SF - 0.01, (92, 28, 46))
    r.back(-6.3, 6.3, 5.9, 6.05, SF - 0.02, (210, 168, 92))
    r.back(-6.45, -6.3, 0, 6.05, SF - 0.02, (210, 168, 92))
    r.back(6.3, 6.45, 0, 6.05, SF - 0.02, (210, 168, 92))
    # the big screen
    r.back(-2.6, 2.6, 3.1, 5.3, D - 0.5, (30, 26, 34))
    r.back(-2.48, 2.48, 3.2, 5.2, D - 0.51, (10, 8, 14))
    r.back(-2.48, 2.48, 3.2, 3.24, D - 0.52, PINK, glow=PINK)
    r.spot_back("screen", -2.6, 2.6, 3.1, 5.3, D - 0.5)
    # podium
    r.box(-0.45, 0.45, SH, SH + 1.1, SF + 1.4, SF + 1.9, (40, 28, 36), occ=False)
    r.back(-0.2, 0.2, SH + 0.75, SH + 0.9, SF + 1.39, (210, 168, 92))

    # the grand piano, stage left; keyboard toward the middle
    kx, kz = -3.3, SF + 0.55
    pb = grand_piano(r, kx, kz, SH)
    r.spot("piano", [(pb[0], pb[4], kz), (pb[1], pb[5], kz), (pb[0], pb[4], pb[3])], pad=8)

    # seats either side, nearest the camera
    for side_ in (-1, 1):
        for i, z in enumerate((3.2, 4.0)):
            x0, x1 = (-hw, -3.3) if side_ < 0 else (3.3, hw)
            r.box(x0, x1, 0, 0.44, z, z + 0.48, (70, 20, 34))
            r.box(x0, x1, 0.44, 0.95, z + 0.42, z + 0.58, (140, 30, 56), top=(170, 52, 76), front=(126, 26, 50))
            k = 0
            sx = x0 + 0.55
            while sx < x1:
                r.line3((sx, 0.5, z + 0.42), (sx, 0.95, z + 0.42), (70, 14, 28), 1.6)
                sx += 0.55

    r.data["exits"]["back"] = {"rect": [440, 630, 400, 90], "label": "GROUND FLOOR", "edge": "bottom"}

    # light: stage washed warm, the floor in pink shadow
    r.pool(-2.2, SF + 1.0, 2.6, (255, 210, 200), 0.5, Y=SH)
    r.pool(2.2, SF + 1.0, 2.6, (255, 210, 200), 0.5, Y=SH)
    r.pool(kx - 0.6, kz + 0.7, 1.6, (255, 230, 200), 0.55, Y=SH)
    r.wash(640, 150, 560, 190, (220, 80, 120), 0.2)
    r.pool(0, 5.4, 4.0, (200, 110, 150), 0.35)
    r.cone((330, -40), (150, 380), (520, 380), (255, 200, 220), 32, 26)
    r.cone((950, -40), (760, 380), (1130, 380), (255, 200, 220), 32, 26)

    # everyday spots (Free Time): the floor in front of the stage. Spaced
    # (with tools' stand solver) so nobody hides anybody, Kaede included.
    for X, Z in ((0.60, 6.35), (-0.75, 5.30), (2.25, 6.20), (3.00, 5.45), (-3.00, 5.00)):
        r.stand(X, Z)
    # Kaede's place: on stage, at the piano bench
    r.stand(kx + 0.65, kz + 0.7, Y=SH, key="kaede", force=True)

    # the prologue's crowd: two neat rows on the floor. The front row stands in
    # the gaps of the back row as seen from the camera, so nobody hides anybody.
    crowd = []
    back = [(-4.2 + i * 1.2, 6.7) for i in range(8)]
    bx = [r.P(X, 0, Z)[0] for X, Z in back]
    zf = 5.75
    front = [(((bx[i] + bx[i + 1]) / 2 - 640) * zf / r.f, zf) for i in range(7)]
    for X, Z in back + front:
        if r.blocked(X, Z):
            print("  ! hall: crowd spot (%.2f, %.2f) is hidden" % (X, Z))
        x, y = r.P(X, 0, Z)
        crowd.append([int(round(x)), int(round(y))])
    r.data["crowd"] = crowd
    r.render(grade=(1.04, 0.96, 1.0), dots=0.25)


def room_dorm():
    """Your dorm room."""
    r = Room("dorm", horizon=300, f=760, ambient=(0.82, 0.74, 0.84))
    hw, D, HT = 2.7, 5.6, 2.7
    shell(r, hw, D, HT, (92, 66, 84), (70, 52, 56), (44, 34, 44))
    tiles(r, -hw, hw, 1.0, D, 0.25, (58, 42, 46), 1.0, across=False)
    baseboard(r, hw, D, 0.1, (56, 38, 50))

    # rug
    r.flat(-0.9, 1.4, 3.2, 4.7, 0.005, (120, 50, 80))
    r.flat(-0.8, 1.3, 3.3, 4.6, 0.006, (150, 64, 100))

    # bolted window (back wall, left)
    r.back(-1.6, -0.2, 0.95, 2.25, D - 0.005, (40, 32, 44))
    bolted_plate(r, -1.55, -0.25, 1.0, 1.6, z=D - 0.01)
    bolted_plate(r, -1.55, -0.25, 1.64, 2.2, z=D - 0.01, shade=(54, 54, 64))
    r.back(-1.4, -0.9, 1.75, 1.95, D - 0.015, (250, 236, 120))      # a sticky note
    r.spot_back("window", -1.6, -0.2, 0.95, 2.25, D)

    # desk with the e-Handbook, chair, lamp, and the monitor above
    r.box(0.25, 2.4, 0.72, 0.77, D - 0.65, D - 0.02, (160, 116, 84))
    for lx in (0.3, 2.35):
        r.box(lx - 0.03, lx + 0.03, 0, 0.72, D - 0.6, D - 0.55, (60, 60, 66), occ=False, ao=False)
    r.box(1.3, 1.75, 0.77, 0.79, D - 0.45, D - 0.2, (40, 16, 30))
    r.flat(1.33, 1.72, D - 0.42, D - 0.23, 0.795, PINK, glow=PINK)
    r.bulb(1.52, 0.9, D - 0.35, 0.8, PINK, 0.6)
    r.spot("handbook", [(1.2, 0.7, D - 0.5), (1.85, 0.95, D - 0.5)], pad=14)
    # lamp
    r.box(2.0, 2.12, 0.77, 1.15, D - 0.3, D - 0.2, (60, 60, 66), occ=False, ao=False)
    r.poly([(1.88, 1.15, D - 0.3), (2.24, 1.15, D - 0.3), (2.16, 1.35, D - 0.3), (1.96, 1.35, D - 0.3)], (250, 220, 170), glow=(255, 220, 160))
    r.pool(2.0, D - 0.5, 2.0, (255, 200, 140), 0.5)
    r.bulb(2.05, 1.2, D - 0.3, 1.5, (255, 200, 150), 0.4)
    chair(r, 1.0, D - 0.9, (90, 60, 72))
    monitor(r, 0.6, 1.9, 1.75, 2.4, D)
    r.spot_back("monitor", 0.55, 1.95, 1.7, 2.45, D)

    # bed along the left wall
    bx0, bx1, bz0, bz1 = -hw, -1.2, 3.0, D - 0.02
    r.box(bx0, bx1, 0, 0.4, bz0, bz1, (70, 40, 58))
    r.box(bx0, bx1, 0.4, 0.58, bz0, bz1, (214, 204, 214), top=(232, 224, 232))
    r.box(bx0 + 0.1, bx1 - 0.1, 0.58, 0.72, bz1 - 0.6, bz1 - 0.1, (240, 236, 240))
    r.box(bx0, bx1, 0.4, 0.62, bz0, bz1 - 0.9, (150, 70, 110), top=(170, 84, 126))
    r.box(bx0, bx0 + 0.06, 0, 1.0, bz1 - 0.05, bz1, (60, 36, 50))
    r.spot("bed", [(bx0, 0, bz0), (bx1, 0.72, bz0), (bx0, 0.72, bz1)], pad=0)

    # shower door (right wall, further back) and the room's door (right wall, near)
    r.side(hw - 0.004, 4.4, 5.3, 0, 2.05, (110, 140, 150))
    r.side(hw - 0.006, 4.5, 5.2, 0.15, 1.95, (150, 180, 190))
    r.spot_side("shower", hw, 4.4, 5.3, 0, 2.05)
    door_side(r, hw, 2.9, 3.95, color=(96, 54, 66), window=False)
    # nameplate
    r.side(hw - 0.012, 3.15, 3.7, 1.55, 1.72, (236, 228, 214))
    r.spot_side("door", hw, 2.85, 4.0, 0, 2.2, kind="exits", label="DORMITORY")

    r.pool(0, 4.0, 3.5, (220, 150, 190), 0.25)
    r.render(grade=(1.03, 0.98, 1.02), dots=0.15)


def room_cafeteria():
    r = Room("cafeteria", horizon=300, f=860, ambient=(0.84, 0.76, 0.76))
    hw, D, HT = 6.5, 12.0, 3.4
    shell(r, hw, D, HT, (110, 70, 66), (60, 40, 40), (38, 26, 30))
    checker(r, -hw, hw, 1.0, D, 0.8, (90, 64, 60), (54, 34, 38))
    wainscot(r, hw, D, 1.1, (120, 60, 60), (160, 120, 90))
    r.reflect = (int(r.P(0, 0, D)[1]), 0.25)

    # kitchen counter + pass-through + pans
    r.back(-4.8, 3.0, 1.05, 2.3, D - 0.01, (26, 18, 22))
    for x in np.arange(-4.4, 2.8, 0.9):
        r.line3((x + 0.2, 2.3, D - 0.4), (x + 0.2, 1.95, D - 0.4), (120, 120, 130), 1.2)
        cx, cy = r.P(x + 0.2, 1.85, D - 0.4)
        rad = r.f * 0.16 / (D - 0.4)
        r.d.ellipse([(cx - rad) * SS, (cy - rad) * SS, (cx + rad) * SS, (cy + rad) * SS], fill=rgba((150, 150, 160)))
    r.box(-4.9, 3.1, 0, 1.0, D - 0.8, D, (140, 140, 150), top=(200, 200, 206), front=(120, 120, 130))
    r.bulb(-0.9, 1.6, D - 0.2, 3.5, (255, 190, 120), 0.35)
    # menu board
    r.back(-2.3, 0.6, 2.5, 3.15, D - 0.01, (40, 26, 22))
    r.back(-2.2, 0.5, 2.56, 3.09, D - 0.02, (24, 48, 40))
    r.text("TODAY'S MENU", -0.85, 2.95, D - 0.03, 0.12, (220, 220, 200))
    for i, y in enumerate((2.78, 2.68)):
        r.line3((-2.0, y, D - 0.03), (0.2 - i * 0.6, y, D - 0.03), (150, 170, 160), 1.2)
    # fridge
    r.box(3.6, 4.7, 0, 2.05, D - 0.75, D - 0.02, (206, 208, 214), top=(230, 232, 236))
    r.line3((3.6, 1.35, D - 0.751), (4.7, 1.35, D - 0.751), (150, 150, 160), 1.5)
    r.box(4.5, 4.56, 0.6, 1.25, D - 0.78, D - 0.75, (120, 120, 130), occ=False)
    r.box(4.5, 4.56, 1.45, 1.85, D - 0.78, D - 0.75, (120, 120, 130), occ=False)
    r.spot_back("fridge", 3.55, 4.75, 0, 2.1, D - 0.75)
    r.spot_back("counter", -4.9, 3.1, 0.6, 2.3, D - 0.8)

    # two long tables, benches either side
    # (short enough that the floor between them and the counter stays open)
    for tx in (-3.0, 3.0):
        x0, x1 = tx - 0.55, tx + 0.55
        for bx in (x0 - 0.45, x1 + 0.1):
            r.box(bx, bx + 0.35, 0.4, 0.46, 4.4, 7.4, (110, 70, 50))
            for lz in (4.6, 7.2):
                r.box(bx + 0.05, bx + 0.3, 0, 0.4, lz - 0.04, lz + 0.04, (50, 50, 56), occ=False, ao=False)
            r.footprint(bx, bx + 0.35, 4.4, 7.4, pad=0.05, a=90)
        for lz in (4.7, 7.1):
            for lx in (x0 + 0.08, x1 - 0.08):
                r.box(lx - 0.03, lx + 0.03, 0, 0.74, lz - 0.03, lz + 0.03, (50, 50, 56), occ=False, ao=False)
        r.box(x0, x1, 0.74, 0.8, 4.5, 7.3, (180, 130, 90), top=(200, 150, 104))
        r.footprint(x0, x1, 4.5, 7.3, pad=0.1, a=80)
        for tz in (5.3, 6.5):
            r.box(tx - 0.1, tx + 0.1, 0.8, 0.86, tz - 0.08, tz + 0.08, (230, 226, 214), occ=False, ao=False)

    # pendant lamps over the tables
    for tx in (-3.0, 3.0):
        for z in (5.0, 7.5, 10.0):
            r.line3((tx, HT, z), (tx, 2.5, z), (40, 40, 44), 1.0)
            r.poly([(tx - 0.25, 2.35, z), (tx + 0.25, 2.35, z), (tx + 0.12, 2.55, z), (tx - 0.12, 2.55, z)], (240, 200, 140), glow=(255, 200, 130))
            r.pool(tx, z, 2.1, (255, 190, 120), 0.45)
    r.wash(640, 280, 700, 200, (255, 170, 120), 0.12)

    # exit: left wall
    door_side(r, -hw, 9.6, 10.8)
    wall_sign_out(r, -hw, 9.5, "CAFETERIA", y=2.5)
    r.spot_side("exit", -hw, 9.4, 11.0, 0, 2.35, kind="exits", label="GROUND FLOOR")

    for X, Z in ((0.15, 6.70), (1.65, 10.90), (-1.20, 7.90), (-3.00, 10.60), (3.00, 10.30)):
        r.stand(X, Z)
    r.render(grade=(1.04, 0.98, 0.96), dots=0.15)


def room_library():
    r = Room("library", horizon=300, f=860, ambient=(0.9, 0.8, 0.78))
    hw, D, HT = 5.5, 11.0, 3.8
    shell(r, hw, D, HT, (66, 44, 40), (52, 34, 32), (26, 18, 20))
    tiles(r, -hw, hw, 1.0, D, 0.28, (40, 26, 24), 1.0, across=False)
    r.flat(-1.4, 1.4, 1.0, D, 0.004, (90, 30, 40))      # a long red runner

    # shelves on the back wall, either side of the chained door
    for x0, x1, seed in ((-hw, -1.3, 1), (1.3, hw, 2)):
        r.back(x0, x1, 0, 3.3, D - 0.01, (60, 36, 28))
        for k, y in enumerate((0.15, 0.75, 1.35, 1.95, 2.55)):
            r.back(x0 + 0.08, x1 - 0.08, y, y + 0.56, D - 0.02, (24, 14, 12))
            books_row(r, x0 + 0.1, x1 - 0.1, y, y + 0.54, D - 0.03, seed * 10 + k)
            r.back(x0, x1, y - 0.04, y, D - 0.03, (86, 54, 40))
    # shelves along the side walls
    for x, seed, z0, z1 in ((-hw + 0.01, 3, 4.0, 7.7), (hw - 0.01, 4, 4.0, D - 0.3)):
        r.side(x, z0, z1, 0, 3.3, (60, 36, 28))
        for k, y in enumerate((0.15, 0.75, 1.35, 1.95, 2.55)):
            books_side(r, x + (0.005 if x < 0 else -0.005), z0 + 0.1, z1 - 0.1, y, y + 0.54, seed * 10 + k)
            r.side(x + (0.006 if x < 0 else -0.006), z0, z1, y - 0.04, y, (86, 54, 40))

    # the chained door
    door_back(r, -0.85, 0.85, D, h=2.4, color=(76, 46, 34), double=True)
    r.line3((-0.85, 0.3, D - 0.05), (0.85, 2.1, D - 0.05), (180, 180, 190), 4)
    r.line3((-0.85, 2.1, D - 0.05), (0.85, 0.3, D - 0.05), (180, 180, 190), 4)
    r.back(-0.14, 0.14, 1.04, 1.36, D - 0.06, (230, 190, 60), glow=(120, 90, 20))
    r.sign("STAFF ONLY", 0, 2.7, D - 0.02, 0.22, (200, 170, 90), INK)
    r.spot_back("door", -0.95, 0.95, 0, 2.85, D)

    # reading table with green lamps
    r.box(-1.5, 1.5, 0.74, 0.8, 6.4, 7.8, (120, 76, 48), top=(140, 92, 60))
    for lx in (-1.4, 1.4):
        for lz in (6.5, 7.7):
            r.box(lx - 0.04, lx + 0.04, 0, 0.74, lz - 0.04, lz + 0.04, (60, 40, 30), occ=False, ao=False)
    r.footprint(-1.5, 1.5, 6.4, 7.8, a=120)
    for lx in (-0.8, 0.8):
        r.box(lx - 0.02, lx + 0.02, 0.8, 1.15, 7.0, 7.04, (200, 170, 90), occ=False, ao=False)
        r.poly([(lx - 0.2, 1.12, 6.95), (lx + 0.2, 1.12, 6.95), (lx + 0.14, 1.25, 6.95), (lx - 0.14, 1.25, 6.95)], (40, 140, 80), glow=(60, 160, 90))
        r.pool(lx, 7.1, 1.0, (255, 220, 150), 0.7, Y=0.8)
        r.bulb(lx, 1.05, 6.9, 1.3, (255, 210, 140), 0.35)
    for cx in (-0.9, 0.0, 0.9):
        chair(r, cx, 8.25, (90, 54, 40), facing=-1)
    r.spot("lamp", [(-1.0, 0.8, 6.95), (1.0, 1.3, 6.95)], pad=10)

    # exit: left wall, past the shelves
    door_side(r, -hw, 8.3, 9.5, color=(80, 50, 38))
    wall_sign_out(r, -hw, 8.2, "LIBRARY", y=2.6)
    r.spot_side("exit", -hw, 8.1, 9.7, 0, 2.95, kind="exits", label="GROUND FLOOR")

    r.pool(0, 9.0, 3.0, (200, 140, 100), 0.25)
    r.wash(640, 300, 600, 220, (160, 110, 80), 0.15)

    for X, Z in ((0.05, 5.70), (-2.50, 8.70), (2.90, 8.25), (-3.25, 6.30), (3.35, 5.55)):
        r.stand(X, Z)
    r.render(grade=(1.04, 0.98, 0.92), dots=0.2)


def room_gym():
    r = Room("gym", horizon=300, f=860, ambient=(0.86, 0.86, 0.95))
    hw, D, HT = 8.0, 15.0, 7.0
    shell(r, hw, D, HT, (62, 66, 84), (150, 98, 58), (30, 30, 40), wall_side=(56, 58, 76))
    tiles(r, -hw, hw, 1.0, D, 0.18, (130, 84, 50), 1.0, across=False)
    r.reflect = (int(r.P(0, 0, D)[1]), 0.35)
    # court lines
    line = (236, 230, 220)
    r.line3((-6.5, 0.003, 3.0), (-6.5, 0.003, D - 1.0), line, 2.2)
    r.line3((6.5, 0.003, 3.0), (6.5, 0.003, D - 1.0), line, 2.2)
    r.line3((-6.5, 0.003, D - 1.0), (6.5, 0.003, D - 1.0), line, 2.2)
    r.line3((-6.5, 0.003, 7.5), (6.5, 0.003, 7.5), line, 2.2)
    pts = [r.P(*p) for p in circle3(0, 7.5, 1.8, 0.003)]
    r.d.line([(x * SS, y * SS) for x, y in pts], fill=rgba(line), width=2 * SS)
    # the key under the hoop, painted pink
    r.flat(-1.8, 1.8, D - 4.8, D - 1.0, 0.002, (180, 60, 110))
    r.line3((-1.8, 0.003, D - 4.8), (1.8, 0.003, D - 4.8), line, 2.2)
    r.line3((-1.8, 0.003, D - 4.8), (-1.8, 0.003, D - 1.0), line, 2.2)
    r.line3((1.8, 0.003, D - 4.8), (1.8, 0.003, D - 1.0), line, 2.2)

    # hoop on the back wall
    r.back(-0.9, 0.9, 2.9, 4.0, D - 0.6, (240, 240, 244))
    r.back(-0.3, 0.3, 3.0, 3.45, D - 0.61, PINK)
    r.back(-0.26, 0.26, 3.04, 3.41, D - 0.62, (240, 240, 244))
    r.box(-0.05, 0.05, 2.0, 2.9, D - 0.6, D - 0.02, (70, 70, 80), occ=False, ao=False)
    pts = [r.P(*p) for p in circle3(0, D - 0.85, 0.23, 3.05)]
    r.d.line([(x * SS, y * SS) for x, y in pts], fill=rgba((255, 120, 40)), width=3 * SS)
    # scoreboard
    r.back(-3.6, -1.6, 4.6, 5.6, D - 0.01, (18, 16, 22))
    r.back(-3.45, -2.7, 4.75, 5.3, D - 0.02, PINK, glow=PINK)
    r.back(-2.5, -1.75, 4.75, 5.3, D - 0.02, CYAN, glow=CYAN)
    r.text("00", -3.07, 5.02, D - 0.03, 0.4, INK)
    r.text("00", -2.12, 5.02, D - 0.03, 0.4, INK)
    r.spot_back("scoreboard", -3.7, -1.5, 4.5, 5.7, D)
    # banners
    for i, (x, c) in enumerate(((2.2, PINK), (3.6, (70, 80, 130)), (5.0, PINK))):
        r.poly([(x - 0.4, 5.8, D - 0.02), (x + 0.4, 5.8, D - 0.02), (x + 0.4, 4.4, D - 0.02), (x, 4.1, D - 0.02), (x - 0.4, 4.4, D - 0.02)], c)

    # bleachers on the left
    for i in range(5):
        x0 = -hw + i * 0.0
        y = 0.45 * (i + 1)
        xs = -hw + (4 - i) * 0.55
        r.box(-hw, xs + 0.55 - (4 - i) * 0.0, 0, y, 5.0, 12.5, (70, 74, 96), top=(110, 116, 140), front=(56, 58, 78))
    # ball cage on the right
    r.box(5.6, 7.2, 0, 1.3, 13.0, 14.4, (40, 40, 50), occ=True)
    for k in range(6):
        cx, cy = r.P(5.8 + (k % 3) * 0.5, 1.4, 13.2 + (k // 3) * 0.5)
        rad = r.f * 0.12 / 13.2
        r.d.ellipse([(cx - rad) * SS, (cy - rad) * SS, (cx + rad) * SS, (cy + rad) * SS], fill=rgba((230, 110, 40)))
    for k in range(9):
        r.line3((5.6 + k * 0.2, 0, 13.0), (5.6 + k * 0.2, 1.3, 13.0), (150, 150, 160), 1.0)

    # exit doors: right wall, near
    door_side(r, hw, 11.0, 12.6, h=2.4, color=(60, 70, 96), window=False)
    r.side(hw - 0.01, 11.4, 12.2, 2.55, 2.8, (40, 200, 120), glow=(60, 220, 140))
    r.spot_side("exit", hw, 10.9, 12.7, 0, 2.85, kind="exits", label="GROUND FLOOR")

    # big cold ceiling lights
    for x in (-4.0, 0.0, 4.0):
        for z in (5.0, 9.0, 13.0):
            r.flat(x - 0.5, x + 0.5, z - 0.3, z + 0.3, HT - 0.01, (240, 244, 255), glow=(220, 230, 255))
            r.pool(x, z, 3.8, (220, 228, 255), 0.22)
    r.wash(640, 200, 700, 260, (200, 210, 255), 0.14)

    for X, Z in ((-1.4, 9.4), (1.9, 9.0), (-2.6, 7.0), (3.3, 7.4), (0.3, 6.0)):
        r.stand(X, Z)
    r.render(grade=(0.98, 1.0, 1.05), dots=0.12)


def room_garden():
    """The atrium garden: a glass dome caged in steel, a fountain in the middle."""
    r = Room("garden", horizon=300, f=860, ambient=(0.66, 0.8, 0.88), bg=(10, 22, 30))
    hw, D, HT = 8.0, 15.0, 9.0
    # sky through the glass
    sky = Image.new("RGBA", (W * SS, H * SS))
    a = np.linspace(0, 1, H * SS)[:, None]
    top, bot = np.array([10, 18, 34]), np.array([30, 60, 70])
    arr = (top * (1 - a) + bot * a)[:, None, :].repeat(W * SS, axis=1)
    sky = Image.fromarray(np.concatenate([arr, np.full((H * SS, W * SS, 1), 255)], axis=2).astype(np.uint8), "RGBA")
    r.img.paste(sky)
    rng = np.random.default_rng(5)
    for _ in range(180):
        x, y = rng.uniform(0, W), rng.uniform(0, 250)
        s = rng.uniform(0.4, 1.4)
        r.d.ellipse([(x - s) * SS, (y - s) * SS, (x + s) * SS, (y + s) * SS], fill=(230, 240, 255, int(rng.uniform(80, 220))))
    # moon
    mx, my = 980, 110
    r.gd.ellipse([(mx - 34) * SS, (my - 34) * SS, (mx + 34) * SS, (my + 34) * SS], fill=(230, 240, 250, 255))
    r.d.ellipse([(mx - 34) * SS, (my - 34) * SS, (mx + 34) * SS, (my + 34) * SS], fill=(230, 240, 250, 255))
    # glass walls (faint), cage bars and dome ribs
    r.side(-hw, ZN, D, 0, HT, (30, 60, 70, 255))
    r.side(hw, ZN, D, 0, HT, (28, 56, 66, 255))
    r.back(-hw, hw, 0, 2.2, D, (24, 46, 52))
    bar = (24, 30, 36)
    for i in range(17):
        x = -hw + i * 1.0
        r.line3((x, 0, D), (x, HT, D), bar, 2.4)
    for y in (2.2, 4.4, 6.6):
        r.line3((-hw, y, D), (hw, y, D), bar, 2.0)
    for z in np.arange(2.0, D, 1.6):
        r.line3((-hw, 0, z), (-hw, HT, z), bar, 2.6)
        r.line3((hw, 0, z), (hw, HT, z), bar, 2.6)
        r.line3((-hw, HT, z), (hw, HT, z), bar, 3.0)
    for y in (2.2, 4.4, 6.6):
        r.line3((-hw, y, ZN), (-hw, y, D), bar, 2.0)
        r.line3((hw, y, ZN), (hw, y, D), bar, 2.0)

    # ground: grass, then the stone path to the fountain
    r.flat(-hw, hw, ZN, D, 0, (34, 70, 46), floor=True)
    rng = np.random.default_rng(9)
    for _ in range(900):
        X, Z = rng.uniform(-hw, hw), rng.uniform(2.5, D)
        x, y = r.P(X, 0, Z)
        s = 40.0 / Z
        r.d.line([(x * SS, y * SS), ((x + rng.uniform(-1, 1)) * SS, (y - s) * SS)], fill=rgba(mix((40, 90, 54), (70, 120, 70), rng.uniform())), width=SS)
    r.flat(-1.0, 1.0, ZN, 7.1, 0.002, (150, 140, 130))
    tiles(r, -1.0, 1.0, 1.0, 7.1, 0.5, (110, 102, 96), 1.0, along=False)
    r.line3((-1.0, 0.003, ZN), (-1.0, 0.003, 7.1), (90, 84, 80), 1.6)
    r.line3((1.0, 0.003, ZN), (1.0, 0.003, 7.1), (90, 84, 80), 1.6)
    # ring of paving around the fountain
    fx, fz, fr = 0.0, 9.2, 1.7
    ring = [r.P(*p) for p in circle3(fx, fz, fr + 0.8, 0.002, 64)]
    r.d.polygon([(x * SS, y * SS) for x, y in ring], fill=rgba((140, 132, 124)))

    # hedges at the back and the sides, with flowers
    def hedge(x0, x1, z0, z1, h=0.9, seed=1):
        r.box(x0, x1, 0, h, z0, z1, (30, 76, 48), top=(44, 100, 60), front=(34, 84, 52))
        rr = np.random.default_rng(seed)
        for _ in range(int((x1 - x0) * (z1 - z0) * 6 + 20)):
            X = rr.uniform(x0, x1)
            Z = z0 + 0.01
            Y = rr.uniform(0.15, h)
            cx, cy = r.P(X, Y, Z)
            s = r.f * 0.035 / Z
            c = [PINK, (255, 220, 120), (240, 240, 255), (180, 120, 255)][rr.integers(4)]
            r.d.ellipse([(cx - s) * SS, (cy - s) * SS, (cx + s) * SS, (cy + s) * SS], fill=rgba(c))
    hedge(-hw, -3.0, D - 1.5, D - 0.3, 1.1, 1)
    hedge(3.0, hw, D - 1.5, D - 0.3, 1.1, 2)
    hedge(-hw, -4.6, 4.0, 9.0, 0.85, 3)
    hedge(4.6, hw, 4.0, 9.0, 0.85, 4)
    # trees behind the hedges
    for X, Z, s in ((-5.6, D - 0.8, 1.0), (5.2, D - 0.8, 1.15), (-2.2, D - 0.6, 0.8), (2.4, D - 0.7, 0.85)):
        r.box(X - 0.09, X + 0.09, 0, 2.2 * s, Z - 0.09, Z + 0.09, (56, 40, 36), occ=False, ao=False)
        for k, (dx, dy, rr_) in enumerate(((0, 2.9, 1.1), (-0.6, 2.5, 0.8), (0.6, 2.5, 0.8), (0, 3.6, 0.8))):
            cx, cy = r.P(X + dx * s, dy * s, Z)
            rad = r.f * rr_ * s / Z
            r.d.ellipse([(cx - rad) * SS, (cy - rad * 0.9) * SS, (cx + rad) * SS, (cy + rad * 0.9) * SS],
                        fill=rgba(mix((24, 60, 46), (40, 92, 60), k / 3.0)))

    # the fountain
    rim_h = 0.5
    back_half = circle3(fx, fz, fr, rim_h, 40, math.pi, 2 * math.pi)  # far side
    outer = circle3(fx, fz, fr, rim_h, 64)
    pts = [r.P(*p) for p in outer]
    pts_low = [r.P(p[0], 0, p[2]) for p in outer]
    # body (front band)
    body = [r.P(*p) for p in circle3(fx, fz, fr, rim_h, 32, 0, math.pi)]
    body_low = [r.P(p[0], 0, p[2]) for p in circle3(fx, fz, fr, 0, 32, 0, math.pi)]
    r.d.polygon([(x * SS, y * SS) for x, y in body + body_low[::-1]], fill=rgba((150, 150, 158)))
    r.d.polygon([(x * SS, y * SS) for x, y in pts], fill=rgba((196, 196, 204)))
    inner = [r.P(*p) for p in circle3(fx, fz, fr - 0.18, rim_h, 64)]
    r.d.polygon([(x * SS, y * SS) for x, y in inner], fill=rgba((40, 150, 160)))
    r.gd.polygon([(x * SS, y * SS) for x, y in inner], fill=rgba((20, 90, 110)))
    # column and bowl
    r.box(-0.14, 0.14, rim_h, 1.6, fz - 0.14, fz + 0.14, (180, 180, 188), occ=False, ao=False)
    bowl = [r.P(*p) for p in circle3(fx, fz, 0.6, 1.6, 40)]
    r.d.polygon([(x * SS, y * SS) for x, y in bowl], fill=rgba((206, 206, 214)))
    bwl = [r.P(*p) for p in circle3(fx, fz, 0.5, 1.6, 40)]
    r.d.polygon([(x * SS, y * SS) for x, y in bwl], fill=rgba((60, 170, 180)))
    r.box(-0.05, 0.05, 1.6, 1.95, fz - 0.05, fz + 0.05, (190, 190, 198), occ=False, ao=False)
    for dx in (-0.5, -0.25, 0.25, 0.5):
        r.line3((dx, 1.58, fz - 0.3), (dx * 1.3, rim_h + 0.02, fz - 0.6), (170, 230, 240), 1.2, glow=True)
    r.bulb(fx, 1.0, fz, 2.4, (80, 220, 230), 0.45)
    bb = r.bbox([(fx - fr, 0, fz - fr), (fx + fr, 1.95, fz - fr)])
    r.occ.append((fz - fr,) + bb)
    r.footprint(fx - fr, fx + fr, fz - fr, fz + fr, pad=0.2, a=110)
    r.spot("fountain", [(fx - fr, 0, fz - fr), (fx + fr, 1.95, fz - fr)], pad=6)

    # benches
    for X, Z in ((-3.4, 7.2), (3.4, 7.2)):
        r.box(X - 0.8, X + 0.8, 0.42, 0.48, Z - 0.22, Z + 0.22, (140, 96, 64))
        r.box(X - 0.8, X + 0.8, 0.48, 0.9, Z + 0.2, Z + 0.26, (130, 88, 58))
        for lx in (X - 0.7, X + 0.7):
            r.box(lx - 0.04, lx + 0.04, 0, 0.42, Z - 0.18, Z + 0.18, (40, 40, 46), occ=False, ao=False)

    # the hand-painted sign
    sx, sz = 4.4, 5.6
    r.box(sx - 0.05, sx + 0.05, 0, 1.1, sz - 0.05, sz + 0.05, (90, 62, 42), occ=False)
    r.box(sx - 0.6, sx + 0.6, 1.0, 1.45, sz - 0.04, sz, (176, 140, 96))
    r.text("PLEASE DO NOT", sx, 1.32, sz - 0.05, 0.11, (60, 30, 30))
    r.text("PICK THE FLOWERS", sx, 1.15, sz - 0.05, 0.11, (60, 30, 30))
    r.spot("sign", [(sx - 0.6, 1.0, sz), (sx + 0.6, 1.45, sz)], pad=12)

    # strings of little lights along the hedges
    for z0, z1, x in ((4.0, 9.0, -4.6), (4.0, 9.0, 4.6)):
        for k in range(22):
            z = z0 + (z1 - z0) * k / 21
            y = 1.25 + 0.12 * math.sin(k * 0.9)
            cx, cy = r.P(x, y, z)
            s = r.f * 0.03 / z
            c = (255, 210, 140) if k % 2 else (255, 140, 200)
            r.gd.ellipse([(cx - s) * SS, (cy - s) * SS, (cx + s) * SS, (cy + s) * SS], fill=rgba(c))

    # moonlight through the glass
    r.cone((900, -20), (520, 560), (900, 600), (170, 220, 255), 34, 30)
    r.pool(0, 9.2, 4.0, (120, 200, 220), 0.35)
    r.pool(0, 5.0, 3.0, (170, 210, 255), 0.25)

    # the way back: behind you
    r.data["exits"]["back"] = {"rect": [440, 630, 400, 90], "label": "GROUND FLOOR", "edge": "bottom"}

    for X, Z in ((-0.05, 6.20), (2.50, 9.05), (-3.05, 9.95), (2.50, 5.75), (-2.90, 6.20)):
        r.stand(X, Z)
    r.stand(-1.35, 7.55, key="kaede", force=True)       # by the fountain's rim
    r.render(grade=(0.96, 1.02, 1.04), dots=0.12, vignette=0.6)


def room_gate():
    """Outside Hollow Spire Academy at dusk. Also split into layers for the
    title screen (images/title/)."""
    # -- sky ------------------------------------------------------------------
    y = np.linspace(0, 1, H)[:, None]
    top = np.array([18, 8, 34], np.float32)
    mid = np.array([110, 24, 78], np.float32)
    low = np.array([255, 96, 120], np.float32)
    sky = np.where(y < 0.62, top + (mid - top) * (y / 0.62), mid + (low - mid) * ((y - 0.62) / 0.38))
    sky = np.repeat(sky[:, None, :], W, axis=1) if sky.ndim == 2 else sky
    sky = sky.copy()
    rng = np.random.default_rng(21)
    for _ in range(260):
        sx, sy = int(rng.uniform(0, W)), int(rng.uniform(0, H * 0.55))
        sky[sy, sx] = np.minimum(255, sky[sy, sx] + rng.uniform(60, 200))
    sky_im = Image.fromarray(sky.astype(np.uint8), "RGB").convert("RGBA")
    # a huge low moon, haloed
    halo = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    hd = ImageDraw.Draw(halo)
    hd.ellipse([640 - 260, 390 - 260, 640 + 260, 390 + 260], fill=(255, 120, 170, 90))
    halo = halo.filter(ImageFilter.GaussianBlur(60))
    sky_im = Image.alpha_composite(sky_im, halo)
    md = ImageDraw.Draw(sky_im)
    md.ellipse([640 - 150, 400 - 150, 640 + 150, 400 + 150], fill=(255, 190, 200, 255))
    # clouds: soft horizontal smears
    cl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    cd = ImageDraw.Draw(cl)
    for _ in range(26):
        cx, cy = rng.uniform(-100, W + 100), rng.uniform(80, 360)
        w_, h_ = rng.uniform(160, 420), rng.uniform(10, 26)
        cd.ellipse([cx - w_, cy - h_, cx + w_, cy + h_], fill=(60, 14, 50, int(rng.uniform(60, 140))))
    cl = cl.filter(ImageFilter.GaussianBlur(8))
    sky_im = Image.alpha_composite(sky_im, cl)
    save("images/title/sky.png", sky_im.convert("RGB"))

    # -- the academy: wings either side, the spire in the middle -------------
    ac = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))
    ad = ImageDraw.Draw(ac)
    ag = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))
    agd = ImageDraw.Draw(ag)
    body = (16, 8, 20, 255)
    edge = (60, 20, 50, 255)

    def R(x0, y0, x1, y1, c=body):
        ad.rectangle([x0 * SS, y0 * SS, x1 * SS, y1 * SS], fill=c)

    def Pg(pts, c=body):
        ad.polygon([(x * SS, y * SS) for x, y in pts], fill=c)

    # wings
    R(80, 420, 520, 720)
    R(760, 420, 1200, 720)
    Pg([(60, 420), (300, 360), (540, 420)])
    Pg([(740, 420), (980, 360), (1220, 420)])
    R(0, 500, 1280, 720)
    # rim light on roof edges
    for a_, b_ in (((60, 420), (300, 360)), ((300, 360), (540, 420)), ((740, 420), (980, 360)), ((980, 360), (1220, 420))):
        ad.line([(a_[0] * SS, a_[1] * SS), (b_[0] * SS, b_[1] * SS)], fill=(255, 80, 150, 255), width=2 * SS)
    # the central block and spire
    R(520, 300, 760, 720)
    Pg([(500, 300), (640, 250), (780, 300)])
    R(590, 120, 690, 300)
    Pg([(580, 120), (640, -10), (700, 120)])
    ad.line([(640 * SS, -10 * SS), (700 * SS, 120 * SS)], fill=(255, 80, 150, 255), width=2 * SS)
    # the eye on the spire
    for g in ((26, (255, 46, 147, 255)), (12, (255, 220, 235, 255))):
        agd.ellipse([(640 - g[0]) * SS, (185 - g[0]) * SS, (640 + g[0]) * SS, (185 + g[0]) * SS], fill=g[1])
    # clock face under it
    ad.ellipse([(640 - 34) * SS, (320 - 34) * SS, (640 + 34) * SS, (320 + 34) * SS], outline=(120, 40, 80, 255), width=3 * SS)
    # windows: rows in each wing, a few lit
    rng = np.random.default_rng(4)
    for x0, x1 in ((110, 500), (780, 1170)):
        for row, yy in enumerate((450, 510, 570, 630)):
            for k in range(8):
                wx = x0 + 18 + k * (x1 - x0 - 30) / 8
                lit = rng.uniform() < 0.28
                c = (255, 140, 190, 255) if lit else (40, 20, 40, 255)
                ad.rectangle([wx * SS, yy * SS, (wx + 22) * SS, (yy + 32) * SS], fill=c)
                if lit:
                    agd.rectangle([wx * SS, yy * SS, (wx + 22) * SS, (yy + 32) * SS], fill=(255, 100, 170, 200))
    for yy in (340, 400, 460):
        for wx in (550, 610, 670):
            lit = rng.uniform() < 0.5
            c = (255, 210, 150, 255) if lit else (40, 20, 40, 255)
            ad.rectangle([wx * SS, yy * SS, (wx + 40) * SS, (yy + 36) * SS], fill=c)
            if lit:
                agd.rectangle([wx * SS, yy * SS, (wx + 40) * SS, (yy + 36) * SS], fill=(255, 190, 120, 180))
    ac = ac.resize((W, H), Image.LANCZOS)
    ag = ag.resize((W, H), Image.LANCZOS)
    bloom = ag.filter(ImageFilter.GaussianBlur(10))
    acad = Image.alpha_composite(ac, ag)
    acad = Image.alpha_composite(acad, bloom)
    save("images/title/academy.png", acad)

    # -- fog (tiles horizontally) --------------------------------------------
    fog = Image.new("RGBA", (W * 2, 260), (0, 0, 0, 0))
    fd = ImageDraw.Draw(fog)
    rng = np.random.default_rng(8)
    for _ in range(70):
        cx = rng.uniform(0, W * 2)
        cy = rng.uniform(80, 220)
        w_, h_ = rng.uniform(120, 300), rng.uniform(20, 50)
        for dx in (-W * 2, 0, W * 2):
            fd.ellipse([cx + dx - w_, cy - h_, cx + dx + w_, cy + h_], fill=(255, 150, 200, int(rng.uniform(14, 34))))
    fog = fog.filter(ImageFilter.GaussianBlur(22))
    save("images/title/fog.png", fog)

    # -- a soft glow for the spire's eye (it pulses on the title screen) -----
    yy, xx = np.mgrid[0:256, 0:256]
    a = np.clip(1.0 - np.hypot(xx - 127.5, yy - 127.5) / 128.0, 0, 1) ** 2.2
    glow = np.zeros((256, 256, 4), np.uint8)
    glow[..., 0], glow[..., 1], glow[..., 2] = 255, 90, 170
    glow[..., 3] = (a * 255).astype(np.uint8)
    save("images/title/glow.png", Image.fromarray(glow, "RGBA"))

    # -- shade behind the menu column: dark on the left, clear by the middle --
    t = np.clip(1.0 - np.arange(W) / 760.0, 0, 1) ** 1.6
    sh = np.zeros((H, W, 4), np.uint8)
    sh[..., 0], sh[..., 1], sh[..., 2] = 12, 8, 16
    sh[..., 3] = (np.tile(t, (H, 1)) * 235).astype(np.uint8)
    save("images/title/shade.png", Image.fromarray(sh, "RGBA"))

    # -- the gate and fence, close up ----------------------------------------
    gt = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))
    gd = ImageDraw.Draw(gt)
    iron = (10, 6, 12, 255)
    # ground
    gd.polygon([(0, 640 * SS), (W * SS, 640 * SS), (W * SS, H * SS), (0, H * SS)], fill=(12, 6, 14, 255))
    # the path to the gate
    gd.polygon([(560 * SS, 640 * SS), (720 * SS, 640 * SS), (900 * SS, H * SS), (380 * SS, H * SS)], fill=(40, 20, 34, 255))
    # fence bars with spikes
    for k in range(0, 66):
        x = k * 20
        if 470 < x < 810:
            continue
        gd.rectangle([(x + 4) * SS, 520 * SS, (x + 10) * SS, 640 * SS], fill=iron)
        gd.polygon([((x + 1) * SS, 522 * SS), ((x + 7) * SS, 500 * SS), ((x + 13) * SS, 522 * SS)], fill=iron)
    gd.rectangle([0, 540 * SS, 470 * SS, 548 * SS], fill=iron)
    gd.rectangle([810 * SS, 540 * SS, W * SS, 548 * SS], fill=iron)
    gd.rectangle([0, 610 * SS, 470 * SS, 616 * SS], fill=iron)
    gd.rectangle([810 * SS, 610 * SS, W * SS, 616 * SS], fill=iron)
    # gate posts + the arch
    for x in (452, 808):
        gd.rectangle([(x - 18) * SS, 430 * SS, (x + 18) * SS, 640 * SS], fill=iron)
        gd.polygon([((x - 24) * SS, 430 * SS), (x * SS, 400 * SS), ((x + 24) * SS, 430 * SS)], fill=iron)
    gd.arc([470 * SS, 380 * SS, 790 * SS, 560 * SS], 180, 360, fill=iron, width=10 * SS)
    for k in range(0, 15):
        x = 480 + k * 22
        gd.rectangle([x * SS, 470 * SS, (x + 6) * SS, 640 * SS], fill=iron)
    gd.rectangle([470 * SS, 500 * SS, 790 * SS, 508 * SS], fill=iron)
    # lamp posts with glowing heads
    glow = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))
    gl = ImageDraw.Draw(glow)
    for x in (300, 980):
        gd.rectangle([(x - 5) * SS, 430 * SS, (x + 5) * SS, 640 * SS], fill=iron)
        gd.rectangle([(x - 14) * SS, 410 * SS, (x + 14) * SS, 432 * SS], fill=iron)
        gl.ellipse([(x - 10) * SS, 412 * SS, (x + 10) * SS, 430 * SS], fill=(255, 200, 220, 255))
    gt = gt.resize((W, H), Image.LANCZOS)
    glow = glow.resize((W, H), Image.LANCZOS)
    gt = Image.alpha_composite(gt, glow)
    gt = Image.alpha_composite(gt, glow.filter(ImageFilter.GaussianBlur(14)))
    gt = Image.alpha_composite(gt, glow.filter(ImageFilter.GaussianBlur(40)))
    save("images/title/gate.png", gt)

    # -- the composite, for the prologue's opening scene ----------------------
    comp = sky_im.copy()
    comp = Image.alpha_composite(comp, acad)
    f1 = fog.crop((300, 0, 300 + W, 260))
    comp.alpha_composite(f1, (0, 430))
    comp = Image.alpha_composite(comp, gt)
    arr = np.asarray(comp.convert("RGB"), dtype=np.float32) / 255.0
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    dd = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
    arr = arr * (1.0 - 0.5 * np.clip((dd - 0.5), 0, 1) ** 1.6)[..., None]
    arr = arr + np.random.default_rng(2).normal(0, 4 / 255.0, (H, W, 1))
    save("images/bg/gate.png", Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8), "RGB"))
    LAYOUT["gate"] = {"horizon": 640, "k": 1.0, "stands": [], "spots": {}, "exits": {}, "fav": {}}


# ---------------------------------------------------------------------------
# painted rooms
# ---------------------------------------------------------------------------
#
# Real art for a room. "source" is scaled to 1280x720 (after cropping to
# "canvas", if given) and saved as images/bg/<room>.png; each "variants" entry
# makes another background the same way. "layout" is what layout.json gets
# for the room, measured on the painting in game pixels:
#   horizon, k        people on the floor: height on screen = k * (y - horizon).
#                     Read off the painting: the aisle carpet's edges meet at
#                     the horizon, and its width fixes k.
#   stands            where people stand in Free Time, best first. [x, y, h]
#                     is someone up on the stage, h tall.
#   crowd             the prologue's fifteen: eight on the stage, seven on the
#                     floor in the gaps between them (script.rpy CROWD_ORDER).
#   fav               someone's own spot (Kaede, standing at the keyboard).
#   seated            people painted into a variant: when they're in the room
#                     the game shows that variant instead, puts the cut-out
#                     ("art", from tools/cut_from_scene.py) exactly on top of
#                     them so they can be hovered and dimmed, and hides the
#                     things they'd be in front of ("covers").

PAINTED = {
    "hall": {
        "source": "art/source/bg/piano_room.png",
        "variants": {
            "hall_kaede": ("art/source/bg/piano_room_kaede.png", (0, 4, 1920, 1084)),
        },
        "layout": {
            "horizon": 242,
            "k": 1.05,
            "spots": {
                "piano": [86, 148, 274, 214],
                "screen": [432, 0, 426, 165],
            },
            "exits": {
                "back": {"rect": [440, 630, 400, 90], "label": "GROUND FLOOR", "edge": "bottom"},
            },
            ## Floor either side of the carpet first; the left third of the
            ## floor stays clear so nobody stands in front of the piano. A
            ## fifth person goes up on the stage, by the podium.
            "stands": [[770, 540], [520, 520], [1000, 530], [1170, 575], [640, 356, 192]],
            "crowd": [[150, 355, 192], [290, 355, 192], [430, 355, 192], [560, 355, 192],
                      [720, 355, 192], [850, 355, 192], [990, 355, 192], [1130, 355, 192],
                      [220, 505], [360, 505], [495, 505], [640, 505], [785, 505], [920, 505],
                      [1060, 505]],
            "fav": {"kaede": [300, 356, 194]},
            "seated": {
                "kaede": {"bg": "hall_kaede", "art": "images/characters/kaede/kaede_piano.png",
                          "pos": [357, 374], "covers": ["piano"]},
            },
        },
    },
}


def painted_room(name):
    spec = PAINTED[name]

    def scaled(src, canvas=None):
        im = Image.open(os.path.join(ROOT, src)).convert("RGB")
        if canvas:
            im = im.crop(canvas)
        return im.resize((W, H), Image.LANCZOS)

    save("images/bg/%s.png" % name, scaled(spec["source"]))
    for var, (src, canvas) in spec.get("variants", { }).items():
        save("images/bg/%s.png" % var, scaled(src, canvas))
    LAYOUT[name] = json.loads(json.dumps(spec["layout"]))


def room(name, generated):
    """The painting if it's there, otherwise the generated room."""
    if name in PAINTED and os.path.exists(os.path.join(ROOT, PAINTED[name]["source"])):
        return lambda: painted_room(name)
    return generated


ROOMS = {
    "lobby": room_lobby,
    "classroom": room_classroom,
    "hall": room("hall", room_hall),
    "dorm": room_dorm,
    "cafeteria": room_cafeteria,
    "library": room_library,
    "gym": room_gym,
    "garden": room_garden,
    "gate": room_gate,
}


def main(names):
    path = os.path.join(GAME, "images", "bg", "layout.json")
    if os.path.exists(path):
        with open(path) as f:
            LAYOUT.update(json.load(f))
    for n in names or ROOMS:
        print("--", n)
        ROOMS[n]()
    with open(path, "w") as f:
        json.dump(LAYOUT, f, indent=1, sort_keys=True)
    print("wrote images/bg/layout.json")


if __name__ == "__main__":
    main(sys.argv[1:])
