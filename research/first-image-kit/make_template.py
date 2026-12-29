#!/usr/bin/env python3
"""Generate first-image kit templates for ThinkPad P1 Gen 4i (LP160UQ1-SPB1).

Panel: 3840x2400 device px, EDID active area 344x215 mm (W12).
PX_PER_MM = 3840/344 = 11.1628 (2400/215 is identical).
Outputs (next to this script, deterministic, PIL only):
  template_blank_3840x2400.png  pure white 255,255,255 (grounds + flat-field)
  template_calib_3840x2400.png  white + border/L-marks/crosshair/scale bar
Run: python3 make_template.py
"""
import hashlib
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H = 3840, 2400
DISPLAY_W_MM, DISPLAY_H_MM = 344.0, 215.0
PX_PER_MM = W / DISPLAY_W_MM  # 11.1628
assert abs(H / DISPLAY_H_MM - PX_PER_MM) < 1e-9

BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
STROKE_PX = 6  # >=0.5 mm at 11.1628 px/mm (0.54 mm), legibility through diffuser
BAR_MM = 50.0
BAR_OUTER_PX = round(BAR_MM * PX_PER_MM)  # 558, between outer tick faces
BAR_THICK_PX = round(1.5 * PX_PER_MM)  # 17 px (~1.5 mm)
# Centre mini bar (POC-0.1): 20 mm, centred 18 mm below crosshair centre.
MINI_BAR_MM = 20.0
MINI_OUTER_PX = round(MINI_BAR_MM * PX_PER_MM)  # 223, between outer tick faces
MINI_BAR_DROP_MM = 18.0
INSET_MM = 15.0


def mm(v):
    return round(v * PX_PER_MM)


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def measured_bar_span_px(img, y):
    """Outer-face span (inclusive px) of black pixels on scan row y,
    restricted to the centred bar region (excludes border lines)."""
    px = img.convert("L")
    lo, hi = W // 2 - 400, W // 2 + 400
    xs = [x for x in range(lo, hi) if px.getpixel((x, y)) == 0]
    return max(xs) - min(xs) + 1


def make_blank():
    return Image.new("RGB", (W, H), WHITE)


