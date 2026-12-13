#!/usr/bin/env python3
"""
Cut a character out of a flat background and save it ready for the game.

    python3 tools/cutout.py SOURCE.png TAG EXPRESSION
    python3 tools/cutout.py SOURCE.png TAG bg          (room figure, "bg character")
    python3 tools/cutout.py SOURCE.png TAG bg2         (a second room pose)

Examples
    python3 tools/cutout.py ~/Downloads/Kaede_idle.png kaede neutral
    python3 tools/cutout.py ~/Downloads/Embarrassed_kaede1.png kaede blush
    python3 tools/cutout.py ~/Downloads/Background_kaede_1.png kaede bg

Writes   game/images/characters/<tag>/<tag>_<expression>.png
and copies the untouched source to art/source/<tag>_<expression>.png so the
cut can be redone later (e.g. after changing the framing below).

Art it expects: one full-body character on a plain, flat background (any
colour), like the 768x1280 sprites from the art pass. Everything is scaled by
the figure's height, so every expression of a character lines up, and the
canvas is centred on the head, so switching expressions never makes the
sprite jump sideways.

  * Talk sprites (EXPRESSION = neutral, happy, blush, ...) are framed like a
    Danganronpa-style talk sprite: head near the top of the screen, cut just
    below the knees (the textbox covers the rest).
  * Room figures (EXPRESSION = bg, bg2, ...) keep the whole body, feet at the
    bottom edge. The game scales them by how far back in the room they stand.

How the cut works: the background colour is read from the image border.
Background-coloured pixels connected to the border are removed, then
background-coloured gaps that are fully enclosed by line art (between an arm
and the body, between the legs) are removed too. Edge pixels are un-mixed from
the background colour so there's no coloured fringe around the outline. On a
light background, the soft pixels just outside the outline are re-mixed
against the outline itself, so pale hair or clothes don't leave a white rim
that shows up in dark rooms.

Options
    --preview FILE    also save a before/after check image
    --tolerance N     how far (0-255) a colour may be from the background and
                      still count as background. Default: worked out from the
                      background's own noise (usually 10-14).
    --no-holes        don't remove enclosed gaps
    --height N        override the figure height in pixels after scaling
    --crop L,T,R,B    use only this box of the source (pixels). For a grey
                      strip or frame along an edge, e.g. --crop 0,0,347,896
    --blank L,T,R,B   paint a box with the background colour before cutting
                      (a shadow in a corner, a watermark). Can be repeated.
    --clear-floor     remove a floor shadow or reflection under the feet:
                      in the bottom part of the figure, everything below each
                      column's lowest line-art pixel counts as background
    --no-defringe     keep the soft pixels outside the outline as they are
    --feather N       fade the figure out over N source pixels wherever it
                      runs off the left, top or right edge of the source (a
                      braid cut off by the frame), instead of a hard straight
                      line

Needs Pillow and numpy (pip install pillow numpy).
"""
import argparse
import os
import shutil
import sys

import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHAR_DIR = os.path.join(ROOT, "game", "images", "characters")
SRC_DIR = os.path.join(ROOT, "art", "source")

## Framing. Talk sprites: the figure is scaled to TALK_FIGURE_H pixels from the
## top of the hair to the soles, then the top TALK_H pixels (with TALK_TOP_PAD
## of air above the hair) are kept, on a TALK_W-wide canvas centred on the head.
## sprites.rpy shows sprites bottom-anchored 40px below the screen edge, so a
## 760px sprite puts the top of the hair ~20px from the top of the screen.
TALK_FIGURE_H = 1000
TALK_H = 760
TALK_W = 600
TALK_TOP_PAD = 20

## Room figures: whole body, scaled to BG_FIGURE_H tall (big enough for the
## closest spot in a room), on a canvas centred on the head.
BG_FIGURE_H = 640
BG_SIDE_PAD = 12


## Small numpy image helpers (no scipy needed) -----------------------------------

def shift(a, dy, dx, fill=False):
    """a shifted by (dy, dx), edges filled with `fill`."""
    out = np.full_like(a, fill)
    h, w = a.shape[:2]
    ys, yd = (slice(0, h - dy), slice(dy, h)) if dy >= 0 else (slice(-dy, h), slice(0, h + dy))
    xs, xd = (slice(0, w - dx), slice(dx, w)) if dx >= 0 else (slice(-dx, w), slice(0, w + dx))
    out[yd, xd] = a[ys, xs]
    return out


