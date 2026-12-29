# Plan: first-image kit (template + grams + iPhone vibration + shot script)

GH issue: https://github.com/ffangelini/particle-size-distribution-app/issues/5 (source of truth)

## User intent (2026-12-29)
- Confirms laptop-first understanding: he will photograph grounds on the
  laptop screen, ideally inside a frame that carries the dimensions/scale.
- New idea: use his **iPhone as a vibrating tool** under/near the tray to
  disperse grounds (commercial tools vibrate to separate).
- Wants our guidance: **how many grams to sprinkle** on the laptop screen.
- Wants to supply an **initial real image** for the project to test against —
  and correctly notes we must provide the **background/template first**
  so that image is taken on the standardised rig.

## Deliverable (worker W13, isolated worktree)
`research/first-image-kit/`:
- `template_calib_3840x2400.png` — white field, black border inset, corner
  marks, centre crosshair, bottom scale bar with 10 mm ticks labelled in mm.
  Device-pixel exact for the P1 screen: 3840 px / 344 mm = 11.16 px/mm
  (EDID 344×215 mm, W12). Physical-inner-rect dimensions stated in README.
- `template_blank_3840x2400.png` — pure white (grounds + flat-field frames).
- `make_template.py` — PIL generator (interim; Blood `psd template` in M1
  reproduces it later). Deterministic, parameters at top.
- `README-shot-script.md` — the whole ritual:
  1. display instructions (fullscreen viewer, Hyprland scale=3 note:
     image is device-res; verify scale bar with a ruler, report measured mm)
  2. camera settings card (from v2 §3.4/W12: 1:2, f/8, ISO 160, mech,
     1/100 s start, WB fixed, JPEG Fine+RAW, brightness 600/600, mains)
  3. grams: computed monolayer target for 47×31 mm FOV at 1:2
     (coverage target ~10–20%, ≥1000 particles; particle area/density
     assumptions shown, result as a RANGE in grams + titration rule:
     coverage% on first photo is the real control, grams is the start)
  4. iPhone vibration protocol: evaluated honestly (web-sourced haptics
     facts), placement (under tray edge / beside tray on screen),
     burst duration, settle time before shot, A/B plan (tap-only spread
     vs iPhone spread — app clump% will arbitrate later)
  5. exact shot list: (1) CALIB through empty tray stack, (2) BLANK empty
     tray, (3) grounds spread #1, (4) optional spread #2 after re-tap/vibrate
  6. where to put files: `inbox-first-images/` on this laptop (gitignored
     originals), keep camera filenames, note diffuser/tray/gap/stack_id
- `research/w13-first-image-kit.md` — report: grams arithmetic with sources,
  iPhone vibration evidence + verdict, template spec, remaining unknowns.

## Rules
- Grams number must show its arithmetic (FOV area, target coverage,
  mean particle projected area at filter size, particle density/thickness
  assumption labelled). No invented density as fact.
- iPhone claims sourced (Apple/haptics references) or marked unverified.
- Template PNGs verified programmatically by worker: dimensions, scale-bar
  pixel length = stated mm × 11.16 px/mm (assert in script output).
- Coordinator validates: file dimensions, script rerun reproduces hashes,
  grams arithmetic rechecked, then merges + presents kit to user.
