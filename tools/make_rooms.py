#!/usr/bin/env python3
"""
Procedural placeholder backgrounds for the rooms added in Chapter 1
(dorm room, corridor, cafeteria, library, gym, garden atrium).

Uses the same helpers and palette as make_art.py, so the rooms match the
prologue art. Swap any PNG for real art later - keep the file name and size
(1280x720). The clickable hotspots in game/investigate.rpy and
game/freetime.rpy are placed on these layouts, so move them too if the
composition of a replacement changes a lot.

Usage:  python3 tools/make_rooms.py          (needs Pillow + numpy)
"""
import os
import random
import sys

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_art import (W, H, PINK, CYAN, S, canvas, down, halftone, vgradient,  # noqa: E402
                      noise, scanlines, vignette, bolt_plate, out)


def finish(im, path, dots=(W / 2, 0), dot_alpha=55):
    im = Image.alpha_composite(im, halftone(W, H, PINK, dots[0], dots[1], 900, step=20, max_r=3, alpha=dot_alpha))
    out(path, vignette(scanlines(noise(im, 8), 20), 0.85))


def floor(d, y, base=(40, 24, 32), line=(26, 15, 21), fan=True):
    d.polygon(S(0, y, W, y, W, H, 0, H), fill=base + (255,))
    if fan:
        for i in range(-10, 22):
            x = W / 2 + i * 90
            d.line(S(W / 2 + i * 30, y, x + (x - W / 2) * 1.6, H), fill=line + (255,), width=2 * 2)
    for yy in range(y + 30, H, 50):
        d.line(S(0, yy, W, yy), fill=line + (255,), width=2 * 2)


def bg_dorm():
    """The player's dorm room: bed (left), desk + handbook (centre), wall
    monitor, bolted window (right), door (far right)."""
    im = vgradient(W, H, (50, 34, 56), (20, 14, 22))
    l, d = canvas(W, H)
    floor(d, 480, (46, 30, 36), (30, 18, 24))
    d.rectangle(S(0, 466, W, 482), fill=(28, 18, 26, 255))
    # bolted window
    d.rectangle(S(842, 112, 1048, 352), fill=(30, 30, 36, 255))
    bolt_plate(d, 850, 120, 1040, 232)
    bolt_plate(d, 850, 236, 1040, 344, (52, 52, 60))
    d.line(S(850, 234, 1040, 234), fill=PINK + (200,), width=4)
    # door
    d.rectangle(S(1090, 150, 1250, 482), fill=(70, 40, 52, 255), outline=(24, 14, 20, 255), width=8)
    d.rectangle(S(1112, 176, 1228, 220), fill=(240, 232, 220, 255))  # name plate
    d.ellipse(S(1210, 320, 1232, 342), fill=(200, 190, 170, 255))
    # wall monitor
    d.rectangle(S(560, 60, 720, 150), fill=(14, 14, 16, 255), outline=(80, 80, 90, 255), width=8)
    # bed
    d.rectangle(S(40, 380, 440, 560), fill=(56, 30, 48, 255))
    d.rectangle(S(40, 350, 440, 400), fill=(214, 200, 210, 255))
    d.rounded_rectangle(S(60, 330, 200, 380), 18, fill=(240, 232, 236, 255))
    d.rectangle(S(36, 250, 70, 600), fill=(34, 20, 30, 255))
    d.rectangle(S(36, 540, 444, 600), fill=(34, 20, 30, 255))
    # desk + chair
    d.rectangle(S(500, 380, 800, 404), fill=(150, 104, 80, 255))
    d.rectangle(S(512, 404, 524, 560), fill=(60, 60, 68, 255))
    d.rectangle(S(776, 404, 788, 560), fill=(60, 60, 68, 255))
    d.rectangle(S(600, 330, 700, 382), fill=(255, 46, 147, 255))  # the e-handbook glow
    d.rectangle(S(608, 338, 692, 374), fill=(20, 12, 18, 255))
    d.rectangle(S(620, 432, 690, 600), fill=(40, 26, 34, 255))
    # shower door (left wall)
    d.rectangle(S(470, 150, 540, 340), fill=(90, 120, 130, 180), outline=(40, 40, 46, 255), width=6)
    im = Image.alpha_composite(im, down(l))
    finish(im, "images/bg/dorm.png")


