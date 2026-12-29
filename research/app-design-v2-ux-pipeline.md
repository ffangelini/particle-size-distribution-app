# Particle-size-distribution app — design v2 (UX + pipeline)

Synthesis worker W10 for https://github.com/ffangelini/particle-size-distribution-app/issues/2
Language: Blood — https://github.com/anomalyco/blood (pinned toolchain 0.0.26).
Plan: `docs/plans/ux-pipeline-v2.md`. Supersedes the X-T6/espresso assumptions in
`research/particle-size-distribution-app.md` (v1 synthesis, issue #1) wherever the
W6–W9 annexes on this branch conflict with it (§12). Date: 2026-12-29.
Amendment 2026-12-29 (issue #4, W12): §7.1/§7.4 gain the W60 coarse-peak-width metric, §11 item 1 is amended, and `research/w12-laptop-investigation.md` (ThinkPad P1 Gen 4i / LG LP160UQ1-SPB1) is the new annex for §3.5 gates T1–T4.

Annexes copied unchanged onto this branch (see §13 map): W6 capture, W7 CV
pipeline, W8 data/UX/datasheet, W9 format/libraries. Every factual claim below
traces to one of those annexes (cited as W6/W7/W8/W9 with section) or is marked
`computed` (arithmetic shown), **[PROPOSED]** (our design choice, not a
standard), or `unverified` (hedges preserved from the annexes — not silently
upgraded to fact).

## 1. Goal, scope, verdict

**Goal.** The user takes a photo, loads the file(s) into the app, answers five
metadata fields, and receives one **datasheet** per run (and comparison
datasheets across runs stored in a database). The app quality-checks the image,
isolates particles, splits touching particles where validated, measures sizes,
computes the particle-size distribution (PSD), and reports labelled
Dn/Dv quantiles, a sweet-spot percentage, and a KDE smoothing curve for display.

**POC scope: FILTER / coarser grinds only — not espresso** (W8 scope update,
W9 brief). Indicative main-peak orientation only (~500–1200 µm in W8's
compilation; ~300–1500 µm in W9's brief — indicative ranges, never acceptance
limits). Primary scale **1:2**; 1:1 remains a secondary fines check at the same
grind. Espresso-fines accuracy (<100 µm) is secondary/out of POC scope.

**Hardware/software:** Fujifilm **X-T30** (assumed original X-T30, not II/III —
`unverified`; W6 §1.1, §4) + laptop only; app in **Blood** (pinned 0.0.26 per
W3/v1), CLI-first. A ~80% Blood / ~20% other-language split is allowed **only**
for the one gated job in §9 (W9).

**Verdict.** Load photo → datasheet. **Blood owns the DB and the whole pipeline**
(ingest/QC, flat-field, threshold, clean, label, measure, stats/KDE, storage,
reporting; W7/W8). The **scikit-image watershed sidecar exists only if the §9
bake-off passes** — it does one job (distance-transform + marker watershed on
suspect-blob crops, W9 §4) and never writes the DB; the pure-Blood classical
path is the fallback and is stamped on the datasheet when used. The laptop-screen
backlight + generated template (W6) is the **conditional** first-choice capture
rig, valid only if the user's own desk passes tests T1–T4 (§3, W6 §2.6) —
front-diffuse light is the fallback the moment any test fails.

**Cross-checks recomputed for v2 (computed):**
`23500 µm / 6240 px = 3.766 µm/px → 3.77 µm/px @1:1`; `6240 × 4160 = 25,958,400 px`
(25.96 MP recorded, below the 32 MP default decode cap noted in W6 §1.3 — W7
still recommends passing explicit `Caps { max_pixels: 67_108_864 }` defensively).

---

## 2. The confirmed UX contract

User requirement (plan, verbatim intent): *user does ONE thing — take a picture,
load the file into the app; the app does everything.* Refined by W6–W9 into:

### The user does (only this)

1. **Take the photo on the backlit tray/template rig** (§3 SOP: stack, template
   mode, sprinkle, **tap/roll the tray ~5 s**, shoot). Physical dispersion is
   the user's step — software cannot undo stacking/occlusion (W7 §2.1, W9 §3).
2. **Load the file** (`psd add <photo.jpg>` or equivalent load action).
3. **Answer the 5 metadata fields** — and only these, ever (W8 §2, §6):
   grinder name · grinder setting (verbatim text) · coffee name/type ·
   processing · frozen-vs-room-temperature flag. Usually not even typed:
   explicit flag → last-used value from `settings` → default → tty prompt → error.
4. **Act on QC flags when they fire** (§4): re-spread, retake, recalibrate —
   the datasheet says which, in plain words.
5. **Decide the §11 items** (sweet-spot band, backlight-vs-front-diffuse after
   T-tests, etc.) — one-time nods, defaults chosen in §11.

### The app does (everything else)

Decode/inspect, EXIF orientation, pre-QC, flat-field correction, calibration
handling (µm/px per session+scale), grayscale/denoise, threshold, speck/hole
cleaning, labelling, touching-particle splitting (where validated), measuring,
stats + KDE, DB storage (single transaction per run), overlay QA image,
datasheet + comparison rendering, export. Capture-technical facts (filename,
SHA-256, format, tray, scale, cutoff, calibration, engine/version) are
**system-captured, never prompted** (W8 §2/§6).

### The user never

- never enters µm/px, cutoff, scale arithmetic, hashes, engine or stats versions;
- never sets threshold/blend/blur parameters or picks a weighting basis
  (Dn vs Dv is always printed labelled — there is no user choice to make);
- never counts, splits, or edits particles by hand in software;
- never chooses/switches the segmenter mid-comparison-series (mixing segmenters
  silently manufactures setting differences — W7 §3; the stamp in §6 prevents it);
- never writes the database, converts RAW, or re-runs analysis to redraw a
  datasheet (regeneration reads the DB only — W8 §5);
- never needs a GUI, a phone, tethering, or any second device (CLI-first, W3/W7).

---

## 3. Capture protocol v2 (condensed from W6)

### 3.1 X-T30 arithmetic (verified specs; W6 §1, W7 head, W9 §0)

Fujifilm official: sensor **23.5 × 15.6 mm**, 26.1 MP effective, recorded large
3:2 **6240 × 4160 = 25,958,400 px** (W6 [S1][S2]). Pitch (computed, Fujifilm does
not publish it): `23500/6240 = 3.766 → 3.77 µm/px` (x); `15600/4160 = 3.75` (y) —
the 0.4% mismatch is rounding in the published sensor size; per-session scale is
always *measured* (§3.4). Rules carried from W2: **≥10 px across** = reliable
(a few %), **≥20 px** = good, ~5 px = detection only.

| Ratio `m` | FOV (mm) | µm/px (computed) | 10 px (reliable ≥) | 20 px (good ≥) | 100 µm in px |
|---|---|---|---|---|---|
| **1:1** | **23.5 × 15.6** | **3.77** | **38 µm** | **75 µm** | 26.6 px |
| **1:2** (0.5×, **POC primary**) | **47.0 × 31.2** | **7.53** | **75 µm** | **151 µm** | 13.3 px |
| 1:4 | 94.0 × 62.4 | 15.06 | 151 µm | 301 µm | 6.6 px |

**Correction:** the 61 µm @1:2 / 6.08 µm/px / 3.04 µm/px figures in W8 (and v1)
are X-T6 leftovers (3.04 µm/px) and are superseded everywhere in v2 by the
W6/W9-verified numbers above — see §12. At 1:2 the <100 µm fines band is only
partially observed ([75,100) µm), so fines % is always "% of detected ≥ cutoff"
with the cutoff printed. 1:1 exists officially (XF30mmF2.8 Macro, max
magnification 1x — W6 [S4][S5]); the user's actual lens is `unverified`.

### 3.2 Laptop-screen backlight stack (W6 §2–§3)

```
camera on copy stand, looking straight down
grounds (monolayer)            <- focus plane; tap/roll here
matte translucent tray         <- tracing-paper on open frame, or frosted acrylic
air gap / spacer rails 0–10 mm <- recorded variable; choose by T2
diffuser paper, matte, unprinted
laptop screen flat, screen-up, template fullscreen, HW brightness 100%
(lid NOT loaded; vents clear; mains power; dim room)
```

Why it can win for opaque brown grounds (W6 §2.6): backlit frames are
**silhouettes** — the projected-area quantity the pipeline measures — with no
per-particle shadow and no top-surface specular glint, and blond roasts
silhouette near-black regardless of roast colour. Costs (all testable, §3.5):
bare-screen brightness is only ~200–400 nits class-wide (W6 [S7]) and the stack
transmits an `unverified` fraction; screens are centre-brightest/non-uniform
(W6 [S10]); PWM flicker × electronic-shutter rolling readout can band
(W6 [S8][S11]); the screen pixel grid is resolvable in principle and saved only
by defocus + diffuser (`unverified` quantitatively); heat/glare guardrails in
W6 §2.4–2.5. Mitigations that are spec, not options: **mechanical shutter only,
hardware brightness 100% always** (never dim the screen; adjust shutter),
auto-brightness/night modes off if present (`unverified` per OS).

### 3.3 Generated template spec (W6 §3 — the Blood app draws these later)

Three fullscreen modes, generated in **device pixels**:

| Mode | Content | Used for |
|---|---|---|
| **A. CAPTURE** | Pure white `#FFFFFF`, **no marks anywhere** | every grounds frame |
| **B. CALIB** | White field + border/crosshair/scale bars (below) | one frame/session/scale, empty tray |
| **C. BLANK FIELD** | Pure white (= A image) | one frame/session/scale, empty tray, for flat-field correction |

**Critical rule:** A/C contain no dark marks at all — marks under the tray would
be counted as particles. Registration comes from mode B + the tray's physical
position (tray does not move between B → sprinkle → A).

Mode B elements (nominal mm on screen; border = FOV at that ratio,
`W = 23.5/m`, `H = 15.6/m`):

| Element | 1:1 | 1:2 | 1:4 | Spec |
|---|---|---|---|---|
| Outer border | 23.5×15.6 mm | 47.0×31.2 mm | 94.0×62.4 mm | black, 0.5 mm line, centred |
| Corner L-marks | — | — | — | 4 mm arms, 0.5 mm wide, 1.5 mm gap outside corners |
| Centre crosshair | — | — | — | 5 mm arms each way, 0.3 mm wide; 0.6×0.6 mm centre square |
| Horizontal scale bar | 20.0 mm | 40.0 mm | 80.0 mm | 2 mm tall, 2 mm above bottom border; end ticks 4 mm tall |
| Vertical scale bar | 12.0 mm | 24.0 mm | 48.0 mm | same style, right inside edge |
| Label under H-bar | "20.0 mm NOMINAL" | "40.0 mm NOMINAL" | "80.0 mm NOMINAL" | ~2 mm cap height; a label, never data |
| Optional coarse grid | 10 mm | 10 mm | 10 mm | `#CCCCCC`, 0.2 mm, CALIB only, off by default |

**Screen-mm handling (the part that makes or breaks calibration, W6 §3.4):**
CSS mm is not physical (CSS px = 1/96 CSS inch; OS scaling/browser zoom remap
it — W6 [S12][S13]). Therefore: generate as PNG at exact device resolution
using a stored `screen_px_per_mm`; measure once with a steel ruler on the glass
(`screen_px_per_mm = drawn_device_px / L_meas_mm`, record to 0.5 mm, x and y);
store the correction profile JSON `{laptop_id, display_device_px, os_scaling_pct,
browser_zoom_pct, screen_px_per_mm_x/y, nominal_bar_mm, measured_bar_mm,
measured_at, stack_id}`; freeze scaling/zoom between calibration and use; the
acceptance test is re-measuring the bar at its nominal length by ruler.

**Using it:** photograph mode B through the full stack, empty tray, focus on
the tray-top plane; `µm/px = bar_mm × 1000 / bar_px` over ≥1000 px where
possible. Honest limit (W6 §3.5): the bar is seen blurred through
diffuser+tray, so a **physical ruler/caliper slide on the tray remains primary**
whenever available; the template bar is the always-available cross-check and
framing reference. Template-vs-ruler disagreement >1% (heuristic carried from
W2, `unverified`) ⇒ trust the ruler, investigate the stack (T4). Recalibrate
per session **and** per scale, and whenever camera/focus/tray/stack changes.

### 3.4 X-T30 settings card (condensed from W6 §4; W9 overrides the quality row)

| Setting | Value | Notes / verified? |
|---|---|---|
| Exposure / focus | **M** manual; **MF** + FOCUS PEAK HIGHLIGHT, focus on tray-top plane, re-check after stopping down | manual-verified [S6]; re-check-after-stop-down `unverified` — do it anyway |
| Aperture | **f/8** @1:1 and @1:2 (f/11 only if grounds visibly tall) | computed DOF estimate (c=0.02 mm, `unverified` CoC): ~0.64 mm @1:1 f/8, ~1.92 mm @1:2 f/8 |
| ISO / shutter type | **160 fixed** (never extended); **mechanical only** | ranges/types verified [S1]; menu path for shutter type `unverified` — confirm in manual |
| Shutter speed | start **1/100 s**, adjust by blank histogram (white just below clip); slower to ~1/2 s on stand if T1 needs it | starting value `unverified` for the user's screen/stack — meter it, don't guess it |
| White balance | **fixed custom** measured on the blank lit tray, or any single fixed preset; never AUTO | procedure verified [S9]; exact Kelvin `unverified` and unnecessary if fixed per session |
| Image size/quality | **L 3:2 (6240×4160), FINE+RAW** — app consumes JPEG Fine, RAW archived (§5) | sizes verified [S1][S9]; this row supersedes W6's JPEG-only card (W9 §1.5) |
| Film simulation / grain / chrome | **PROVIA/STANDARD**; Grain **OFF**; Colour Chrome **OFF** | verified options [S9] |
| Clarity / Texture | **n/a on original X-T30** (absent from official list [S9]) | if the user's body has these menus it is likely II/III — stop and re-verify (§1 flag) |
| Sharpness / Noise Reduction | **0** / **−4** (ranges −4…+4, **no true off** on either) | ranges verified [S9]; edge-effect magnitude `unverified` |
| Tones / DR | Highlight/Shadow/Colour **0/0/0**; Dynamic Range **100%**, D RANGE PRIORITY **OFF** | verified [S9]; AUTO DR would silently change per frame |
| Long-exposure NR / Lens Modulation Optimizer | **OFF / OFF** | options verified [S9]; macro effect `unverified` |
| Colour space / stabilisation | **sRGB**; body has **no IBIS** to switch; lens OIS (if fitted) **OFF** on stand | [S1]; XF30-no-OIS is secondary-source, `unverified` officially [S16] |
| Release | single frame, **2 s self-timer** (or remote/tethered if available) | timer verified [S1] |

### 3.5 SOP (≤10 steps, W6 §5) + physical-test gates

1. Stack (§3.2), screen 100%, dim room. 2. Mode B + settings card (§3.4),
focus on tray plane. 3. **Blank first:** mode C blank (histogram + T1/T2/T3),
then mode B CALIB; don't move anything after. 4. Switch to **mode A pure
white before adding grounds**. 5. Sprinkle a small pinch (≤~10–20% coverage
heuristic, `unverified`), lint brushed off first. 6. **Tap/roll ~5 s** in
place; tease clumps apart with a toothpick; re-spread if clumps survive —
don't rely on software. 7. Shoot: 2 s timer, 3–5 frames/spread, slide tray
laterally only (never lift). 8. Check one frame at 100% zoom (sharp, separated,
no grid/stripes); bad frame → re-spread. 9. Repeat fresh pinches to
**≥1,000 detected particles/setting** (W2 heuristic, `unverified`). 10. If
anything moved, return to step 3 and re-shoot blank+CALIB; log scale, stack,
screen profile, shutter in the session log.

**Gates T1–T4 (W6 §2.6) — the backlight recommendation is conditional until
the user runs these on their own desk/laptop and records pass/fail:**
**T1 banding** (3 blank frames, 200% centre+corners, no stripes; fail → slower
shutter fixes, else front-diffuse) · **T2 pixel grid** (100% zoom, no visible
screen pattern; fail → widen diffuser gap/second sheet, else front-diffuse) ·
**T3 uniformity** (corner-vs-centre gradient flat-field-correctable; fail →
fix diffuser/room light first) · **T4 template legibility** (scale-bar end
ticks locatable by eye through the full stack; fail → narrower stack for
calibration only, or physical-ruler calibration). W6 also lists **T5
stability** (two blank frames minutes apart match; fail → find the drift cause
before measuring anything) — carried here as a fifth check, not a substitute
for T1–T4. **Fallback if any gate fails: front-diffuse large soft light**
(W2 §3 default; proven, no PWM/grid/heat issues, stable tray for tap/roll).

---

## 4. Pipeline stages (condensed from W7)

Input: 1+ X-T30 JPEGs (+ session blank/flat frame + calibration). Output per
run: datasheet (text + PNG charts/overlay + per-particle rows in DB) with QC
flags printed. Two resolutions deliberately: **downscaled (≤1/4) for QC/
preview/sensitivity, full-res for measurement** (W7 §1, §5). Blood ground truth
from the W3 audit is respected throughout: decode/encode, resize/crop, tasks,
CSV/JSON, atomic writes, `std.sys.Process`, `f32/f64` math **EXIST**
(spike-run); Otsu, morphology, connected components, distance transform,
watershed, EXIF orientation, charts are **to write**; no ML runtime exists in
Blood (W7 head). Tags: `[pure-EXISTS]` · `[write-pure]` · `[write-pure-hard]` ·
`[FFI-spike]` · `[subprocess]`.

```
S1 ingest/QC → S2 flat-field+calibration → S3 gray+denoise → S4 threshold
→ S5 clean → S6 label → S7 split touching → S8 measure → S9 stats/KDE
→ DB (§6) → S10 datasheet/render
```

| Stage | In → Out | Algorithm | Blood |
|---|---|---|---|
| **S1 Ingest + pre-QC** | JPEG → decoded image(s) + probe + pre-QC verdicts | `image.inspect` first (reject >cap/wrong format); scaled decode 1/4–1/2 for QC; own minimal EXIF-orientation parser (~100 lines est.) before anything geometric; full-res decode only after pre-QC passes (26 MP RGBA ≈104 MB transient — decode-convert-drop) | `[pure-EXISTS]` decode (explicit raised `Caps`); `[write-pure]` EXIF parser; Fujifilm EXIF flavour `unverified` — test on real X-T30 files |
| **S2 Flat-field + calibration** | gray sample + gray blank → corrected gray; span → µm/px | `corrected = sample / (flat / mean(flat))`, flat strongly smoothed first (downsample×16→upsample) so tray dust doesn't print holes; no dark frame at JPEG brightfield (NEUBIAS recipe, W7 [S]); no-flat fallback = retrospective background `[unverified]` for grounds. Calibration `µm/px = known_µm/span_px`, span ≥1000 px, per session+scale; centre-vs-corner >~1–2% ⇒ inner ~70% crop, stated | `[write-pure]` (trivial pass/LUT) |
| **S3 Grayscale + denoise** | RGB(A) → `Gray` | fixed luminance 0.299/0.587/0.114 everywhere; separable Gaussian/box blur σ≈0.8–1.5 px **[PROPOSED]** (far below the 10 px cutoff); optional 3×3 median only if speckle proves a problem | `[pure-EXISTS]` luminance in `pkg/color`; `[write-pure]` blur |
| **S4 Threshold** | corrected gray → binary `Mask` | **Otsu global, default, computed on flat-corrected image, held fixed per session** (per-frame recompute = diagnostic only; drift = lighting drift); fallback when vignetting trips with no flat: local/adaptive via integral image, window ≳50–100 px **[PROPOSED]**; sensitivity rerun at ±3–5 levels on downscaled copy (S9/QC) | `[write-pure]` (~40 lines Otsu est.) |
| **S5 Clean** | `Mask` → cleaned `Mask` | 3×3 close (plug 1 px JPEG gaps) then hole-fill (border flood; interior holes < `A_hole_max` **[PROPOSED, set from overlay QA]** reclassified fg); prefer area-opening after labelling over morphological opening (opening erodes every real particle) | `[write-pure]` tiny passes + flood fill |
| **S6 Label** | `Mask` → `Labels{Vec<u32>}` + per-component skeleton | two-pass union-find, 8-conn fg / 4-conn bg; border-touch recorded now, excluded from stats at S8, counted in footer; specks < `A_min` (π·5²≈79 px², the 10-px rule) deleted here, counted for the lint flag. Labels @26 MP ≈104 MB — largest buffer; S7 works on **crops** | `[write-pure]` (~150–250 lines est.) |
| **S7 Split touching** | `Labels` → refined `Labels` (suspects split; singles untouched) | **Method A (default):** distance transform → h-minima markers (`h` **[PROPOSED]** `max(2px, 0.1–0.2×DT peak)`, set from validation, printed on datasheet) → priority-flood watershed on −DT, **suspect crops only** (suspect = DT ≥2 markers at h, or solidity <0.9 **[PROPOSED]**). **Method B** (concave-point) = second opinion on elongated blobs only — W7 recommends "maybe-split" annotation until validation earns it (singles are themselves concave). Physical prep first (§3.5 step 6): the app cannot vibrate the tray and cannot see stacked particles | `[write-pure-hard]` DT+watershed (W3's hardest module, ~300–600 lines est.); W9 sidecar = the gated implementation of this stage (§9); `[FFI-spike]` OpenCV C-shim fallback |
| **S8 Measure** | `Labels` → per-particle records | one pass: area, centroid, bbox, perimeter (diagnostic); headline **area-equivalent `d_eq=√(4A/π)·µm/px`**; Feret max/min from monotone-chain hull (~80 lines est.) as shape diagnostic beside d_eq — never silently "the diameter"; edge-touching excluded, counted; cutoff applied in px, printed in µm (38 @1:1 / 75 @1:2) | `[write-pure]`; no sub-pixel edge model in v1 |
| **S9 Stats + KDE** | diameters → quantiles/means/tails + KDE curve | Dn/Dv/Ds quantiles, D[3,2], D[4,3], span, fines/boulders per §7; KDE Gaussian on **ln d**, Silverman bandwidth (§7) — **display only, quantiles always empirical [PROPOSED rule]** | `[pure-EXISTS]` sort/math; `[write-pure]` quantiles (~100 lines) |
| **DB** (§6) | records → one transaction | `runs` + all `particles` + `run_stats` in one `tx_write`; failure rolls back all three — no half-runs | `[pure-EXISTS]` `sql.sqlite` (W8 spike-verified) |
| **S10 Datasheet** | stats+flags+overlay → one datasheet/run | outline overlay PNG (counted/merged/split colour-coded, mandatory QA); cumulative + histogram PNGs drawn by own rect/line code (no chart library in Blood) or SVG (§7); Markdown via own template + atomic write; header carries QC verdict + mandatory footer (N, cutoff µm+px, µm/px+how calibrated, diameter definition, weighting, scale/crop). **BLOCK flags suppress headline µm numbers** (overlay preview still issued, sheet stamped BLOCKED) | `[pure-EXISTS]` PNG/CSV/atomic; `[write-pure]` drawing+template; font-in-raster `unverified` (spike gate, §10) |

**Residual-clump estimator (W7 §2.4, printed per run):**
`clump_area_%` = fg area in suspect blobs (≥2 DT markers at h, or solidity
<0.85 **[PROPOSED]**) / total fg area; plus `clump_count_%` and, after
splitting, `residual_%` (multi-marker area still unsplit). Known biases stated:
stacked particles are invisible to all three (true % ≥ estimate); elongated
singles inflate it. Cross-check is the mandatory overlay. **Honest ceiling:**
no sourced % accuracy exists for coffee shards — any such number would be
invented; watershed over-splits elongated singles and under-splits ≥3-stacks,
and d³ weighting amplifies every error (W7 §2.5).

**Speed budget [ESTIMATE — order of magnitude, not measurements; W7 §5]:**
classical total ~3–10 s per full-res 26 MP frame, a 5-frame run ~15–50 s,
peak memory ~260 MB if stages overlap. Knobs: QC/preview always downscaled;
measurement always full-res; split suspect crops only; ML subprocess =
minutes CPU `[unverified]`, opt-in only.

### QC flags (W7 §4) — all thresholds [PROPOSED], ours to tune on validation spreads

**BLOCK** = no headline µm numbers (overlay preview issued, sheet stamped
BLOCKED with reasons). **WARN** = datasheet issued with flags in the header.
Every flag also fires per-frame internally; the datasheet shows the worst
verdict + metric values.

| Flag | Metric | Threshold [PROPOSED] | Verdict | User action |
|---|---|---|---|---|
| `blurry` | variance of Laplacian, 1/4-scale centre crop, vs session reference median | <50% of ref WARN; <25% BLOCK (absolute cutoffs don't transfer between rigs) | WARN/BLOCK | "Retake: refocus on tray plane, f/8, timer release" |
| `overexposed` | % px ≥250 (clipped) | >0.5% WARN; >2% BLOCK | WARN/BLOCK | "Retake: lower exposure / kill backlight glare" |
| `underexposed` | bg median gray; Otsu separability η | bg <150 WARN, <100 BLOCK; η<0.6 WARN | WARN/BLOCK | "Retake: raise exposure/light; check blond-roast contrast" |
| `too-crowded` | coverage = fg/analysed px (inner crop) | >20% WARN, >35% BLOCK | WARN/BLOCK | "**Re-spread with less**; tap/roll 5 s" |
| `clumps` | `clump_area_%` (§4 above), residual after split | >10% WARN, >25% BLOCK | WARN/BLOCK | "**Re-spread**; tease apart" (+ optional second-opinion run, §9) |
| `too-few-particles` | N ≥cutoff across run | <1000 WARN; <300 BLOCK (heuristics) | WARN/BLOCK | "Add frames / wider scale; don't quote Dv90" |
| `calibration-missing` | µm/px present for session+scale? | absent ⇒ BLOCK (px-only preview, stamped UNCALIBRATED) | BLOCK | "Photograph ruler/micrometer at this scale; set µm/px" |
| `calibration-implausible` | µm/px vs same-scale history; span length | >10% deviation, span <1000 px ⇒ BLOCK; sanity band 0.5–50 µm/px [PROPOSED] | BLOCK | "Camera moved / wrong scale label — recalibrate per scale" |
| `vignetting` | blank 3×3 grid corner/centre ratio; post-correction residual | ratio <0.85 WARN, <0.70 BLOCK uncorrected; residual >±10% ⇒ WARN | WARN/BLOCK | "Fix light evenness; fresh flat frame; inner-crop applied" |
| `lint-specks` | sub-cutoff speck area/count vs fg/N | speck area >2% fg or count >10% N ⇒ WARN | WARN | "Brush tray, remove chaff/lint; accept with warning if overlay clean" |
| `threshold-unstable` | ΔDv50 threshold vs ±4-level rerun (downscaled) | >5% WARN; >10% BLOCK | WARN/BLOCK | "Segmentation-limited: fix light/contrast, retake" |
| `edge-heavy` | border-touching fg area / total fg | >15% WARN | WARN | "Shift tray / widen frame; edge particles excluded, N biased" |

---

## 5. Image format decision (from W9)

**Shoot JPEG Fine + RAW (`FINE+RAW`, L 3:2 6240×4160, all §3.4 settings
unchanged). The POC app consumes the JPEG Fine file; RAF files are archived
untouched (checksumed) next to the session.** Converting RAF→16-bit TIFF is a
bake-off experiment (§5 gate below), not default ingest. Rationale (W9 §1.5):
Blood JPEG decode is spike-proven, RAF decode is **MISSING** (W3); shooting RAW
costs only card/disk space while *not* shooting it destroys the option
irreversibly; this overrides W6's JPEG-FINE-only card (scoped "RAW out of MVP"
by its task) **without changing what the MVP consumes**. JPEG *Normal* is not
recommended for measurement frames.

**Caveats, honestly stated (W9 §1):**

- **JPEG FINE ≠ lossless.** It is camera-rendered, lossy DCT, still 8-bit,
  still tone/sharpen/NR-rendered in camera — and on the X-T30 Sharpness/NR have
  no true "off" (W6 §4). **Fujifilm publishes no numeric quality factor for
  FINE vs NORMAL** in the fetched manual — any "FINE ≈ Q90" number would be
  invented; do not use one (`unverified`).
- **RAF/X-Trans is not a trivial decode:** 6×6 CFA (20G/8R/8B), LibRaw
  `filters==9`, dedicated demosaic, and a crop-alignment gotcha that shifts
  ~2 rows/cols vs the EXIF crop — so **TIFF16 geometry ≠ JPEG geometry until
  proven otherwise; recalibrate µm/px per ingest format** (W9 §1.3). ExifTool
  is *not* a RAW developer (it extracts the embedded JPEG preview — zero gain).
- Sizing the effect at filter scale (W9 §1.2, computed order-of-magnitude):
  main-peak particles are **40–200 px across @1:2** (300–1500 µm; 80–400 px is
  the 1:1 range — brief correction in W9 §0). A sub-pixel JPEG edge bias is a
  few-% diameter effect at the fine end of the main peak, <1% at the coarse
  end, partially averaging out in Dv50. Expected Fine↔TIFF16 Dv50 move:
  order ≤1–2% for the main peak — **`unverified`, the gate below must prove or
  refute it.** It is very unlikely JPEG Fine is the Dv50 bottleneck vs focus,
  flat-field/lighting, threshold, and above all dispersion/clumping (W9 §1.4
  ranking).

**TIFF16 bake-off gate (W9 §1.5):** locked rig; `FINE+RAW` pairs (same scene
by construction, tray untouched); convert RAF→demosaiced linear TIFF16 with one
pinned, recorded converter command (exact X-Trans flag combination
`unverified` until one file is converted and inspected by eye+histogram);
run the *identical* pipeline on both; compare Dv10/50/90, Dn50, fg%, N, and
per-particle matched area/IoU for ≥300 µm particles (match by centroid, mind
the crop offset); controls = same-spread repeats (isolates format) vs
re-spreads (prep noise floor). **Decision rule [PROPOSED]:** median |ΔDv50| <2%
*and* < re-spread CV ⇒ JPEG Fine stays default, RAF archive-only; |ΔDv50| >5%
consistently ⇒ promote TIFF16 ingest (Blood decodes TIFF/PNG16 per W3, unspiked
at 26 MP) and recalibrate per format; 2–5% ⇒ keep JPEG, re-examine demosaic
quality before blaming JPEG. Uncompressed RGB TIFF16 @26 MP = 155.7 MB/frame
(computed) — bake-off subset only.

---

## 6. Data model + DB (condensed from W8)

### Storage verdict — native SQLite, spike-verified (W8 §1)

W3 missed this; W8 closed it by inspecting Blood **v0.0.26** (`5e39bf1…`) and
running a spike: `pkg/sql` (dialect-neutral interface, migrations, bound `?`)
+ `pkg/sql/sqlite` over `pkg/bsqlite` (**pure-Blood SQLite 3**, real file
format, WAL, no FFI, no system `libsqlite3` needed). Spike result: a
Blood-written `spike.db` read back by system `sqlite3 3.54.1` with rows intact
— **the schema below is plain portable SQLite**. Fixes/quirks carried into spec:

- **Durability:** `sql.sqlite.Open` defaults `synchronous=NORMAL` ("can lose
  recent commits on power failure") ⇒ **[PROPOSED] fix, spike-verified:**
  `pragma_exec("synchronous = FULL")` right after open.
- Use the `sql.sqlite` layer, not raw `bsqlite` (raw clock stopped at
  2026-12-15 until set; the layer stamps real UTC — and the app still inserts
  ISO-8601 timestamps explicitly).
- Unsupported SQL in bsqlite (`WITH RECURSIVE`, `RIGHT/FULL/NATURAL` joins,
  `REGEXP`, `ATTACH`, `EXPLAIN`, `VACUUM INTO`, …) — our queries need none;
  **do not let filters grow `REGEXP`** (fails at runtime, not authoring).
- WAL sidecars stay with the `.db` while open; backup = checkpoint
  (`wal_checkpoint`) then copy the single file.

### Schema summary (migration v1, [PROPOSED]; full DDL in W8 §2)

One `.db` file, four tables (`schema_migrations` is managed by `sql.migrate`;
never created by hand):

| Table | Holds |
|---|---|
| `settings` | last-used values (`last_grinder_name/setting`, `last_coffee_name`, `last_processing`, `last_coffee_frozen`, `tray_label`), presets (`default_scale='1:2'`, `calibration_um_per_px_1to2` — **seed corrected to 7.53**, `…_1to1` — **seed 3.77**, `cutoff_px=10`, `sweet_lo/hi_factor=0.80/1.25`, `kde_enabled=1`, `hist_bin_ln_width=ln√2`), updated only on successful `add` |
| `runs` | the **only 5 user fields** (`grinder_name`, `grinder_setting` TEXT verbatim + nullable derived `grinder_setting_num` sort helper, `coffee_name`, `processing`, `coffee_frozen` 0/1) + system-captured technical fields: `tray_label`, `scale_label` (default `1:2`), `magnification`, `calibration_um_per_px` + `calibration_method`, `cutoff_px`/`cutoff_um`, `n_images`, `n_particles`, `n_rejected_edge`, `n_clumped`, **`image_path`** (file actually decoded, prefer relative), **`capture_format`** (`JPEG/RAW/TIFF/PNG/OTHER`), **`source_filename`**, **`image_sha256`** (of the *source capture*), `image_bytes`, **`conversion_step`** (`'none'` is the only POC value; exists so a future RAW/TIFF route enters labelled, never silently normalised), `qc_flags/notes`, `app_version`, `toolchain_version`, `stats_version` |
| `particles` | **one row per accepted particle**: `run_id`, `particle_idx`, `equiv_diameter_um`, `feret_um` (nullable; MVP writes NULL — hull is v2), `area_px` (nearest thing to ground truth; `d_eq = √(4·area_px/π) × µm/px`). Index on `(run_id, equiv_diameter_um)` |
| `run_stats` | one row/run: `computed_at`, **`stats_version`**, `diameter_definition`, `quantile_method`, `cutoff_um` snapshot, `n_used`, Dn10/50/90, Dv10/50/90, Ds50, D[3,2], D[4,3], `span_vol`, `fines_vol_pct_100`, `boulders_vol_pct_1000` + tail counts `n_below_100_um`/`n_above_1000_um`, `sweet_lo/hi_um`, `sweet_spot_pct`, `sweet_spot_def` (e.g. `vol_[0.80,1.25]xDv50_v1`), `mode_vol_um` + `mode_bin_ln_width`, KDE params (`kde_weighting`, `kde_bandwidth_ln`, `kde_n_eff`, grid limits) |

**`engine` / `engine_version` stamped per run** on `runs` (`blood-pure` vs
e.g. `python:<script>@<version>`) so a mixed history stays auditable and
comparable. **Storing all particles, not bins:** ~1–15k rows/run ≈ 0.05–0.5 MB —
negligible next to an 8 MB JPEG — and buys recomputation under any future
cutoff/binning/quantile/sweet-spot definition, recalibration via `area_px`, and
the KDE raw points (design note, W8 §2). Bins are a render-time derivation; no
bins table in v1. `run_stats` is a table, not a view, so a datasheet regenerated
in a year reproduces bit-identical headline numbers. One photo = one run in v1
(`n_images` anticipates a future `run_images` migration; until then frames are
separate runs selected together in `compare`). Insert path **[PROPOSED]** (§4
S-DB): one `tx_write` for runs+particles+stats; bulk-insert ergonomics **on
0.0.26 unverified** — spike item (§10). Free text for grinder/coffee/processing
(deliberate — no lookup tables; `SELECT DISTINCT …` autocomplete needs no schema
change later, W8 §2).

### Single-writer rule

**Blood always owns storage — the sidecar never writes the DB.** Any sidecar
returns particle rows (`equiv µm`, Feret µm or empty, `area_px`) plus QC
counters; Blood validates them (§9 contract) and inserts in its one
transaction (W8 §1.3-A′). Storage fallbacks ranked in W8 §1.3: A′ sidecar
exchange co-primary *for analysis only*; subprocess `sqlite3` CLI = fallback
driver only (same file/DDL); files-only = rejected as primary (kept as export).

---

## 7. Outputs (condensed from W8 §3–§5)

### 7.1 Headline metrics — every label, every time

Particle *i*: headline diameter `d_i` = area-equivalent µm (from `area_px`).
Weightings: number ∝1, surface ∝d², volume ∝d³ (π/6 cancels). All volume
figures are **derived** under the stated assumptions (one shape factor, one
density, spheres) and every output prints that (W8 §3, v1 §7.5 footer).

- **Quantile convention [proposed, W4]:** weighted empirical CDF per weighting;
  x-quantile log-linearly interpolated in `ln d` between bracketing particles;
  clamp at first/last particle (never extrapolate); zero-width brackets skipped.
  Unit-test anchor: 1000×100 µm + 1×1000 µm → Dn50=100 µm, D[3,2]=182 µm,
  D[4,3]=550 µm.
- **Dn10/50/90** (by number, native) · **Dv10/50/90** (by volume, derived) ·
  Ds50 (detail) · **D[3,2]** `Σd³/Σd²` · **D[4,3]** `Σd⁴/Σd³` ·
  **span (volume)** `(Dv90−Dv10)/Dv50` · **fines** `100·Qv(100µm)` and
  **oversize** `100·(1−Qv(1000µm))` — both "% of detected ≥ cutoff", with tail
  counts `n<100`/`n>1000` printed beside them. **POC-primary cutoff printed on
  every output: `10 px = 75 µm @1:2` (38 µm @1:1).** At 1:2 fines are flagged
  `fines_partially_observed` when `cutoff_um > 50` **[PROPOSED]** (only
  [75,100) µm observed); ">1000 µm" at filter scale is main-population tail,
  labelled "oversize", with its n-count doing the honesty work.
- **60% Coarse Peak Width (Kaffeemacher headline)** `W60 µm = Qcoarse⁻¹(0.80) − Qcoarse⁻¹(0.20)`, coarse = volume distribution renormalised above 100 µm; definition string `coarsepeak60_v1`; **[PROPOSED endpoint convention]** — Kaffeemacher defines it as 'size range containing 60% of coarse (>100µm) mass' but does not publish exact percentiles (W4 §1.4). Printed in µm beside sweet-spot % (absolute vs relative width). Their >~300µm 'scattered' observation is espresso/lab context (W1 §1.2), NOT a filter acceptance limit — do not print it as a verdict.
- **Mode** = centre of the fullest volume log-bin **above 100 µm**, bin width
  stated (default √2 series); NULL on a top-two tie **[PROPOSED]**.
- Never a bare "D50": every number carries weighting, diameter definition,
  N, cutoff (µm+px), µm/px + how calibrated, scale/crop (§7.4 footer, §4 S10).

### 7.2 Sweet spot — PROPOSED, needs the user's nod (§11.1)

> **[PROPOSED], not a standard (no cited coffee "sweet spot" band was found in
> W1–W4 or W8's searches): sweet-spot % = volume % within
> `[0.80 × Dv50, 1.25 × Dv50]`, computed empirically (log-linear Qv interpolation,
> §7.1), stored with bounds + definition string `vol_[0.80,1.25]xDv50_v1`.**

Log-symmetric (`1/0.80 = 1.25` ⇒ band = `Dv50 ×/÷ 1.25` = `ln Dv50 ± ln 1.25`;
geometric mean of bounds = Dv50) — centred in the same log geometry the charts
use; an arithmetic ±20% band would tilt in ln for no benefit (W8 §3.2).
Alternatives tabled (all switchable in `settings` at zero re-analysis cost
because particles are stored): log ±10% [0.909,1.10] (strict discriminator),
log ±50% [0.667,1.50] (lenient, span-like), arithmetic ±10% [0.90,1.10],
arithmetic ±25% [0.75,1.25]. **Honesty box printed on every datasheet:** the %
is centred on the run's *own* Dv50, so it measures concentration/width, **not**
closeness to any externally-correct grind. A fixed-target variant (vs a
reference run's Dv50) is a compare-time computation (§7.4), not a stored stat.

### 7.3 KDE spec (W8 §3.3, W7 S9)

Gaussian KDE on **`y = ln d`** (log-domain removes the d=0 boundary problem by
construction; charts plot density **per ln µm**, no back-transform for display).
Weighted (`f̂(y)=Σ w̃ᵢ·(1/(h√2π))·exp(−(y−yᵢ)²/2h²)`): **volume-weighted**
headline curve, number-weighted detail only — never mixed in one curve.
Bandwidth = **Silverman `bw.nrd0` form on ln d**:
`h = 0.9·min(sd_y, IQR_y/1.34)·n_eff^(−1/5)` with weighted sd/IQR (population sd,
**[PROPOSED]**) and `n_eff=(Σw)²/Σw²` (SciPy's `silverman` is a *different*
rule — name ours `silverman_nrd0` so nobody "fixes" it). Floor **[PROPOSED]**:
`h ≥ max(0.25×hist_bin_ln_width, 0.02)`; if sd=IQR=0 ⇒ no KDE, flag
`kde_degenerate`. Grid: 256 points in ln from `ln(cutoff)` to `ln(max d)`,
renormalised to unit integral over the grid (density of *detected ≥cutoff*
particles — stated). **Shown always with the histogram** (bars scaled to density
per ln µm so curve and bars are comparable) unless `--no-kde` — no noise-detector
heuristic **[PROPOSED]**. Bimodality warning (why the guardrail matters):
normal-reference bandwidths oversmooth bimodal data (coffee: fines+main peaks);
never read a KDE peak/valley/mode as a result — empirical quantiles (§7.1)
remain headline. Flag `kde_low_neff` when volume `n_eff < 100` **[PROPOSED]**.
Params (`h`, weighting, `n_eff`, grid) stored in `run_stats` (§6).

### 7.4 Datasheet mock layout (text; values illustrative, structure literal)

Values below are W8's mock structure with the cutoff **corrected** to X-T30
numbers (75 µm @1:2; W8's mock printed its X-T6 61 µm — §12). BLOCK verdicts
replace the headline table with the stamped reasons (§4 S10).

```text
┌──────────────────────────────────────────────────────────────────────┐
│ PARTICLE-SIZE DATASHEET · run #12 · 2026-12-29 · psd 0.1.0 / blood 0.0.26 │
│ Grinder: 1Zpresso K-Max    Setting: 12 clicks                         │
│ Coffee:  Sidamo Guji       Processing: washed                        │
│ Beans:   frozen before grinding: NO                                   │
├──────────────────────────────────────────────────────────────────────┤
│ QC   N=980 accepted (≥cutoff) · 14 edge-rejected · 22 clumped        │
│      flags: fines_partially_observed (1:2 cutoff 75 µm)              │
│      capture: JPEG · DSCF1204.JPG · sha256:9f3c…e1 · conversion: none│
│      tray: translucent tray · scale 1:2 · 7.53 µm/px (ruler)          │
│      cutoff: 10.0 px = 75 µm · overlay: DSCF1204.overlay.png          │
│      segmenter: blood-classical (sidecar-unavailable: <reason>)      │
├───────────────────────────────┬──────────────────────────────────────┤
│ Measure (µm unless stated)    │ by number │ by volume │ surface      │
│  D10 / D50 / D90              │ 180/420/810 │ 280/720/1250│  —/—/—   │
│  D[3,2] Sauter                │     —      │      390    │            │
│  D[4,3] De Brouckère          │     —      │      830    │            │
│  Span (vol) (Dv90−Dv10)/Dv50  │     —      │      1.35    │            │
│  Fines <100 µm (vol % of det.)│     —      │       4.6 %  │ n<100=210  │
│    (band [75,100) only at 1:2)│     —      │              │            │
│  Oversize >1000 µm (vol %)    │     —      │      18.4 %  │ n>1000=88  │
│  Sweet spot (vol %) [PROPOSED]│     —      │      38 %    │            │
│    band [0.80,1.25]×Dv50 = [576, 900] µm                               │
│  W60 coarse peak width        │     —      │     420 µm   │            │
│    coarsepeak60_v1 [PROPOSED]                                          │
│  Main-peak mode (vol, √2 bins)│     —      │      650     │            │
├───────────────────────────────┴──────────────────────────────────────┤
│ [chart 1] Cumulative by volume Qv(d), log µm axis, Dv10/50/90 ticks, │
│           100 µm line          DSCF1204-cumulative.png               │
│ [chart 2] Volume histogram (√2 bins, density per ln µm) + Gaussian   │
│           KDE on ln d (h=0.118 ln µm, vol-weighted, n_eff=38)        │
│           DSCF1204-density.png                                       │
├──────────────────────────────────────────────────────────────────────┤
│ Assumptions & method (every datasheet, no exceptions):                │
│ diameter = area-equivalent √(4A/π); volume ∝ d³ assumes one shape    │
│ factor & density (fines/boulders caveat); quantiles log-linear in    │
│ ln d (loglinear_Q_vs_ln_d_v1); % are of detected ≥75 µm only —       │
│ fines <100 µm partially observed at 1:2; capture/conversion as QC;   │
│ sweet spot = vol% in [0.80,1.25]×Dv50 (own median — width measure,    │
│ not a target) [PROPOSED §11.1]; KDE display-only, numbers empirical; │
│ N, cutoff, scale, calibration as in QC block above. Generated …      │
└──────────────────────────────────────────────────────────────────────┘
```

Formats Blood can emit **[PROPOSED]** (W8 §5): **Markdown datasheet primary**
(own template; `pkg/md` parses, doesn't generate) + own-drawn **PNG** charts/
overlay (text-in-raster needs a font — `pkg/image` text primitive
`unverified`, spike gate §10; fallback = tiny bitmap font or **SVG-first** —
hand-written `<rect>/<polyline>/<text>`, diffable, `--svg`) + optional single-file
**HTML** (browser-print path). **PDF not promised** (no writer verified).
CSV/JSON via `psd export`. Filenames `datasheet-run12.md`,
`datasheet-compare-12-15-18.md`, `<stem>-cumulative/-density.png|.svg` in
`--out DIR` (default `./datasheets/` **[PROPOSED]**). Regeneration is
idempotent from the DB alone.

### 7.5 Comparison view (W8 §4)

Unit = stored run. **Select:** explicit ids primary (`psd compare 12 15 18`);
filter-resolved convenience (`--grinder/--coffee/--processing/--frozen/
--room-temp/--setting/--since/--limit`, `--last N`) records the resolved id
list + filter in the output for reproducibility. **Minimum 2 runs; warn (don't
refuse) above 6 overlaid curves [PROPOSED]** — i.e. ≤6 is the supported overlay
size. Terminal-only `compare` (no `--out`) prints text + delta table, no charts.

Comparison datasheet = §7.4 skeleton with: one mini header block per run (the
5 fields each — where "frozen vs room" is legible at a glance); **combined
cumulative-by-volume chart** (log-µm axis auto-ranged to the union, Dv-tick
markers per curve, 100 µm line, fines region shaded "partially observed at
1:2", optional indicative ~500–1200 µm main-peak zone shaded as orientation
only, `--no-ref-band` to omit **[PROPOSED]**); **density chart** (per-run volume
histograms + §7.3 KDE per run, legend `#id grinder setting frozen?`);
**delta table** (rows: Dn/Dv10/50/90, D[3,2], D[4,3], span, fines %, oversize %,
sweet-spot % + band, mode; columns: one per run sub-headed `N · cutoff µm ·
scale · µm/px`, plus **Δ vs first-selected run** — absolute for µm, explicitly
`pp` (percentage points) for %, relative Δ% for diameters alongside; reference
named in header, e.g. "Δ vs #12"); optional `--sweet-ref first|last`
fixed-target sweet-spot per run vs the reference Dv50 **[PROPOSED]**.
**QC banners printed, not silent:** differing cutoffs (e.g. 38 µm @1:1 vs
75 µm @1:2) ⇒ "not like-for-like; compare Dv quantiles above the higher cutoff
only with caution" (runs are **never concatenated or silently merged**);
runs carrying `low_n`/`high_clump`/`kde_low_neff`-class flags are listed.
Repeats shown side-by-side as selected; no automatic averaging in MVP.

---

## 8. CLI commands (from W8 §6)

Program `psd`. **[PROPOSED]** surface (behaviour, not a claim about Blood argv
APIs; `@derive(cli.Command)` was spike-proved per W3). Guiding rule: **the 5
metadata fields are the only things ever asked for**; precedence per field:
explicit flag → `settings` last-value → default → tty prompt (default shown) →
error naming what's missing. Capture labelling (filename, size, SHA-256,
format, `conversion_step='none'` in POC) is automatic, never prompted (§6).

```text
psd init [--db PATH]                        # create DB + migrations; print DB path
psd template [--out template.md]            # blank run-sheet skeleton (5 fields +
                                            # examples). Documentation aid only.
psd add <photo.jpg> [options]               # analyse ONE photo: decode → segment →
                                            # measure → stats → overlay → one DB tx
    --grinder TEXT  --setting TEXT  --coffee TEXT  --processing TEXT
    --frozen | --room-temp                  # default: last value (first run: room-temp)
    --db PATH                               # default: $PSD_DB or ./psd.db
    --scale 1:2|1:1                         # default 1:2 (POC primary); sets label +
                                            # µm/px preset (7.53 / 3.77, corrected §12)
    --um-per-px REAL                        # default: settings preset for --scale
    --engine NAME                           # default blood-pure; sidecar name recorded
    --tray TEXT  --cutoff-px REAL (=10) | --cutoff-um REAL  --out DIR
psd list [--grinder T] [--coffee T] [--processing T] [--frozen|--room-temp]
         [--setting T] [--since DATE] [--limit N=25] [--json]
psd show <id> [--json]                      # metadata + stats + QC, text only
psd compare <id> <id>… [--out DIR] [--no-kde] [--sweet-ref first|last]
psd compare --grinder T [--frozen] …        # filter-resolved; resolved ids printed
psd datasheet <id> [--out DIR] [--no-kde] [--svg] [--sweet LO,HI]
psd datasheet --compare <id> <id>… [--out DIR] [--no-kde] [--svg]
psd export <id> [--csv|--json] [--out FILE] # particles + metadata (backup/interop)
psd settings [--show] [--set key=value]…    # last-values, calibration presets, sweet factors
```

Flow notes (W8 §6): `add` success prints new id + one-line summary
(e.g. `#12 Dv50=720µm span=1.35 fines=5%* sweet=38% N=980 cutoff 75µm @1:2`,
`*` = flag-attached when the 1:2 fines band is partial) + QC flags +
`next: psd datasheet 12`. `N=0` ⇒ failure, nothing stored; `N<300` ⇒ stored
with `low_n` (labelled, not refused). Repeats are one line
(`psd add IMG.jpg --setting 13`). Non-tty ⇒ error naming missing fields,
exit ≠0 (interactive line-read API `unverified` — spike §10; flag-only path
works regardless). `datasheet` never re-analyses the photo; `--sweet LO,HI`
recomputes that display only from stored particles (stored stat untouched).
Errors to stderr, non-zero exit, always naming the remedy.

---

## 9. Library decision (from W9)

**80/20 split, single choice: Blood does everything; a Python 3.12 sidecar
(`scikit-image==0.25.2` + SciPy `distance_transform_edt`) does exactly one job —
distance-transform + `peak_local_max` markers + watershed splitting of
suspect-blob crops — spawned once per run via `std.sys.Process`, returning
16-bit PNG label crops.** Why scikit-image over OpenCV for this job: its
mask-based `watershed(-distance, markers, mask=…)` + `peak_local_max
(min_distance)` API is the direct expression of W7 Method A (W9 [F19]);
Fiji = same algorithm in a ~0.5–0.7 GB JVM/macro stack for zero gain;
Cellpose = cell prior + CC-BY-NC weights + PyTorch weight; StarDist =
star-convex shape family structurally wrong for concave shards + TensorFlow
coupling; ilastik = 650 MB + training burden for a problem Otsu may not have
(W9 §2, §4.1). **Pinning contract:** venv + frozen lockfile generated at
install-spike time (`sidecar/requirements.lock` from `pip freeze`; hand-typing
transitive versions would be `unverified`); Blood runs `--selftest` requiring
`scikit-image==0.25.2` exact match — mismatch ⇒ fallback, never a silent run.

**Interface contract (W9 §4.2):** workdir `<run>/sidecar/` with
`in/manifest.csv` (`crop_id,x0,y0,w,h,src_label,min_distance_px,
threshold_abs_px`) + `crop_<id>.png` (8-bit mask, pad 8px **[PROPOSED]**) →
`out/crop_<id>_labels.png` (16-bit PNG: 0=bg, 1..k), `splits.csv`,
`sidecar.json` (status, versions, params echoed). Blood-side suspect selection
without a DT (Blood has none yet): suspect iff `area_px ≥ A_cutoff` **and**
(fill ratio `area/(w·h) < 0.75` **or** `area > 4×` session median) **[PROPOSED,
tune in bake-off]**; `min_distance_px` Blood-computed per session
(`max(3, round(0.4×cutoff_diameter_px))` **[PROPOSED]**). Blood validation (all
must pass else fallback): dims match; `labels==0` exactly where mask==0; every
fg pixel ≥1; `n_labels≥1`; versions match pin. Blood renumbers into its own
label map and measures everything downstream in pure Blood. **Fallback
(explicit):** python/selftest missing, version mismatch, nonzero exit, timeout
**[PROPOSED 120 s/run]**, or any validation failure ⇒ pure-Blood classical
path exactly as W7 MVP (no splitting unless/until pure Method A lands), clumps
flagged, datasheet stamped `segmenter=blood-classical (sidecar-unavailable:
<reason>)`. `--segmenter blood|sidecar` forces either path for the bake-off.
Process-timeout plumbing is `unverified` — spike it (§10).

**Adoption gate — 3-way bake-off (W9 §4.3), decides sidecar, format (§5), and
the "10×" question together.** Samples: 5 filter/coarse settings spanning
~300–1500 µm; per sample 3 re-spreads × 2 frames = 30 frames; same saved frames
through both segmenters (paired). Arms: **(a)** pure-Blood classical (state
explicitly if Method-A watershed is not yet in Blood ⇒ (a) = no-split baseline);
**(b)** Blood + sidecar (§9 contract, params logged); **(c)** sieve reference
(if Kruve/lab stack available; compare by rank + mass-vs-volume mapping, expect
a documented width-vs-d_eq offset) / hand-labelled subset (all suspect crops in
3 frames/sample labelled single vs multi-k by overlay review; ambiguous/stacked
= *unresolvable*, excluded from precision/recall denominators — the physics
ceiling). Nested format arm per §5. **Pre-registered metrics [PROPOSED]:**

| Metric | Adoption rule [PROPOSED] |
|---|---|
| Dv50 repeatability CV (3 re-spreads) | sidecar must not worsen CV vs (a); target ≤5% (W4 gate) |
| Split precision/recall (hand-labelled crops) | (b) beats (a) split-F1 by ≥0.20 **and** over-split on true singles ≤5% |
| Dv50/Dv90 shift (b)−(a) | report; shift toward sieve-rank agreement (c) supports (b) |
| Sieve rank agreement | both segmenters rank 5/5 correctly to claim setting discrimination |
| Runtime incl. subprocess | (b) ≤30 s/frame [PROPOSED] on the laptop, else reject/tune |
| Failure rate | >10% fallbacks ⇒ sidecar not shippable as default |

**Two-phase honesty rule:** Phase 1 (sidecar vs no-split (a)) tests *whether
splitting helps on coffee at all* — it does **not** prove scikit-image > a
future pure-Blood watershed. When/if pure Method A lands in Blood, re-run as
(a′) Blood-watershed vs (b) sidecar and only then decide permanently.

**"10× accuracy" verdict: No — honestly.** As a total-accuracy claim it is
unsupported (W9 §3). The one place a library-sized gain is plausible is
*touching-particle splitting vs a no-split baseline* — but that gain belongs to
the watershed **algorithm** (W7 Method A), which pure Blood is already planned
to implement; a library mainly de-risks that implementation. On a well-spread
monolayer the same library gains ~nothing. No library fixes calibration, prep/
occlusion, projection physics, or d³ weighting (one merged pair = a 1.41d fake
particle at 2.83× volume weight, computed), and no segmenter converges a photo
Dv50 onto a laser/sieve Dv50 — they measure different diameters. The honest
ceiling is a **repeatable, calibrated ranking of grinder settings** (proposed
gate: Dv50 CV ≤5%, fines-% range ≤5 pp across re-spreads). ML (Cellpose/
StarDist/U-Net via subprocess, W7 §3) stays off the default path: Blood runs no
neural net, installs are multi-GB/TensorFlow-coupled, CPU inference is
minutes-scale `[unverified]`, and no coffee-shard benchmark for any candidate
was found — invoke ML only behind its own A/B gate + opt-in, never silently.

---

## 10. Validation + build roadmap MVP → v2

Each step = one testable deliverable. **Step 0 is physical/spike gates — no
code is trusted until they pass** (W6 tests, W8 §8 spikes, W9 §4.3 bake-off
protocol, W9 §1.5 format gate).

**Step 0a — Desk tests T1–T4 (+T5) (§3.5).** *Test:* written pass/fail per test
on the user's laptop/tray; any failure ⇒ front-diffuse fallback rig chosen and
recorded before any measurement is trusted.

**Step 0b — Blood spikes (W8 §8 + W9 §4.2/§1.5, all small):** (i)
`sql.migrate` + `tx_write` bulk insert ~15k particles on 0.0.26 (ergonomics/perf
`unverified`; API documented at tag); (ii) chart text: does `pkg/image` have a
text primitive? No ⇒ bitmap-font vs SVG-first decision (§7.4); (iii)
interactive stdin prompt (flag-only works without it); (iv) `std.sys.Process`
argv form + timeout plumbing (sidecar spawn; also validates the §9 exchange
format round-trip); (v) `pkg/csv` write end-to-end (W3: adjacent-not-run)
before `export --csv` is promised; (vi) sidecar install-spike: frozen venv +
`--selftest` version gate; (vii) one RAF→TIFF16 conversion inspected by
eye+histogram with the exact converter command recorded (§5). *Test:* each
spike has a written pass/fail + the artefact it was meant to de-risk.

**Step 1 — Skeleton + DB.** Pinned `blood 0.0.26` project; `psd init` creates
the §6 DB (migrations, `synchronous=FULL`); `settings` presets seeded with the
**corrected** X-T30 numbers (7.53 @1:2 / 3.77 @1:1). *Test:* spike-style
insert/query round-trip read back by system `sqlite3`; a deliberately corrupted
µm/px preset is detectable in `show`.

**Step 2 — Ingest + calibration + template.** JPEG inspect/decode (explicit
`Caps`), EXIF orientation (own parser or mandated upright shots, flagged),
per-session+scale µm/px from a measured span (ruler primary, template bar
cross-check §3.3), blank-frame capture CRITERIA wired to S2; Blood template
generator (device-px PNG modes A/B/C + stored screen profile). *Test:* ruler
reads 1.000 mm in every used zone; template bar re-measures nominal by ruler;
v1 spike image still decodes/thresholds to 4,054 dark px (W3 anchor).

**Step 3 — Preprocess + label (no-split MVP).** Gray+blur, Otsu fixed-per-session,
3×3 close + hole-fill, union-find labelling, area cutoff, edge exclusion,
clump/crowding counters, mandatory overlay PNG. *Test:* exactly 2 labels on the
W3 two-disc image, areas within 2%; blond+dark roast spreads pass overlay QA;
`too-crowded`/`clumps` flags fire correctly on deliberately bad spreads.

**Step 4 — Measure + stats + datasheet.** d_eq headline (+Feret NULL in MVP),
Dn/Dv/Ds, D[3,2], D[4,3], span, fines/oversize with 75 µm @1:2 cutoff labelling,
mode with tie rule, sweet-spot **[PROPOSED §11.1]**, KDE (§7.3), Markdown
datasheet + charts (PNG or SVG per Step 0b-ii), `add/list/show/compare/
datasheet/export` (§8); DB written in one transaction per `add`. *Test:* toy
example reproduces Dn50=100, D[3,2]=182, D[4,3]=550 µm; a datasheet regenerated
from the DB alone reproduces every headline; `N=0` stores nothing.

**Step 5 — Validation gate (v1 §9, scoped to filter POC).** Beads (~100/300/
600/1000 µm or available equivalents) recovery; sieve fractions (photograph each
fraction; expect/document the width-vs-d_eq offset); repeatability 3× same
spread vs reproducibility 3× re-dispersed; setting-comparison acceptance
**[PROPOSED]**: ≥3 repeats/setting, accept a comparison only if Dv50 CV ≤5% and
fines-% range ≤5 pp. *Test:* written pass/fail per criterion; bake-off `h` and
§4 thresholds set from these spreads, not theory.

**Step 6 — Bake-off (§9 + §5).** 5 samples × 3 re-spreads × 2 frames; arms
(a)/(b)/(c) + hand-labelled subset + nested FINE-vs-TIFF16 format arm; synthetic
overlapping-disc ground truth for split tuning. *Test:* pre-registered metrics
table filled; adoption rules (§9, §5) applied as written — including the
two-phase rule (Phase 1 ≠ sidecar-vs-future-Blood-watershed verdict).

**Step 7 — Splitting adopted (one of), stamped per run.** Either the sidecar
(§9 contract + fallback + stamp) becomes default, or pure-Blood Method A is
implemented and Phase-2 re-bake-off decides; if neither passes, MVP ships
clumps-flagged-not-split permanently. *Test:* split-F1/over-split/CV from Step 6
reproduced on fresh spreads; a comparison series never mixes segmenters silently.

**v2 (each behind its own spike/gate):** Feret via own convex hull (nullable
column already in schema); concave-point second opinion only if validation
shows wins (W7 §2.3); in-frame scale-bar/template detection for calibration
(`unverified`, manual span stays default — W7 §6); retrospective flat-field
only after validation against measured flats; multi-frame merged runs
(`run_images` migration — until then separate runs + `compare`); model fits
(lognormal mixture / Rosin–Rammler with fit-quality labelling, v1 §7.4);
ML subprocess (Cellpose first) only after a labelled coffee dataset + A/B gate
(W7 §3, W9 §2.2 — StarDist rejected on shape family); TIFF16-default ingest only
if the §5 gate promotes it; optional GUI/TUI only after `pkg/ui` headless +
native-window proof on Linux (unchanged risk, §12); RAW tethering last.

**Never on the critical path:** native GUI, RAF decode in Blood, tethering,
Blood ML runtime (does not exist), PDF writer — all W3-risky or absent.

---

## 11. Decisions needing the user's nod

Numbered; **DEFAULT chosen** (what v2 builds if silent) + alternative +
consequence. Items 1–5 are the load-bearing five; 6–7 fold in W8 §8's remaining
nods so nothing is silently decided.

1. **Sweet-spot band.** DEFAULT: volume % in `[0.80, 1.25] × Dv50`
   (`vol_[0.80,1.25]xDv50_v1`, §7.2). Alternative: log ±10% / ±50% or arithmetic
   ±10% / ±25% (table in §7.2). Consequence: none structural — particles are
   stored, so the band can be switched in `settings` and every stored stat
   recomputed at zero re-analysis cost; but cross-run comparisons are only
   valid within one definition string. AMENDED 2026-12-29 (issue #4): both W60µm and sweet-spot % are printed; user confirmed §11 defaults (items 2-5) and directed laptop investigation in place of manual T-tests (see w12 annex).
2. **Backlight vs front-diffuse.** DEFAULT: laptop-screen backlight (§3.2/§3.3)
   **conditional on T1–T4 (+T5) passing on the user's desk** (§3.5). Alternative:
   front-diffuse large soft light (W2 §3). Consequence: if any T-test fails, the
   template/flat-field design still works (template becomes a framing aid seen
   in front light only if legible — otherwise physical-ruler calibration and a
   photograph-the-empty-tray flat); the rig choice is recorded per session
   (`stack_id`) so runs from different rigs are never silently pooled.
3. **Sidecar adoption gate.** DEFAULT: sidecar ships **only if** the §9 bake-off
   rules pass (split-F1 +≥0.20, over-split ≤5%, CV not worsened, ≤30 s/frame,
   ≤10% fallbacks); otherwise pure-Blood classical (clumps flagged, or pure
   Method A if implemented and Phase-2-verified). Alternative: adopt on faith /
   implement pure watershed first and skip the sidecar. Consequence: faith
   adoption risks a second runtime + version-drift for an unmeasured gain;
   pure-first delays splitting by the hardest Blood module (W3 estimate).
4. **JPEG-in-POC vs TIFF16-first.** DEFAULT: shoot `FINE+RAW`, consume JPEG
   Fine, archive RAF checksumed; TIFF16 promoted only if the §5 gate's >5%
   rule fires. Alternative: TIFF16-first ingest (needs a pinned converter,
   per-format recalibration, 155.7 MB/frame working set). Consequence: JPEG-first
   may carry a (measured-at-gate, currently `unverified`) few-% edge effect at
   the fine end of the main peak; TIFF-first pays converter/demosaic risk before
   any measurement exists — while archiving RAW keeps the upgrade irreversible-
   free either way.
5. **Metadata free-text lock-ins.** DEFAULT: the 5 fields are free text as
   entered (setting verbatim; `grinder_setting_num` auto-derived only when the
   text is a bare number), filtered case-insensitively, **no lookup tables**
   (W8 §2). Alternative: controlled vocabularies / lookup tables. Consequence:
   typos fragment filters ("K-Max" vs "k-max" — mitigated by `COLLATE NOCASE`
   and DISTINCT-based autocomplete later, no schema change); lookups would need
   create/manage UI for data one user types once per run. **This item also
   carries the frozen-flag semantics:** DEFAULT label = "frozen before grinding"
   (`coffee_frozen=1`); if the flag means something else, only the datasheet
   label changes, never the column.
6. **KDE display policy.** DEFAULT: KDE always drawn alongside the histogram,
   empirical numbers always headline, `--no-kde` to hide (§7.3). Alternative:
   noise-triggered showing. Consequence: always-on risks eyes reading oversmoothed
   bimodal curves as results — mitigated by the printed h + "display only"
   labelling; a trigger heuristic would be one more unvalidated threshold.
7. **Capture-rig record.** DEFAULT: `stack_id`/screen-profile recorded per
   session and change = recalibrate per scale (§3.3). Alternative: treat rig
   changes as invisible. Consequence: invisible changes silently invalidate
   µm/px and flat-field (the two silent-error modes in §4) — rejected; the
   record is system-captured, never a user prompt.

---

## 12. Superseded v1 assumptions + consolidated unverified list

### Superseded / corrected (v1 → v2)

| v1 assumption (`particle-size-distribution-app.md`) | v2 (authoritative) |
|---|---|
| Camera **X-T6**: 23.5×15.7 mm, 7728×5152 (39.8 MP), pitch 3.04 µm/px; cutoffs 30 µm @1:1 / **61 µm @1:2** (good 61/122 µm); presets 3.04/6.08 | **X-T30**: 23.5×15.6 mm, 6240×4160 = 25,958,400 px, pitch **3.77 µm/px**; cutoffs **38 µm @1:1 / 75 µm @1:2** (good 75/151 µm); presets **3.77/7.53** (W6 §1.3). **W8's X-T6 leftovers** (61 µm mock cutoff, `[61,100)` fines band, 6.08/3.04 seeds, 30-vs-61 compare banner) are corrected to 75 µm / `[75,100)` / 7.53/3.77 / 38-vs-75 throughout v2 |
| POC implicitly espresso-first (1:1 for fines/espresso peak, espresso ranges) | **FILTER/coarser POC only**; 1:2 primary, 1:1 secondary fines check; espresso = future work (W8 scope, W9 brief) |
| Body IBIS present (X-T6 5-axis) | X-T30: **no body IBIS listed** (OIS lenses only) — irrelevant on a stand; lens OIS off (W6 §1.1/§4) |
| Pixel-cap footgun: 39.8 MP frame exceeds 32 MP default cap, raised `Caps` mandatory | 25.96 MP is **below** the default cap (W6 §1.3 computed comparison); explicit `Caps` still recommended defensively (W7) — footgun effectively gone for X-T30 JPEGs |
| Lighting: front-diffuse default; light-table translucent tray = one option | **Laptop-screen backlight + generated template = conditional first choice**, gated by T1–T5; front-diffuse = named fallback (W6 §2.6) |
| Settings: RAW+JPEG (app imports JPEG), base ISO 125, Clarity/Texture off | **`FINE+RAW` shot, JPEG Fine consumed, RAF archived** (W9 §1.5); ISO **160**; Clarity/Texture **n/a on original X-T30** (possible ID check for II/III, W6 §4) |
| Watershed: pure-Blood v2 module, out of MVP; fallback ladder pure → FFI → subprocess | Splitting implementation = **gated scikit-image sidecar on suspect crops** inside the ladder (pure-Blood remains fallback + possible Phase-2 winner); FFI OpenCV shim stays last-resort `[FFI-spike]` (W9 §4) |
| Storage: CSV/JSON files; DB engine an open question (W3 blind spot) | **Blood native `sql.sqlite`/`bsqlite` spike-verified**; DB primary, files = export only; `synchronous=FULL` fix (W8 §1) |
| Stats: Dn/Dv, D[3,2]/D[4,3], span, fines/boulders, modes; KDE only as a display-curve idea in the plan | Same core **plus** sweet-spot **[PROPOSED §11.1]**, full KDE spec (§7.3), tail counts, `fines_partially_observed` at the 1:2 cutoff — all with v2 X-T30 numbers |
| GUI risk: `pkg/ui` on Linux unproven (wgpu-native absent) | **Unchanged.** CLI-first MVP; GUI v2 behind the same headless+native-window proof (v1 §11 step 12) |

### Consolidated unverified list (hedges preserved — nothing here is a spec)

- **Body/rig identity:** user's exact body (original X-T30 vs II/III — Clarity/
  Texture menus would betray II/III), macro lens owned, laptop model/panel type
  (PWM behaviour, nits, viewing-angle falloff, heat/vents), tray/diffuser
  material transmission, screen→diffuser gap optimum, template legibility
  through the stack, moiré at 1:4 (W6 §6).
- **Capture numbers:** starting shutter time and the 1/100 s floor; macro DOF
  CoC c=0.02 mm and pupil≈1 effective-aperture factor; Sharpness/NR edge-effect
  magnitude; Lens Modulation Optimizer / Long Exposure NR at macro; 1%
  template-vs-ruler threshold (W2 heuristic); N≥1000 and ≤10–20% coverage
  heuristics (W2, carried).
- **Pipeline thresholds [PROPOSED]:** all §4 QC thresholds, blur σ, adaptive
  window, `A_hole_max`, watershed `h`, solidity suspects, clump estimator
  constants — to be set from validation spreads (Step 5), none is a cited
  standard. Retrospective flat-field on grounds; blond-roast saturation
  fallback; EXIF Fujifilm flavour; concave-point value on shards.
- **Speeds/sizes:** W7 §5 timings (estimates anchored to the W3 synthetic
  spike); ML install sizes + 26 MP inference times; scikit-image total installed
  MB; OpenCV wheel sizes (downstream measurement, version-dependent); Fiji
  macro runtime (W9 §5).
- **Format:** numeric JPEG quality factors for X-T30 FINE/NORMAL (unpublished);
  JPEG↔TIFF16 Dv50 delta on this rig (the §5 gate must measure it); exact
  dcraw/LibRaw X-Trans demosaic flags + LibRaw-CLI equivalence; X-T30 TIFF16
  crop offset vs JPEG geometry; Blood TIFF16/PNG16 decode at 26 MP (unspiked).
- **Blood spikes outstanding (W8 §8, W9 §4.2):** `sql.migrate`/`tx_write` bulk
  ergonomics on 0.0.26; `pkg/image` text primitive existence; stdin line-read;
  `std.sys.Process` argv + timeout plumbing; `pkg/csv` write end-to-end;
  sidecar exchange round-trip (W9 format); FFI OpenCV shim (unbuilt).
- **Statistics/coffee (carried from v1 §12):** no cited standard for the sweet-
  spot band (§7.2 — ours, needs nod); Silverman oversmoothing on bimodal coffee
  (documented behaviour, mitigated by histogram guardrail); all brew-range
  figures indicative/sample values, never acceptance limits; model-fit
  thresholds (RMSE >~3 pp / Dv50 >~5%) proposed-only.
- **Libraries (W9 §5):** absence of a coffee-shard benchmark for every candidate
  (a statement about the search, not proof none exists); Cellpose licence
  discrepancy (BSD-3 classifier/code vs GPLv3 README badge — resolve from
  LICENSE at pin time; weights CC-BY-NC); StarDist weights licence (secondary
  source only — moot given rejection); ilastik headless-prediction workflow.

---

## 13. Sources + annex map

### Annex map (all on this branch, copied unchanged)

| File | Branch / commit | Covers |
|---|---|---|
| `research/w6-capture-x-t30-backlight.md` | `origin/w6-capture` @ `52d23a3` | X-T30 verified specs + recomputed arithmetic; laptop backlight feasibility + T1–T5; generated template spec; settings card; 10-step SOP (§3) |
| `research/w7-cv-pipeline.md` | `origin/w7-cv` @ `d91b14c` | Pipeline stages S1–S10; touching-particle deep-dive (Methods A/B); ML assessment; QC flags; speed budget (§4, §9) |
| `research/w8-data-ux-datasheet.md` | `origin/w8-data` @ `dcfb2c9` | Blood native SQLite spike; DB schema; metric/KDE/sweet-spot definitions; comparison UX; datasheet; CLI (§6–§8) — **note:** its X-T6 numbers (61 µm, 6.08/3.04 presets) are superseded per §12 |
| `research/w9-format-libraries.md` | `origin/w9-libraries` @ `31d3c3a` | JPEG Fine POC + RAW archive; TIFF16 gate; library evaluation; "10×" verdict No; sidecar contract + bake-off (§5, §9) |
| `research/particle-size-distribution-app.md` | `main` (v1 synthesis, issue #1) | Base statistics/pipeline/validation/Blood audit, superseded where §12 says so |
| `docs/plans/ux-pipeline-v2.md` | `main` | v2 workplan + user's stated UX intent (§2) |

### Sources (deduplicated URLs actually used by W6–W9)

1. http://coinimaging.com/dof_macro_equation.html
2. https://acta.uni-obuda.hu/Poth_Trpovski_Loncar-Turukalo_103.pdf
3. https://andrewthomasjones.com.au/logKDE
4. https://arxiv.org/abs/1806.03535
5. https://blogs.sas.com/content/iml/2026/07/13/kde-positive.html
6. https://cellpose.readthedocs.io/en/latest/models.html
7. https://dechifro.org/dcraw/dcraw.1.html
8. https://developer.mozilla.org/en-US/docs/Glossary/CSS_pixel
9. https://developer.mozilla.org/en-US/docs/Glossary/Device_pixel
10. https://digitalcamera-support-en.fujifilm.com/digitalcameraengpcdetail?aid=000008345
11. https://digitizefluid.com/products/omni
12. https://docs.librephotos.com/docs/development/contribution/backend/opencv-wheel/
13. https://docs.opencv.org/4.13.0/d3/db4/tutorial_py_watershed.html
14. https://docs.opencv.org/4.x/d2/dbd/tutorial_distance_transform.html
15. https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.gaussian_kde.html
16. https://downloads.imagej.net/fiji/stable
17. https://egarpor.github.io/NP-EAFIT/dens-prac.html
18. https://eizo.com/library/basics/difference_in_image_quality
19. https://en.wikipedia.org/wiki/Kernel_density_estimation
20. https://fujifilm-dsc.com/en/manual/x-t30/menu_shooting/image_quality_setting/index.html
21. https://fujifilm-dsc.com/en/manual/x-t30/taking_photo/manual-focus/index.html
22. https://fujifilm-dsc.com/en/manual/x-t30/technical_notes/spec/index.html
23. https://fujifilm-dsc.com/en/manual/x30/menu_shooting/image_quality/index.html
24. https://fujifilm-x.com/en-us/products/cameras/x-t30/
25. https://fujifilm-x.com/en-us/products/lenses/xf30mmf28-r-lm-wr-macro
26. https://github.com/MouseLand/cellpose
27. https://github.com/ffangelini/particle-size-distribution-app/issues/2
28. https://github.com/stardist/stardist
29. https://github.com/thesimon82/Laplacian-Blur-Detector
30. https://hivebook.wiki/wiki/stardist-star-convex-nucleus-and-cell-detection
31. https://ilastik.github.io/license.html
32. https://imagej.net/ij/docs/guide/146-29.html
33. https://imagej.net/imaging/watershed
34. https://imagej.net/plugins/distance-transform-watershed
35. https://imagej.net/scripting/headless
36. https://imagej.net/software/fiji
37. https://joss.theoj.org/papers/10.21105/joss.00870.pdf
38. https://libraw.org/node/2872
39. https://loc.gov/preservation/digital/formats/fdd/fdd000153.shtml
40. https://man.archlinux.org/man/dcraw.1.en
41. https://nature.com/articles/s41592-020-01018-x
42. https://neubias.github.io/training-resources/flatfield_correction
43. https://opencv.org/license/
44. https://pmc.ncbi.nlm.nih.gov/articles/PMC7113072/
45. https://projecteuclid.org/journals/statistical-science/volume-19/issue-4/Density-Estimation/10.1214/088342304000000297.pdf
46. https://pubmed.ncbi.nlm.nih.gov/20656653/
47. https://pypi.org/project/cellpose
48. https://pypi.org/project/opencv-python-headless/
49. https://pypi.org/project/qualityvision/0.1.1
50. https://pypi.org/project/scikit-image/0.25.2
51. https://pypi.org/project/stardist
52. https://pypi.org/project/stardist/0.9.1
53. https://raw.githubusercontent.com/LibRaw/LibRaw/master/src/demosaic/xtrans_demosaic.cpp
54. https://reference-global.com/download/article/10.4038/engineer.v40i3.7143.pdf
55. https://ruleronline.net/guides/css-pixels-explained
56. https://scikit-image.org/docs/0.25.x/license.html
57. https://scikit-image.org/docs/stable/api/skimage.segmentation.html
58. https://scikit-image.org/docs/stable/auto_examples/segmentation/plot_watershed.html
59. https://shuttermath.com/tools/macro-dof.html
60. https://stat.ethz.ch/R-manual/R-devel/library/stats/html/bandwidth.html
61. https://stats.stackexchange.com/questions/6670/which-is-the-formula-from-silverman-to-calculate-the-bandwidth-in-a-kernel-density-estimation
62. https://toolbox365.net/tutorials/on-screen-ruler-calibration-css-pixels-vs-physical-mm
63. https://voxel51.com/glossary/image-blurriness
64. https://www.bhphotovideo.com/c/compare/FUJIFILM_XF+30mm+f_2.8+R+LM+WR+Macro+Lens_vs_FUJIFILM_XF+80mm+f_2.8+R+LM+OIS+WR+Macro+Lens
65. https://www.edmundoptics.com/knowledge-center/application-notes/imaging/limitations-on-resolution-and-contrast-the-airy-disk/
66. https://www.fujifilm-x.com/en-us/products/cameras/x-t6/specifications
67. https://www.fujifilm-x.com/en-us/products/lenses/xf30mmf28-r-lm-wr-macro/specifications/
68. https://www.ilastik.org/documentation/basics/installation
69. https://www.ilastik.org/download
70. https://www.libraw.org/docs/API-datastruct-eng.html
71. https://www.libraw.org/supported-cameras
72. https://www.mathworks.com/help/stats/ksdensity.html
73. https://www.mdpi.com/2076-3417/15/17/9712
74. https://www.ni.com/docs/en-US/bundle/ni-vision/page/introduction-to-flat-field-correction.html
75. https://www.notebookcheck.net/PWM-Ranking-Notebooks-Smartphones-and-Tablets-with-PWM.163979.0.html
76. https://www.notebookcheck.net/These-are-the-five-brightest-laptops-we-ve-tested-thus-far.316670.0.html
77. https://www.notebookcheck.net/Why-Pulse-Width-Modulation-PWM-is-such-a-headache.270240.0.html
78. https://www.rawtojpg.com/blog/exiftool-extract-jpg-from-raw
79. https://www.researchgate.net/figure/Limitations-of-StarDist-segmentations-and-unknown-truth-A-Non-star-convex-shapes_fig7_361291409
80. https://www.sciencedirect.com/science/article/abs/pii/S0031320309001435
81. https://www.w3.org/TR/PNG
82. https://x-alchemy.app/academy/clarity-sharpness-noise-reduction

Local (in-tree, not web): `research/particle-size-distribution-app.md` (v1),
`research/w1-prior-art.md`, `research/w2-imaging-protocol.md`,
`research/w3-blood-language.md`, `research/w4-statistics-coffee.md` (all on
`main`); `research/w6-*.md` … `research/w9-*.md` (this branch, §13 map);
Blood repo evidence at tag v0.0.26 as cited in W8 §7 (paths `pkg/sql/…`,
`pkg/bsqlite/…`, `std/sys/process.blood`, `std/crypto/sha256.blood`).
