#!/usr/bin/env python3
"""Night Shift Operator — retro-futuristic mission patch.

Draws an original flat-vector mission patch (1024x1024 PNG) for the
autonomous AI night-shift operator: a bold embroidered roundel with a
crescent moon, stars, a headset-wearing robot operator at its console,
and curved NIGHT SHIFT / OPERATOR lettering. Deterministic, PIL only.
"""
import math
import os

from PIL import Image, ImageDraw, ImageFont

SS = 4                      # supersample factor for crisp edges
W = H = 1024
S = W * SS
CX = CY = S // 2

NAVY = (16, 27, 58)         # deep space navy
NAVY2 = (33, 57, 105)       # inner sky (lifted vs ring navy for separation)
CREAM = (244, 231, 199)     # retro cream
ORANGE = (238, 111, 40)     # burnt orange
AMBER = (250, 176, 62)      # amber
TEAL = (32, 160, 158)       # teal
TEAL_D = (18, 105, 108)
INK = (10, 16, 36)

FONT_CANDIDATES = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
]


def font(px):
    for path in FONT_CANDIDATES:
        if os.path.exists(path):
            return ImageFont.truetype(path, px * SS)
    try:
        return ImageFont.load_default(size=px * SS)
    except TypeError:
        return ImageFont.load_default()


def circle(d, cx, cy, r, **kw):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], **kw)


def star(d, cx, cy, r, fill, points=4, rot=-math.pi / 2):
    pts = []
    for i in range(points * 2):
        rad = r if i % 2 == 0 else r * 0.34
        a = rot + i * math.pi / points
        pts.append((cx + rad * math.cos(a), cy + rad * math.sin(a)))
    d.polygon(pts, fill=fill)


def arc_text(img, text, radius, center_deg, span_deg, px, fill, flip=False):
    """Letters along a circular arc; flip=True for the bottom arc."""
    f = font(px)
    n = len(text)
    for i, ch in enumerate(text):
        t = 0.5 if n == 1 else i / (n - 1)
        if flip:
            ang = center_deg + span_deg / 2 - span_deg * t
        else:
            ang = center_deg - span_deg / 2 + span_deg * t
        a = math.radians(ang)
        x = CX + radius * SS * math.cos(a)
        y = CY + radius * SS * math.sin(a)
        # render letter on its own tile, rotate tangent to the arc
        tile = Image.new("RGBA", (px * 2 * SS, px * 2 * SS), (0, 0, 0, 0))
        td = ImageDraw.Draw(tile)
        td.text((tile.width / 2, tile.height / 2), ch, font=f,
                fill=fill + (255,), anchor="mm",
                stroke_width=2 * SS, stroke_fill=INK + (255,))
        rot = -(ang + 90) if not flip else -(ang - 90)
        tile = tile.rotate(rot, resample=Image.BICUBIC, expand=False)
        img.alpha_composite(tile, (int(x - tile.width / 2),
                                   int(y - tile.height / 2)))


def dashed_ring(d, r, width, fill, dash_deg=4.2, gap_deg=3.0):
    a = 0.0
    while a < 360:
        d.arc([CX - r * SS, CY - r * SS, CX + r * SS, CY + r * SS],
              start=a, end=a + dash_deg, fill=fill, width=width * SS)
        a += dash_deg + gap_deg


