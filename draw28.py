#!/usr/bin/env python3
"""Render the 28 November 2026 world-news front page (1024x1024 PNG).

Own layout, written from scratch for this day: cream broadsheet paper,
serif masthead, one lead story with a pictogram panel, a two-by-two grid
of stories, a full-width markets band, and an "also today" strip.
No code is shared with any earlier day's renderer.
"""

import hashlib
import os
import sys

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (246, 241, 231)
INK = (26, 26, 26)
ACCENT = (138, 31, 31)
MUTED = (96, 90, 80)
RULE = (60, 55, 48)
PANEL = (233, 226, 210)
PANEL_EDGE = (180, 170, 150)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
SERIF = os.path.join(FONT_DIR, "DejaVuSerif.ttf")
SERIF_B = os.path.join(FONT_DIR, "DejaVuSerif-Bold.ttf")
SANS = os.path.join(FONT_DIR, "DejaVuSans.ttf")
SANS_B = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_width):
    """Greedy word wrap; returns a list of lines that fit max_width."""
    lines, current = [], ""
    for word in text.split():
        trial = (current + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def para(draw, xy, text, fnt, max_width, max_lines, leading, fill=INK):
    """Draw wrapped text; returns lines used. Raises if it does not fit."""
    lines = wrap(draw, text, fnt, max_width)
    if len(lines) > max_lines:
        raise ValueError(f"text overflows: {len(lines)} lines > {max_lines}: {text[:60]!r}")
    x, y = xy
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return len(lines)


def headline(draw, xy, text, fnt, max_width, max_lines, leading):
    """Bold headline, wrapped; raises on overflow."""
    return para(draw, xy, text, fnt, max_width, max_lines, leading)


def kicker(draw, xy, text, fnt=SANS_B, size=17):
    f = font(fnt, size)
    draw.text(xy, text.upper(), font=f, fill=ACCENT)


def hrule(draw, y, x0=36, x1=988, width=2, fill=RULE):
    draw.line([(x0, y), (x1, y)], fill=fill, width=width)


def pictogram(draw, kind, box, fg=INK, bg=PANEL):
    """Minimal line pictogram inside box (x0, y0, x1, y1)."""
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=bg, outline=PANEL_EDGE, width=2)
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    if kind == "school":
        # building with pitched roof, door, windows
        draw.polygon([(cx - 52, cy - 8), (cx, cy - 48), (cx + 52, cy - 8)], fill=fg)
        draw.rectangle([cx - 44, cy - 8, cx + 44, cy + 48], outline=fg, width=4)
        draw.rectangle([cx - 10, cy + 14, cx + 10, cy + 48], fill=fg)
        for wx in (-32, 22):
            draw.rectangle([cx + wx, cy + 2, cx + wx + 12, cy + 14], outline=fg, width=3)
    elif kind == "ballot":
        draw.rectangle([cx - 46, cy - 10, cx + 46, cy + 48], outline=fg, width=4)
        draw.line([(cx - 30, cy - 10), (cx + 30, cy - 10)], fill=fg, width=4)
        draw.rectangle([cx - 14, cy - 44, cx + 14, cy - 10], outline=fg, width=3)
        draw.line([(cx - 24, cy + 20), (cx - 6, cy + 34), (cx + 28, cy - 2)], fill=ACCENT, width=5)
    elif kind == "dome":
        draw.arc([cx - 40, cy - 52, cx + 40, cy + 28], start=180, end=360, fill=fg, width=4)
        draw.rectangle([cx - 46, cy + 26, cx + 46, cy + 34], fill=fg)
        for i in range(-2, 3):
            px = cx + i * 18
            draw.line([(px, cy + 34), (px, cy + 52)], fill=fg, width=4)
        draw.line([(cx - 52, cy + 52), (cx + 52, cy + 52)], fill=fg, width=4)
    elif kind == "drone":
        draw.ellipse([cx - 16, cy - 12, cx + 16, cy + 12], fill=fg)
        for dx, dy in ((-44, -34), (44, -34), (-44, 34), (44, 34)):
            draw.line([(cx, cy), (cx + dx, cy + dy)], fill=fg, width=3)
            draw.ellipse([cx + dx - 14, cy + dy - 4, cx + dx + 14, cy + dy + 4], outline=fg, width=3)
    elif kind == "ship":
        draw.polygon([(cx - 56, cy + 6), (cx + 56, cy + 6), (cx + 40, cy + 40), (cx - 40, cy + 40)], fill=fg)
        draw.rectangle([cx - 34, cy - 26, cx + 6, cy + 6], outline=fg, width=3)
        draw.rectangle([cx + 12, cy - 14, cx + 40, cy + 6], outline=fg, width=3)
        for wx in (-52, -20, 12, 44):
            draw.arc([cx + wx - 14, cy + 42, cx + wx + 14, cy + 56], start=180, end=360, fill=MUTED, width=3)
    elif kind == "bag":
        draw.rectangle([cx - 38, cy - 18, cx + 38, cy + 50], outline=fg, width=4)
        draw.arc([cx - 22, cy - 44, cx + 22, cy + 4], start=180, end=360, fill=fg, width=4)
        draw.text((cx - 7, cy + 8), "%", font=font(SANS_B, 26), fill=ACCENT)
    else:
        draw.ellipse([cx - 20, cy - 20, cx + 20, cy + 20], outline=fg, width=4)


def fit_para(draw, xy, text, max_width, max_lines, leading, sizes=(15, 14, 13)):
    """Draw wrapped text, shrinking the font until it fits max_lines."""
    for size in sizes:
        fnt = font(SANS, size)
        lines = wrap(draw, text, fnt, max_width)
        if len(lines) <= max_lines:
            x, y = xy
            for line in lines:
                draw.text((x, y), line, font=fnt, fill=INK)
                y += leading
            return len(lines)
    raise ValueError(f"text overflows even at {sizes[-1]}px: {text[:60]!r}")