def bg_corridor():
    """A long one-point-perspective hallway with doors and a camera."""
    im = vgradient(W, H, (40, 22, 40), (16, 10, 16))
    l, d = canvas(W, H)
    vx, vy = W / 2, 330
    d.polygon(S(0, H, W, H, vx + 90, vy + 60, vx - 90, vy + 60), fill=(44, 26, 34, 255))   # floor
    d.polygon(S(0, 0, W, 0, vx + 90, vy - 70, vx - 90, vy - 70), fill=(28, 16, 26, 255))   # ceiling
    d.polygon(S(0, 0, vx - 90, vy - 70, vx - 90, vy + 60, 0, H), fill=(58, 34, 52, 255))   # left wall
    d.polygon(S(W, 0, vx + 90, vy - 70, vx + 90, vy + 60, W, H), fill=(52, 30, 48, 255))   # right wall
    d.rectangle(S(vx - 90, vy - 70, vx + 90, vy + 60), fill=(14, 10, 14, 255))             # far end
    # doors along the walls
    for k, t in enumerate((0.08, 0.32, 0.52, 0.68)):
        for side in (-1, 1):
            xn = W / 2 + side * (W / 2 - t * (W / 2 - 90))
            xf = W / 2 + side * (W / 2 - (t + 0.1) * (W / 2 - 90))
            top_n, bot_n = vy - 70 - (1 - t) * 260, vy + 60 + (1 - t) * 300
            top_f, bot_f = vy - 70 - (1 - t - 0.1) * 260, vy + 60 + (1 - t - 0.1) * 300
            d.polygon(S(xn, top_n * 0.6 + bot_n * 0.4 - 140 * (1 - t), xf, top_f * 0.6 + bot_f * 0.4 - 140 * (1 - t - 0.1),
                        xf, bot_f - 8, xn, bot_n - 8), fill=(82, 46, 60, 255))
    # pink strip lights on the ceiling
    for t in (0.1, 0.3, 0.5, 0.7, 0.85):
        y = (vy - 70) * (1 - t) * 0.5 + 20 * t
        hw = (W / 2) * (1 - t) * 0.5 + 20
        d.rectangle(S(vx - hw * 0.5, y, vx + hw * 0.5, y + 8 * (1 - t) + 2), fill=PINK + (200,))
    # camera
    d.polygon(S(120, 70, 172, 60, 178, 84, 126, 94), fill=(200, 200, 210, 255))
    d.ellipse(S(166, 68, 182, 84), fill=PINK + (255,))
    im = Image.alpha_composite(im, down(l))
    finish(im, "images/bg/corridor.png", dots=(W / 2, H * 0.45))


