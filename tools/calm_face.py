#!/usr/bin/env python3
"""
Make a calm version of a blushing drawing: take the blush off the cheeks and
paint out sweat drops, so a character who only has flustered art still has a
face for ordinary lines. The result is a new source image; cut it out with
tools/cutout.py like any other.

    python3 tools/calm_face.py SOURCE.png OUT.png --face L,T,R,B
        [--keep X,Y,RX,RY ...] [--drop X,Y,RX,RY ...]

Maki's calm face, from her flustered art (coordinates are source pixels):

    python3 tools/calm_face.py art/source/maki_blush.png art/source/maki_neutral.png \\
        --face 342,138,470,200 \\
        --keep 376,130,19,12 --keep 441,136,18,12 --keep 406,176,13,5 \\
        --drop 373,167,4,6 --drop 377,221,3,3 --drop 251,545,4,17 \\
        --drop 305,648,4,5 --drop 314,669,4,9
    python3 tools/cutout.py art/source/maki_neutral.png maki neutral

  --face   the box the blush is in (cheeks, nose). Inside it, skin that is
           redder than the rest of the face is brought back to the face's own
           skin colour and lightness. Line art is left alone.
  --keep   an ellipse inside the box to leave exactly as it is: eyes (a red
           iris would lose its colour), lips. Repeatable.
  --drop   an ellipse to paint over from its surroundings: a sweat drop or a
           blush hatch mark. Repeatable.

The redness is measured in Lab colour (a*): the blush is the part of the face
whose a* is above the face's ordinary skin, which is read from the box itself.

Needs Pillow, numpy and opencv-python-headless (pip install opencv-python-headless).
"""
import argparse
import sys

import numpy as np
from PIL import Image

try:
    import cv2
except ImportError:      # pragma: no cover - explained to the user instead
    sys.exit("calm_face.py needs OpenCV: pip install opencv-python-headless")


def parse_nums(text, n):
    vals = tuple(float(v) for v in text.split(","))
    if len(vals) != n:
        raise argparse.ArgumentTypeError("expected {} numbers".format(n))
    return vals


def ellipse_mask(shape, cx, cy, rx, ry, soft=1.5):
    """1 inside the ellipse, 0 outside, with a soft edge `soft` px wide."""
    h, w = shape
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    r = np.sqrt(((xx - cx) / max(rx, 0.5)) ** 2 + ((yy - cy) / max(ry, 0.5)) ** 2)
    edge = soft / max(min(rx, ry), 0.5)
    return np.clip((1.0 + edge - r) / edge, 0.0, 1.0)


def calm(rgb, face, keep=(), drops=(), report=print):
    """rgb: HxWx3 uint8. Returns the calmed copy."""
    lab = cv2.cvtColor(rgb, cv2.COLOR_RGB2LAB).astype(np.float32)
    L, A, B = lab[..., 0], lab[..., 1] - 128.0, lab[..., 2] - 128.0
    h, w = L.shape

    x0, y0, x1, y1 = (int(v) for v in face)
    region = np.zeros((h, w), np.float32)
    region[y0:y1, x0:x1] = 1.0
    ## Feather the box so the change fades out at its edges.
    region = cv2.GaussianBlur(region, (0, 0), 3.0)
    region[y0 + 3:y1 - 3, x0 + 3:x1 - 3] = 1.0
    hold = np.zeros((h, w), np.float32)
    for cx, cy, rx, ry in keep:
        hold = np.maximum(hold, ellipse_mask((h, w), cx, cy, rx, ry))

    ## The face's ordinary skin: light pixels in the box, the less red half.
    inside = (region > 0.99) & (hold < 0.01) & (L > 185)
    if inside.sum() < 50:
        raise SystemExit("--face box has almost no light skin in it; check the coordinates")
    base_a = float(np.percentile(A[inside], 25))
    base_b = float(np.percentile(B[inside], 50))
    base_L = float(np.percentile(L[inside], 70))
    peak_a = float(np.percentile(A[inside], 97))

    ## How much of each pixel is blush: redness above the skin, faded out for
    ## dark pixels (line art, lashes) so they keep their colour.
    span = max(peak_a - base_a - 2.0, 4.0)
    wgt = np.clip((A - base_a - 2.0) / span, 0.0, 1.0)
    wgt *= np.clip((L - 150.0) / 35.0, 0.0, 1.0)
    wgt = cv2.GaussianBlur(wgt, (0, 0), 1.2)
    wgt *= region * (1.0 - hold)

    L2 = L + wgt * np.maximum(base_L - L, 0.0) * 0.9
    A2 = A - wgt * (A - base_a)
    B2 = B - wgt * (B - base_b)
    out = np.dstack([L2, A2 + 128.0, B2 + 128.0])
    out = cv2.cvtColor(np.clip(out, 0, 255).round().astype(np.uint8), cv2.COLOR_LAB2RGB)

    if drops:
        mask = np.zeros((h, w), np.uint8)
        for cx, cy, rx, ry in drops:
            mask |= (ellipse_mask((h, w), cx, cy, rx, ry, soft=0.01) > 0.5).astype(np.uint8)
        out = cv2.inpaint(out, mask * 255, 4, cv2.INPAINT_TELEA)

    report("skin a* {:.1f} (blush up to {:.1f}), skin L {:.0f}; blush pixels {}; drops {}".format(
        base_a, peak_a, base_L, int((wgt > 0.25).sum()), len(drops)))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("source")
    ap.add_argument("out")
    ap.add_argument("--face", required=True, type=lambda t: parse_nums(t, 4))
    ap.add_argument("--keep", action="append", default=[ ], type=lambda t: parse_nums(t, 4))
    ap.add_argument("--drop", action="append", default=[ ], type=lambda t: parse_nums(t, 4))
    args = ap.parse_args(argv)

    rgb = np.asarray(Image.open(args.source).convert("RGB"))
    out = calm(rgb, args.face, args.keep, args.drop)
    Image.fromarray(out, "RGB").save(args.out, optimize=True)
    print("{} -> {}".format(args.source, args.out))


if __name__ == "__main__":
    sys.exit(main())
