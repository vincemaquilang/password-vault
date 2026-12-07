"""Draws the Vault logo and writes the SVG favicon plus the PNG app icons.

Run from the repo root:  python tools/make_icons.py
Geometry is in a 512-unit square so the SVG and the PNGs match.
"""
from pathlib import Path
from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parent.parent
TOP, BOTTOM = (59, 130, 246), (30, 58, 138)       # blue-500 -> blue-900
KEY = (30, 58, 138)
RADIUS = 112                                       # corner radius of the "any" icon

# Padlock, 512 units, centred on (256, 256)
SHACKLE_C, SHACKLE_R, SHACKLE_W = (256, 214), 78, 44
SHACKLE_LEG_BOTTOM = 262
BODY = (136, 236, 376, 412, 44)                    # x0, y0, x1, y1, corner radius
KEY_CIRCLE = (256, 306, 30)
KEY_STEM = (243, 318, 269, 366, 8)


def hexc(c):
    return '#%02x%02x%02x' % c


def svg(rounded=True, scale=1.0):
    t = f'translate(256 256) scale({scale}) translate(-256 -256)'
    cx, cy = SHACKLE_C
    r = SHACKLE_R
    x0, y0, x1, y1, br = BODY
    kx, ky, kr = KEY_CIRCLE
    sx0, sy0, sx1, sy1, sr = KEY_STEM
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512">
  <defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="{hexc(TOP)}"/><stop offset="1" stop-color="{hexc(BOTTOM)}"/></linearGradient></defs>
  <rect width="512" height="512" rx="{RADIUS if rounded else 0}" fill="url(#g)"/>
  <g transform="{t}">
    <path d="M{cx - r} {SHACKLE_LEG_BOTTOM} V{cy} A{r} {r} 0 0 1 {cx + r} {cy} V{SHACKLE_LEG_BOTTOM}" fill="none" stroke="#fff" stroke-width="{SHACKLE_W}" stroke-linecap="round"/>
    <rect x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}" rx="{br}" fill="#fff"/>
    <circle cx="{kx}" cy="{ky}" r="{kr}" fill="{hexc(KEY)}"/>
    <rect x="{sx0}" y="{sy0}" width="{sx1 - sx0}" height="{sy1 - sy0}" rx="{sr}" fill="{hexc(KEY)}"/>
  </g>
</svg>
'''


def png(size, rounded=True, scale=1.0):
    ss = 4
    S = size * ss
    k = S / 512

    # diagonal gradient background
    grad = Image.new('RGB', (S, S))
    px = grad.load()
    for y in range(S):
        for x in range(S):
            t = (x + y) / (2 * (S - 1))
            px[x, y] = tuple(round(TOP[i] + (BOTTOM[i] - TOP[i]) * t) for i in range(3))
    mask = Image.new('L', (S, S), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, S - 1, S - 1), radius=RADIUS * k if rounded else 0, fill=255)
    img = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    img.paste(grad, (0, 0), mask)

    d = ImageDraw.Draw(img)
    f = lambda v: (256 + (v - 256) * scale) * k       # map a 512-unit coordinate
    w = SHACKLE_W * scale * k
    cx, cy = SHACKLE_C
    r = SHACKLE_R
    # shackle: top half-ring + two legs + round caps
    d.arc((f(cx - r) - w / 2, f(cy - r) - w / 2, f(cx + r) + w / 2, f(cy + r) + w / 2), 180, 360, fill='white', width=round(w))
    for lx in (cx - r, cx + r):
        d.rectangle((f(lx) - w / 2, f(cy), f(lx) + w / 2, f(SHACKLE_LEG_BOTTOM)), fill='white')
    x0, y0, x1, y1, br = BODY
    d.rounded_rectangle((f(x0), f(y0), f(x1), f(y1)), radius=br * scale * k, fill='white')
    kx, ky, kr = KEY_CIRCLE
    d.ellipse((f(kx - kr), f(ky - kr), f(kx + kr), f(ky + kr)), fill=KEY)
    sx0, sy0, sx1, sy1, sr = KEY_STEM
    d.rounded_rectangle((f(sx0), f(sy0), f(sx1), f(sy1)), radius=sr * scale * k, fill=KEY)
    return img.resize((size, size), Image.LANCZOS)


(OUT / 'icon.svg').write_text(svg(), encoding='utf-8')
png(192).save(OUT / 'icon-192.png')
png(512).save(OUT / 'icon-512.png')
png(512, rounded=False, scale=0.78).save(OUT / 'icon-maskable-512.png')   # Android crops these to circles/squircles
png(180, rounded=False, scale=0.86).convert('RGB').save(OUT / 'apple-touch-icon.png')  # iOS rounds the corners itself
print('icons written to', OUT)