def bg_cafeteria():
    """Long tables, a kitchen counter at the back and a menu board."""
    im = vgradient(W, H, (70, 42, 50), (24, 16, 20))
    l, d = canvas(W, H)
    floor(d, 440, (58, 38, 40), (36, 22, 26))
    d.rectangle(S(0, 426, W, 442), fill=(30, 18, 24, 255))
    # kitchen counter + pass-through
    d.rectangle(S(160, 210, 1120, 440), fill=(40, 26, 32, 255))
    d.rectangle(S(200, 240, 1080, 360), fill=(18, 12, 16, 255))
    d.rectangle(S(150, 360, 1130, 390), fill=(190, 186, 178, 255))
    for x in range(240, 1080, 110):     # hanging pans
        d.ellipse(S(x, 258, x + 50, 300), fill=(90, 90, 100, 255))
        d.line(S(x + 25, 240, x + 25, 260), fill=(90, 90, 100, 255), width=4)
    # menu board
    d.rectangle(S(470, 70, 810, 190), fill=(26, 42, 36, 255), outline=(70, 46, 30, 255), width=12)
    for k in range(3):
        d.line(S(500, 104 + k * 30, 500 + 180 + k * 40, 104 + k * 30), fill=(220, 220, 210, 160), width=4)
    # fridge (right)
    d.rectangle(S(1150, 160, 1260, 440), fill=(200, 204, 210, 255), outline=(40, 40, 46, 255), width=6)
    d.line(S(1150, 260, 1260, 260), fill=(40, 40, 46, 255), width=6)
    # long tables
    for y, s in ((480, 0.7), (560, 0.85), (650, 1.0)):
        x0, x1 = W / 2 - 520 * s, W / 2 + 520 * s
        d.polygon(S(x0, y, x1, y, x1 + 20 * s, y + 24 * s, x0 - 20 * s, y + 24 * s), fill=(176, 120, 86, 255))
        d.rectangle(S(x0 - 20 * s, y + 24 * s, x1 + 20 * s, y + 34 * s), fill=(110, 70, 52, 255))
    im = Image.alpha_composite(im, down(l))
    finish(im, "images/bg/cafeteria.png")


def bg_library():
    """Tall shelves on both sides, a reading table, a locked back room."""
    im = vgradient(W, H, (40, 30, 52), (16, 12, 20))
    l, d = canvas(W, H)
    floor(d, 500, (38, 28, 40), (24, 18, 26))
    rng = random.Random(11)
    book_cols = [(160, 40, 70), (60, 80, 120), (200, 170, 90), (80, 120, 90), (120, 60, 120), (220, 210, 200)]
    for x0 in (30, 250, 830, 1050):
        d.rectangle(S(x0, 70, x0 + 200, 500), fill=(60, 36, 34, 255))
        for sy in range(90, 490, 70):
            d.rectangle(S(x0 + 8, sy + 54, x0 + 192, sy + 62), fill=(90, 56, 46, 255))
            bx = x0 + 12
            while bx < x0 + 186:
                bw = rng.randint(8, 18)
                bh = rng.randint(34, 52)
                d.rectangle(S(bx, sy + 54 - bh, bx + bw, sy + 54), fill=rng.choice(book_cols) + (255,))
                bx += bw + 2
    # back-room door with chain
    d.rectangle(S(560, 150, 720, 500), fill=(40, 24, 30, 255), outline=(20, 12, 16, 255), width=8)
    d.line(S(560, 300, 720, 360), fill=(170, 170, 180, 255), width=10)
    d.line(S(560, 360, 720, 300), fill=(170, 170, 180, 255), width=10)
    d.rectangle(S(620, 312, 660, 352), fill=(220, 190, 70, 255))
    # reading table + lamp
    d.polygon(S(420, 540, 860, 540, 900, 580, 380, 580), fill=(150, 100, 70, 255))
    d.rectangle(S(380, 580, 900, 594), fill=(96, 62, 48, 255))
    d.polygon(S(610, 470, 670, 470, 690, 500, 590, 500), fill=(60, 140, 90, 255))
    d.rectangle(S(636, 500, 644, 540), fill=(150, 150, 160, 255))
    im = Image.alpha_composite(im, down(l))
    im = Image.alpha_composite(im, halftone(W, H, (255, 230, 160), 640, 520, 260, step=14, max_r=3, alpha=70))
    finish(im, "images/bg/library.png")


