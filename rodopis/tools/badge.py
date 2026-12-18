"""Uniform portrait badge: a round picture with a coloured ring on a plain background.

Turns a portrait, a reconstruction from an image tool or a silhouette into the same badge
every time: square crop, circle mask, ring of fixed colour and thickness reaching almost to
the edge, background colour in the corners, optional small signature along the bottom of the
ring. Standard library and Pillow only.

The workflow around it is in rodopis/portraits.md.

Examples:
    python rodopis/tools/badge.py work/raw.png portrait/josef-novak-1871-badge.jpg
    python rodopis/tools/badge.py raw.png out.webp --rering --signature "J. N. 2026"
    python rodopis/tools/badge.py --check portrait/josef-novak-1871-badge.jpg

--rering is for images that already carry a ring (the output of an image tool asked to copy
a reference badge): the old ring is detected by its colour and only what lies inside it is
kept, so a ring drawn too small, too thin or in a drifted colour is replaced by the standard
one. --check measures an existing badge (ring position, thickness, colour, colourfulness of
the centre) and prints a verdict, so the ring is checked by a script and not by eye.
"""
import argparse
import colorsys
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

DEFAULTS = {
    'size': 800,
    'ring': '#E8792B',        # change to your own palette (rodopis.config.md: ring_colour)
    'background': '#F3EEE6',  # warm paper tone; never pure white
    'ring_outer': 0.974,      # outer edge of the ring as a share of half the side
    'ring_width': 0.0275,     # ring thickness as a share of the side
}
SUPERSAMPLE = 4
MEASURE = 400                 # side of the working copy used for measuring


def hex_rgb(value):
    v = value.strip().lstrip('#')
    if len(v) != 6:
        raise argparse.ArgumentTypeError('colour must be #RRGGBB, got %r' % value)
    return tuple(int(v[i:i + 2], 16) for i in (0, 2, 4))


def ranged(kind, lo, hi, label):
    """argparse type: a number of the given kind within [lo, hi]."""
    def parse(value):
        try:
            v = kind(value)
        except ValueError:
            raise argparse.ArgumentTypeError('%s must be a number, got %r' % (label, value))
        if not lo <= v <= hi:
            raise argparse.ArgumentTypeError('%s must be between %s and %s, got %s' % (label, lo, hi, value))
        return v
    return parse


def centre(value):
    try:
        x, y = (float(v) for v in value.split(','))
    except ValueError:
        raise argparse.ArgumentTypeError('centre must be two shares x,y such as 0.5,0.42, got %r' % value)
    if not (0 <= x <= 1 and 0 <= y <= 1):
        raise argparse.ArgumentTypeError('centre shares must be between 0 and 1, got %r' % value)
    return x, y


def open_image(path):
    """Open an image or stop with a one-line error and exit code 2."""
    try:
        im = Image.open(path)
        im.load()
        return im
    except (OSError, ValueError, Image.DecompressionBombError) as e:
        print('error: cannot read %s as an image (%s)' % (path, e.__class__.__name__), file=sys.stderr)
        raise SystemExit(2)


def square(im, cx=0.5, cy=0.42):
    """Largest square around the point (cx, cy) given as shares of width and height."""
    w, h = im.size
    k = min(w, h)
    left = min(max(int(cx * w - k / 2), 0), w - k)
    top = min(max(int(cy * h - k / 2), 0), h - k)
    return im.crop((left, top, left + k, top + k))


def flatten(im, background):
    """RGB on the background colour (transparent silhouettes and cutouts included)."""
    if im.mode in ('RGBA', 'LA') or (im.mode == 'P' and 'transparency' in im.info):
        im = im.convert('RGBA')
        base = Image.new('RGBA', im.size, background + (255,))
        base.alpha_composite(im)
        return base.convert('RGB')
    return im.convert('RGB')


def ring_profile(im, ring_rgb, tolerance):
    """Share of ring-coloured pixels at every whole radius of a MEASURE x MEASURE copy."""
    a = square(im, 0.5, 0.5).convert('RGB').resize((MEASURE, MEASURE), Image.LANCZOS)
    px = a.load()
    c = (MEASURE - 1) / 2
    half = MEASURE // 2
    hits = [0] * half
    total = [0] * half
    tr, tg, tb = ring_rgb
    tol2 = tolerance * tolerance
    for y in range(MEASURE):
        dy = y - c
        for x in range(MEASURE):
            r = int(math.hypot(x - c, dy))
            if r >= half:
                continue
            total[r] += 1
            p = px[x, y]
            if (p[0] - tr) ** 2 + (p[1] - tg) ** 2 + (p[2] - tb) ** 2 <= tol2:
                hits[r] += 1
    return [hits[i] / total[i] if total[i] else 0.0 for i in range(half)], a


