#!/usr/bin/env python3
"""Draw the front page for make.fun's "Today's News in One Image" mini bounty.

One 1024x1024 PNG: a newspaper front page for Sunday 6 December 2026 (UTC).
Every card names its news source and the date on the card itself, as the
bounty requires. Pure Pillow, no network, no randomness: the same bytes
come out on every run.

    python3 tools/make_image.py [out.png]     # default: ../entry.png
"""

import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

# ---------------------------------------------------------------- fonts

F_DIR = "/usr/share/fonts/truetype/noto"
DISPLAY = f"{F_DIR}/NotoSerifDisplay-Black.ttf"
SERIF_B = f"{F_DIR}/NotoSerif-Bold.ttf"
SERIF = f"{F_DIR}/NotoSerif-Regular.ttf"
SERIF_I = f"{F_DIR}/NotoSerif-Italic.ttf"
SANS_B = f"{F_DIR}/NotoSans-Bold.ttf"
SANS = f"{F_DIR}/NotoSans-Regular.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


# ---------------------------------------------------------------- palette

PAPER = (248, 243, 230)
INK = (26, 22, 16)
FAINT = (96, 88, 74)
RED = (163, 30, 30)
RULE = (26, 22, 16)
CARD_LINE = (178, 168, 148)

W, H = 1024, 1024
MARGIN = 26
CW = W - 2 * MARGIN  # content width


# ---------------------------------------------------------------- helpers

def wrap(draw, text, fnt, width):
    """Greedy word wrap to a pixel width; returns a list of lines."""
    lines, cur = [], ""
    for word in text.split():
        trial = f"{cur} {word}".strip()
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def text(draw, xy, s, fnt, fill=INK, anchor="la", spacing=4):
    draw.multiline_text(xy, s, font=fnt, fill=fill, anchor=anchor, spacing=spacing)


def block(draw, x, y, s, fnt, width, fill=INK, leading=1.22, align="left"):
    """Wrapped paragraph; returns the y just past its last line."""
    lines = wrap(draw, s, fnt, width)
    lh = int(fnt.size * leading)
    for i, ln in enumerate(lines):
        if align == "center":
            draw.text((x + width / 2, y + i * lh), ln, font=fnt, fill=fill, anchor="ma")
        else:
            draw.text((x, y + i * lh), ln, font=fnt, fill=fill)
    return y + len(lines) * lh


def hrule(draw, y, x0=MARGIN, x1=W - MARGIN, fill=RULE, wdt=2):
    draw.line([(x0, y), (x1, y)], fill=fill, width=wdt)


def scene_canvas(w, h, top, bottom):
    """A small RGBA image filled with a vertical two-stop gradient."""
    img = Image.new("RGBA", (w, h), top + (255,))
    d = ImageDraw.Draw(img)
    for yy in range(h):
        t = yy / max(1, h - 1)
        c = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3)) + (255,)
        d.line([(0, yy), (w, yy)], fill=c)
    return img


# ---------------------------------------------------------------- scenes
# Each scene draws into an RGBA tile of the given size. Flat shapes only.

def sc_gaza(w, h):
    img = scene_canvas(w, h, (16, 22, 48), (52, 44, 66))
    d = ImageDraw.Draw(img)
    # crescent moon
    d.ellipse([w - 64, 10, w - 28, 46], fill=(238, 230, 200, 255))
    d.ellipse([w - 52, 6, w - 20, 42], fill=(24, 30, 56, 255))
    # rooftops
    base = h
    blocks = [(0, 46, 90), (86, 30, 150), (146, 58, 210), (206, 38, 268),
              (262, 52, 330), (326, 34, 396), (392, 48, 452)]
    for x0, hh, x1 in blocks:
        d.rectangle([x0, base - hh, min(x1, w), base], fill=(10, 12, 22, 255))
        for wy in range(base - hh + 8, base - 10, 14):
            for wx in range(x0 + 7, min(x1, w) - 8, 16):
                if (wx * 7 + wy * 13) % 5 == 0:
                    d.rectangle([wx, wy, wx + 5, wy + 7], fill=(250, 205, 110, 255))
    # burst over the middle block
    cx, cy = int(w * 0.52), int(h * 0.52)
    for r, col in [(46, (255, 120, 40, 110)), (32, (255, 160, 60, 170)),
                   (20, (255, 205, 110, 230)), (10, (255, 240, 190, 255))]:
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col)
    for dx, dy in [(-52, -18), (54, -26), (-38, 26), (44, 22), (0, -52), (-58, 4), (60, 6)]:
        d.line([(cx, cy), (cx + dx, cy + dy)], fill=(255, 170, 80, 200), width=3)
    return img


