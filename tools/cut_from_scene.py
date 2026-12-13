#!/usr/bin/env python3
"""
Cut a character out of a painted scene (not a flat background), so the game
can treat them as a person in the room: outline them on hover, dim them while
you talk to someone else, take them out of the picture when they get up.

    python3 tools/cut_from_scene.py SCENE.png TAG POSE --roi L,T,R,B [hints] [framing]

Used for Kaede at the piano in the auditorium:

    python3 tools/cut_from_scene.py art/source/bg/piano_room_kaede.png kaede piano \\
        --canvas 0,4,1920,1084 --size 1280x720 --roi 430,290,650,575 \\
        --bg 430,418,502,431 --bg 430,431,542,443 --bg 430,290,485,418 \\
        --bg 570,495,642,575 --bg 570,481,645,552 --bg 542,485,570,552 --bg 617,320,650,495 \\
        --fg 580,335,6 --fg 602,352,5 --fg 560,350,4 --fg 570,390,8 --fg 595,400,6 \\
        --fg 542,418,4 --fg 580,450,6 --fg 615,460,5 --fg 530,495,5 --fg 518,512,4 \\
        --fg 500,538,5 --fg 525,545,4

Writes game/images/characters/<tag>/<tag>_<pose>.png (just the person, cropped)
and prints where it goes: the bottom-centre point, in game pixels, to put in
the room's "seated" entry in tools/make_bgs.py. The command is also recorded in
art/source/cuts.txt.

All coordinates are pixels of the source scene.
    --roi L,T,R,B      the box around the person (a little margin is fine)
    --bg L,T,R,B       a box that is certainly NOT the person (repeatable)
    --fg X,Y,R         a dot that certainly IS the person (repeatable)
    --canvas L,T,R,B   the part of the scene the game background was made from
    --size WxH         the size that part was scaled to (the game's 1280x720)

How it works: OpenCV's GrabCut separates the person from the scene inside the
box, steered by the hint boxes and dots. Then the curtain-red that shows
between strands of hair is trimmed off the edge, the outline is softened by a
pixel, and the cut is scaled exactly like the background, so it sits on top of
the painted person pixel for pixel.

Needs OpenCV, Pillow and numpy:  pip install opencv-python-headless pillow numpy
"""
import argparse
import os
import sys

import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHAR_DIR = os.path.join(ROOT, "game", "images", "characters")
SRC_DIR = os.path.join(ROOT, "art", "source")


def box(text):
    v = tuple(int(x) for x in text.split(","))
    if len(v) != 4:
        raise argparse.ArgumentTypeError("a box is L,T,R,B")
    return v


def dot(text):
    v = tuple(int(x) for x in text.split(","))
    if len(v) != 3:
        raise argparse.ArgumentTypeError("a dot is X,Y,R")
    return v


def size(text):
    w, h = text.lower().split("x")
    return int(w), int(h)


