#!/usr/bin/env python3
"""Build docs/social-preview.png (1280 x 640): the picture shown when the repo or the
website is shared (GitHub social preview, og:image of the site).

It shows the desktop app (docs/app-done.png) and the console screen
(docs/console-done.svg), so run it after the screenshots are updated.
Usage: python3 tools/make_social.py     (needs: pillow, rsvg-convert, a sans-serif font)
"""
import os
import subprocess
import tempfile

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
DOCS = os.path.join(ROOT, "docs")
W, H = 1280, 640


def font(style, size):
    """A sans-serif font file: Inter if installed, else what fontconfig picks."""
    for name in (f"Inter:{style}", f"Open Sans:{style}", f"DejaVu Sans:{style}", f"sans:{style}"):
        try:
            path = subprocess.run(["fc-match", "-f", "%{file}", name],
                                  capture_output=True, text=True, check=True).stdout
            if path and path.lower().endswith((".ttf", ".otf")):
                return ImageFont.truetype(path, size)
        except (OSError, subprocess.CalledProcessError):
            pass
    return ImageFont.load_default(size)


def gradient():
    top, bottom = (59, 130, 246), (30, 64, 175)          # blue, like the app header
    img = Image.new("RGB", (W, H))
    px = img.load()
    for y in range(H):
        for x in range(W):
            t = min(1.0, (0.65 * y / H + 0.35 * x / W))
            px[x, y] = tuple(round(a + (b - a) * t) for a, b in zip(top, bottom))
    glow = Image.new("L", (W, H), 0)
    ImageDraw.Draw(glow).ellipse((-300, 260, 700, 1000), fill=70)
    glow = glow.filter(ImageFilter.GaussianBlur(120))
    return Image.composite(Image.new("RGB", (W, H), (96, 165, 250)), img, glow)


def rounded(im, radius):
    mask = Image.new("L", im.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, im.width - 1, im.height - 1), radius, fill=255)
    out = im.convert("RGBA")
    out.putalpha(mask)
    return out


def paste_with_shadow(base, im, xy, blur=24, offset=(0, 14), alpha=110):
    shadow = Image.new("RGBA", (im.width + 4 * blur, im.height + 4 * blur), (0, 0, 0, 0))
    a = im.getchannel("A").point(lambda v: v * alpha // 255)
    shadow.paste(Image.new("RGBA", im.size, (8, 20, 60, 255)), (2 * blur, 2 * blur), a)
    shadow = shadow.filter(ImageFilter.GaussianBlur(blur))
    base.alpha_composite(shadow, (xy[0] - 2 * blur + offset[0], xy[1] - 2 * blur + offset[1]))
    base.alpha_composite(im, xy)


def chip(img, x, y, text, f):
    """A see-through pill with white text; returns the x after it."""
    l, t, r, b = ImageDraw.Draw(img).textbbox((0, 0), text, font=f)
    w, h = r - l + 32, 42
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(layer).rounded_rectangle((x, y, x + w, y + h), h // 2, fill=(255, 255, 255, 40),
                                            outline=(255, 255, 255, 140), width=2)
    img.alpha_composite(layer)
    ImageDraw.Draw(img).text((x + 16, y + h // 2), text, font=f, fill="white", anchor="lm")
    return x + w + 10


def main():
    img = gradient().convert("RGBA")

    # Right: the app, and the console screen in front of it
    app = Image.open(os.path.join(DOCS, "app-done.png")).convert("RGB")
    app = app.resize((410, round(app.height * 410 / app.width)), Image.LANCZOS)
    paste_with_shadow(img, rounded(app, 16), (W - 410 - 56, 44))
    with tempfile.TemporaryDirectory() as tmp:
        png = os.path.join(tmp, "console.png")
        subprocess.run(["rsvg-convert", "-w", "248", os.path.join(DOCS, "console-done.svg"), "-o", png],
                       check=True)
        con = Image.open(png).convert("RGBA")
    paste_with_shadow(img, con, (W - 410 - 56 - 120, H - con.height - 40), blur=20)

    # Left: icon, name, what it does, where it runs
    d = ImageDraw.Draw(img)
    icon = Image.open(os.path.join(ROOT, "assets", "icon-256.png")).convert("RGBA").resize((120, 120), Image.LANCZOS)
    paste_with_shadow(img, icon, (64, 56), blur=14, offset=(0, 8), alpha=90)
    d.text((60, 192), "Dotcleaner", font=font("bold", 80), fill="white")
    body = font("medium", 27)
    for i, line in enumerate(("Removes macOS junk from SD cards", "and USB drives: no more ghost games.",
                              "On your computer or on the console,", "with 1 or 2 SD cards.")):
        d.text((64, 304 + i * 37), line, font=body, fill=(226, 236, 255))
    small = font("semibold", 20)
    x = chip(img, 64, 470, "macOS · Windows · Linux", small)
    chip(img, x, 470, "5 languages", small)
    chip(img, 64, 524, "ArkOS · Knulli · muOS · ROCKNIX · MinUI…", small)

    out = os.path.join(DOCS, "social-preview.png")
    img.convert("RGB").save(out, optimize=True)
    print(f"{os.path.relpath(out, ROOT)} updated")


if __name__ == "__main__":
    main()