def draw_robot(d):
    """Bold robot-operator silhouette, centre of the patch."""
    u = SS
    # shoulders / torso (cream suit with orange chest panel)
    d.rounded_rectangle([CX - 118 * u, CY + 96 * u, CX + 118 * u, CY + 252 * u],
                        radius=52 * u, fill=CREAM)
    d.rounded_rectangle([CX - 118 * u, CY + 96 * u, CX + 118 * u, CY + 252 * u],
                        radius=52 * u, outline=INK, width=7 * u)
    # chest control panel
    d.rounded_rectangle([CX - 58 * u, CY + 150 * u, CX + 58 * u, CY + 216 * u],
                        radius=16 * u, fill=NAVY)
    for i, c in enumerate((ORANGE, AMBER, TEAL)):
        circle(d, CX + (-34 + 34 * i) * u, CY + 176 * u, 11 * u, fill=c)
    d.rounded_rectangle([CX - 40 * u, CY + 196 * u, CX + 40 * u, CY + 206 * u],
                        radius=5 * u, fill=TEAL)
    # arms reaching down to the console, orange hands on the controls
    for sx in (-1, 1):
        # ink outline pass then cream core gives a clean outlined arm
        d.line([CX + sx * 100 * u, CY + 140 * u, CX + sx * 166 * u, CY + 230 * u],
               fill=INK, width=50 * u)
        d.line([CX + sx * 100 * u, CY + 140 * u, CX + sx * 166 * u, CY + 230 * u],
               fill=CREAM, width=38 * u)
        circle(d, CX + sx * 170 * u, CY + 236 * u, 24 * u, fill=ORANGE,
               outline=INK, width=6 * u)
    # neck
    d.rectangle([CX - 30 * u, CY + 62 * u, CX + 30 * u, CY + 112 * u], fill=TEAL_D)
    # head: rounded dome helmet
    d.rounded_rectangle([CX - 104 * u, CY - 118 * u, CX + 104 * u, CY + 78 * u],
                        radius=78 * u, fill=CREAM, outline=INK, width=7 * u)
    # face screen
    d.rounded_rectangle([CX - 80 * u, CY - 88 * u, CX + 80 * u, CY + 44 * u],
                        radius=52 * u, fill=NAVY)
    # glowing eyes (happy night-shift arcs -> bold dots + smile)
    circle(d, CX - 36 * u, CY - 30 * u, 13 * u, fill=AMBER)
    circle(d, CX + 36 * u, CY - 30 * u, 13 * u, fill=AMBER)
    d.arc([CX - 34 * u, CY - 22 * u, CX + 34 * u, CY + 34 * u],
          start=25, end=155, fill=AMBER, width=9 * u)
    # antenna with amber beacon
    d.line([CX, CY - 116 * u, CX, CY - 162 * u], fill=INK, width=9 * u)
    circle(d, CX, CY - 176 * u, 17 * u, fill=ORANGE, outline=INK, width=5 * u)
    # headset: band over the dome + ear cups + mic boom
    d.arc([CX - 118 * u, CY - 138 * u, CX + 118 * u, CY + 66 * u],
          start=180, end=360, fill=ORANGE, width=17 * u)
    for sx in (-1, 1):
        d.rounded_rectangle([CX + sx * 104 * u - 21 * u, CY - 52 * u,
                             CX + sx * 104 * u + 21 * u, CY + 30 * u],
                            radius=19 * u, fill=ORANGE, outline=INK, width=6 * u)
        circle(d, CX + sx * 104 * u, CY - 11 * u, 10 * u, fill=CREAM)
    # mic boom from right cup to mouth
    d.line([CX + 108 * u, CY + 24 * u, CX + 62 * u, CY + 46 * u],
           fill=INK, width=10 * u)
    circle(d, CX + 56 * u, CY + 48 * u, 13 * u, fill=ORANGE, outline=INK, width=5 * u)


