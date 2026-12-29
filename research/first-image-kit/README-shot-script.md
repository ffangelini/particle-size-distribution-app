# First images — shot script (ThinkPad P1 Gen 4i + X-T30 @1:2)

Self-contained ritual for the first backlit photos. Templates come from
`make_template.py` in this folder (3840×2400 PNGs, 50 mm scale bar):
`template_blank_3840x2400.png`, `template_calib_3840x2400.png`.

Do the shots in order 1→4. Do not move tray/stack/camera height between them.
Fill the stack log at the end (last section) — filename + log are the evidence.

## 0. Display setup (read this before opening anything)

- Mains power, dim room, lid flat screen-up, vents clear, stack assembled:
  screen → diffuser → air gap → matte translucent tray (tray top = focus plane).
- One command sets brightness 100% (600/600), opens the calib template
  fullscreen, inhibits idle/sleep, and restores brightness on Ctrl-C:
  `./setup-capture.sh calib` (or `./setup-capture.sh blank` for the blank
  template). `--dry-run` prints the plan without changing anything;
  `./setup-capture.sh check` is report-only. Never dim the screen to fix
  exposure — exposure is set by shutter only (below).
- Manual fallback if the script cannot write brightness (no sudo): set
  `600` in `/sys/class/backlight/intel_backlight/brightness` (or
  `brightnessctl set 100%`) and open the PNG fullscreen with
  `eog --fullscreen template_calib_3840x2400.png` / `xdg-open`, so it is
  presented at actual device pixels, no window borders/chrome in frame.

### ⚠ Hyprland scale=3 warning (this laptop)

Hyprland runs this panel at `scale: 3` (1280×800 logical on 3840×2400 device,
W12 §1/§4). The compositor scales logical→device, so a PNG can silently be
shown at 1/3 size. **Verify with a ruler on the glass before shooting:**
measure the 50 mm bar on the physical screen (calib template, bottom centre)
and write the actual mm in the inbox log. Nominal is 50.0 mm (558 device px
at 11.1628 px/mm).

- Bar reads **~16.7 mm (= 50/3)** → you are viewing at logical scale. Stop:
  fix the viewer/fullscreen path first (simplest robust option per W12 §4:
  run the session at **scale = 1**; or freeze this exact scale-3 +
  fullscreen-actual-size path for every session and keep the ruler number).
- Bar reads ~50 mm (within a few %) → good. Record the measured mm anyway:
  the app uses it later as the correction factor (50 / measured_mm).
- Freeze resolution/scaling/viewer zoom afterwards. Any change invalidates
  the measurement — re-measure the bar.

## 1. Camera card (X-T30, copy stand, sensor parallel to tray)

| Setting | Value |
|---|---|
| Magnification | **1:2** |
| Exposure | M manual, **f/8**, **ISO 160 fixed** |
| Shutter type | **Mechanical only** (never electronic) |
| Shutter speed | Start **1/100 s**; adjust *shutter only* until the white field sits just below clipping (no big spike at 255 in the histogram) |
| White balance | **Fixed** custom preset (measured on the blank lit tray) or any single fixed preset — **never AUTO** |
| Focus | **MF + peaking**, magnified focus on the **tray-top plane** |
| Image | **L 3:2, JPEG FINE + RAW**, sRGB |
| Grain / Sharpness / NR | Grain **OFF**, Sharpness **0**, Noise Reduction **−4** |
| Release | **2 s self-timer** |

Brush lint off the tray first. Align the tray by eye against the calib
template's border/L-marks, then do not move it during shots 1–4.

## 2. How much coffee: pinch-and-titrate by coverage (grams are secondary)

- **Start amount ≈ 0.05 g** (working range **0.03–0.10 g** per spread in the
  47.0 × 31.2 mm frame; derivation in `research/w13-first-image-kit.md` Part A).
  Weigh it only if you have a 0.01 g scale; otherwise take a small pinch —
  you will titrate by coverage from the first photo, not by grams.
- **Pinch-and-scatter:** scatter from low height over the frame area only,
  a few particles at a time. Aim for a sparse monolayer: **10–20% of frame
  area covered, gaps between most particles.**
- **Titration rule (judge the first grounds photo by coverage, not grams):**
  - **>25% covered** → remove some / re-spread with less next pinch.
  - **<5% covered** → add a pinch.
  - In between: tease clumps apart with a toothpick, tap/roll, reshoot.