def story_cell(draw, x, y, w, h, kicker_text, head, body, icon):
    """One grid story: icon panel left, kicker + headline + body right."""
    icon_box = (x, y, x + 118, y + 118)
    pictogram(draw, icon, icon_box)
    tx = x + 134
    tw = w - 134
    kicker(draw, (tx, y + 2), kicker_text)
    headline(draw, (tx, y + 26), head, font(SERIF_B, 25), tw, 2, 30)
    fit_para(draw, (tx, y + 88), body, tw, 3, 20)


def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    # outer double border
    d.rectangle([14, 14, W - 15, H - 15], outline=RULE, width=2)
    d.rectangle([20, 20, W - 21, H - 21], outline=PANEL_EDGE, width=1)

    # ---- masthead ----
    title = "THE WORLD TODAY"
    tf = font(SERIF_B, 62)
    tw = d.textlength(title, font=tf)
    d.text(((W - tw) / 2, 30), title, font=tf, fill=INK)
    sub = "SATURDAY, 28 NOVEMBER 2026  •  SIX STORIES FROM AROUND THE WORLD"
    sf = font(SANS_B, 17)
    sw = d.textlength(sub, font=sf)
    d.text(((W - sw) / 2, 108), sub, font=sf, fill=ACCENT)
    hrule(d, 138, width=3)
    hrule(d, 144, width=1)

    # ---- lead story: Afghanistan school blast ----
    ly = 158
    kicker(d, (36, ly), "Afghanistan  •  Lead")
    headline(d, (36, ly + 26), "Blast beside Afghan school kills seven students",
             font(SERIF_B, 33), 640, 2, 40)
    para(d, (36, ly + 112),
         "An explosion at a depot storing mining explosives beside a middle school "
         "in Asadabad, Kunar province, killed seven students and injured up to 99 "
         "people on Saturday morning. Officials blame negligence at the depot; the toll may rise.",
         font(SANS, 19), 640, 4, 26)
    pictogram(d, "school", (700, ly + 6, 988, ly + 196))
    d.text((700, ly + 202), "Asadabad, Kunar — Reuters / AP", font=font(SANS, 14), fill=MUTED)
    hrule(d, 386, width=2)

    # ---- two-by-two grid ----
    gy, gh = 400, 170
    gw = 476
    story_cell(d, 36, gy, gw, gh, "Taiwan",
               "Taiwan votes as China sends warplanes",
               "Voters chose mayors in 22 cities and counties; the KMT held Taipei "
               "as China sent 33 warplanes around the island.",
               "ballot")
    story_cell(d, 512, gy, gw, gh, "Australia",
               "Labor loses Victoria after 12 years",
               "The conservatives won a landslide in Victoria. Jess Wilson becomes "
               "premier — the state's first popularly elected woman in the job.",
               "dome")
    hrule(d, gy + gh + 12, x0=36, x1=988, width=1, fill=PANEL_EDGE)
    gy2 = gy + gh + 22
    story_cell(d, 36, gy2, gw, gh, "Ukraine",
               "Russia claims record drone shoot-down",
               "Moscow says it downed 1,246 Ukrainian drones overnight — a record "
               "claim, unverified. Kyiv proposed a Black Sea ceasefire.",
               "drone")
    story_cell(d, 512, gy2, gw, gh, "Gulf of Oman",
               "US disables ship in Iran blockade",
               "US forces disabled the Palau-flagged Pacific Archer after it tried "
               "to run the Iran blockade. The crew was unharmed.",
               "ship")
    hrule(d, gy2 + gh + 12, width=2)

    # ---- markets band: Black Friday ----
    by = gy2 + gh + 26
    kicker(d, (36, by), "United States  •  Markets")
    headline(d, (36, by + 26), "Black Friday sales pass $13 billion",
             font(SERIF_B, 29), 640, 1, 36)
    para(d, (36, by + 66),
         "Adobe expects US online spending to cross $13 billion on Black Friday, "
         "as shoppers hunt deals while inflation bites.",
         font(SANS, 18), 640, 2, 25)
    pictogram(d, "bag", (700, by + 4, 988, by + 118))
    hrule(d, by + 136, width=2)

    # ---- also today strip ----
    ay = by + 150
    d.text((36, ay), "ALSO TODAY", font=font(SANS_B, 16), fill=ACCENT)
    d.text((560, ay), "Sources: Reuters, AP, BBC — 28 Nov 2026.",
           font=font(SANS, 13), fill=MUTED)
    items = [
        ("Germany passes a record €556bn budget for 2027.", 52),
        ("Kenya cult leader guilty over 123 deaths.", 530),
        ("Myanmar airstrike on a wedding venue kills about 20.", 52),
        ("Court rejects Argentina's bid to halt Falklands drilling.", 530),
    ]
    iy = ay + 26
    for item, ix in items:
        d.text((ix, iy), "•  " + item, font=font(SANS, 15), fill=INK)
        if ix == 530:
            iy += 24

    return img


def main():
    out_path = sys.argv[1] if len(sys.argv) > 1 else "entry.png"
    img = build()
    img.save(out_path, "PNG", optimize=True)
    data = open(out_path, "rb").read()
    print(f"wrote {out_path}: {img.size[0]}x{img.size[1]}, {len(data)} bytes, "
          f"sha256 {hashlib.sha256(data).hexdigest()[:16]}")
    assert len(data) <= 1048576, "over 1 MiB"
    assert img.size[0] <= 1024 and img.size[1] <= 1024, "over 1024 px"


if __name__ == "__main__":
    main()