def find_ring(profile, threshold=0.5):
    """Outermost continuous band of radii where most pixels have the ring colour."""
    band = [i for i, share in enumerate(profile) if share > threshold]
    if not band:
        return None
    r_out = max(band)
    r_in = r_out
    while r_in - 1 >= 0 and profile[r_in - 1] > threshold:
        r_in -= 1
    return r_in, r_out


def colourfulness(a, radius):
    """Mean saturation (0-255) and hue spread (degrees) of the centre disc."""
    px = a.load()
    c = (MEASURE - 1) / 2
    sats, hues = [], []
    for y in range(0, MEASURE, 2):
        for x in range(0, MEASURE, 2):
            if math.hypot(x - c, y - c) > radius:
                continue
            r, g, b = (v / 255 for v in px[x, y][:3])
            h, s, v = colorsys.rgb_to_hsv(r, g, b)
            sats.append(s * 255)
            if s > 0.15 and v > 0.15:
                hues.append(h * 360)
    if not sats:
        return 0.0, 0.0
    sat = sum(sats) / len(sats)
    if len(hues) < 2:
        return sat, 0.0
    mean = sum(hues) / len(hues)
    spread = math.sqrt(sum((h - mean) ** 2 for h in hues) / len(hues))
    return sat, spread


def inside_old_ring(im, ring_rgb, tolerance):
    """Crop to the disc inside an existing ring; returns (image, info) or (None, info)."""
    sq = square(im, 0.5, 0.5)
    profile, _ = ring_profile(sq, ring_rgb, tolerance)
    ring = find_ring(profile)
    if not ring:
        return None, 'no ring of that colour found'
    r_in, r_out = ring
    scale = sq.size[0] / MEASURE
    k = sq.size[0] / 2
    inner = (r_in - 1) * scale
    box = (int(k - inner), int(k - inner), int(math.ceil(k + inner)), int(math.ceil(k + inner)))
    return sq.crop(box), 'old ring at radius %d to %d of %d (%.0f%% of the edge)' % (
        r_in, r_out, MEASURE // 2, 100 * (r_out + 1) / (MEASURE / 2))


def load_font(path, size):
    candidates = [path] if path else []
    candidates += ['DejaVuSerif.ttf', 'georgia.ttf', 'Georgia.ttf', 'times.ttf', 'DejaVuSans.ttf', 'arial.ttf']
    for c in candidates:
        try:
            return ImageFont.truetype(c, size)
        except OSError:
            continue
    try:
        return ImageFont.load_default(size)
    except TypeError:
        return ImageFont.load_default()


def arc_text(canvas, text, centre, radius, font, fill):
    """Draw text along the bottom of a circle, reading left to right, tops towards the centre."""
    widths = [font.getlength(ch) for ch in text]
    span = sum(widths) / radius
    angle = math.pi / 2 + span / 2           # start left of the bottom point (y axis points down)
    asc, desc = font.getmetrics()
    for ch, w in zip(text, widths):
        mid = angle - (w / 2) / radius
        x = centre + radius * math.cos(mid)
        y = centre + radius * math.sin(mid)
        side = int(max(w, asc + desc) * 2) + 4
        tile = Image.new('RGBA', (side, side), (0, 0, 0, 0))
        ImageDraw.Draw(tile).text((side / 2, side / 2), ch, font=font, fill=fill, anchor='mm')
        tile = tile.rotate(math.degrees(math.pi / 2 - mid), resample=Image.BICUBIC)
        canvas.alpha_composite(tile, (int(x - side / 2), int(y - side / 2)))
        angle -= w / radius


def make_badge(content, size, ring_rgb, bg_rgb, ring_outer, ring_width, signature=None, font_path=None):
    S = size * SUPERSAMPLE
    c = S / 2
    r_out = ring_outer * S / 2
    r_in = r_out - ring_width * S
    canvas = Image.new('RGBA', (S, S), bg_rgb + (255,))
    d = int(round(2 * r_in)) + 2
    face = content.resize((d, d), Image.LANCZOS)
    mask = Image.new('L', (d, d), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, d - 1, d - 1), fill=255)
    canvas.paste(face, (int(round(c - d / 2)), int(round(c - d / 2))), mask)
    draw = ImageDraw.Draw(canvas)
    draw.ellipse((c - r_out, c - r_out, c + r_out, c + r_out), outline=ring_rgb + (255,),
                 width=int(round(r_out - r_in)))
    if signature:
        light = tuple(int(v + (255 - v) * 0.35) for v in ring_rgb) + (255,)
        font = load_font(font_path, max(8, int((r_out - r_in) * 0.62)))
        arc_text(canvas, signature, c, (r_out + r_in) / 2, font, light)
    return canvas.convert('RGB').resize((size, size), Image.LANCZOS)