LUMA = np.array([0.299, 0.587, 0.114])


def dilate4(mask):
    """Grow a mask by one pixel, 4-connected (can't slip through a diagonal line)."""
    out = mask.copy()
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        out |= shift(mask, dy, dx)
    return out


def dilate(mask, r=1):
    out = mask.copy()
    for _ in range(r):
        grown = out.copy()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)):
            grown |= shift(out, dy, dx)
        out = grown
    return out


def box_mean(img, mask, r):
    """Mean of img over the masked pixels in a (2r+1)^2 window (integral images)."""
    m = mask.astype(np.float64)
    if img.ndim == 3:
        vals = img * m[..., None]
    else:
        vals = img * m

    def integral(a):
        s = a.cumsum(0).cumsum(1)
        pad = [(1, 0), (1, 0)] + ([(0, 0)] if a.ndim == 3 else [])
        return np.pad(s, pad)

    def window_sum(s):
        h, w = mask.shape
        y0 = np.clip(np.arange(h) - r, 0, h)
        y1 = np.clip(np.arange(h) + r + 1, 0, h)
        x0 = np.clip(np.arange(w) - r, 0, w)
        x1 = np.clip(np.arange(w) + r + 1, 0, w)
        return (s[y1][:, x1] - s[y0][:, x1] - s[y1][:, x0] + s[y0][:, x0])

    total = window_sum(integral(vals))
    count = window_sum(integral(m))
    with np.errstate(invalid="ignore", divide="ignore"):
        if img.ndim == 3:
            return total / count[..., None], count
        return total / count, count


def components(mask):
    """Label 4-connected components of a boolean mask. Returns (labels, n).
    Works on runs of pixels with union-find, so it's quick in pure Python."""
    h, w = mask.shape
    parent = [0]

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    runs_prev = [ ]
    row_runs = [ ]
    for y in range(h):
        row = mask[y]
        d = np.diff(np.concatenate(([0], row.view(np.int8), [0])))
        starts = np.where(d == 1)[0]
        ends = np.where(d == -1)[0]
        runs = [ ]
        j = 0
        for s, e in zip(starts, ends):
            lab = len(parent)
            parent.append(lab)
            ## Overlapping runs in the row above (4-connectivity).
            while j < len(runs_prev) and runs_prev[j][1] <= s:
                j += 1
            k = j
            while k < len(runs_prev) and runs_prev[k][0] < e:
                a, b = find(lab), find(runs_prev[k][2])
                if a != b:
                    parent[max(a, b)] = min(a, b)
                k += 1
            runs.append((s, e, lab))
        row_runs.append(runs)
        runs_prev = runs

    labels = np.zeros((h, w), np.int32)
    remap = { }
    for y, runs in enumerate(row_runs):
        for s, e, lab in runs:
            root = find(lab)
            if root not in remap:
                remap[root] = len(remap) + 1
            labels[y, s:e] = remap[root]
    return labels, len(remap)


## The cut ----------------------------------------------------------------------