def grab(rgb, roi, bgs, fgs):
    import cv2
    x0, y0, x1, y1 = roi
    crop = np.ascontiguousarray(rgb[y0:y1, x0:x1])
    H, W = crop.shape[:2]
    bgr = cv2.cvtColor(crop, cv2.COLOR_RGB2BGR)
    mask = np.full((H, W), cv2.GC_PR_FGD, np.uint8)
    edge = 6
    mask[:edge, :] = mask[-edge:, :] = cv2.GC_BGD
    mask[:, :edge] = mask[:, -edge:] = cv2.GC_BGD
    for l, t, r, b in bgs:
        mask[max(t - y0, 0):max(b - y0, 0), max(l - x0, 0):max(r - x0, 0)] = cv2.GC_BGD
    for x, y, rad in fgs:
        cv2.circle(mask, (x - x0, y - y0), rad, cv2.GC_FGD, -1)
    bgd = np.zeros((1, 65), np.float64)
    fgd = np.zeros((1, 65), np.float64)
    cv2.grabCut(bgr, mask, None, bgd, fgd, 10, cv2.GC_INIT_WITH_MASK)
    fg = ((mask == cv2.GC_FGD) | (mask == cv2.GC_PR_FGD)).astype(np.uint8)

    def biggest(m):
        n, lab, stats, _ = cv2.connectedComponentsWithStats(m, 8)
        if n <= 1:
            return m
        return (lab == 1 + np.argmax(stats[1:, cv2.CC_STAT_AREA])).astype(np.uint8)

    fg = biggest(fg)
    ## Fill pinholes.
    n, lab, stats, _ = cv2.connectedComponentsWithStats(1 - fg, 4)
    for i in range(1, n):
        x, y, w, h = stats[i, :4]
        if stats[i, cv2.CC_STAT_AREA] < 60 and x > 0 and y > 0 and x + w < W and y + h < H:
            fg[lab == i] = 1
    ## Strong red (stage curtains) along the edge is background showing through.
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV).astype(int)
    hue, sat, val = hsv[..., 0] * 2, hsv[..., 1] / 255.0, hsv[..., 2] / 255.0
    red = ((hue >= 335) | (hue <= 12)) & (sat > 0.5) & (val < 0.9)
    band = cv2.dilate(1 - fg, np.ones((9, 9), np.uint8)) > 0
    fg[red & band] = 0
    fg = biggest(fg)
    fg = cv2.morphologyEx(fg, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
    alpha = cv2.GaussianBlur(fg.astype(np.float32), (3, 3), 0.8)
    full = np.zeros(rgb.shape[:2], np.float32)
    full[y0:y1, x0:x1] = alpha
    return full


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("source")
    ap.add_argument("tag")
    ap.add_argument("pose")
    ap.add_argument("--roi", type=box, required=True)
    ap.add_argument("--bg", type=box, action="append", default=[ ])
    ap.add_argument("--fg", type=dot, action="append", default=[ ])
    ap.add_argument("--canvas", type=box)
    ap.add_argument("--size", type=size, default=(1280, 720))
    args = ap.parse_args(argv)

    src = Image.open(args.source).convert("RGB")
    rgb = np.asarray(src)
    alpha = grab(rgb, args.roi, args.bg, args.fg)

    ## Same crop and scale as the background, premultiplied so no colour
    ## bleeds in from the cut-away pixels.
    canvas = args.canvas or (0, 0, src.width, src.height)
    rgba = np.dstack([rgb.astype(np.float64) * alpha[..., None], alpha * 255.0])
    im = Image.fromarray(np.clip(rgba, 0, 255).round().astype(np.uint8), "RGBA").crop(canvas)
    im = im.resize(args.size, Image.LANCZOS)
    p = np.asarray(im).astype(np.float64)
    a = p[..., 3:]
    with np.errstate(invalid="ignore", divide="ignore"):
        p[..., :3] = np.where(a > 0, p[..., :3] * 255.0 / a, 0)
    out = Image.fromarray(np.clip(p, 0, 255).round().astype(np.uint8), "RGBA")
    l, t, r, b = out.getbbox()
    if (r - l) % 2:
        r += 1          ## even width, so the bottom-centre point is a whole pixel
    out = out.crop((l, t, r, b))

    dest_dir = os.path.join(CHAR_DIR, args.tag)
    os.makedirs(dest_dir, exist_ok=True)
    dest = os.path.join(dest_dir, "{}_{}.png".format(args.tag, args.pose))
    out.save(dest, optimize=True)

    ## The command, so the cut can be redone.
    rel = os.path.relpath(os.path.abspath(args.source), ROOT)
    opts = ["--roi " + ",".join(map(str, args.roi))]
    if args.canvas:
        opts.append("--canvas " + ",".join(map(str, args.canvas)))
    opts.append("--size {}x{}".format(*args.size))
    opts += ["--bg " + ",".join(map(str, v)) for v in args.bg]
    opts += ["--fg " + ",".join(map(str, v)) for v in args.fg]
    line = " ".join(["python3 tools/cut_from_scene.py", rel, args.tag, args.pose] + opts)
    log = os.path.join(SRC_DIR, "cuts.txt")
    lines = [ ]
    if os.path.exists(log):
        with open(log) as f:
            lines = [x for x in f.read().splitlines()
                     if x and not x.startswith("python3 tools/cut_from_scene.py {} {} {} ".format(rel, args.tag, args.pose))]
    lines.append(line)
    with open(log, "w") as f:
        f.write("\n".join(sorted(lines)) + "\n")

    print("{} -> {}  {}x{}  pos (bottom centre) [{}, {}]".format(
        os.path.basename(args.source), os.path.relpath(dest, ROOT), out.width, out.height,
        (l + r) // 2, b))
    print("  (top-left [{}, {}])".format(l, t))


if __name__ == "__main__":
    sys.exit(main())
