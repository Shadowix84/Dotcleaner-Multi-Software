#!/usr/bin/env python3
"""Dotcleaner trailer (1280x720, 30 fps, 35.5 s). Needs: python3 cairocffi numpy pillow, ffmpeg, rsvg-convert, font Inter.
Usage (scratch folder: $TRAILER_WORK, default /tmp/dotcleaner-trailer):
   python3 tools/trailer/trailer.py preview LANG   -> PNGs of key moments in WORK/prev
   python3 tools/trailer/trailer.py render LANG    -> one mp4 per scene in WORK/out/LANG (en or fr)
   python3 tools/trailer/music.py                  -> WORK/music.wav ; then join the scenes with ffmpeg (concat, -c copy) and add the music
Texts are in the T dict at the top; the screenshots come from docs/ (run it again after a release).
"""
import math
import os
import subprocess
import sys

import cairocffi as cairo
import numpy as np
from PIL import Image

W, H, FPS = 1280, 720, 30
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
WORK = os.environ.get("TRAILER_WORK", "/tmp/dotcleaner-trailer")   # scratch files and scenes
os.makedirs(WORK, exist_ok=True)
SANS, MONO = "Inter", "DejaVu Sans Mono"

# ------------------------------------------------------------------ texts
T = {
    "en": dict(
        s1a="Your SD card is full of games.", s1b="And full of macOS junk.",
        s2t="Sound familiar?", s2c=["Ghost games in your menu", "Hundreds of hidden files", "Slow scans, weird errors"],
        s2f="…every time you copy from a Mac.",
        s3="Removes macOS junk from SD cards and USB drives.",
        s4a="Scan first.", s4b="Clean when you're sure.", s4r="7 items deleted (28.0 KB)  ·  card ejected",
        s4c=["Preview deletes nothing", "One click to clean", "Safe to unplug"],
        s5="Right on your console.", s5c="1 or 2 SD cards",
        s6="Works everywhere.", s6c=["macOS 11+", "Windows 10 / 11  ·  ARM", "Linux  ·  Steam Deck", "Raspberry Pi", "5 languages", "Terminal"],
        safe="Your games, saves and BIOS are never touched.",
        s7a="Free and open source", s7b="Get the latest release",
    ),
    "fr": dict(
        s1a="Votre carte SD est pleine de jeux.", s1b="Et pleine de déchets macOS.",
        s2t="Ça vous dit quelque chose ?", s2c=["Des jeux fantômes dans le menu", "Des centaines de fichiers cachés", "Scans lents, erreurs bizarres"],
        s2f="…à chaque copie depuis un Mac.",
        s3="Supprime les fichiers macOS inutiles des cartes SD et clés USB.",
        s4a="Scannez d'abord.", s4b="Nettoyez en confiance.", s4r="7 éléments supprimés (28,0 Ko)  ·  carte éjectée",
        s4c=["L'aperçu ne supprime rien", "Un clic pour nettoyer", "Débranchez sans risque"],
        s5="Directement sur la console.", s5c="1 ou 2 cartes SD",
        s6="Marche partout.", s6c=["macOS 11+", "Windows 10 / 11  ·  ARM", "Linux  ·  Steam Deck", "Raspberry Pi", "5 langues", "Terminal"],
        safe="Vos jeux, sauvegardes et BIOS ne sont jamais touchés.",
        s7a="Gratuit et open source", s7b="Téléchargez la dernière version",
    ),
}
FIRMWARES = ["ArkOS", "Knulli", "Batocera", "ROCKNIX", "muOS", "MinUI", "TrimUI", "Onion", "Recalbox", "Steam Deck"]
SCENES = [("s1", 5.0), ("s2", 4.0), ("s3", 4.5), ("s4", 7.0), ("s5", 6.0), ("s6", 4.5), ("s7", 4.5)]