def cut(rgb, tolerance=None, holes=True, report=print, defringe_edges=True):
    """Returns (alpha 0..1, decontaminated rgb, info)."""
    h, w, _ = rgb.shape
    border = np.concatenate([rgb[0], rgb[-1], rgb[:, 0], rgb[:, -1]])
    bg_color = np.median(border, 0)
    dist_border = np.sqrt(((border - bg_color) ** 2).sum(1))
    quiet = border[dist_border < 30]
    noise = float(np.sqrt(((quiet - quiet.mean(0)) ** 2).sum(1)).std()) if len(quiet) else 2.0
    if tolerance is None:
        tolerance = float(np.clip(8.0 + 6.0 * noise, 10.0, 24.0))

    dist = np.sqrt(((rgb - bg_color) ** 2).sum(2))
    cand = dist < tolerance
    labels, n = components(cand)

    on_border = np.unique(np.concatenate([labels[0], labels[-1], labels[:, 0], labels[:, -1]]))
    on_border = on_border[on_border > 0]
    bg = np.isin(labels, on_border)

    removed_holes = 0
    if holes:
        luma = rgb @ np.array([0.299, 0.587, 0.114])
        dark = (luma < 120) | (dist > 90)
        sizes = np.bincount(labels.ravel(), minlength=n + 1)
        for lab in range(1, n + 1):
            if lab in on_border or sizes[lab] < 12:
                continue
            comp = labels == lab
            ys, xs = np.nonzero(comp)
            y0, y1, x0, x1 = max(ys.min() - 3, 0), ys.max() + 4, max(xs.min() - 3, 0), xs.max() + 4
            c = comp[y0:y1, x0:x1]
            ring = dilate(c, 2) & ~c
            ## A real gap is outlined by line art all the way round; a patch of
            ## background-coloured shading inside the figure isn't.
            if dark[y0:y1, x0:x1][ring].mean() >= 0.55 and dist[comp].mean() < tolerance * 0.7:
                bg |= comp
                removed_holes += 1

    fg = ~bg

    ## Local background colour (handles gentle gradients and vignettes).
    local_bg, cnt = box_mean(rgb, bg, 6)
    local_bg[cnt == 0] = bg_color

    ## Edge band: foreground pixels within 2px of the background. Estimate the
    ## pure foreground colour there from the solid pixels just inside it.
    band = fg & dilate(bg, 2)
    core = fg & ~band
    fcol = np.where(core[..., None], rgb, 0.0)
    known = core.copy()
    for _ in range(4):
        m, c = box_mean(np.where(known[..., None], fcol, 0.0), known, 1)
        new = band & ~known & (c > 0)
        fcol[new] = m[new]
        known |= new
    fcol[band & ~known] = rgb[band & ~known]

    alpha = fg.astype(np.float64)
    B = local_bg[band]
    P = rgb[band]
    F = fcol[band]
    fb = F - B
    denom = (fb ** 2).sum(1)
    a = np.where(denom > 25 ** 2, ((P - B) * fb).sum(1) / np.maximum(denom, 1e-6), 1.0)
    a = np.clip(a, 0.0, 1.0)
    ## Pixels that are clearly not background stay solid.
    a = np.where(np.sqrt(((P - B) ** 2).sum(1)) > 0.92 * np.sqrt(denom), 1.0, a)
    alpha[band] = a

    out = rgb.copy()
    with np.errstate(invalid="ignore", divide="ignore"):
        un = B + (P - B) / np.maximum(a, 1e-3)[:, None]
    un = np.clip(un, 0, 255)
    col = np.where((a > 0.2)[:, None], un, F)
    col = np.where((a >= 0.98)[:, None], P, col)
    out[band] = col

    rim = defringe(rgb, fg, bg, local_bg, alpha, out, bg_color) if defringe_edges else 0
    out[bg] = 0

    info = dict(bg=bg_color.round(1).tolist(), noise=round(noise, 2), tolerance=round(tolerance, 1),
                holes=removed_holes, rim=rim)
    return alpha, out, info


def defringe(rgb, fg, bg, local_bg, alpha, out, bg_color, steps=2, ink_luma=135):
    """The soft pixels between the background and the outline are a blend of
    the two. Un-mixing them against the figure's inside colour fails when that
    colour is about as pale as the background (white-ish hair on white): they
    stay solid and show as a light rim on a dark room. Here every pixel the
    background can reach without crossing the outline (4-connected, at most
    `steps` pixels deep) is re-mixed against the nearest outline colour. That
    includes fine flyaway hairs, which are only a pixel wide: with no outline
    close by they take the outline colour from further off, or the figure's
    usual outline colour.
    Only for light backgrounds; changes alpha and out in place. Returns the
    number of pixels changed."""
    if float(bg_color @ LUMA) < 150:
        return 0
    ink = fg & ((rgb @ LUMA) < ink_luma)
    if not ink.any():
        return 0
    outside = bg.copy()
    for _ in range(steps):
        outside |= dilate4(outside) & fg & ~ink
    rim = outside & fg
    if not rim.any():
        return 0
    near, cnt = box_mean(rgb, ink, 2)
    far, cnt_far = box_mean(rgb, ink, 6)
    ink_col = np.where((cnt > 0)[..., None], near,
                       np.where((cnt_far > 0)[..., None], far, np.median(rgb[ink], 0)))
    P, B, F = rgb[rim], local_bg[rim], ink_col[rim]
    fb = F - B
    denom = (fb ** 2).sum(1)
    a = np.clip(((P - B) * fb).sum(1) / np.maximum(denom, 1e-6), 0.0, 1.0)
    ok = denom > 40 ** 2
    idx = np.nonzero(rim)
    keep = alpha[idx]
    alpha[idx] = np.where(ok, np.minimum(keep, a), keep)
    out[idx] = np.where(ok[:, None], F, out[idx])
    return int(ok.sum())


