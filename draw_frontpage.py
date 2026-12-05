#!/usr/bin/env python3
"""THE WORLD IN ONE DAY - Saturday 5 December 2026.

A dramatic broadsheet front page drawn entirely with PIL primitives:
giant serif masthead, red date band, a big lead illustration of the
Fujian tunnel fire, five colour-blocked stories with drawn icons and
giant numerals, and an ALSO TODAY strip. Rendered at 2x and downscaled
for clean edges. Output: entry.png, exactly 1024x1024.
"""

import math
import random

from PIL import Image, ImageDraw, ImageFont

S = 2                      # supersample factor
W = H = 1024 * S
PAPER = (244, 236, 217)
INK = (22, 19, 14)
RED = (178, 24, 24)
CREAM = (250, 246, 233)

SERIF_BLACK = "/usr/share/fonts/truetype/noto/NotoSerif-Black.ttf"
SERIF_BOLD = "/usr/share/fonts/truetype/noto/NotoSerif-Bold.ttf"
SANS_BLACK = "/usr/share/fonts/truetype/noto/NotoSans-Black.ttf"
SANS_BOLD = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"


def font(path, size):
    return ImageFont.truetype(path, int(size * S))


def tw(draw, text, fnt, tracking=0):
    """Text width including letter tracking."""
    w = 0
    for ch in text:
        w += draw.textlength(ch, font=fnt) + tracking * S
    return w - (tracking * S if text else 0)


def draw_tracked(draw, xy, text, fnt, fill, tracking=0, anchor="la"):
    x, y = xy
    total = tw(draw, text, fnt, tracking)
    if anchor[0] == "m":
        x -= total / 2
    elif anchor[0] == "r":
        x -= total
    for ch in text:
        draw.text((x, y), ch, font=fnt, fill=fill, anchor="la")
        x += draw.textlength(ch, font=fnt) + tracking * S
    return total


