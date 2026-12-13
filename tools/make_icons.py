"""Regenerate PhoneBeam's app icons and social preview image (needs Pillow).

    python tools/make_icons.py            # writes app/icon-*.png, app/apple-touch-icon.png, og-phonebeam.png
"""
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APP = os.path.join(ROOT, 'app')
TEAL, WHITE, GOLD = (42, 122, 106), (255, 255, 255), (245, 194, 107)


def icon(size, maskable, path):
    S = size * 4  # draw large, downsample for smooth edges
    im = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if maskable:
        d.rectangle([0, 0, S, S], fill=TEAL); pad = S * 0.22
    else:
        d.rounded_rectangle([0, 0, S - 1, S - 1], radius=S * 0.22, fill=TEAL); pad = S * 0.16
    w = S - 2 * pad
    px0, py0, px1, py1 = pad + w * 0.56, pad + w * 0.12, pad + w * 0.92, pad + w * 0.88
    d.rounded_rectangle([px0, py0, px1, py1], radius=w * 0.07, outline=WHITE, width=int(w * 0.055))
    cx = (px0 + px1) / 2
    d.ellipse([cx - w * 0.03, py1 - w * 0.11, cx + w * 0.03, py1 - w * 0.05], fill=WHITE)
    for i, x in enumerate([0.08, 0.22, 0.36]):  # the "beam": three chevrons
        x0, y0, s = pad + w * x, pad + w * 0.5, w * 0.09
        d.line([(x0, y0 - s * 1.3), (x0 + s, y0), (x0, y0 + s * 1.3)], fill=GOLD if i == 2 else WHITE, width=int(w * 0.05), joint='curve')
    im.resize((size, size), Image.LANCZOS).save(path)


def font(sz, bold=False):
    f = 'C:/Windows/Fonts/segoeuib.ttf' if bold else 'C:/Windows/Fonts/segoeui.ttf'
    return ImageFont.truetype(f, sz) if os.path.exists(f) else ImageFont.load_default()


def og(path):
    im = Image.new('RGB', (1200, 630), (251, 247, 241))
    d = ImageDraw.Draw(im)
    ic = Image.open(os.path.join(APP, 'icon-512.png')).resize((300, 300))
    im.paste(ic, (80, 165), ic)
    d.text((430, 170), 'PhoneBeam', font=font(96, True), fill=(29, 27, 34))
    d.text((434, 300), 'Send files from PC to phone', font=font(46), fill=TEAL)
    d.text((434, 360), 'iPhone & Android · end-to-end encrypted', font=font(34), fill=(107, 102, 114))
    d.text((434, 408), 'No app, no upload, no account · scan a QR code', font=font(34), fill=(107, 102, 114))
    im.save(path, optimize=True)


if __name__ == '__main__':
    icon(192, False, os.path.join(APP, 'icon-192.png'))
    icon(512, False, os.path.join(APP, 'icon-512.png'))
    icon(512, True, os.path.join(APP, 'icon-maskable-512.png'))
    icon(180, True, os.path.join(APP, 'apple-touch-icon.png'))
    og(os.path.join(ROOT, 'og-phonebeam.png'))
    print('icons written to app/, preview image to og-phonebeam.png')