def save(im, path):
    ext = os.path.splitext(path)[1].lower()
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    if ext in ('.jpg', '.jpeg'):
        im.save(path, quality=92, subsampling=0)
    elif ext == '.webp':
        im.save(path, quality=90, method=6)
    elif ext == '.png':
        im.save(path, optimize=True)
    else:
        raise SystemExit('output must end in .png, .webp or .jpg')


def check(path, ring_rgb, tolerance, ring_outer, ring_width):
    im = open_image(path)
    profile, a = ring_profile(im, ring_rgb, tolerance)
    ring = find_ring(profile)
    half = MEASURE / 2
    print('file: %s  (%dx%d)' % (os.path.basename(path), im.size[0], im.size[1]))
    problems = []
    if im.size[0] != im.size[1]:
        problems.append('not square')
    if not ring:
        print('ring: none found in colour %s' % ('#%02X%02X%02X' % ring_rgb))
        problems.append('no ring in the expected colour (colour drifted or no ring)')
        r_in = half * 0.9
    else:
        r_in, r_out = ring
        want_out = ring_outer * half
        want_w = ring_width * MEASURE
        width = r_out - r_in + 1
        print('ring: radius %d to %d of %d, thickness %d (expected outer about %.0f, thickness about %.0f)'
              % (r_in, r_out, half, width, want_out, want_w))
        if r_out + 1 < want_out - 3:
            problems.append('ring too small: crop to the ring and scale up (run with --rering)')
        if abs(width - want_w) > 3:
            problems.append('ring thickness off')
    sat, spread = colourfulness(a, r_in * 0.6)
    print('centre: mean saturation %.0f of 255, hue spread %.0f degrees' % (sat, spread))
    if sat < 50 or spread < 15:
        print('note: centre looks monochrome or sepia; fine for a silhouette, not for a colour reconstruction')
    print('verdict: ' + ('OK' if not problems else 'REDO OR FIX: ' + '; '.join(problems)))
    return 0 if not problems else 1


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    p.add_argument('src', help='input image (portrait, reconstruction, silhouette; PNG, JPG or WebP)')
    p.add_argument('out', nargs='?', help='output file (.png, .webp or .jpg)')
    p.add_argument('--size', type=ranged(int, 64, 4000, 'size'), default=DEFAULTS['size'], help='side in px (default %(default)s)')
    p.add_argument('--ring', type=hex_rgb, default=DEFAULTS['ring'], help='ring colour (default %(default)s)')
    p.add_argument('--background', type=hex_rgb, default=DEFAULTS['background'],
                   help='background colour (default %(default)s)')
    p.add_argument('--ring-outer', type=ranged(float, 0.5, 1.0, 'ring-outer'), default=DEFAULTS['ring_outer'],
                   help='outer ring edge, share of half the side (default %(default)s)')
    p.add_argument('--ring-width', type=ranged(float, 0.001, 0.25, 'ring-width'), default=DEFAULTS['ring_width'],
                   help='ring thickness, share of the side (default %(default)s)')
    p.add_argument('--center', type=centre, default=(0.5, 0.42),
                   help='where to centre the square crop, as shares x,y of the input (default 0.5,0.42)')
    p.add_argument('--zoom', type=ranged(float, 1.0, 10.0, 'zoom'), default=1.0, help='crop tighter than the largest square, e.g. 1.3')
    p.add_argument('--rering', action='store_true',
                   help='input already has a ring: keep only what is inside it and draw the standard ring')
    p.add_argument('--old-ring', type=hex_rgb, help='colour of the existing ring for --rering (default: --ring)')
    p.add_argument('--tolerance', type=ranged(int, 0, 441, 'tolerance'), default=70, help='colour distance that still counts as the ring')
    p.add_argument('--signature', help='short text along the bottom of the ring, e.g. initials and year')
    p.add_argument('--font', help='TrueType font file for the signature')
    p.add_argument('--check', action='store_true', help='measure src as a finished badge and print a verdict')
    a = p.parse_args(argv)

    if a.check:
        return check(a.src, a.ring, a.tolerance, a.ring_outer, a.ring_width)
    if not a.out:
        p.error('give an output file, or use --check')

    im = flatten(open_image(a.src), a.background)
    if a.rering:
        inner, info = inside_old_ring(im, a.old_ring or a.ring, a.tolerance)
        print(info)
        if inner is None:
            print('stopped: nothing changed; check the colour with --old-ring or drop --rering')
            return 1
        content = inner
    else:
        cx, cy = a.center
        content = square(im, cx, cy)
        if a.zoom > 1:
            k = content.size[0]
            m = int(k * (1 - 1 / a.zoom) / 2)
            content = content.crop((m, m, k - m, k - m))
    badge = make_badge(content, a.size, a.ring, a.background, a.ring_outer, a.ring_width,
                       a.signature, a.font)
    save(badge, a.out)
    print('saved %s (%dx%d)' % (a.out, a.size, a.size))
    return 0


if __name__ == '__main__':
    sys.exit(main())