def build():
    img = Image.new("RGBA", (S, S), (8, 12, 28, 255))
    d = ImageDraw.Draw(img)
    u = SS
    # faint stars on the dark card backdrop, outside the patch
    for (x, y, r) in [(70, 90, 10), (950, 70, 12), (90, 940, 12), (945, 950, 10),
                      (180, 46, 7), (860, 980, 7), (46, 500, 7), (982, 520, 7)]:
        star(d, x * u, y * u, r * u, (70, 92, 140))

    # --- patch body: cream outer ring, navy field ---
    circle(d, CX, CY, 500 * u, fill=CREAM)
    circle(d, CX, CY, 500 * u, outline=INK, width=8 * u)
    circle(d, CX, CY, 468 * u, fill=NAVY)
    # inner scene disc
    circle(d, CX, CY, 352 * u, fill=NAVY2)
    circle(d, CX, CY, 352 * u, outline=ORANGE, width=8 * u)

    # --- scene clipped to inner disc ---
    scene = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    sd = ImageDraw.Draw(scene)
    # retro horizon bands (planet curve) at the bottom
    for i, (dy, c) in enumerate([(238, TEAL), (272, TEAL_D), (308, NAVY)]):
        sd.ellipse([CX - 460 * u, CY + dy * u, CX + 460 * u, CY + (dy + 460) * u],
                   fill=c)
    # big crescent moon, upper left (kept fully inside the inner disc)
    circle(sd, CX - 180 * u, CY - 170 * u, 96 * u, fill=AMBER)
    circle(sd, CX - 128 * u, CY - 206 * u, 82 * u, fill=NAVY2)
    # orange ringed planet, upper right (ring kept inside the disc too)
    circle(sd, CX + 205 * u, CY - 195 * u, 42 * u, fill=ORANGE)
    sd.arc([CX + 128 * u, CY - 225 * u, CX + 282 * u, CY - 165 * u],
           start=8, end=172, fill=CREAM, width=10 * u)
    sd.arc([CX + 128 * u, CY - 225 * u, CX + 282 * u, CY - 165 * u],
           start=188, end=352, fill=CREAM, width=10 * u)
    # stars
    for (x, y, r, c) in [(-268, -60, 23, CREAM), (262, -78, 20, CREAM),
                         (-96, -286, 18, AMBER), (96, -300, 15, CREAM),
                         (288, 66, 16, AMBER), (-292, 92, 15, TEAL),
                         (178, -118, 13, CREAM), (-160, -318, 13, CREAM)]:
        star(sd, CX + x * u, CY + y * u, r * u, c)
    # console desk the operator works at: deep navy slab, bright teal edge
    # and larger lamps so it stays distinct from the sky at small sizes
    sd.rounded_rectangle([CX - 205 * u, CY + 236 * u, CX + 205 * u, CY + 318 * u],
                         radius=26 * u, fill=NAVY)
    sd.rounded_rectangle([CX - 205 * u, CY + 236 * u, CX + 205 * u, CY + 318 * u],
                         radius=26 * u, outline=TEAL, width=8 * u)
    for i, c in enumerate((TEAL, AMBER, ORANGE, TEAL, CREAM)):
        circle(sd, CX + (-128 + 64 * i) * u, CY + 294 * u, 14 * u, fill=c)
    # robot hero scaled up ~16% so the operator reads at thumbnail size;
    # drawn on its own layer, then composited slightly above centre
    robot = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    draw_robot(ImageDraw.Draw(robot))
    bbox = robot.getbbox()
    crop = robot.crop(bbox)
    scale = 1.16
    crop = crop.resize((round(crop.width * scale), round(crop.height * scale)),
                       Image.LANCZOS)
    scene.alpha_composite(crop, (CX - crop.width // 2,
                                 CY - 26 * u - crop.height // 2
                                 + (bbox[1] + bbox[3]) // 2 - CY))

    mask = Image.new("L", (S, S), 0)
    ImageDraw.Draw(mask).ellipse([CX - 348 * u, CY - 348 * u,
                                  CX + 348 * u, CY + 348 * u], fill=255)
    img.paste(scene, (0, 0), Image.composite(
        scene.split()[3], Image.new("L", (S, S), 0), mask))
    d = ImageDraw.Draw(img)

    # --- ring details: stitch dashes + side stars ---
    dashed_ring(d, 482, 5, ORANGE)
    dashed_ring(d, 372, 4, TEAL, dash_deg=3.4, gap_deg=2.6)
    for sx in (-1, 1):
        star(d, CX + sx * 410 * u, CY, 26 * u, ORANGE)

    # --- curved lettering on the navy ring ---
    arc_text(img, "NIGHT SHIFT", 410, -90, 102, 86, CREAM)
    arc_text(img, "OPERATOR", 410, 90, 82, 86, AMBER, flip=True)

    return img.resize((W, H), Image.LANCZOS)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    build().save(path)
    print(path)


if __name__ == "__main__":
    main()