def sc_ukraine(w, h):
    img = scene_canvas(w, h, (10, 16, 38), (38, 48, 74))
    d = ImageDraw.Draw(img)
    # searchlight beams
    d.polygon([(30, h), (150, 6), (186, 6)], fill=(190, 205, 235, 60))
    d.polygon([(w - 40, h), (w - 170, 2), (w - 138, 2)], fill=(190, 205, 235, 50))
    # drones: small quadcopter silhouettes
    for cx, cy, s in [(120, 30, 13), (210, 18, 10), (262, 42, 12)]:
        d.ellipse([cx - 5, cy - 3, cx + 5, cy + 3], fill=(230, 235, 245, 255))
        for dx, dy in [(-s, -s // 2), (s, -s // 2), (-s, s // 2), (s, s // 2)]:
            d.line([(cx, cy), (cx + dx, cy + dy)], fill=(230, 235, 245, 255), width=2)
            d.ellipse([cx + dx - 3, cy + dy - 2, cx + dx + 3, cy + dy + 2],
                      outline=(230, 235, 245, 255), width=1)
    # skyline
    for x0, hh, x1 in [(0, 26, 70), (64, 36, 128), (122, 22, 196), (190, 32, 252), (246, 24, 312)]:
        d.rectangle([x0, h - hh, min(x1, w), h], fill=(6, 8, 18, 255))
    return img


def sc_congo(w, h):
    img = scene_canvas(w, h, (150, 196, 150), (96, 148, 92))
    d = ImageDraw.Draw(img)
    d.ellipse([w - 58, 6, w - 26, 38], fill=(252, 224, 130, 255))  # sun
    d.polygon([(0, h), (0, int(h * 0.55)), (int(w * 0.45), int(h * 0.34)),
               (int(w * 0.72), int(h * 0.6)), (w, int(h * 0.42)), (w, h)],
              fill=(70, 122, 66, 255))  # hills
    d.polygon([(0, h), (int(w * 0.4), int(h * 0.72)), (w, int(h * 0.78)), (w, h)],
              fill=(150, 128, 96, 255))  # road
    # truck carrying a supply crate
    tx, ty = int(w * 0.34), int(h * 0.52)
    d.rectangle([tx, ty, tx + 96, ty + 30], fill=(238, 236, 228, 255), outline=(60, 60, 60, 255), width=2)
    d.rectangle([tx + 96, ty + 8, tx + 122, ty + 30], fill=(70, 96, 140, 255))
    d.rectangle([tx + 102, ty + 12, tx + 116, ty + 22], fill=(190, 220, 245, 255))
    d.rectangle([tx + 40, ty + 6, tx + 50, ty + 24], fill=(200, 40, 40, 255))  # cross
    d.rectangle([tx + 33, ty + 12, tx + 57, ty + 18], fill=(200, 40, 40, 255))
    for wx in (tx + 18, tx + 100):
        d.ellipse([wx, ty + 26, wx + 16, ty + 42], fill=(30, 30, 30, 255))
    return img


def sc_gambia(w, h):
    img = scene_canvas(w, h, (240, 234, 214), (226, 216, 192))
    d = ImageDraw.Draw(img)
    # flag stripes down the left edge (red / blue / green)
    for i, col in enumerate([(206, 42, 48, 255), (44, 62, 138, 255), (44, 128, 64, 255)]):
        d.rectangle([10, 10 + i * 18, 34, 24 + i * 18], fill=col)
    d.rectangle([10, 8, 13, h - 8], fill=(90, 80, 60, 255))
    # ballot box and paper
    bx, by = int(w * 0.42), int(h * 0.38)
    d.rectangle([bx, by, bx + 120, by + 52], fill=(120, 88, 52, 255))
    d.rectangle([bx + 8, by + 8, bx + 112, by + 16], fill=(52, 38, 22, 255))
    d.polygon([(bx + 34, by - 26), (bx + 86, by - 26), (bx + 78, by + 4), (bx + 42, by + 4)],
              fill=(252, 250, 244, 255), outline=(120, 115, 100, 255))
    # big tick on the paper
    d.line([(bx + 48, by - 14), (bx + 58, by - 4), (bx + 76, by - 22)],
           fill=(30, 130, 60, 255), width=4)
    return img


def sc_capitol(w, h):
    img = scene_canvas(w, h, (196, 214, 232), (150, 172, 200))
    d = ImageDraw.Draw(img)
    cx = int(w * 0.34)
    # dome building
    d.rectangle([cx - 78, h - 26, cx + 78, h], fill=(238, 238, 240, 255))
    d.pieslice([cx - 52, h - 78, cx + 52, h - 8], 180, 360, fill=(238, 238, 240, 255))
    d.rectangle([cx - 4, h - 92, cx + 4, h - 66], fill=(238, 238, 240, 255))
    for i in range(-3, 4):
        d.rectangle([cx + i * 20 - 3, h - 24, cx + i * 20 + 3, h - 4], fill=(120, 132, 150, 255))
    # atom mark to the right
    ax, ay = int(w * 0.76), int(h * 0.46)
    layer = Image.new("RGBA", (120, 120), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    ld.ellipse([10, 42, 110, 78], outline=(163, 30, 30, 255), width=4)
    layer_r = layer.rotate(60, resample=Image.BILINEAR, center=(60, 60))
    layer_l = layer.rotate(-60, resample=Image.BILINEAR, center=(60, 60))
    img.alpha_composite(layer, (ax - 60, ay - 60))
    img.alpha_composite(layer_r, (ax - 60, ay - 60))
    img.alpha_composite(layer_l, (ax - 60, ay - 60))
    d = ImageDraw.Draw(img)
    d.ellipse([ax - 6, ay - 6, ax + 6, ay + 6], fill=(163, 30, 30, 255))
    return img


def sc_mh370(w, h):
    img = scene_canvas(w, h, (170, 205, 228), (52, 106, 156))
    d = ImageDraw.Draw(img)
    # wave strokes
    for row in range(3):
        yy = int(h * (0.58 + row * 0.15))
        for x0 in range(-10, w, 46):
            d.arc([x0, yy, x0 + 34, yy + 14], 180, 360, fill=(225, 240, 250, 200), width=2)
    # search vessel
    sx, sy = int(w * 0.16), int(h * 0.34)
    d.polygon([(sx, sy + 18), (sx + 96, sy + 18), (sx + 82, sy + 32), (sx + 12, sy + 32)],
              fill=(30, 40, 58, 255))
    d.rectangle([sx + 30, sy + 2, sx + 62, sy + 18], fill=(235, 238, 240, 255))
    d.line([(sx + 74, sy + 16), (sx + 74, sy - 12)], fill=(30, 40, 58, 255), width=3)
    # sonar arcs under the hull
    for r in (16, 30, 44):
        d.arc([sx + 74 - r, sy + 34 - r // 3, sx + 74 + r, sy + 34 + r], 20, 160,
              fill=(250, 220, 120, 230), width=2)
    # small plane, high right
    px, py = int(w * 0.8), int(h * 0.2)
    d.polygon([(px, py), (px + 30, py + 6), (px, py + 10)], fill=(240, 244, 248, 255))
    d.polygon([(px + 4, py + 2), (px - 8, py - 8), (px - 2, py + 4)], fill=(240, 244, 248, 255))
    return img


def sc_london(w, h):
    img = scene_canvas(w, h, (238, 214, 178), (206, 178, 150))
    d = ImageDraw.Draw(img)
    d.ellipse([18, 8, 52, 42], fill=(250, 200, 96, 255))  # sun
    # needle tower (the far skyline they left behind)
    tx = int(w * 0.78)
    d.polygon([(tx - 16, h), (tx, 6), (tx + 16, h)], fill=(120, 110, 128, 255))
    d.ellipse([tx - 9, 34, tx + 9, 50], outline=(240, 240, 240, 255), width=2)
    # rooftops in front
    for x0, hh, x1 in [(0, 22, 84), (78, 30, 168), (162, 20, 240)]:
        d.rectangle([x0, h - hh, min(x1, w), h], fill=(88, 66, 54, 255))
        d.polygon([(x0 - 4, h - hh), (x0 + (min(x1, w) - x0) // 2, h - hh - 12),
                   (min(x1, w) + 4, h - hh)], fill=(64, 48, 40, 255))
    # plane coming home
    px, py = int(w * 0.3), int(h * 0.3)
    d.polygon([(px, py), (px + 52, py + 8), (px + 4, py + 14)], fill=(246, 248, 250, 255))
    d.polygon([(px + 10, py + 4), (px - 6, py - 12), (px + 2, py + 6)], fill=(246, 248, 250, 255))
    d.line([(px - 14, py - 2), (px - 40, py - 8)], fill=(255, 255, 255, 160), width=3)
    return img


# ---------------------------------------------------------------- page

def source_line(draw, x, y, s, width):
    draw.text((x, y), s, font=font(SANS_B, 15), fill=RED)


def card(draw, page, x, y, w, hgt, scene_fn, kicker, headline, caption, source):
    tile = scene_fn(w, 54)
    page.paste(tile, (x, y))
    draw.rectangle([x, y, x + w - 1, y + hgt - 1], outline=CARD_LINE, width=1)
    cy = y + 61
    draw.text((x + 10, cy), kicker, font=font(SANS_B, 15), fill=RED)
    cy += 20
    cy = block(draw, x + 10, cy, headline, font(SERIF_B, 22), w - 20, leading=1.16)
    cy += 3
    block(draw, x + 10, cy, caption, font(SERIF, 16), w - 20, leading=1.2)
    source_line(draw, x + 10, y + hgt - 23, source, w - 20)


def main():
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "entry.png"
    page = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(page)

    # ---- masthead
    d.text((MARGIN, 18), "SUNDAY · 6 DECEMBER 2026", font=font(SANS_B, 17), fill=INK)
    d.text((W - MARGIN, 18), "WORLD EDITION · ONE PAGE, ONE DAY", font=font(SANS_B, 17),
           fill=INK, anchor="ra")
    hrule(d, 46, wdt=3)
    name = "THE DAILY WIRE"
    mast_font = font(DISPLAY, 76)
    size = 76
    while size > 10 and d.textlength(name, font=mast_font) > CW:
        size -= 2
        mast_font = font(DISPLAY, size)
    d.text((W // 2, 56), name, font=mast_font, fill=INK, anchor="ma")
    hrule(d, 140, wdt=1)
    hrule(d, 144, wdt=3)
    d.text((W // 2, 150), "The world news of Sunday 6 December 2026, as reported that day — every story credited on its card",
           font=font(SERIF_I, 17), fill=FAINT, anchor="ma")

    # ---- lead story
    ly = 176
    d.text((MARGIN, ly), "LEAD STORY · GAZA", font=font(SANS_B, 19), fill=RED)
    ly += 28
    ly = block(d, MARGIN, ly,
               "Israel Says It Killed Hamas's Military Chief in Overnight Strike on Gaza City",
               font(SERIF_B, 43), CW, leading=1.14)
    ly += 6
    tile = sc_gaza(CW, 88)
    page.paste(tile, (MARGIN, ly))
    d = ImageDraw.Draw(page)
    ly += 96
    ly = block(d, MARGIN, ly,
               "The Israeli military said on Sunday that an overnight strike on a residential apartment "
               "killed Nafez Sabih, the fifth commander to lead Hamas's military wing since the war began "
               "in October 2023. Hospital sources said four people were killed and nine injured; Hamas had "
               "not confirmed the claim.",
               font(SERIF, 19), CW, leading=1.22)
    ly += 4
    source_line(d, MARGIN, ly, "REUTERS · BBC — 6 DECEMBER 2026", CW)
    ly += 26
    hrule(d, ly, wdt=2)

    # ---- card grid: 3 columns x 2 rows
    gap = 16
    cw3 = (CW - 2 * gap) // 3
    row_h = 230
    gy = ly + 12
    cards = [
        (sc_ukraine, "UKRAINE",
         "Russia's Drone Barrage Injures 24 in Zaporizhzhia",
         "Kyiv says 117 of 127 drones launched overnight were downed.",
         "UNITED24 MEDIA — 6 DECEMBER 2026"),
        (sc_congo, "DR CONGO",
         "Ebola Supply Workers Killed in Congo Attack",
         "Two Ebola-supply workers were killed in an armed attack, WHO said.",
         "REUTERS — 6 DECEMBER 2026"),
        (sc_gambia, "THE GAMBIA",
         "Barrow Leads Gambia Count as Results Roll In",
         "With two-thirds declared, Barrow led on 49.9%; Darboe had 27.9%.",
         "IEC VIA ALKAMBA TIMES — 6 DEC 2026"),
        (sc_capitol, "WASHINGTON",
         "Congress Has Days to Block Saudi Nuclear Deal",
         "Trump's 30-year nuclear pact takes effect 13 December unless blocked.",
         "REUTERS — 6 DECEMBER 2026"),
        (sc_mh370, "MALAYSIA",
         "Search for Missing Flight MH370 Resumes",
         "The hunt for the jet missing 12 years resumed Sunday, families said.",
         "REUTERS — 6 DECEMBER 2026"),
        (sc_london, "LONDON",
         "Two Britons Home After 18 Years in Dubai Jail",
         "Ryan Cornelius, 72, and Charles Ridley were freed after 18 years.",
         "BBC — 6 DECEMBER 2026"),
    ]
    for i, (fn, kick, head, cap, src) in enumerate(cards):
        cx = MARGIN + (i % 3) * (cw3 + gap)
        cyy = gy + (i // 3) * (row_h + gap)
        card(d, page, cx, cyy, cw3, row_h, fn, kick, head, cap, src)
        d = ImageDraw.Draw(page)

    # ---- closing line
    fy = gy + 2 * row_h + gap + 10
    hrule(d, fy, wdt=1)
    d.text((W // 2, fy + 8),
           "Every story on this page was reported on Sunday 6 December 2026 · Sources are credited on each card",
           font=font(SANS, 15), fill=FAINT, anchor="ma")

    page.save(out, format="PNG", optimize=True)
    print(f"wrote {out} ({out.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
