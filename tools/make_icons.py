"""Generates the Budget Tracker logo/icons (PNG) for iOS + PWA.

Mark: two overlapping coins (one per partner) on a deep indigo gradient.
The overlap (the shared money) is white.
"""
import os
import sys
from PIL import Image, ImageDraw, ImageChops, ImageFilter

OUT = sys.argv[1] if len(sys.argv) > 1 else "icons"
os.makedirs(OUT, exist_ok=True)

S = 2048  # supersampled canvas


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def gradient(size, c1, c2):
    img = Image.new("RGB", (size, size))
    px = img.load()
    for y in range(size):
        for x in range(size):
            t = (x + y) / (2 * (size - 1))
            px[x, y] = lerp(c1, c2, t)
    return img


def base_icon(full_bleed=True, scale=1.0):
    small = 256
    bg = gradient(small, (30, 27, 75), (91, 92, 230)).resize((S, S), Image.BICUBIC)
    img = bg.convert("RGBA")

    # soft highlight glow top-left
    glow = Image.new("L", (S, S), 0)
    ImageDraw.Draw(glow).ellipse((-S * 0.3, -S * 0.4, S * 0.7, S * 0.5), fill=38)
    glow = glow.filter(ImageFilter.GaussianBlur(S * 0.12))
    img = Image.composite(Image.new("RGBA", (S, S), (255, 255, 255, 255)), img, glow)

    r = int(S * 0.215 * scale)
    cy = S // 2
    off = int(S * 0.125 * scale)
    lx, rx = S // 2 - off, S // 2 + off

    left = Image.new("L", (S, S), 0)
    ImageDraw.Draw(left).ellipse((lx - r, cy - r, lx + r, cy + r), fill=255)
    right = Image.new("L", (S, S), 0)
    ImageDraw.Draw(right).ellipse((rx - r, cy - r, rx + r, cy + r), fill=255)
    both = ImageChops.multiply(left, right)

    # drop shadow
    sh = ImageChops.lighter(left, right).filter(ImageFilter.GaussianBlur(S * 0.03))
    shadow = Image.new("RGBA", (S, S), (10, 8, 40, 0))
    shadow.putalpha(sh.point(lambda v: int(v * 0.45)))
    shadow = shadow.transform((S, S), Image.AFFINE, (1, 0, 0, 0, 1, -int(S * 0.02)))
    img = Image.alpha_composite(img, shadow)

    teal = Image.new("RGBA", (S, S), (45, 212, 191, 255))
    coral = Image.new("RGBA", (S, S), (251, 113, 133, 255))
    white = Image.new("RGBA", (S, S), (255, 255, 255, 255))
    img = Image.composite(teal, img, left)
    img = Image.composite(coral, img, right)
    img = Image.composite(white, img, both)

    # inner ring detail on each coin (coin rim)
    ring_w = int(S * 0.012 * scale)
    ov = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    ri = r - int(S * 0.045 * scale)
    d.ellipse((lx - ri, cy - ri, lx + ri, cy + ri), outline=(255, 255, 255, 70), width=ring_w)
    d.ellipse((rx - ri, cy - ri, rx + ri, cy + ri), outline=(255, 255, 255, 70), width=ring_w)
    img = Image.alpha_composite(img, ov)
    # re-paint overlap clean white so rims don't cross it
    img = Image.composite(white, img, both)
    return img


def save(img, size, name, rounded=False):
    im = img.resize((size, size), Image.LANCZOS)
    if rounded:
        mask = Image.new("L", (size * 4, size * 4), 0)
        ImageDraw.Draw(mask).rounded_rectangle((0, 0, size * 4 - 1, size * 4 - 1), radius=int(size * 4 * 0.2237), fill=255)
        mask = mask.resize((size, size), Image.LANCZOS)
        im.putalpha(mask)
    else:
        im = im.convert("RGB")
    im.save(os.path.join(OUT, name), optimize=True)


icon = base_icon()
save(icon, 180, "apple-touch-icon.png")
save(icon, 192, "icon-192.png")
save(icon, 512, "icon-512.png")
save(icon, 1024, "logo-1024.png")
save(icon, 512, "logo-rounded.png", rounded=True)
save(icon, 64, "favicon.png", rounded=True)
mask = base_icon(scale=0.8)
save(mask, 512, "icon-maskable-512.png")
print("icons written to", OUT)
