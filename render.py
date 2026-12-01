#!/usr/bin/env python3
"""Render Tiny Robot Coffee Buddy (1024x1024) for make.fun art jam.

Deterministic: no randomness, no timestamps, no network.
Draws at 2048x2048 (supersampled) then downscales LANCZOS to 1024x1024.
Requires Pillow only at build time; main.py is stdlib-only.
"""
import math

from PIL import Image, ImageDraw

S = 2  # supersampling factor; design coordinates are in 1024 space


def s(v):
    return int(round(v * S))


def box(x0, y0, x1, y1):
    return [s(x0), s(y0), s(x1), s(y1)]


W = 1024
H = 1024
BIG = W * S

# Palette
CREAM_TOP = (255, 246, 232)
CREAM_BOTTOM = (255, 227, 194)
GLOW_PEACH = (255, 217, 168)
TEAL = (46, 196, 182)
TEAL_DARK = (37, 179, 166)
TEAL_LIGHT = (92, 214, 200)
TEAL_OUTLINE = (21, 154, 143)
INK = (31, 61, 58)
AMBER = (255, 183, 3)
AMBER_DARK = (230, 150, 0)
CORAL = (255, 138, 128)
CHEEK = (255, 158, 158)
ORANGE = (255, 140, 66)
ORANGE_DARK = (230, 110, 40)
CUP_CREAM = (255, 248, 231)
TERRA = (224, 120, 86)
COFFEE = (111, 78, 55)
COFFEE_LIGHT = (160, 116, 80)
TONGUE = (255, 150, 160)
SHADOW = (120, 70, 40)


def lerp(a, b, t):
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


def heart_points(cx, cy, size, n=120):
    """Parametric heart polygon, centered at (cx, cy), width ~ size."""
    pts = []
    for i in range(n):
        t = 2 * math.pi * i / n
        x = 16 * math.sin(t) ** 3
        y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        pts.append((s(cx + x * size / 32.0), s(cy - y * size / 32.0)))
    return pts


def draw_heart(draw, cx, cy, size, fill, outline=None, width=0):
    pts = heart_points(cx, cy, size)
    if outline is not None and width:
        draw.polygon(pts, fill=fill, outline=outline)
        # thicken outline by drawing the polygon outline in segments
        for i in range(len(pts)):
            draw.line([pts[i], pts[(i + 1) % len(pts)]], fill=outline, width=s(width))
    else:
        draw.polygon(pts, fill=fill)


def sparkle(draw, cx, cy, r, fill):
    """Four-point star sparkle."""
    pts = [
        (s(cx), s(cy - r)),
        (s(cx + r * 0.28), s(cy - r * 0.28)),
        (s(cx + r), s(cy)),
        (s(cx + r * 0.28), s(cy + r * 0.28)),
        (s(cx), s(cy + r)),
        (s(cx - r * 0.28), s(cy + r * 0.28)),
        (s(cx - r), s(cy)),
        (s(cx - r * 0.28), s(cy - r * 0.28)),
    ]
    draw.polygon(pts, fill=fill)


def wavy_line(layer_draw, x, y0, y1, amp, waves, width, fill):
    pts = []
    steps = 120
    for i in range(steps + 1):
        t = i / steps
        y = y0 + (y1 - y0) * t
        xx = x + amp * math.sin(t * waves * 2 * math.pi)
        pts.append((s(xx), s(y)))
    layer_draw.line(pts, fill=fill, width=s(width), joint="curve")


