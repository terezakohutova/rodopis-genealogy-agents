"""Cut objects generated on a pure green sheet (#00FF00) out to transparent PNGs.

Usage:
    python rodopis/tools/green_key.py sheet.png out.png            whole sheet, background removed, cropped
    python rodopis/tools/green_key.py sheet.png outdir/ --split     one PNG per object (separate islands)

Why green: an image tool cannot give a real transparent background, and a white one eats
white collars, lace and porcelain. Ask for objects side by side on #00FF00 with gaps
(prompt in rodopis/image-prompt-examples.md, "What they wore"), then key it here.

Needs Pillow and NumPy (pip install pillow numpy). Not part of the standard-library tools.
"""
import os
import sys

import numpy as np
from PIL import Image, ImageFilter


def key(path):
    im = Image.open(path).convert('RGB')
    a = np.asarray(im).astype(np.float32)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    d = g - np.maximum(r, b)                              # how green a pixel is
    alpha = np.clip(255 - (d - 40) * 255 / 60, 0, 255)    # d <= 40 opaque, d >= 100 transparent
    alpha[g < 90] = 255
    al = Image.fromarray(alpha.astype(np.uint8)).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.8))
    alpha = np.asarray(al).astype(np.float32)
    g2 = np.where(d > 0, np.maximum(r, b), g)             # green spill on edges
    return Image.fromarray(np.dstack([r, g2, b, alpha]).clip(0, 255).astype(np.uint8), 'RGBA')


def islands(rgba, min_px=4000):
    """Bounding boxes of separate objects: columns and rows of the alpha mask with no gap."""
    mask = np.asarray(rgba)[..., 3] > 20
    boxes = []
    cols = np.where(mask.any(axis=0))[0]
    if not len(cols):
        return boxes
    starts = [cols[0]] + [c for p, c in zip(cols, cols[1:]) if c - p > 2]
    ends = [p for p, c in zip(cols, cols[1:]) if c - p > 2] + [cols[-1]]
    for x0, x1 in zip(starts, ends):
        rows = np.where(mask[:, x0:x1 + 1].any(axis=1))[0]
        if len(rows) and (x1 - x0) * (rows[-1] - rows[0]) >= min_px:
            boxes.append((int(x0), int(rows[0]), int(x1) + 1, int(rows[-1]) + 1))
    return boxes


def main(argv):
    split = '--split' in argv
    paths = [a for a in argv if a != '--split']
    if len(paths) != 2:
        print(__doc__)
        return 2
    src, dst = paths
    rgba = key(src)
    if split:
        os.makedirs(dst, exist_ok=True)
        base = os.path.splitext(os.path.basename(src))[0]
        for n, box in enumerate(islands(rgba), 1):
            out = os.path.join(dst, '%s-%02d.png' % (base, n))
            rgba.crop(box).save(out)
            print(out)
        return 0
    box = Image.fromarray(((np.asarray(rgba)[..., 3] > 20) * 255).astype(np.uint8)).getbbox()
    (rgba.crop(box) if box else rgba).save(dst)
    print(dst)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