# ------------------------------------------------------------------ helpers
clamp = lambda x, a=0.0, b=1.0: max(a, min(b, x))
def prog(t, a, b): return clamp((t - a) / (b - a))
def e_out(x): return 1 - (1 - x) ** 3
def e_io(x): return 0.5 * (1 - math.cos(math.pi * x))
def e_back(x, s=1.9): x = clamp(x) - 1; return 1 + (s + 1) * x ** 3 + s * x ** 2

def rgb(h, a=1.0):
    h = h.lstrip("#"); return (int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255, a)

def rr(c, x, y, w, h, r):
    r = min(r, w / 2, h / 2)
    c.new_sub_path()
    c.arc(x + w - r, y + r, r, -math.pi / 2, 0); c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi); c.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    c.close_path()

def font(c, size, bold=False, mono=False, family=None):
    c.select_font_face(family or (MONO if mono else SANS), cairo.FONT_SLANT_NORMAL,
                       cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(size)

def text(c, s, x, y, size, color, bold=False, mono=False, align="l", alpha=1.0, family=None, maxw=None):
    font(c, size, bold, mono, family)
    ext = c.text_extents(s)
    if maxw and ext[4] > maxw:          # shrink long (translated) texts to fit
        size *= maxw / ext[4]; font(c, size, bold, mono, family); ext = c.text_extents(s)
    if align == "c": x -= ext[4] / 2
    elif align == "r": x -= ext[4]
    c.set_source_rgba(*(color[:3]), color[3] * alpha if len(color) == 4 else alpha)
    c.move_to(x, y); c.show_text(s)
    return ext[4]

def twidth(c, s, size, bold=False, mono=False):
    font(c, size, bold, mono); return c.text_extents(s)[4]

def chip(c, x, y, s, size=26, alpha=1.0, fill=(1, 1, 1, 0.16), line=(1, 1, 1, 0.6), col=(1, 1, 1, 1), scale=1.0, bold=True):
    """Pill; (x, y) is its top-left. Returns its width."""
    w = twidth(c, s, size, bold) + size * 1.4; h = size * 1.9
    c.save()
    if scale != 1.0:
        c.translate(x + w / 2, y + h / 2); c.scale(scale, scale); c.translate(-w / 2, -h / 2); x = y = 0
    rr(c, x, y, w, h, h / 2); c.set_source_rgba(fill[0], fill[1], fill[2], fill[3] * alpha); c.fill_preserve()
    c.set_source_rgba(line[0], line[1], line[2], line[3] * alpha); c.set_line_width(2); c.stroke()
    text(c, s, x + w / 2, y + h / 2 + size * 0.34, size, col, bold=bold, align="c", alpha=alpha)
    c.restore()
    return w

def shadow(c, x, y, w, h, r, alpha=0.35, spread=26):
    for i in range(7):
        k = i / 6
        rr(c, x - spread * k + 0, y - spread * k + 14, w + 2 * spread * k, h + 2 * spread * k, r + spread * k)
        c.set_source_rgba(0.02, 0.05, 0.15, alpha * 0.10 * (1 - k) ** 1.5 + 0.004); c.fill()

def pil_surface(img):
    a = np.array(img.convert("RGBA"), dtype=np.uint8)
    a[..., :3] = (a[..., :3].astype(np.uint16) * a[..., 3:4] // 255).astype(np.uint8)
    bgra = np.ascontiguousarray(a[..., [2, 1, 0, 3]])
    s = cairo.ImageSurface.create_for_data(bgra, cairo.FORMAT_ARGB32, img.width, img.height)
    s._keep = bgra
    return s

def draw_image(c, surf, x, y, scale=1.0, alpha=1.0, radius=0, clip_h=None):
    c.save(); c.translate(x, y); c.scale(scale, scale)
    w, h = surf.get_width(), surf.get_height()
    if radius or clip_h:
        rr(c, 0, 0, w, clip_h or h, radius / scale); c.clip()
    c.set_source_surface(surf, 0, 0); c.paint_with_alpha(alpha); c.restore()

def check_mark(c, x, y, s, col, lw=None):
    c.set_source_rgba(*col); c.set_line_width(lw or s * 0.16); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.move_to(x - s * 0.5, y); c.line_to(x - s * 0.12, y + s * 0.4); c.line_to(x + s * 0.55, y - s * 0.4); c.stroke()


def safe_pill(c, x, y, maxw, msg, alpha, size=24):
    """White pill with a green check and the sentence wrapped to maxw; (x, y) top-left."""
    words, lines, cur = msg.split(), [], ""
    for wd in words:
        if twidth(c, (cur + " " + wd).strip(), size, True) > maxw - 90 and cur: lines.append(cur); cur = wd
        else: cur = (cur + " " + wd).strip()
    lines.append(cur)
    h = 36 + len(lines) * size * 1.3; w = max(twidth(c, ln, size, True) for ln in lines) + 96
    yy = y + (1 - alpha) * 14
    rr(c, x, yy, w, h, min(h / 2, 34)); c.set_source_rgba(1, 1, 1, 0.97 * alpha); c.fill()
    check_mark(c, x + 38, yy + h / 2, 16, (0.1, 0.6, 0.35, alpha))
    for j, ln in enumerate(lines):
        text(c, ln, x + 68, yy + 18 + size * 1.0 + j * size * 1.3, size, (0.1, 0.2, 0.4, 1), bold=True, alpha=alpha)
    return h

# ------------------------------------------------------------------ cached layers
_cache = {}
def blue_bg():
    if "blue" not in _cache:
        s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
        g = cairo.LinearGradient(0, 0, W, H); g.add_color_stop_rgb(0, 0.231, 0.510, 0.965); g.add_color_stop_rgb(1, 0.118, 0.251, 0.686)
        c.set_source(g); c.paint()
        g = cairo.RadialGradient(260, 600, 10, 260, 600, 700); g.add_color_stop_rgba(0, 0.4, 0.65, 1, 0.55); g.add_color_stop_rgba(1, 0.4, 0.65, 1, 0)
        c.set_source(g); c.paint(); _cache["blue"] = s
    return _cache["blue"]

def dark_bg():
    if "dark" not in _cache:
        s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
        g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, 0.05, 0.07, 0.14); g.add_color_stop_rgb(1, 0.08, 0.11, 0.22)
        c.set_source(g); c.paint(); _cache["dark"] = s
    return _cache["dark"]

def paint_bg(c, kind):
    c.set_source_surface(blue_bg() if kind == "blue" else dark_bg(), 0, 0); c.paint()

def asset(name, key=None):
    k = key or name
    if k not in _cache:
        if name.endswith(".svg"):
            png = f"{WORK}/tmp_{os.path.basename(name)}.png"
            subprocess.run(["rsvg-convert", "-w", "520", name, "-o", png], check=True)
            _cache[k] = pil_surface(Image.open(png))
        else:
            _cache[k] = pil_surface(Image.open(name))
    return _cache[k]

# ------------------------------------------------------------------ scenes
GAME = rgb("#e6edff"); JUNK = rgb("#ff9a5c")
ROWS = [("Pokemon Emerald.gba", 0), ("._Pokemon Emerald.gba", 1), ("Sonic Advance.gba", 0), ("._Sonic Advance.gba", 1), (".DS_Store", 1),
        ("Metroid Fusion.gba", 0), ("._Metroid Fusion.gba", 1), (".Spotlight-V100", 1), ("Zelda Minish Cap.gba", 0), ("._Zelda Minish Cap.gba", 1), (".Trashes", 1)]
ROW_T = [0.5, 2.3, 0.9, 2.5, 2.7, 1.3, 2.9, 3.1, 1.7, 3.3, 3.5]

def s1(c, t, L):
    paint_bg(c, "dark")
    a = e_out(prog(t, 0.1, 0.7)); text(c, L["s1a"], W / 2, 92 + (1 - a) * 18, 50, (1, 1, 1, 1), bold=True, align="c", alpha=a)
    b = e_out(prog(t, 2.0, 2.6)); text(c, L["s1b"], W / 2, 156 + (1 - b) * 18, 50, JUNK, bold=True, align="c", alpha=b)
    px, pw, py, rh = 330, 620, 196, 42
    shadow(c, px, py, pw, 11 * rh + 24, 18, 0.5)
    rr(c, px, py, pw, 11 * rh + 24, 18); c.set_source_rgba(0.11, 0.15, 0.27, 1); c.fill()
    y = py + 12
    for (name, junk), t0 in zip(ROWS, ROW_T):
        ap = e_out(prog(t, t0, t0 + 0.38))
        if ap <= 0: continue
        ry = y + (1 - ap) * 14
        shake = math.sin(t * 40 + t0 * 9) * 2.0 * (1 - prog(t, t0, t0 + 0.6)) if junk else 0
        if junk:
            rr(c, px + 12 + shake, ry + 3, pw - 24, rh - 6, 10); c.set_source_rgba(1, 0.45, 0.2, 0.16 * ap); c.fill()
        rr(c, px + 28 + shake, ry + 12, 14, 18, 3); c.set_source_rgba(*(JUNK if junk else rgb("#6ea0ff"))[:3], ap); c.fill()
        text(c, name, px + 56 + shake, ry + 28, 22, GAME if not junk else JUNK, mono=True, alpha=ap)
        if junk and prog(t, t0 + 0.3, t0 + 0.6) > 0:
            text(c, "macOS", px + pw - 32, ry + 28, 15, JUNK, bold=True, align="r", alpha=0.8 * prog(t, t0 + 0.3, t0 + 0.6))
        y += rh * ap
    paint_fade(c, t, 5.0)

def s2(c, t, L):
    paint_bg(c, "dark")
    a = e_out(prog(t, 0.1, 0.6)); text(c, L["s2t"], W / 2, 120 + (1 - a) * 16, 58, (1, 1, 1, 1), bold=True, align="c", alpha=a)
    cw, ch, gap = 340, 270, 36; x0 = (W - (3 * cw + 2 * gap)) / 2
    for i in range(3):
        k = e_back(prog(t, 0.6 + i * 0.35, 1.2 + i * 0.35))
        if k <= 0: continue
        x = x0 + i * (cw + gap); y = 190
        c.save(); c.translate(x + cw / 2, y + ch / 2); c.scale(k, k); c.translate(-cw / 2, -ch / 2)
        shadow(c, 0, 0, cw, ch, 22, 0.5)
        rr(c, 0, 0, cw, ch, 22); c.set_source_rgba(0.12, 0.17, 0.31, 1); c.fill_preserve()
        c.set_source_rgba(1, 0.55, 0.3, 0.55); c.set_line_width(2); c.stroke()
        if i == 0:
            text(c, "._*", cw / 2, 128, 84, JUNK, bold=True, mono=True, align="c")
        elif i == 1:
            text(c, ".DS_Store", cw / 2, 118, 46, JUNK, bold=True, mono=True, align="c")
            text(c, "x 1360", cw / 2, 168, 32, (1, 0.8, 0.65, 1), mono=True, align="c")
        else:
            c.move_to(cw / 2, 52); c.line_to(cw / 2 + 52, 140); c.line_to(cw / 2 - 52, 140); c.close_path()
            c.set_source_rgba(*JUNK[:3], 1); c.set_line_width(9); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke()
            text(c, "!", cw / 2, 126, 62, JUNK, bold=True, align="c")
        text(c, L["s2c"][i], cw / 2, 222, 24, (1, 1, 1, 1), bold=True, align="c", maxw=cw - 36)
        c.restore()
    f = e_out(prog(t, 2.5, 3.1)); text(c, L["s2f"], W / 2, 560, 36, (0.78, 0.84, 1, 1), align="c", alpha=f)
    paint_fade(c, t, 4.0)

def draw_icon(c, cx, cy, size, alpha=1.0):
    s = asset(f"{REPO}/assets/icon-256.png", "icon"); k = size / 256
    c.save(); c.translate(cx - size / 2, cy - size / 2); c.scale(k, k); c.set_source_surface(s, 0, 0); c.paint_with_alpha(alpha); c.restore()

def s3(c, t, L):
    paint_bg(c, "dark")
    r = e_io(prog(t, 0.0, 1.0)) * 1100
    c.save(); c.arc(W / 2, H / 2, r, 0, 2 * math.pi); c.clip(); paint_bg(c, "blue"); c.restore()
    k = e_back(prog(t, 0.7, 1.4), 2.2)
    if k > 0:
        shadow(c, W / 2 - 85 * k, 250 - 85 * k, 170 * k, 170 * k, 38 * k, 0.45)
        draw_icon(c, W / 2, 250, 170 * k)
    a = e_out(prog(t, 1.3, 1.9)); text(c, "Dotcleaner", W / 2, 440 + (1 - a) * 24, 104, (1, 1, 1, 1), bold=True, align="c", alpha=a)
    b = e_out(prog(t, 1.9, 2.5)); text(c, L["s3"], W / 2, 510 + (1 - b) * 16, 31, (0.88, 0.93, 1, 1), align="c", alpha=b, maxw=1120)
    if t > 2.9:
        for i in range(10):          # tiny sparkles around the icon
            ph = (t * 1.2 + i * 0.37) % 1.0; ang = i * 0.63 + 0.4
            rad = 120 + ph * 90; sx, sy = W / 2 + math.cos(ang) * rad, 250 + math.sin(ang) * rad * 0.8
            c.set_source_rgba(1, 1, 1, (1 - ph) * 0.7 * prog(t, 2.9, 3.4)); c.arc(sx, sy, 3.5 * (1 - ph) + 1, 0, 7); c.fill()
    paint_fade(c, t, 4.5)

def s4(c, t, L):
    paint_bg(c, "blue")
    a = e_out(prog(t, 0.3, 0.9)); text(c, L["s4a"], 90, 255 + (1 - a) * 20, 76, (1, 1, 1, 1), bold=True, alpha=a, maxw=540)
    b = e_out(prog(t, 1.0, 1.6)); text(c, L["s4b"], 90, 345 + (1 - b) * 20, 42, (0.85, 0.92, 1, 1), bold=True, alpha=b, maxw=540)
    ys = 395
    for i, s in enumerate(L["s4c"]):
        at = 3.9 + i * 0.5 if i else 0.0
        if i == 0:
            at = 1.9
        e = e_out(prog(t, at, at + 0.45)) if i < 3 else 0
        if e > 0:
            check_mark(c, 112, ys + 26 + i * 62 - 8, 22, (0.65, 1, 0.8, e))
            text(c, s, 150, ys + 32 + i * 62 - 10 + (1 - e) * 12, 30, (1, 1, 1, 1), bold=True, alpha=e)
    # the real app screenshot
    im = asset(f"{REPO}/docs/app-{'fr' if L is T['fr'] else 'en'}.png", "app-scan-" + ("fr" if L is T["fr"] else "en"))
    sc = 650 / im.get_height(); x = 680 + (1 - e_out(prog(t, 0.1, 0.8))) * 520; y = 36
    sh = im.get_height() * sc; wd = im.get_width() * sc
    shadow(c, x, y, wd, sh, 22, 0.55)
    c.save(); draw_image(c, im, x, y, sc, 1.0, radius=22)
    # scan sweep over the results
    sw = prog(t, 1.3, 2.6)
    if 0 < sw < 1:
        yy = y + (410 + (770 - 410) * sw) * sc
        g = cairo.LinearGradient(0, yy - 40, 0, yy + 4); g.add_color_stop_rgba(0, 0.2, 0.5, 1, 0); g.add_color_stop_rgba(1, 0.2, 0.5, 1, 0.45)
        c.set_source(g); c.rectangle(x, yy - 40, wd, 44); c.fill()
        c.set_source_rgba(0.2, 0.5, 1, 0.9); c.rectangle(x, yy, wd, 3); c.fill()
    # click on Clean
    bx, by = x + 360 * sc, y + 808 * sc
    if 3.0 < t < 4.0:
        p = prog(t, 3.0, 3.6); c.set_source_rgba(1, 1, 1, 0.9 * (1 - p)); c.set_line_width(5)
        c.arc(bx, by, 14 + 70 * e_out(p), 0, 7); c.stroke()
    done = e_out(prog(t, 3.5, 4.0))
    if done > 0:   # result banner over the status area
        rr(c, x + 34 * sc, y + 836 * sc, 652 * sc, 40 * sc, 8 * sc); c.set_source_rgba(1, 1, 1, 1); c.fill()
        rr(c, x + 34 * sc, y + 836 * sc, 652 * sc, 40 * sc, 8 * sc); c.set_source_rgba(0.86, 0.96, 0.9, done); c.fill()
        check_mark(c, x + 56 * sc, y + 856 * sc - 2, 12, (0.1, 0.55, 0.3, done))
        text(c, L["s4r"], x + 74 * sc, y + 861 * sc, 17, (0.06, 0.45, 0.25, 1), bold=True, alpha=done)
    c.restore()
    sp = e_out(prog(t, 5.1, 5.7))
    if sp > 0: safe_pill(c, 90, 580, 540, L["safe"], sp, 24)
    paint_fade(c, t, 7.0)

def s5(c, t, L):
    paint_bg(c, "dark")
    a = e_out(prog(t, 0.2, 0.8)); text(c, L["s5"], 80, 128 + (1 - a) * 18, 48, (1, 1, 1, 1), bold=True, alpha=a, maxw=540)
    x, y, row = 80, 170, 0
    for i, f in enumerate(FIRMWARES):
        k = e_back(prog(t, 0.8 + i * 0.16, 1.2 + i * 0.16))
        if k <= 0: continue
        w = twidth(c, f, 23, True) + 32
        if x + w > 600: x, y = 80, y + 66
        chip(c, x, y, f, 23, alpha=clamp(k), scale=k, fill=(0.3, 0.55, 1, 0.22), line=(0.45, 0.68, 1, 0.8))
        x += w + 14
    b = e_out(prog(t, 3.2, 3.8))
    if b > 0:
        rr(c, 80, 410 + (1 - b) * 14, 270, 70, 35); c.set_source_rgba(0.3, 0.55, 1, b); c.fill()
        text(c, L["s5c"], 80 + 135, 455 + (1 - b) * 14, 30, (1, 1, 1, 1), bold=True, align="c", alpha=b)
    d = e_out(prog(t, 4.3, 4.9))
    if d > 0: safe_pill(c, 80, 520, 540, L["safe"], d, 24)
    # terminal: cleaning, then done
    t1 = asset(f"{REPO}/docs/console-cleaning.svg", "cc"); t2 = asset(f"{REPO}/docs/console-done.svg", "cd")
    k = e_out(prog(t, 0.3, 1.0)); tx = 650 + (1 - k) * 480; ty = 70
    sh = t1.get_height(); shadow(c, tx, ty, 520, sh, 18, 0.6)
    draw_image(c, t1, tx, ty); x2 = e_io(prog(t, 3.0, 3.6))
    if x2 > 0: draw_image(c, t2, tx, ty, alpha=x2)
    paint_fade(c, t, 6.0)

def s6(c, t, L):
    paint_bg(c, "blue")
    a = e_out(prog(t, 0.1, 0.7)); text(c, L["s6"], W / 2, 150 + (1 - a) * 18, 78, (1, 1, 1, 1), bold=True, align="c", alpha=a)
    items = L["s6c"]; sizes = [twidth(c, s, 32, True) + 45 for s in items]
    rows = [items[:3], items[3:]]; idx = 0
    for r, row in enumerate(rows):
        tot = sum(sizes[idx + j] for j in range(len(row))) + 22 * (len(row) - 1); x = (W - tot) / 2
        for j, s in enumerate(row):
            k = e_back(prog(t, 0.6 + idx * 0.22, 1.0 + idx * 0.22))
            if k > 0: chip(c, x, 245 + r * 100, s, 32, alpha=clamp(k), scale=k)
            x += sizes[idx] + 22; idx += 1
    d = e_out(prog(t, 2.6, 3.2))
    if d > 0:
        w = twidth(c, L["safe"], 32, True) + 100
        rr(c, (W - w) / 2, 500 + (1 - d) * 16, w, 80, 40); c.set_source_rgba(1, 1, 1, 0.97 * d); c.fill()
        check_mark(c, (W - w) / 2 + 42, 540 + (1 - d) * 16, 20, (0.1, 0.6, 0.35, d))
        text(c, L["safe"], (W - w) / 2 + 74, 551 + (1 - d) * 16, 32, (0.1, 0.2, 0.4, 1), bold=True, alpha=d)
    paint_fade(c, t, 4.5)

def s7(c, t, L):
    paint_bg(c, "blue")
    k = e_back(prog(t, 0.2, 0.9));
    if k > 0:
        shadow(c, W / 2 - 70 * k, 200 - 70 * k, 140 * k, 140 * k, 30 * k, 0.4); draw_icon(c, W / 2, 200, 140 * k)
    a = e_out(prog(t, 0.7, 1.3)); text(c, "Dotcleaner", W / 2, 366 + (1 - a) * 20, 96, (1, 1, 1, 1), bold=True, align="c", alpha=a)
    b = e_out(prog(t, 1.2, 1.8)); text(c, L["s7a"] + "  ·  MIT", W / 2, 426, 34, (0.88, 0.93, 1, 1), align="c", alpha=b)
    d = e_out(prog(t, 1.8, 2.4))
    if d > 0:
        s = "github.com/Shadowix84/Dotcleaner-Multi-Software"; w = twidth(c, s, 30, True) + 70
        rr(c, (W - w) / 2, 490 + (1 - d) * 14, w, 70, 35); c.set_source_rgba(1, 1, 1, 0.97 * d); c.fill()
        text(c, s, W / 2, 534 + (1 - d) * 14, 30, (0.1, 0.25, 0.6, 1), bold=True, align="c", alpha=d)
        text(c, L["s7b"], W / 2, 610, 26, (0.88, 0.93, 1, 1), align="c", alpha=d)
    paint_fade(c, t, 4.5, fade_out=0.8)

def paint_fade(c, t, T_, fade_in=0.25, fade_out=0.3):
    a = max(1 - t / fade_in, 1 - (T_ - t) / fade_out, 0)
    if a > 0:
        c.set_source_rgba(0.03, 0.05, 0.1, clamp(a)); c.paint()

FUNCS = dict(s1=s1, s2=s2, s3=s3, s4=s4, s5=s5, s6=s6, s7=s7)

# ------------------------------------------------------------------ driver
def frame(name, t, L):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
    c.set_antialias(cairo.ANTIALIAS_BEST); FUNCS[name](c, t, L); return s

def preview(lang):
    L = T[lang]; os.makedirs(f"{WORK}/prev", exist_ok=True)
    pts = [("s1", 1.2), ("s1", 4.0), ("s2", 3.0), ("s3", 2.8), ("s4", 2.0), ("s4", 6.2), ("s5", 5.0), ("s6", 3.8), ("s7", 3.0)]
    ims = []
    for n, t in pts:
        p = f"{WORK}/prev/{lang}_{n}_{t}.png"; frame(n, t, L).write_to_png(p); ims.append(p)
    return ims

def render(lang):
    L = T[lang]; out = f"{WORK}/out/{lang}"; os.makedirs(out, exist_ok=True)
    for name, dur in SCENES:
        tmp = f"{out}/{name}.tmp.mp4"; fin = f"{out}/{name}.mp4"
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-r", str(FPS), "-f", "mp4", tmp], stdin=subprocess.PIPE)
        for i in range(int(round(dur * FPS))):
            p.stdin.write(frame(name, i / FPS, L).get_data())
        p.stdin.close()
        if p.wait() != 0: raise SystemExit(f"ffmpeg failed on {name}")
        os.rename(tmp, fin); print("scene", name, "ok", flush=True)

if __name__ == "__main__":
    {"preview": preview, "render": render}[sys.argv[1]](sys.argv[2])