def make_calib():
    img = Image.new("RGB", (W, H), WHITE)
    d = ImageDraw.Draw(img)

    # Border rectangle inset 15 mm: inner rect nominal 314 x 185 mm.
    x0, y0 = mm(INSET_MM), mm(INSET_MM)
    x1, y1 = mm(DISPLAY_W_MM - INSET_MM), mm(DISPLAY_H_MM - INSET_MM)
    d.rectangle([x0, y0, x1, y1], outline=BLACK, width=STROKE_PX)

    # Corner registration L-marks outside the border corners
    # (arms 4 mm, stroke >=0.5 mm, gap 1.5 mm; v2 section 3.3 spec).
    gap, arm = mm(1.5), mm(4.0)
    corners = [
        (x0, y0, -1, -1), (x1, y0, +1, -1),
        (x0, y1, -1, +1), (x1, y1, +1, +1),
    ]
    for cx, cy, sx, sy in corners:
        px_, py_ = cx + sx * gap, cy + sy * gap
        d.line([(px_, py_), (px_ + sx * arm, py_)], fill=BLACK, width=STROKE_PX)
        d.line([(px_, py_), (px_, py_ + sy * arm)], fill=BLACK, width=STROKE_PX)

    # Centre crosshair: 40 mm total span (20 mm each way from centre), 6 px strokes.
    cxp, cyp = W // 2, H // 2
    a = mm(20.0)
    d.line([(cxp - a, cyp), (cxp + a, cyp)], fill=BLACK, width=STROKE_PX)
    d.line([(cxp, cyp - a), (cxp, cyp + a)], fill=BLACK, width=STROKE_PX)

    # Scale bar inside border, bottom, centred horizontally.
    # End ticks placed by OUTER faces so span is exactly BAR_OUTER_PX (558).
    bar_left = cxp - BAR_OUTER_PX // 2
    bar_right = bar_left + BAR_OUTER_PX - 1  # inclusive
    y_bar = y1 - mm(10.0)
    half_bar = BAR_THICK_PX // 2
    d.rectangle([bar_left, y_bar - half_bar, bar_right, y_bar - half_bar + BAR_THICK_PX - 1],
                fill=BLACK)
    tick_half = half_bar + mm(2.0)
    tick_top, tick_bot = y_bar - tick_half, y_bar + tick_half
    tick_centres = []
    for i in range(6):
        if i == 0:
            tx0 = bar_left
        elif i == 5:
            tx0 = bar_right - STROKE_PX + 1
        else:
            centre = bar_left + STROKE_PX / 2 + i * ((bar_right - STROKE_PX + 1 + STROKE_PX / 2) - (bar_left + STROKE_PX / 2)) / 5
            tx0 = round(centre - STROKE_PX / 2)
        d.rectangle([tx0, tick_top, tx0 + STROKE_PX - 1, tick_bot], fill=BLACK)
        tick_centres.append(tx0 + STROKE_PX // 2)

    # mm labels under ticks (0,10,...,50) + "mm": ~48 px font (~4.3 mm).
    try:
        font = ImageFont.load_default(size=48)
    except TypeError:
        font = ImageFont.load_default()
    label_y = tick_bot + mm(2.0)
    for i, xc in enumerate(tick_centres):
        d.text((xc, label_y), str(i * 10), fill=BLACK, font=font, anchor="ma")
    d.text((tick_centres[-1] + mm(4.0), label_y), "mm", fill=BLACK, font=font, anchor="la")

    # Self-check: scan a row through the ticks above the bar.
    span = measured_bar_span_px(img, tick_top + 2)
    assert span == BAR_OUTER_PX, f"bar span {span} != {BAR_OUTER_PX}"
    print(f"scale bar: {span} px for {BAR_MM:g} mm -> {span / BAR_MM:.4f} px/mm "
          f"(nominal PX_PER_MM={PX_PER_MM:.4f})")

    # Centre mini scale bar: 20 mm, centred 18 mm below crosshair centre
    # (y = 1200 + round(18*11.1628) = 1401), 5 ticks every 5 mm, same
    # thickness/tick geometry as the bottom bar. Keep in sync with Blood
    # `template` in psd/main.blood (make_template_calib).
    mini_left = cxp - MINI_OUTER_PX // 2
    mini_right = mini_left + MINI_OUTER_PX - 1  # inclusive
    y_mini = cyp + mm(MINI_BAR_DROP_MM)
    d.rectangle([mini_left, y_mini - half_bar, mini_right, y_mini - half_bar + BAR_THICK_PX - 1],
                fill=BLACK)
    mini_tick_top, mini_tick_bot = y_mini - tick_half, y_mini + tick_half
    for i in range(5):
        if i == 0:
            tx0 = mini_left
        elif i == 4:
            tx0 = mini_right - STROKE_PX + 1
        else:
            centre = mini_left + STROKE_PX / 2 + i * ((mini_right - STROKE_PX + 1 + STROKE_PX / 2) - (mini_left + STROKE_PX / 2)) / 4
            tx0 = round(centre - STROKE_PX / 2)
        d.rectangle([tx0, mini_tick_top, tx0 + STROKE_PX - 1, mini_tick_bot], fill=BLACK)

    # Self-check: scan a row through the mini ticks above the mini bar.
    mini_span = measured_bar_span_px(img, mini_tick_top + 2)
    assert mini_span == MINI_OUTER_PX, f"mini bar span {mini_span} != {MINI_OUTER_PX}"
    print(f"centre mini bar: {mini_span} px for {MINI_BAR_MM:g} mm at y={y_mini} "
          f"(drop {MINI_BAR_DROP_MM:g} mm below centre) -> {mini_span / MINI_BAR_MM:.4f} px/mm")
    return img


def main():
    out = Path(__file__).resolve().parent
    blank = make_blank()
    assert blank.size == (W, H) and blank.convert("L").getextrema() == (255, 255)
    calib = make_calib()
    assert calib.size == (W, H)
    for name, im in [("template_blank_3840x2400.png", blank),
                     ("template_calib_3840x2400.png", calib)]:
        p = out / name
        im.save(p, compress_level=6)
        with Image.open(p) as chk:
            assert chk.size == (W, H), (name, chk.size)
        print(f"{name}: {W}x{H}, {p.stat().st_size} bytes, sha256={sha256(p)}")


if __name__ == "__main__":
    main()