def bg_gym():
    """Wooden court, a basketball hoop, bleachers and a scoreboard."""
    im = vgradient(W, H, (36, 30, 46), (14, 12, 18))
    l, d = canvas(W, H)
    d.polygon(S(0, 430, W, 430, W, H, 0, H), fill=(150, 98, 60, 255))
    for k in range(0, W, 46):
        d.line(S(k, 430, k + (k - W / 2) * 0.9, H), fill=(120, 76, 46, 255), width=2)
    d.ellipse(S(440, 520, 840, 700), outline=(240, 236, 226, 255), width=8)
    d.line(S(640, 430, 640, H), fill=(240, 236, 226, 255), width=8)
    # bleachers (left)
    for k in range(5):
        d.rectangle(S(20, 250 + k * 36, 380 - k * 10, 280 + k * 36), fill=(70 - k * 4, 40, 60, 255))
    # hoop
    d.rectangle(S(820, 110, 1010, 230), fill=(236, 236, 240, 255), outline=(30, 30, 34, 255), width=8)
    d.rectangle(S(880, 160, 950, 210), outline=PINK + (255,), width=8)
    d.ellipse(S(880, 222, 950, 240), outline=(255, 120, 40, 255), width=8)
    d.rectangle(S(905, 230, 925, 430), fill=(60, 60, 68, 255))
    # scoreboard
    d.rectangle(S(470, 40, 690, 120), fill=(14, 14, 16, 255), outline=(90, 90, 100, 255), width=8)
    d.rectangle(S(492, 62, 560, 100), fill=PINK + (255,))
    d.rectangle(S(600, 62, 668, 100), fill=CYAN + (255,))
    # weights rack (right)
    d.rectangle(S(1080, 300, 1250, 440), fill=(50, 50, 58, 255))
    for k in range(4):
        d.ellipse(S(1094 + k * 38, 330, 1126 + k * 38, 362), fill=(30, 30, 34, 255))
    im = Image.alpha_composite(im, down(l))
    finish(im, "images/bg/gym.png", dots=(W / 2, 0))


def bg_garden():
    """An indoor atrium garden under a caged glass dome, with a fountain."""
    im = vgradient(W, H, (34, 60, 70), (14, 20, 22))
    l, d = canvas(W, H)
    # dome bars
    for k in range(-6, 7):
        d.line(S(W / 2, -200, W / 2 + k * 160, 420), fill=(30, 40, 44, 255), width=10)
    for k in range(4):
        y = 60 + k * 90
        d.arc(S(-200, y - 300, W + 200, y + 300), 200, 340, fill=(30, 40, 44, 255), width=8)
    # hedges + flowers
    d.rectangle(S(0, 420, W, H), fill=(26, 46, 34, 255))
    rng = random.Random(4)
    for x in range(-40, W + 40, 70):
        d.ellipse(S(x, 380 + rng.randint(-10, 10), x + 120, 470), fill=(36, 80, 50, 255))
    for _ in range(60):
        x, y = rng.randint(0, W), rng.randint(440, 700)
        d.ellipse(S(x, y, x + 10, y + 10), fill=rng.choice([PINK, (255, 220, 90), (240, 236, 226)]) + (255,))
    # path
    d.polygon(S(560, 420, 720, 420, 900, H, 380, H), fill=(120, 110, 100, 255))
    # fountain
    d.ellipse(S(500, 470, 780, 560), fill=(160, 160, 170, 255))
    d.ellipse(S(520, 478, 760, 544), fill=(60, 120, 140, 255))
    d.rectangle(S(626, 380, 654, 510), fill=(170, 170, 180, 255))
    d.ellipse(S(596, 370, 684, 398), fill=(170, 170, 180, 255))
    # flower bed with the "do not pick" sign (right)
    d.rectangle(S(980, 520, 1180, 560), fill=(90, 60, 40, 255))
    d.rectangle(S(1060, 440, 1068, 520), fill=(120, 90, 60, 255))
    d.rectangle(S(1010, 420, 1120, 460), fill=(240, 232, 220, 255))
    im = Image.alpha_composite(im, down(l))
    finish(im, "images/bg/garden.png", dots=(W / 2, H * 0.2), dot_alpha=40)


def main():
    bg_dorm()
    bg_corridor()
    bg_cafeteria()
    bg_library()
    bg_gym()
    bg_garden()


if __name__ == "__main__":
    main()