def head_center_x(alpha, top, bottom):
    """x of the head's centre: middle of the opaque pixels a little below the
    top of the hair (past any ahoge), ignoring stray strands."""
    hgt = bottom - top
    y0, y1 = top + int(hgt * 0.07), top + int(hgt * 0.15)
    cols = (alpha[y0:y1] > 0.5).sum(0)
    xs = np.nonzero(cols > 0.25 * cols.max())[0]
    return int((xs.min() + xs.max()) / 2)


def frame(alpha, rgb, kind, height=None):
    ys, xs = np.nonzero(alpha > 0.03)
    top, bottom = ys.min(), ys.max() + 1
    hx = head_center_x(alpha, top, bottom)
    rgba = np.dstack([rgb, alpha * 255]).astype(np.uint8)
    im = Image.fromarray(rgba, "RGBA")

    fig_h = bottom - top
    target = height or (TALK_FIGURE_H if kind == "talk" else BG_FIGURE_H)
    scale = target / fig_h

    if kind == "talk":
        ## Canvas in source pixels, centred on the head.
        cw = TALK_W / scale
        ch = TALK_H / scale
        left = hx - cw / 2
        up = top - TALK_TOP_PAD / scale
        box = (int(round(left)), int(round(up)), int(round(left + cw)), int(round(up + ch)))
        size = (TALK_W, TALK_H)
    else:
        half = max(hx - xs.min(), xs.max() + 1 - hx) + BG_SIDE_PAD / scale
        box = (int(round(hx - half)), int(top), int(round(hx + half)), int(bottom))
        size = (max(2, int(round(2 * half * scale))), target)

    ## crop() pads with transparency outside the source.
    crop = im.crop(box)
    ## Premultiply before resizing so transparent pixels can't bleed colour.
    arr = np.asarray(crop).astype(np.float64)
    arr[..., :3] *= arr[..., 3:] / 255.0
    pm = Image.fromarray(arr.round().astype(np.uint8), "RGBA").resize(size, Image.LANCZOS)
    p = np.asarray(pm).astype(np.float64)
    a = p[..., 3:]
    with np.errstate(invalid="ignore", divide="ignore"):
        p[..., :3] = np.where(a > 0, p[..., :3] * 255.0 / a, 0)
    return Image.fromarray(np.clip(p, 0, 255).round().astype(np.uint8), "RGBA")