def main():
    img = Image.new("RGB", (BIG, BIG), CREAM_TOP)
    d = ImageDraw.Draw(img)

    # --- vertical gradient background ---
    for y in range(BIG):
        t = y / (BIG - 1)
        d.line([(0, y), (BIG, y)], fill=lerp(CREAM_TOP, CREAM_BOTTOM, t))

    # --- soft radial peach glow behind the robot ---
    glow = Image.new("RGBA", (BIG, BIG), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    cx, cy, rmax = s(512), s(560), s(430)
    steps = 48
    for i in range(steps, 0, -1):
        r = rmax * i / steps
        alpha = int(70 * (1 - i / steps) ** 1.6) + 8
        gd.ellipse([cx - r, cy - r, cx + r, cy + r],
                   fill=GLOW_PEACH + (alpha,))
    img = Image.alpha_composite(img.convert("RGBA"), glow)
    d = ImageDraw.Draw(img)

    # --- ground shadow (soft ellipse) ---
    sh = Image.new("RGBA", (BIG, BIG), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    for i in range(24, 0, -1):
        rx = s(330) * i / 24
        ry = s(48) * i / 24
        sd.ellipse([s(512) - rx, s(862) - ry, s(512) + rx, s(862) + ry],
                   fill=SHADOW + (int(26 * (1 - i / 24) + 6),))
    img = Image.alpha_composite(img, sh)
    d = ImageDraw.Draw(img)

    # --- back sparkles ---
    for (x, y, r, col) in [(180, 300, 16, AMBER), (860, 210, 12, (255, 255, 255)),
                           (150, 700, 12, (255, 255, 255)), (880, 760, 14, AMBER),
                           (700, 120, 10, (255, 255, 255)), (300, 130, 10, AMBER)]:
        sparkle(d, x, y, r, col)

    # --- antenna (behind head) ---
    d.line([(s(512), s(250)), (s(512), s(150))], fill=INK, width=s(7))
    # glow behind amber ball
    gl = Image.new("RGBA", (BIG, BIG), (0, 0, 0, 0))
    gld = ImageDraw.Draw(gl)
    gld.ellipse(box(512 - 46, 150 - 46, 512 + 46, 150 + 46), fill=AMBER + (90,))
    img = Image.alpha_composite(img, gl)
    d = ImageDraw.Draw(img)
    d.ellipse(box(512 - 22, 150 - 22, 512 + 22, 150 + 22),
              fill=AMBER, outline=INK, width=s(5))
    d.ellipse(box(512 - 13, 150 - 15, 512 - 1, 150 - 3), fill=(255, 255, 255))
    # small coral heart floating near antenna tip
    draw_heart(d, 596, 168, 52, CORAL, outline=INK, width=4)

    # --- ear bolts ---
    for ex in (322, 702):
        d.ellipse(box(ex - 22, 380 - 22, ex + 22, 380 + 22),
                  fill=AMBER, outline=INK, width=s(5))
        d.ellipse(box(ex - 12, 380 - 14, ex - 2, 380 - 4), fill=(255, 255, 255))

    # --- head: big squircle ---
    d.rounded_rectangle(box(322, 240, 702, 540), radius=s(120),
                        fill=TEAL, outline=INK, width=s(6))
    # top highlight
    hl = Image.new("RGBA", (BIG, BIG), (0, 0, 0, 0))
    hld = ImageDraw.Draw(hl)
    hld.ellipse(box(360, 258, 560, 330), fill=TEAL_LIGHT + (110,))
    img = Image.alpha_composite(img, hl)
    d = ImageDraw.Draw(img)

    # --- eyes: big expressive ovals ---
    for ex in (428, 596):
        d.ellipse(box(ex - 32, 340 - 44, ex + 32, 340 + 44),
                  fill=(255, 255, 255), outline=INK, width=s(5))
        d.ellipse(box(ex - 16, 340 - 24, ex + 16, 340 + 24), fill=INK)
        d.ellipse(box(ex - 10, 340 - 20, ex + 2, 340 - 8), fill=(255, 255, 255))
    # --- cheeks ---
    blush = Image.new("RGBA", (BIG, BIG), (0, 0, 0, 0))
    bd = ImageDraw.Draw(blush)
    for cx in (392, 632):
        bd.ellipse(box(cx - 34, 430 - 18, cx + 34, 430 + 18), fill=CHEEK + (190,))
    img = Image.alpha_composite(img, blush)
    d = ImageDraw.Draw(img)

    # --- open smile with tongue ---
    d.pieslice(box(462, 440, 562, 520), start=0, end=180, fill=INK)
    d.ellipse(box(482, 478, 542, 516), fill=TONGUE)
    d.arc(box(462, 440, 562, 520), start=0, end=180, fill=INK, width=s(4))

    # --- body: rounded rect ---
    d.rounded_rectangle(box(362, 560, 662, 800), radius=s(70),
                        fill=TEAL_DARK, outline=INK, width=s(6))
    # belly panel
    d.rounded_rectangle(box(412, 620, 612, 780), radius=s(40),
                        fill=CUP_CREAM, outline=INK, width=s(5))
    draw_heart(d, 512, 700, 64, CORAL, outline=INK, width=4)

    # --- feet ---
    for fx0 in (400, 560):
        d.rounded_rectangle(box(fx0, 790, fx0 + 64, 836), radius=s(22),
                            fill=TEAL_DARK, outline=INK, width=s(6))

    # --- scarf at neck ---
    d.rounded_rectangle(box(372, 528, 652, 576), radius=s(20),
                        fill=ORANGE, outline=INK, width=s(6))
    d.ellipse(box(622, 522, 668, 568), fill=ORANGE_DARK, outline=INK, width=s(5))
    # fluttering scarf end
    d.polygon([(s(648), s(540)), (s(742), s(528)), (s(726), s(586)),
               (s(700), s(560)), (s(660), s(576))],
              fill=ORANGE, outline=INK)
    d.line([(s(648), s(540)), (s(742), s(528))], fill=INK, width=s(5))
    d.line([(s(742), s(528)), (s(726), s(586))], fill=INK, width=s(5))
    d.line([(s(726), s(586)), (s(700), s(560))], fill=INK, width=s(5))
    d.line([(s(700), s(560)), (s(660), s(576))], fill=INK, width=s(5))

    # --- arms (thick lines: dark underlay then teal) reaching to the cup ---
    for (x0, y0, x1, y1) in [(372, 640, 448, 716), (652, 640, 576, 716)]:
        d.line([(s(x0), s(y0)), (s(x1), s(y1))], fill=INK, width=s(52))
        d.line([(s(x0), s(y0)), (s(x1), s(y1))], fill=TEAL_DARK, width=s(40))
        d.ellipse(box(x0 - 20, y0 - 20, x0 + 20, y0 + 20), fill=TEAL_DARK)
        d.ellipse(box(x0 - 20, y0 - 20, x0 + 20, y0 + 20), outline=INK, width=s(5))

    # --- cup handle (behind cup body) ---
    d.ellipse(box(606, 668, 700, 772), outline=INK, width=s(7))
    d.ellipse(box(614, 676, 692, 764), fill=CUP_CREAM)
    d.ellipse(box(622, 684, 684, 756), outline=INK, width=s(5))

    # --- cup body ---
    d.rounded_rectangle(box(382, 640, 642, 800), radius=s(36),
                        fill=CUP_CREAM, outline=INK, width=s(6))
    # coffee surface
    d.ellipse(box(398, 636, 626, 676), fill=COFFEE, outline=INK, width=s(5))
    # lighter swirl on coffee
    d.arc(box(430, 640, 540, 672), start=200, end=340, fill=COFFEE_LIGHT, width=s(6))
    d.arc(box(500, 644, 600, 672), start=160, end=320, fill=COFFEE_LIGHT, width=s(5))
    # terracotta band with small heart
    d.rectangle(box(382, 712, 642, 756), fill=TERRA)
    d.line([(s(382), s(712)), (s(642), s(712))], fill=INK, width=s(4))
    d.line([(s(382), s(756)), (s(642), s(756))], fill=INK, width=s(4))
    draw_heart(d, 512, 734, 34, (255, 248, 231), outline=INK, width=3)

    # --- hands on the cup ---
    for hx in (398, 626):
        d.ellipse(box(hx - 18, 716 - 18, hx + 18, 716 + 18),
                  fill=TEAL_DARK, outline=INK, width=s(5))

    # --- steam: wavy translucent lines + one heart puff ---
    steam = Image.new("RGBA", (BIG, BIG), (0, 0, 0, 0))
    sd = ImageDraw.Draw(steam)
    wavy_line(sd, 470, 640, 552, 14, 2.0, 7, (255, 255, 255, 150))
    wavy_line(sd, 540, 640, 542, 16, 2.5, 7, (255, 255, 255, 150))
    wavy_line(sd, 600, 640, 558, 12, 2.0, 6, (255, 255, 255, 130))
    img = Image.alpha_composite(img, steam)
    d = ImageDraw.Draw(img)
    # heart-shaped steam puff, just above the cup's right edge (clear of the face)
    puff = Image.new("RGBA", (BIG, BIG), (0, 0, 0, 0))
    pd = ImageDraw.Draw(puff)
    draw_heart(pd, 636, 592, 46, (255, 255, 255, 170))
    img = Image.alpha_composite(img, puff)
    d = ImageDraw.Draw(img)

    # --- coffee beans, bottom-left corner ---
    for (bx, by, ang) in [(150, 900, -25), (215, 938, 15), (120, 948, 40)]:
        bean = Image.new("RGBA", (s(90), s(70)), (0, 0, 0, 0))
        bdraw = ImageDraw.Draw(bean)
        bdraw.ellipse([s(4), s(4), s(86), s(66)], fill=COFFEE, outline=INK, width=s(4))
        bdraw.arc([s(20), s(8), s(70), s(62)], start=250, end=110,
                  fill=COFFEE_LIGHT, width=s(5))
        bean = bean.rotate(ang, resample=Image.BICUBIC, expand=True)
        img.paste(bean, (s(bx) - bean.width // 2, s(by) - bean.height // 2), bean)
    d = ImageDraw.Draw(img)

    # --- floating hearts ---
    draw_heart(d, 210, 250, 46, CORAL, outline=INK, width=4)
    draw_heart(d, 830, 320, 38, CORAL, outline=INK, width=4)

    # --- downscale to 1024x1024 ---
    out = img.convert("RGB").resize((W, H), Image.LANCZOS)
    out.save("entry.png", format="PNG", optimize=True)
    print("saved entry.png")


if __name__ == "__main__":
    main()