def wrap(draw, text, fnt, max_w):
    words, lines, cur = text.split(), [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w * S or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def body_text(draw, x, y, text, fnt, fill, max_w, leading):
    for line in wrap(draw, text, fnt, max_w):
        draw.text((x * S, y * S), line, font=fnt, fill=fill, anchor="la")
        y += leading
    return y


def flame(draw, cx, cy, r, lean=0.35):
    """Layered teardrop flame centred near (cx, cy), radius r (final px)."""
    layers = [((214, 69, 18), 1.0), ((240, 125, 26), 0.72),
              ((250, 186, 54), 0.46), ((255, 232, 150), 0.24)]
    for colour, k in layers:
        pts = []
        for i in range(25):
            t = i / 24 * math.pi * 2
            rr = r * k * (0.72 + 0.28 * math.sin(t - math.pi / 2))
            px = cx + rr * math.cos(t) + lean * r * k * max(0.0, -math.sin(t))
            py = cy + rr * math.sin(t) * 1.25
            pts.append((px * S, py * S))
        draw.polygon(pts, fill=colour)


def smoke(draw, cx, cy, r, shade=70, alpha_seed=7):
    rng = random.Random(alpha_seed)
    for _ in range(14):
        ox = rng.uniform(-0.8, 0.8) * r
        oy = rng.uniform(-0.55, 0.55) * r
        rr = r * rng.uniform(0.35, 0.75)
        g = shade + rng.randint(-18, 26)
        draw.ellipse([(cx + ox - rr) * S, (cy + oy - rr * 0.8) * S,
                      (cx + ox + rr) * S, (cy + oy + rr * 0.8) * S],
                     fill=(g, g, g + 6))


def star(draw, cx, cy, r, colour, spikes=9, seed=3):
    rng = random.Random(seed)
    pts = []
    for i in range(spikes * 2):
        ang = i / (spikes * 2) * math.pi * 2
        rr = r if i % 2 == 0 else r * rng.uniform(0.32, 0.5)
        pts.append(((cx + rr * math.cos(ang)) * S,
                    (cy + rr * math.sin(ang)) * S))
    draw.polygon(pts, fill=colour)


def clipped(img, x, y, w, h, fn):
    """Render fn(draw, 0, 0, w, h) on a temp canvas and paste it clipped."""
    tmp = Image.new("RGB", (int(w * S), int(h * S)), PAPER)
    fn(ImageDraw.Draw(tmp), 0, 0, w, h)
    img.paste(tmp, (int(x * S), int(y * S)))


# ---------------------------------------------------------------- scenes

def scene_tunnel(d, x, y, w, h):
    """Lead illustration: burning truck inside the Jikeng tunnel."""
    d.rectangle([x * S, y * S, (x + w) * S, (y + h) * S], fill=(24, 20, 26))
    # tunnel arch: concentric rings fading into the dark
    cx, cy = x + w * 0.52, y + h * 0.98
    for i, shade in enumerate(range(96, 26, -10)):
        rw = w * (0.62 - i * 0.055)
        rh = h * (1.25 - i * 0.11)
        d.pieslice([(cx - rw) * S, (cy - rh) * S, (cx + rw) * S, (cy + rh) * S],
                   180, 360, fill=(shade, shade - 6, shade + 4))
    # road with perspective
    d.polygon([(x + 30) * S, (y + h) * S, (cx - 52) * S, (y + h * 0.62) * S,
               (cx + 58) * S, (y + h * 0.62) * S, (x + w - 16) * S, (y + h) * S],
              fill=(52, 50, 56))
    for i in range(5):  # centre dashes shrinking away
        t = i / 5
        yy = y + h - 8 - t * h * 0.34
        ww = 7 - t * 4.5
        d.rectangle([(cx - ww / 2) * S, yy * S, (cx + ww / 2) * S,
                     (yy + 16 - t * 10) * S], fill=(226, 214, 170))
    # wall lights receding
    for i in range(4):
        t = i / 4
        lx = x + 66 + t * (cx - 120 - x)
        ly = y + 58 + t * h * 0.3
        r = 7 - t * 3.4
        d.ellipse([(lx - r) * S, (ly - r) * S, (lx + r) * S, (ly + r) * S],
                  fill=(255, 196, 92))
        rx = x + w - 66 - t * (x + w - 66 - (cx + 120))
        d.ellipse([(rx - r) * S, (ly - r) * S, (rx + r) * S, (ly + r) * S],
                  fill=(255, 196, 92))
    # bus silhouette trapped behind, headlights on
    bx, by = x + 58, y + h - 118
    d.rounded_rectangle([bx * S, by * S, (bx + 168) * S, (by + 104) * S],
                        radius=14 * S, fill=(16, 15, 20))
    for i in range(4):
        wx = bx + 14 + i * 40
        d.rounded_rectangle([wx * S, (by + 14) * S, (wx + 30) * S,
                             (by + 44) * S], radius=4 * S,
                            fill=(255, 176, 84))
    d.ellipse([(bx + 12) * S, (by + 66) * S, (bx + 34) * S, (by + 88) * S],
              fill=(255, 238, 180))
    d.ellipse([(bx + 134) * S, (by + 66) * S, (bx + 156) * S, (by + 88) * S],
              fill=(255, 238, 180))
    # burning semi-trailer, centre right
    tx, ty = cx + 6, y + h - 132
    d.rectangle([tx * S, ty * S, (tx + 196) * S, (ty + 96) * S],
                fill=(30, 24, 24))
    d.rectangle([tx * S, ty * S, (tx + 196) * S, (ty + 14) * S],
                fill=(64, 52, 48))
    for wx in (tx + 26, tx + 148):
        d.ellipse([wx * S, (ty + 82) * S, (wx + 34) * S, (ty + 116) * S],
                  fill=(10, 10, 12))
        d.ellipse([(wx + 10) * S, (ty + 92) * S, (wx + 24) * S,
                   (ty + 106) * S], fill=(90, 88, 92))
    rng = random.Random(11)
    for i in range(9):  # flames along the trailer
        fx = tx + 18 + i * 21 + rng.uniform(-5, 5)
        flame(d, fx, ty + rng.uniform(-6, 16), rng.uniform(26, 46))
    flame(d, tx + 96, ty - 34, 58)
    smoke(d, tx + 116, ty - 84, 52, shade=66, alpha_seed=5)
    smoke(d, cx - 96, y + 52, 58, shade=52, alpha_seed=9)
    # sparks
    for _ in range(46):
        sx = tx + rng.uniform(-30, 220)
        sy = ty + rng.uniform(-120, 30)
        r = rng.uniform(1.2, 3.0)
        d.ellipse([(sx - r) * S, (sy - r) * S, (sx + r) * S, (sy + r) * S],
                  fill=(255, rng.randint(150, 220), 70))


def icon_mine(d, x, y, w, h):
    """Ochre hills, headframe tower and mine mouth (Reko Diq)."""
    d.rectangle([x * S, y * S, (x + w) * S, (y + h) * S], fill=(226, 178, 106))
    d.ellipse([(x + w - 74) * S, (y + 12) * S, (x + w - 22) * S,
               (y + 64) * S], fill=(250, 224, 150))
    d.polygon([x * S, (y + h) * S, (x + w * 0.34) * S, (y + h * 0.34) * S,
               (x + w * 0.66) * S, (y + h) * S], fill=(176, 116, 62))
    d.polygon([(x + w * 0.42) * S, (y + h) * S, (x + w * 0.78) * S,
               (y + h * 0.46) * S, (x + w) * S, (y + h) * S],
              fill=(150, 94, 50))
    # mine mouth
    mx, my = x + w * 0.30, y + h - 52
    d.pieslice([(mx - 34) * S, (my - 44) * S, (mx + 34) * S, (my + 44) * S],
               180, 360, fill=(40, 26, 18))
    d.rectangle([(mx - 34) * S, my * S, (mx + 34) * S, (y + h) * S],
                fill=(40, 26, 18))
    # headframe
    hx, hy = x + w * 0.72, y + h
    for dx in (-26, 26):
        d.line([(hx + dx) * S, hy * S, hx * S, (hy - 96) * S],
               fill=(52, 36, 26), width=6 * S)
    d.line([(hx - 20) * S, (hy - 40) * S, (hx + 20) * S, (hy - 40) * S],
           fill=(52, 36, 26), width=5 * S)
    d.ellipse([(hx - 13) * S, (hy - 110) * S, (hx + 13) * S, (hy - 84) * S],
              outline=(52, 36, 26), width=6 * S)
    d.line([hx * S, (hy - 84) * S, hx * S, (hy - 46) * S],
           fill=(52, 36, 26), width=3 * S)
    d.rectangle([(hx - 11) * S, (hy - 46) * S, (hx + 11) * S, (hy - 26) * S],
                fill=(70, 48, 32))


def icon_jet(d, x, y, w, h):
    """F-16 going down over the strait, parachute, drone boat below."""
    d.rectangle([x * S, y * S, (x + w) * S, (y + h) * S], fill=(18, 42, 74))
    sea = y + h * 0.74
    d.rectangle([x * S, sea * S, (x + w) * S, (y + h) * S], fill=(24, 84, 120))
    rng = random.Random(4)
    for _ in range(26):  # wave flecks
        wx = x + rng.uniform(6, w - 26)
        wy = sea + rng.uniform(6, h * 0.22)
        d.arc([wx * S, wy * S, (wx + 20) * S, (wy + 9) * S], 200, 340,
              fill=(150, 205, 230), width=2 * S)
    # smoke trail arcing down
    for i in range(16):
        t = i / 15
        px = x + 26 + t * w * 0.52
        py = y + 26 + t * t * h * 0.52
        r = 4 + t * 13
        g = 150 - int(t * 60)
        d.ellipse([(px - r) * S, (py - r * 0.8) * S, (px + r) * S,
                   (py + r * 0.8) * S], fill=(g, g, g + 8))
    # jet silhouette, nose down-right
    jx, jy = x + w * 0.60, y + h * 0.56
    body = [(jx + 52, jy + 26), (jx + 6, jy - 4), (jx - 34, jy - 26),
            (jx - 18, jy + 2), (jx - 44, jy + 20), (jx - 6, jy + 16),
            (jx + 22, jy + 34)]
    d.polygon([(px * S, py * S) for px, py in body], fill=(12, 16, 24))
    flame(d, jx - 30, jy - 14, 13, lean=-0.4)
    # parachute + pilot
    px, py = x + w * 0.82, y + h * 0.30
    d.pieslice([(px - 30) * S, (py - 26) * S, (px + 30) * S, (py + 26) * S],
               180, 360, fill=(240, 120, 40))
    for dx in (-28, 0, 28):
        d.line([(px + dx) * S, py * S, px * S, (py + 34) * S],
               fill=(235, 230, 220), width=2 * S)
    d.ellipse([(px - 6) * S, (py + 34) * S, (px + 6) * S, (py + 46) * S],
              fill=(240, 200, 160))
    d.line([px * S, (py + 46) * S, px * S, (py + 66) * S],
           fill=(235, 230, 220), width=5 * S)
    # drone boat
    bx, by = x + w * 0.66, sea + h * 0.10
    d.polygon([(bx - 44) * S, by * S, (bx + 52) * S, by * S,
               (bx + 34) * S, (by + 18) * S, (bx - 28) * S, (by + 18) * S],
              fill=(210, 214, 218))
    d.rectangle([(bx - 16) * S, (by - 18) * S, (bx + 14) * S, by * S],
                fill=(160, 168, 176))
    d.line([(bx + 2) * S, (by - 18) * S, (bx + 2) * S, (by - 40) * S],
           fill=(210, 214, 218), width=3 * S)
    d.ellipse([(bx - 3) * S, (by - 46) * S, (bx + 7) * S, (by - 36) * S],
              fill=(255, 90, 70))


def icon_missiles(d, x, y, w, h):
    """Missile trails bursting over a dam (Kyiv / Kaniv)."""
    d.rectangle([x * S, y * S, (x + w) * S, (y + h) * S], fill=(38, 16, 22))
    rng = random.Random(8)
    for _ in range(30):  # stars / embers
        sx, sy = x + rng.uniform(4, w - 4), y + rng.uniform(4, h * 0.6)
        d.ellipse([(sx - 1.6) * S, (sy - 1.6) * S, (sx + 1.6) * S,
                   (sy + 1.6) * S], fill=(240, 220, 200))
    # incoming trails
    for i, fx in enumerate((0.16, 0.44, 0.72)):
        sx, sy = x + w * fx, y + 8
        ex, ey = x + w * (fx + 0.20), y + h * 0.52
        for j in range(13):
            t = j / 12
            px = sx + (ex - sx) * t
            py = sy + (ey - sy) * t * t
            r = 2.2 + t * 3.4
            d.ellipse([(px - r) * S, (py - r) * S, (px + r) * S, (py + r) * S],
                      fill=(255, 170 - int(t * 60), 80))
        star(d, ex, ey, 30 - i * 4, (255, 196, 84), seed=20 + i)
        star(d, ex, ey, 16 - i * 2, (255, 240, 200), seed=30 + i)
    # dam wall + water
    dy = y + h * 0.72
    d.rectangle([x * S, dy * S, (x + w) * S, (y + h) * S], fill=(70, 74, 84))
    for i in range(6):
        gx = x + 14 + i * (w - 28) / 6
        d.rectangle([gx * S, (dy + 12) * S, (gx + 22) * S, (y + h - 8) * S],
                    fill=(40, 90, 120))
    d.rectangle([x * S, (dy - 8) * S, (x + w) * S, dy * S], fill=(96, 100, 110))
    for i in range(5):  # gantry lights
        lx = x + 24 + i * (w - 48) / 4
        d.ellipse([(lx - 4) * S, (dy - 22) * S, (lx + 4) * S, (dy - 14) * S],
                  fill=(255, 214, 120))


def icon_court(d, x, y, w, h):
    """Courthouse pediment and columns (Fort Hood sentencing)."""
    d.rectangle([x * S, y * S, (x + w) * S, (y + h) * S], fill=(26, 24, 30))
    cx = x + w / 2
    ped_top = y + h * 0.08
    ped_base = y + h * 0.34
    d.polygon([(x + w * 0.08) * S, ped_base * S, cx * S, ped_top * S,
               (x + w * 0.92) * S, ped_base * S], fill=(214, 206, 188))
    r = h * 0.09
    d.ellipse([(cx - r) * S, (ped_base - r * 1.7) * S, (cx + r) * S,
               (ped_base + r * 0.3) * S], fill=(26, 24, 30))
    beam = ped_base + h * 0.05
    d.rectangle([(x + w * 0.11) * S, ped_base * S, (x + w * 0.89) * S,
                 beam * S], fill=(214, 206, 188))
    base = y + h * 0.86
    for i in range(5):
        colx = x + w * (0.18 + i * 0.16)
        cw = w * 0.028
        d.rectangle([(colx - cw) * S, beam * S, (colx + cw) * S, base * S],
                    fill=(196, 188, 168))
    d.rectangle([(x + w * 0.09) * S, base * S, (x + w * 0.91) * S,
                 (base + h * 0.06) * S], fill=(214, 206, 188))
    d.rectangle([(x + w * 0.05) * S, (base + h * 0.07) * S,
                 (x + w * 0.95) * S, (y + h - 2) * S],
                fill=(150, 142, 124))


def icon_boat(d, x, y, w, h):
    """Small boat foundering on teal waves under a moon (Tunisia)."""
    d.rectangle([x * S, y * S, (x + w) * S, (y + h) * S], fill=(10, 52, 62))
    d.ellipse([(x + w - 78) * S, (y + 14) * S, (x + w - 30) * S,
               (y + 62) * S], fill=(238, 232, 200))
    d.ellipse([(x + w - 92) * S, (y + 8) * S, (x + w - 44) * S,
               (y + 56) * S], fill=(10, 52, 62))
    rng = random.Random(6)
    for row in range(4):
        wy = y + h * (0.52 + row * 0.13)
        for i in range(7):
            wx = x + 8 + i * (w - 16) / 7 + rng.uniform(-6, 6)
            d.arc([wx * S, wy * S, (wx + 44) * S, (wy + 20) * S], 195, 345,
                  fill=(120, 200, 205), width=3 * S)
    # tilted hull
    bx, by = x + w * 0.44, y + h * 0.52
    hull = [(bx - 86, by - 6), (bx + 92, by + 22), (bx + 58, by + 48),
            (bx - 52, by + 26)]
    d.polygon([(px * S, py * S) for px, py in hull], fill=(120, 74, 44))
    d.line([(bx - 86) * S, (by - 6) * S, (bx + 92) * S, (by + 22) * S],
           fill=(226, 196, 150), width=5 * S)
    for i in range(5):  # figures aboard
        fx = bx - 56 + i * 30
        fy = by - 12 + i * 5
        d.ellipse([(fx - 7) * S, (fy - 22) * S, (fx + 7) * S, (fy - 8) * S],
                  fill=(240, 205, 170))
        d.line([fx * S, (fy - 8) * S, fx * S, (fy + 10) * S],
               fill=(30, 34, 44), width=7 * S)


# ---------------------------------------------------------------- layout

def story_block(img, d, x, y, w, h, bg, kicker, headline, body, numeral,
                icon, fg=CREAM, accent=(255, 205, 92)):
    """Tall colour block: kicker, icon, headline, short body, numeral."""
    d.rectangle([x * S, y * S, (x + w) * S, (y + h) * S], fill=bg)
    pad = 16
    draw_tracked(d, ((x + pad) * S, (y + 11) * S), kicker,
                 font(SANS_BLACK, 16), accent, tracking=2.5)
    icon_h = 72
    clipped(img, x + pad, y + 38, w - 2 * pad, icon_h, icon)
    hy = y + 118
    head_f = font(SERIF_BLACK, 27)
    for line in wrap(d, headline, head_f, w - 2 * pad):
        d.text(((x + pad) * S, hy * S), line, font=head_f, fill=fg,
               anchor="la")
        hy += 33
    num_f = font(SANS_BLACK, 52 if len(numeral) <= 2 else 40)
    nw = d.textlength(numeral, font=num_f)
    d.text(((x + w - pad) * S - nw, (y + h - 66) * S), numeral,
           font=num_f, fill=accent, anchor="la")
    body_text(d, x + pad, hy + 3, body, font(SANS, 17.5), fg,
              w - 2 * pad - nw / S - 12, 22)


def wide_block(img, d, x, y, w, h, bg, kicker, headline, body, numeral,
               icon, fg=CREAM, accent=(255, 205, 92)):
    """Wide colour block: text left, icon panel right, numeral over icon."""
    d.rectangle([x * S, y * S, (x + w) * S, (y + h) * S], fill=bg)
    pad = 16
    icon_w = 196
    clipped(img, x + w - icon_w, y, icon_w, h, icon)
    text_w = w - icon_w - 2 * pad
    draw_tracked(d, ((x + pad) * S, (y + 11) * S), kicker,
                 font(SANS_BLACK, 15), accent, tracking=2)
    hy = y + 38
    head_f = font(SERIF_BLACK, 21)
    for line in wrap(d, headline, head_f, text_w):
        d.text(((x + pad) * S, hy * S), line, font=head_f, fill=fg,
               anchor="la")
        hy += 26
    body_text(d, x + pad, hy + 4, body, font(SANS, 16.5), fg, text_w, 20)
    num_f = font(SANS_BLACK, 58)
    nw = d.textlength(numeral, font=num_f)
    nx = (x + w - 14) * S - nw
    ny = (y + h - 74) * S
    d.text((nx + 3 * S, ny + 3 * S), numeral, font=num_f, fill=(0, 0, 0),
           anchor="la")
    d.text((nx, ny), numeral, font=num_f, fill=accent, anchor="la")


def fit_font(d, text, path, start_size, max_w, tracking=1):
    size = start_size
    while size > 20 and tw(d, text, font(path, size), tracking) > max_w * S:
        size -= 2
    return font(path, size)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    margin = 36
    inner = 1024 - 2 * margin

    # kicker line + masthead + red date band
    draw_tracked(d, (512 * S, 20 * S),
                 "SIX STORIES · FIVE CONTINENTS · ONE DAY",
                 font(SANS_BOLD, 16), (90, 80, 64), tracking=4, anchor="ma")
    d.line([margin * S, 46 * S, (1024 - margin) * S, 46 * S],
           fill=INK, width=2 * S)
    mast = fit_font(d, "THE WORLD IN ONE DAY", SERIF_BLACK, 84, inner)
    draw_tracked(d, (512 * S, 54 * S), "THE WORLD IN ONE DAY", mast, INK,
                 tracking=1, anchor="ma")
    d.rectangle([margin * S, 140 * S, (1024 - margin) * S, 180 * S], fill=RED)
    draw_tracked(d, (512 * S, 148 * S), "SATURDAY · 5 DECEMBER 2026",
                 font(SANS_BLACK, 25), CREAM, tracking=6, anchor="ma")

    # ---- lead story
    ly = 194
    draw_tracked(d, (margin * S, ly * S), "CHINA · FUJIAN PROVINCE",
                 font(SANS_BLACK, 17), RED, tracking=3)
    d.text((margin * S, (ly + 24) * S), "26 DEAD IN TUNNEL FIRE",
           font=font(SERIF_BLACK, 58), fill=INK, anchor="la")
    clipped(img, margin, ly + 100, 596, 186, scene_tunnel)
    cx = margin + 620
    cw = 1024 - margin - cx
    d.text((cx * S, (ly + 96) * S), "26", font=font(SANS_BLACK, 88),
           fill=RED, anchor="la")
    d.text(((cx + 118) * S, (ly + 112) * S), "dead,\n22 at the\nscene",
           font=font(SANS_BOLD, 20), fill=INK, anchor="la")
    body_text(
        d, cx, ly + 186,
        "A semi-trailer's tyres caught fire near midnight in the 2.4 km "
        "Jikeng tunnel, trapping a bus in thick smoke. The driver "
        "was detained.",
        font(SANS, 18.5), INK, cw, 23)
    d.line([margin * S, 492 * S, (1024 - margin) * S, 492 * S],
           fill=INK, width=3 * S)

    # ---- middle row: three tall blocks
    my, mh = 506, 258
    bw = (inner - 24) / 3
    story_block(
        img, d, margin, my, bw, mh, (122, 78, 34),
        "PAKISTAN · BALOCHISTAN",
        "30 HOSTAGES AT COPPER MINE",
        "Separatists stormed the Reko Diq camp, killing five; "
        "950 people freed.",
        "30", icon_mine, accent=(255, 224, 150))
    story_block(
        img, d, margin + bw + 12, my, bw, mh, (16, 38, 70),
        "STRAIT OF HORMUZ",
        "F-16 DOWN, PILOT SAVED",
        "Drone boat saved the pilot off Oman. Iran: friendly fire.",
        "F-16", icon_jet, accent=(140, 205, 240))
    story_block(
        img, d, margin + 2 * (bw + 12), my, bw, mh, (96, 20, 26),
        "UKRAINE · KYIV & KANIV",
        "25 MISSILES DOWNED, 4 DEAD",
        "123 drones also came. A Dnipro dam town was hit too.",
        "25", icon_missiles, accent=(255, 196, 120))

    # ---- bottom row: two wide blocks
    by, bh = my + mh + 14, 164
    bw2 = (inner - 12) / 2
    wide_block(
        img, d, margin, by, bw2, bh, (30, 28, 36),
        "UNITED STATES · FORT HOOD",
        "FIRING SQUAD FOR FORT HOOD KILLER",
        "Hasan murdered 13 fellow soldiers in 2009. The Army's "
        "first execution since 1961.",
        "13", icon_court, accent=(232, 220, 190))
    wide_block(
        img, d, margin + bw2 + 12, by, bw2, bh, (8, 64, 74),
        "TUNISIA · MEDITERRANEAN",
        "23 MIGRANTS DROWN OFF TUNISIA",
        "An Italy-bound boat sank off Mahdia; four children "
        "among the dead, 14 rescued.",
        "23", icon_boat, accent=(150, 225, 220))

    # ---- ALSO TODAY strip
    ay = by + bh + 14
    d.rectangle([margin * S, ay * S, (1024 - margin) * S, (ay + 56) * S],
                fill=INK)
    draw_tracked(d, ((margin + 16) * S, (ay + 8) * S), "ALSO",
                 font(SANS_BLACK, 19), (255, 205, 92), tracking=3)
    draw_tracked(d, ((margin + 16) * S, (ay + 31) * S), "TODAY",
                 font(SANS_BLACK, 19), (255, 205, 92), tracking=3)
    also = ("Bolton jailed 6 months, $2.25m fine  ·  Bitcoin under $50,000  ·  "
            "Sarov nuclear fire kills 5, no radiation leak  ·  Papua toll "
            "reaches 64  ·  Denmark opens Greenland to US forces")
    body_text(d, margin + 108, ay + 9, also, font(SANS_BOLD, 15.5), CREAM,
              inner - 124, 19)

    img = img.resize((1024, 1024), Image.LANCZOS)
    img.save("entry.png", optimize=True)
    print("wrote entry.png 1024x1024")


if __name__ == "__main__":
    main()