def preview(src, out, path):
    """Source | cut on a checkerboard | cut on ink | cut on white."""
    h = 640
    s = src.convert("RGBA").resize((int(src.width * h / src.height), h))
    o = out.resize((int(out.width * h / out.height), h), Image.LANCZOS)
    tiles = [s]
    ck = Image.new("RGBA", o.size, (200, 200, 200, 255))
    px = ck.load()
    for y in range(o.height):
        for x in range(o.width):
            if (x // 16 + y // 16) % 2:
                px[x, y] = (150, 150, 150, 255)
    for bgc in (ck, Image.new("RGBA", o.size, (14, 11, 18, 255)), Image.new("RGBA", o.size, (255, 255, 255, 255))):
        t = bgc.copy()
        t.alpha_composite(o)
        tiles.append(t)
    sheet = Image.new("RGBA", (sum(t.width for t in tiles) + 10 * (len(tiles) - 1), h), (255, 0, 255, 255))
    x = 0
    for t in tiles:
        sheet.paste(t, (x, 0))
        x += t.width + 10
    sheet.convert("RGB").save(path)


def parse_box(text):
    box = tuple(int(v) for v in text.split(","))
    if len(box) != 4:
        raise argparse.ArgumentTypeError("a box is L,T,R,B")
    return box


def feather_edges(alpha, n):
    """Fade alpha to 0 over n pixels towards the left, top and right edges,
    on the edges the figure actually touches (the bottom is left alone: feet,
    or the knee cut of a talk sprite)."""
    h, w = alpha.shape
    ramp = np.clip(np.arange(max(h, w)) / float(n), 0.0, 1.0)
    out = alpha.copy()
    if (alpha[:, 0] > 0.03).any():
        out *= ramp[:w][None, :]
    if (alpha[:, -1] > 0.03).any():
        out *= ramp[:w][::-1][None, :]
    if (alpha[0] > 0.03).any():
        out *= ramp[:h][:, None]
    return out


def clear_floor(rgb, bg_color, start=0.88, dark=70):
    """Everything below the lowest line-art pixel of each column, in the
    bottom (1 - start) of the image, becomes background. Line art closes the
    bottom of every shoe, so what's under it is shadow or reflection."""
    h = rgb.shape[0]
    y0 = int(h * start)
    luma = rgb[y0:] @ np.array([0.299, 0.587, 0.114])
    out = rgb.copy()
    for x in range(rgb.shape[1]):
        ys = np.nonzero(luma[:, x] < dark)[0]
        top = y0 + (ys.max() + 3 if len(ys) else 0)
        out[top:, x] = bg_color
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("source")
    ap.add_argument("tag")
    ap.add_argument("expression")
    ap.add_argument("--preview")
    ap.add_argument("--tolerance", type=float)
    ap.add_argument("--no-holes", action="store_true")
    ap.add_argument("--height", type=int)
    ap.add_argument("--crop", type=parse_box)
    ap.add_argument("--blank", type=parse_box, action="append", default=[ ])
    ap.add_argument("--clear-floor", action="store_true")
    ap.add_argument("--no-defringe", action="store_true")
    ap.add_argument("--feather", type=int)
    ap.add_argument("--no-copy", action="store_true", help="don't copy the source into art/source/")
    args = ap.parse_args(argv)

    tag = args.tag.lower()
    expr = args.expression.lower()
    kind = "bg" if expr.startswith("bg") else "talk"

    src = Image.open(args.source)
    if args.crop:
        src = src.crop(args.crop)
    rgb = np.asarray(src.convert("RGB")).astype(np.float64)
    if args.blank or args.clear_floor:
        border = np.concatenate([rgb[0], rgb[-1], rgb[:, 0], rgb[:, -1]])
        bg_color = np.median(border, 0)
        for l, t, r, b in args.blank:
            rgb[t:b, l:r] = bg_color
        if args.clear_floor:
            rgb = clear_floor(rgb, bg_color)
        src = Image.fromarray(rgb.round().astype(np.uint8), "RGB")
    alpha, clean, info = cut(rgb, args.tolerance, not args.no_holes, defringe_edges=not args.no_defringe)
    if args.feather:
        alpha = feather_edges(alpha, args.feather)
    out = frame(alpha, clean, kind, args.height)

    dest_dir = os.path.join(CHAR_DIR, tag)
    os.makedirs(dest_dir, exist_ok=True)
    dest = os.path.join(dest_dir, "{}_{}.png".format(tag, expr))
    out.save(dest, optimize=True)

    if not args.no_copy:
        os.makedirs(SRC_DIR, exist_ok=True)
        keep = os.path.join(SRC_DIR, "{}_{}{}".format(tag, expr, os.path.splitext(args.source)[1].lower() or ".png"))
        if os.path.abspath(keep) != os.path.abspath(args.source):
            shutil.copyfile(args.source, keep)
        ## Remember the options, so the cut can be redone from art/source/.
        opts = [ ]
        if args.crop:
            opts.append("--crop " + ",".join(map(str, args.crop)))
        for box in args.blank:
            opts.append("--blank " + ",".join(map(str, box)))
        if args.clear_floor:
            opts.append("--clear-floor")
        if args.tolerance is not None:
            opts.append("--tolerance {:g}".format(args.tolerance))
        if args.no_holes:
            opts.append("--no-holes")
        if args.no_defringe:
            opts.append("--no-defringe")
        if args.feather:
            opts.append("--feather {}".format(args.feather))
        if args.height:
            opts.append("--height {}".format(args.height))
        log = os.path.join(SRC_DIR, "cuts.txt")
        lines = [ ]
        if os.path.exists(log):
            with open(log) as f:
                lines = [l for l in f.read().splitlines() if l and not l.startswith("python3 tools/cutout.py art/source/{} ".format(os.path.basename(keep)))]
        lines.append(" ".join(["python3 tools/cutout.py", os.path.relpath(keep, ROOT), tag, expr] + opts))
        with open(log, "w") as f:
            f.write("\n".join(sorted(lines)) + "\n")

    if args.preview:
        preview(src, out, args.preview)

    print("{} -> {}  {}x{}  background {}  noise {}  tolerance {}  gaps removed {}  rim pixels {}".format(
        os.path.basename(args.source), os.path.relpath(dest, ROOT), out.width, out.height,
        info["bg"], info["noise"], info["tolerance"], info["holes"], info["rim"]))


if __name__ == "__main__":
    sys.exit(main())