- Keep the dose from the same pinch source for both A/B spreads (below) so
  the tap-vs-vibration comparison is like-for-like.

## 3. iPhone vibration protocol (Spread #2 only)

Placement options, in order of preference:

1. **Beside the tray, edge touching the tray rim** (RECOMMENDED). On the
   diffuser/screen surface next to the tray, partly outside the frame area.
   Couples vibration into the rim without covering the backlight in the FOV.
2. Under the tray **edge only** (rim strip, outside the central FOV): stronger
   coupling, but can tilt the tray and thin/patch the backlight — check the
   blank after; only if option 1 does nothing.
3. Under the tray centre: **do not** — the opaque phone blocks the backlight
   and prints a dark patch into the flat-field/grounds area.
4. On the screen bezel/desk: too indirect; tends to shake the whole stack.

Trigger (built-in, no extra app): Shortcuts → **Repeat** loop containing
**Vibrate Device** (Apple documents exactly this loop). There is no Apple
"vibrate forever" switch:

- First, on the bench, measure how long your loop takes (stopwatch) and pick
  the Repeat count that gives a **10–20 s burst**. Pulse length varies by
  iPhone/iOS — do not assume a count equals seconds.
- Place the phone (option 1), start the burst, let it run to completion,
  **stop completely, settle 10 s**, then shoot. **Never shoot while it is
  vibrating or still moving.**
- After settling, check the tray against the border/L-marks: it must not
  have walked off the template area. If it slid, note it in the log and
  re-spread/reposition before shooting that spread.
- Record iPhone model + mode used (Shortcut name/count) in the log. Short
  bursts only: repeated motor use drains battery and can warm the phone.

## 4. Shot list (in order)

1. **CALIB** — calib template on screen, **empty tray in final stack
   position**, shoot. Frame the 50 mm scale bar for this shot (stand height
   and focus plane unchanged; shift the camera laterally to the bar at the
   bottom of the screen, or ruler-measure the bar on the glass — then return
   to centre framing). This is the T4 legibility frame: end ticks must be
   locatable by eye through the full stack at 100% zoom.
2. **BLANK** — blank template, empty tray, same position/settings, shoot.
   Flat-field frame; also the T2 pixel-grid check at 100% zoom (centre +
   corners: no periodic screen/RGB pattern) and the white-just-below-clip
   check (adjust shutter now if clipped, then reshoot this frame).
3. **GROUNDS TAP** — blank template, tray with grounds (pinch-and-scatter,
   §2), **tap/roll 5 s** in place, settle, shoot. (Spread #1: hand only.)
4. **GROUNDS VIBRATE** — re-tap/roll or use a fresh pinch from the same
   source, iPhone vibrate **15 s** (§3), settle **10 s**, shoot.
   (Spread #2: the A/B partner — the app compares clump% later.)

If anything (tray, stack, camera height/focus) moves, go back to shot 1.

## 5. Files + stack log

Copy the **originals** (keep DSCF names) to:

```
~/particle-size-distribution-app/inbox-first-images/
```

Trial-frame filenames in order: ① CALIB ② BLANK ③ GROUNDS TAP ④ GROUNDS VIBRATE.

Fill this log (one block per session; paste into the inbox folder):

```text
date/time:
camera scale / shutter chosen / focus plane: 1:2 / ___ s / tray-top
diffuser material:
tray material:
screen→diffuser gap (mm, measured):
screen brightness reading (cat .../brightness): ___ / 600
measured scale-bar mm (ruler on glass, nominal 50.0):
display path frozen (Hyprland scale / viewer / fullscreen):
grams used (if weighed) / pinch:
iPhone model + vibration mode (Shortcut + count, placement):
shot filenames 1-4:
T2 pixel grid pass/fail:   T4 ticks locatable pass/fail:
coverage judged (%): Spread#1 ___  Spread#2 ___
notes (tray walked? clumps? striped blank?):
```

Skipped/not checked: template legibility and pixel grid are only proven by
shots 1–2 above (T2/T4) — this script cannot pass them for you; grams are a
starting pinch only, coverage rules. Risk: scale=3 mis-viewing (§0) is the
main way to silently corrupt every later pixel measurement.
