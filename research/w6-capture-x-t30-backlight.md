# W6 — Capture v2: Fujifilm X-T30 + laptop-screen backlight/template

Worker W6 (capture v2) for https://github.com/ffangelini/particle-size-distribution-app/issues/2

Date: 2026-12-29. This file **replaces** the X-T6 capture assumptions in
`research/particle-size-distribution-app.md` §5 (W5 synthesis on
`main`) and `research/w2-imaging-protocol.md` §2.4/§3 (W2 annex on
`main`) — read both first; nothing below repeats their statistics,
pipeline, or validation sections. Changed inputs, per the user:

1. Camera is **Fujifilm X-T30** (assumed: original X-T30, not II/III —
   see §4 flag; **unverified** which variant the user owns).
2. Proposed light/background: the **laptop screen itself as a backlight**,
   displaying a **generated template** (border/guides/blank white) under
   a translucent sample tray, to standardise framing and calibration.

Every factual claim is sourced in §6 or marked `unverified`/`computed`.
`computed` = arithmetic from a sourced input, shown so it can be re-checked.

---

## 1. X-T30 verified specs + recomputed arithmetic

### 1.1 Official numbers (Fujifilm specs page + owner's-manual spec page)

| Item | X-T30 value | Source |
|---|---|---|
| Image sensor | **23.5 × 15.6 mm** (APS-C), X-Trans CMOS 4 | Fujifilm X-T30 official specs [S1][S2] |
| Effective pixels | **26.1 million** | [S1][S2] |
| Recorded pixels, large 3:2 | **6240 × 4160** (= 25.96 MP) | [S1][S2] |
| Standard ISO range | ISO 160–12800 (1/3 EV steps); extended 80/100/125/25600/51200 | [S1][S2] |
| Shutter types | Mechanical (to 1/4000 s), Electronic (to 1/32000 s), Mechanical+Electronic; flash sync 1/180 s or slower | [S1] |
| Body stabilisation | Fujifilm lists stabiliser only as "Supported with OIS type lenses" — **no body IBIS listed** (inference from the official spec wording) | [S1] |
| Self-timer | 10 s / 2 s | [S1] |

Pixel pitch (computed, Fujifilm does not publish it):

```
pitch_x = 23 500 µm / 6240 px = 3.766 µm/px
pitch_y = 15 600 µm / 4160 px = 3.750 µm/px
```

Use **3.77 µm/px** (x) for planning; the 0.4 % x/y mismatch is rounding
in the published sensor size. Per-session scale is always *measured*
(§3.4, w2 §5) — pitch here is only for predicting cutoffs.

### 1.2 FOV and reliable cutoff vs reproduction ratio

Reproduction ratio `m` = image size ÷ object size. Field of view is
**sensor-size driven**: `FOV = sensor / m` at any `m` a lens reaches.
Rules carried over from w2 §2.3 (sourced there): **≥10 px across** a
particle for a size accurate to a few percent; **≥20 px** = "good";
~5 px is Nyquist detection, not measurement. With
`µm/px = 3.766 / m` (computed):

| Ratio `m` | FOV (mm) | µm/px | 10 px (reliable ≥) | 20 px (good ≥) | 100 µm in px | 50 µm in px |
|---|---|---|---|---|---|---|
| **1:1** | **23.5 × 15.6** | **3.77** | **38 µm** | **75 µm** | **26.6 px** | 13.3 px |
| **1:2** (0.5×) | **47.0 × 31.2** | **7.53** | **75 µm** | **151 µm** | **13.3 px** | 6.6 px |
| **1:4** (0.25×) | **94.0 × 62.4** | **15.06** | **151 µm** | **301 µm** | 6.6 px | 3.3 px |

1:1 on X-mount exists officially: the XF30mmF2.8 Macro lists
"max. magnification 1x" [S5] and Fujifilm describes its "1:1 macro
capability" [S4]. Any `m` below a lens's maximum is reached by backing
the camera up (w2 §2.2); focal length changes working distance only.
**Unverified:** which macro lens the user actually owns.

### 1.3 X-T30 vs X-T6 — what got better, what got worse

X-T6 official: 23.5 × 15.7 mm, 40.2 MP effective, recorded large 3:2
7728 × 5152 [S3]; its stabiliser is a 5-axis sensor-shift mechanism [S3]
(X-T30 has none listed, §1.1).

| Quantity | X-T6 | X-T30 | Change | Verdict |
|---|---|---|---|---|
| Sensor size | 23.5 × 15.7 mm | 23.5 × 15.6 mm | height −0.6 % | **Same FOV in mm** at any `m` (sensor-size driven) |
| Recorded pixels (3:2 L) | 7728 × 5152 (39.81 MP) | 6240 × 4160 (25.96 MP) | −34.8 % files | Better: smaller frames/memory (the synthesis §1 noted X-T6's 39.8 MP needed a raised decode pixel cap; 25.96 MP is below that 32 MP default — computed comparison) |
| Pixel pitch | 3.04 µm/px | 3.77 µm/px | +23.8 % coarser | **Worse: every cutoff in µm rises 23.8 %** |
| Cutoff @1:1 (10 px / 20 px) | 30 / 61 µm | 38 / 75 µm | +8 / +14 µm | Worse |
| Cutoff @1:2 (10 px / 20 px) | 61 / 122 µm | 75 / 151 µm | +14 / +29 µm | Worse |
| Cutoff @1:4 (10 px / 20 px) | 122 / 243 µm | 151 / 301 µm | +29 / +58 µm | Worse |
| 100 µm fine @1:1 | 32.9 px | 26.6 px | still >20 px | **Still "good" — espresso fines survive** |
| 100 µm fine @1:2 | 16.4 px | 13.3 px | reliable, not good | Borderline-good, was near-good |
| 50 µm fine @1:1 | 16.4 px | 13.3 px | reliable only | Borderline (was borderline-good) |
| 30 µm fine @1:1 | 9.9 px | 8.0 px | below 10 px rule | Now truncated at 1:1 |
| Body IBIS | 5-axis sensor-shift [S3] | none listed (OIS lenses only) [S1] | — | Irrelevant on a rigid stand; lens OIS (if fitted) must be off (§4) |

**Espresso-fines implication (computed):** the coffee "fines" band
(<100 µm, w2 §2.3) is still measurable at 1:1 on the X-T30 — 100 µm =
26.6 px, above the 20 px "good" line, and 50 µm = 13.3 px clears the
10 px reliable line. What is lost vs X-T6 is the bottom slice:
particles under ~38 µm now fall below the reliable cutoff at 1:1
(was ~30 µm), so "% fines" must be reported as "% of detected ≥38 µm"
at 1:1 (≥75 µm at 1:2) — the w2 §6.4 labelling rule, with new numbers.
Strategy unchanged (w2 §2.3): 1:1 for fines/espresso peak, 1:2 for
boulders/coarse/N-per-frame, never naively concatenated.

---

## 2. Laptop screen as backlight — honest feasibility

### 2.1 Brightness and uniformity

- **Brightness.** Notebookcheck's measured-sample summary: "Most
  mainstream laptop and Ultrabook displays hover around the 300 to
  400 nit range while cheaper models are commonly limited to
  200 to 250 nits" [S7]. That is the *bare screen* figure. A diffuser
  sheet + translucent tray in front of it transmits only a fraction —
  **transmission % for any specific paper/acrylic: unverified** (it is
  material-dependent; measure with the blank-frame histogram test in
  §2.6, not by guessing). Practical consequence: expect to expose for
  the *stack*, at screen hardware brightness 100 %, in a dim room,
  adjusting shutter (manual exposure, §4) until the white field sits
  just below clipping. **No starting shutter time is verified for the
  user's screen+tray combination** — §4 gives a test procedure instead
  of a magic number.
- **Uniformity.** EIZO's LCD check guide: "Generally speaking, the
  center of an LCD screen is the brightest and it gradually gets darker
  towards the edges," and brightness/chromaticity variation across
  panels is common and product-dependent [S10]. A laptop screen used
  as a lightbox is therefore **not** a flat field by default. This is
  exactly what the pure-white blank frame (§3, mode C) is for:
  photograph the empty tray each session and use that frame for
  flat-field/background division before thresholding (w2 §6.2). If the
  blank frame shows a gradient too strong for one global threshold
  after correction, fix the light (diffuser distance, §2.3), don't
  tune the threshold around it.

### 2.2 PWM flicker × shutter interaction

Facts (sourced):

- PWM dims an LED backlight by switching it on/off rapidly instead of
  analog current [S8]. Notebookcheck's explainer gives the common
  heuristic: "Since PWM is only utilized between degrees below 100%
  and above 0%, a screen at 100% brightness would mean you could not
  experience the detriments of a screen with a low PWM frequency"
  [S8]. **But this is a heuristic, not a guarantee:** Notebookcheck
  laptop reviews variously report flicker "at a brightness setting of
  99% and below" (i.e. clean at 100 %), flicker only at low settings,
  and models flicker-free at all settings (search-snippet sources,
  §6) — behaviour is per-model. One fetched review reports flicker
  even "at a brightness setting of 100% and below" (search snippet,
  [S14]). **Verdict on the heuristic: set hardware brightness to
  100 % always, but verify on the user's own laptop with the blank-
  frame test (§2.6). Do not dim via the hardware brightness slider;
  if exposure must come down, close the shutter (§4), not the screen.**
  (Notebookcheck also notes dimming via graphics-driver colour
  controls while the panel stays at full brightness [S8] — an option
  if 100 % is too bright, **unverified** for uniformity effects.)
- Fujifilm's own support page: with the electronic shutter, readout
  proceeds row-by-row (`in order from the edge of the sensor in the
  vertical direction`), causing a time lag across the frame
  ("rolling shutter phenomenon") [S11]. For a static subject rolling
  *distortion* is harmless, but row-by-row sampling of a
  PWM-modulated light source is the classic recipe for bright/dark
  **banding** across the frame. The mechanical focal-plane shutter
  (X-T30 flash sync 1/180 s [S1]; at shutter speeds of 1/180 s or
  slower the frame is exposed as a whole — standard focal-plane
  behaviour, **the PWM-averaging consequence is `unverified` inference,
  to be confirmed by the blank test**) integrates many PWM cycles at
  e.g. 1/100 s — hence:
  - **Mechanical shutter only** for this rig. Never electronic.
  - **Starting shutter ≥1/100 s** (i.e. 1/100 s or slower) so each
    frame integrates ≥10 ms of screen output; on a rigid stand with a
    static subject, slower (1/30–1/2 s) is allowed and averages PWM
    further — pick by the blank-frame banding test, balancing against
    any stand vibration (use the 2 s timer, §4). **The specific
    1/100 s floor is a reasoned starting point, `unverified` for the
    user's panel PWM frequency** (Notebookcheck examples range from
    ~240 Hz to tens of kHz depending on model [S8][S14]; at ≥1 kHz a
    1/100 s exposure already spans ≥10 cycles).
  - Also disable screen auto-brightness / night-shift / dynamic
    contrast if present (**unverified** that these exist on the
    user's OS — check), plugged into mains (battery saver may dim).

### 2.3 Screen pixel grid, moiré, and the diffuser-distance trade

Screen pixel pitch is `25.4 / ppi` mm (computed). For common panel
classes (arithmetic examples, **not** a claim about the user's laptop):

| Example panel (assumed) | Pitch (computed) | Screen px = camera px @1:1 (3.77 µm/px) |
|---|---|---|
| 13.3″ 1920×1080 | 0.153 mm | ~41 camera px |
| 14″ 1920×1080 | 0.161 mm | ~43 camera px |
| 15.6″ 1920×1080 | 0.180 mm | ~48 camera px |
| 13.3″ 2560×1600 | 0.112 mm | ~30 camera px |
| 15.6″ 3840×2160 | 0.090 mm | ~24 camera px |

At 1:1 the camera samples the grounds plane at 3.77 µm/px, so one
screen pixel spans 24–48 camera pixels: the grid is *resolvable in
principle*, and RGB sub-pixels (pitch/3) span ~8–16 camera px — also
resolvable. Two effects save the image, and both must be verified,
not assumed:

1. **The grounds are not in the screen plane.** Focus is on the tray
   top; the screen sits a few mm below. At 1:1 and f/8 the computed
   depth of field is only ~0.64 mm (§4), so the screen plane is far
   outside the focus zone and its grid is strongly defocus-blurred.
   (Qualitative optics; blur size depends on stack distances —
   `unverified` quantitatively, hence test T2 in §2.6.)
2. **The diffuser sheet scatters** screen light before it reaches the
   tray, further washing out pixel structure — at the cost of also
   blurring template marks (§3.5).

At 1:4 the camera samples at 15.06 µm/px, so an RGB sub-pixel period
(~0.03–0.06 mm) approaches 2–4 camera px — classic moiré/colour-alias
territory between grounds. Mitigations, in order: (i) increase the
screen→diffuser air gap with a spacer frame (start 5 mm, try 10–15 mm —
**optimum `unverified`, find by blank-frame test; larger gap also dims
and blurs the template more**); (ii) a second diffuser sheet;
(iii) never focus on the screen plane. Rotating the camera a few
degrees relative to the screen grid decorrelates sampling
(**unverified** benefit here; it also rotates the image — acceptable
but complicates template registration, so try last).

### 2.4 Viewing angle: overhead camera vs flat screen

The camera looks *down* at a screen laid flat — i.e. near the panel
normal, the best viewing direction. EIZO warns that nominal ~180°
viewing-angle specs only mean the image stays "visible" until contrast
collapses (to 10:1 or 5:1) off-axis, with brightness and chromaticity
shifting with angle [S10]. At the frame corners the chief ray is
off-normal by roughly half the lens's diagonal angle of view (XF30:
50.7° diagonal [S5], so ~25°) — computed geometry, panel-type
dependence (TN shifts more than IPS at off-axis vertical angles) is
**unverified** for the user's panel. Consequences are handled by the
flat-field blank frame (per-channel colour cast at corners divides
out with the background). **Physical caveat (`unverified` per model):**
the laptop must lie screen-up, hinge opened flat; check that vents/feet
aren't blocked, don't load the lid with the tray stack, and keep
sessions short — see §2.5. Laying a laptop flat may also be
ergonomically awkward for changing template modes; switch modes
*before* placing the tray, or pre-stage files on a timer
(**unverified** workflow, try it).

### 2.5 Heat and glare

- **Glare:** the glossy screen surface is covered by matte diffuser
  paper, so its specular reflection is largely killed — a genuine
  advantage of the stack over bare glass-over-lightbox (w2 §3). The
  tray top itself must be matte; a glossy translucent tray would
  reflect the camera/stand. Room lights reflecting in the tray are
  avoided by working in a dim room (also needed for contrast, §2.6).
- **Heat (`unverified` effects):** a backlit screen warms the diffuser
  and tray over time. Any effect on grounds (moisture/static) is
  unmeasured here; practical guardrails: short sessions, break if the
  lid/tray feels warm, never leave the rig running unattended, and
  don't block the laptop's vents (§2.4). Flagged as a risk, not a
  finding.

### 2.6 Verdict for opaque brown grounds — ranked

Grounds are opaque, so from above they are seen (camera side) against
light, never lit by it: a backlit frame is a **silhouette** — the dark
outline of each particle blocking a bright field. That is precisely
the projected-area quantity the pipeline measures (w2 §1, §6), with
**no per-particle shadow and no top-surface specular glint** — the
two failure modes w2 §3 ranked for front light. The costs are the
§2.1–2.5 items, all testable in minutes on the user's own laptop.

**Ranking (for opaque brown grounds, silhouette/area measurement):**

1. **Laptop-screen backlight through diffuser + translucent tray —
   conditional first choice.** Ranked first *iff* the user's rig
   passes tests T1–T4 below. Blend roasts (even blond, low luminance
   contrast in front light per w2 §6.1) silhouette near-black against
   white regardless of roast colour — an advantage over front-diffuse
   for thresholding, at the price of losing top-surface colour/texture
   for human QA (the outline overlay, w2 §6.7, still shows the
   silhouette; colour QA can use one front-lit reference frame per
   session if wanted — **unverified** need).
2. **Front-diffuse large soft light** (w2 §3 default: LED panel/
   softbox behind diffuser, or window + diffuser). Proven, no
   screen heat/PWM/grid issues, stable opaque tray for tap/roll.
   Loses only on shadows/glints, which diffusion mitigates.
   **This is the fallback the moment any T-test fails.**

**Pass/fail tests on the user's own laptop/tray (do all, record results):**

- **T1 Banding:** 3 blank-field frames (mode C, §3) at capture
  settings. Zoom to 200 % centre+corners: no stripes/bands. Fail →
  try slower shutter / 100 % brightness fixes (§2.2); still failing →
  front-diffuse.
- **T2 Pixel grid:** same frames at 100 % zoom: no visible RGB/screen
  pixel pattern between where grounds will sit. Fail → widen diffuser
  gap / second sheet (§2.3); still failing → front-diffuse.
- **T3 Uniformity:** blank frame corners vs centre: gradient must be
  correctable by flat-field division (app-side check later; for now,
  eyeball that no corner is grossly darker/coloured). Fail → fix
  diffuser/room light first (w2 §6.2 rule).
- **T4 Template legibility:** calibration template (§3) through the
  full stack: scale-bar end ticks locatable by eye. Fail → narrower
  stack for calibration only, or physical-ruler calibration (§3.5).
- **T5 Stability:** two blank frames minutes apart should match by
  eye (no auto-brightness drift, no thermal dimming). Fail → find the
  setting causing drift before measuring anything.

---

## 3. Generated template spec (for the Blood app to draw later)

### 3.1 Physical stack (text diagram)

```
   camera on copy stand / tripod column, looking straight down
   ===============================  focus plane: grounds top
   grounds (monolayer, §5 SOP)          <- tap/roll on the tray
   matte translucent tray               <- tracing-paper sheet on an
        |                                  open frame, or frosted
        |  air gap / spacer rails 0-10mm  acrylic 2-3mm  (choose by T2)
   diffuser paper sheet, matte,           <- plain, no print texture
        |  unprinted
   laptop screen, laid flat screen-up,     <- template fullscreen,
        white field, HW brightness 100%      modes A/B/C below
   (laptop lid NOT loaded; vents clear — §2.4)
```

Distances are part of the spec only as *recorded variables*: the app
profile (§3.4) must store which stack was calibrated. **Tray material
is `unverified`** — the template must survive being seen through it in
calibration mode (T4); if a frosted-acrylic tray fails T4, a
tracing-paper tray is the specified fallback, and vice versa for
T2/T3. Do not add water/ioniser etc. to the measured sample (w2 §4.4).

### 3.2 Three display modes (one fullscreen program, three frames)

| Mode | Content | Used for |
|---|---|---|
| **A. CAPTURE** | **Pure white (#FFFFFF) fullscreen, no marks anywhere** | Every grounds frame |
| **B. CALIB** | White field + border/crosshair/scale bars (§3.3), one scale per file | One frame per session per scale, empty tray in place |
| **C. BLANK FIELD** | Pure white fullscreen (= mode A image) | One frame per session per scale, empty tray, for flat-field correction (w2 §5) |

Critical design rule: **mode A/C contain no dark marks at all.** Marks
under a translucent tray would appear in grounds photos as soft dark
blobs and be counted as particles. Registration comes from mode B
(tray doesn't move between B → sprinkle → A frames; §5 SOP), and from
the tray's physical corners against the spacer frame — not from marks
visible during capture.

### 3.3 Mode B elements (exact, nominal mm on screen)

One template per reproduction ratio. Border = nominal FOV at that
ratio, `W = 23.5/m`, `H = 15.6/m` mm (X-T30 sensor, §1.1):

| Element | 1:1 (`m`=1) | 1:2 (`m`=0.5) | 1:4 (`m`=0.25) | Spec |
|---|---|---|---|---|
| Outer border rectangle | 23.5 × 15.6 mm | 47.0 × 31.2 mm | 94.0 × 62.4 mm | Black #000 line, width 0.5 mm, centred on screen |
| Corner L-marks | — | — | — | 4 mm arms, 0.5 mm wide, 1.5 mm gap outside each border corner |
| Centre crosshair | — | — | — | Arms 5 mm each way (10 mm total), 0.3 mm wide; centre square 0.6 × 0.6 mm |
| Horizontal scale bar | 20.0 mm | 40.0 mm | 80.0 mm | Height 2 mm, centred, 2 mm above bottom border (inside); end ticks 4 mm tall, 0.5 mm wide |
| Vertical scale bar | 12.0 mm | 24.0 mm | 48.0 mm | Same style, right inside edge (x/y screen-pitch + distortion check) |
| Label under H-bar | "20.0 mm NOMINAL" | "40.0 mm NOMINAL" | "80.0 mm NOMINAL" | ~2 mm cap height, black; text is a label, never data |
| Optional coarse grid | 10 mm | 10 mm | 10 mm | #CCCCCC, 0.2 mm lines, **CALIB mode only, off by default**, clipped to outside the border+5 mm margin |

Generated size in device pixels: `px = mm × screen_px_per_mm`
(§3.4), rounded to integer device px, minimum 1 device px per stroke.
Position tolerances are meaningless until §3.4 is done — all mm above
are *targets*, verified by ruler.

### 3.4 Screen-mm handling (the part that makes or breaks calibration)

CSS `mm` is **not** a physical fact: CSS px is normatively 1/96 CSS
inch (MDN [S12]), and OS/browser scaling (display scaling %, browser
zoom, device-pixel-ratio) remaps CSS units to device pixels, so a
"20 mm" CSS bar routinely differs from 20.0 mm on glass (search-
snippet sources [S13]). The template must therefore be specified and
generated in **device pixels**, calibrated once per laptop:

1. **Generate in device px (preferred: PNG).** The app renders mode B
   as a PNG at the display's exact device resolution (e.g. 1920×1080)
   using a stored `screen_px_per_mm`, and displays it fullscreen at
   100 % with no scaling (image viewer "actual size", or the app's own
   fullscreen). HTML/canvas generators must use canvas device pixels
   (account for `devicePixelRatio`), browser zoom 100 %, fullscreen,
   and the OS display-scaling % **frozen** between calibration and use.
2. **Measure once with a steel ruler on the glass.** Display mode B
   (1:1 file), lay the ruler over the horizontal bar, read its true
   length `L_meas` mm (record to 0.5 mm). Then:
   `screen_px_per_mm = drawn_device_px / L_meas_mm`. Repeat for the
   vertical bar (`_y`). They should agree (uniform pixel grid);
   disagreement beyond ruler-reading error is a finding, investigate,
   don't average silently. Also measure in two screen positions —
   pixel pitch is uniform across a panel by construction
   (assumption, checked by this measurement).
3. **Stored correction profile (JSON, app-owned):**
   `{laptop_id, display_device_px:[w,h], os_scaling_pct, browser_zoom_pct,
   screen_px_per_mm_x, screen_px_per_mm_y, nominal_bar_mm, measured_bar_mm,
   measured_at, stack_id}`. Any change to resolution/scaling/zoom
   invalidates the profile (**unverified** that the OS exposes these
   reliably — the Blood app must read them defensively or ask).
4. **Generator rule:** every §3.3 mm dimension × `screen_px_per_mm`
   (x for widths, y for heights) = drawn device px. After correction,
   a 20.0 mm bar must re-measure 20.0 mm by ruler before first use —
   that re-measure is the acceptance test (tolerance: ruler
   readability, **heuristic `unverified`**).

### 3.5 Using the template for µm/px — and its limit

Mode B is photographed with the **full stack in place, empty tray,
focus on the tray-top plane** (the grounds plane; §2). Bar length in
camera px gives `µm/px = bar_mm × 1000 / bar_px` (w2 §5 formula),
over ≥1000 camera px where possible (1:1 bar: 20 000 µm / 3.77 ≈
5300 px — computed, spanning 85 % of frame width). **Honest limit:**
the bar is seen through diffuser + translucent tray, ~mm below the
focus plane, so its edges are blurred; locating the bar ends is
harder than reading a physical ruler *on* the tray. Therefore:

- Primary calibration remains a physical ruler/caliper slide on the
  tray (w2 §5) whenever available.
- The template bar is the always-available cross-check and the
  framing/registration reference. If template-derived and
  ruler-derived µm/px disagree by >1 % (**heuristic threshold carried
  from w2 §5 corner-rule, `unverified`**), trust the ruler and
  investigate the stack (T4).
- Recalibrate per session **and per scale**, and whenever camera,
  focus, tray height, or stack changes (w2 §5 — macro `m` drifts).

---

## 4. Final X-T30 settings card

Assumes original X-T30 (§1.1), any 1:1-capable X-mount macro (user's
lens **unverified**). "Verified" = in the fetched official manual/spec
[S1][S2][S6][S9]; everything else is flagged.

| Setting | Value | Why / verified? |
|---|---|---|
| Exposure mode | **M** (manual) | Verified mode exists [S1]. Locked exposure = locked threshold behaviour |
| Focus mode | **MF**; AF/MF SETTING → MF ASSIST = **FOCUS PEAK HIGHLIGHT** (or STANDARD magnification), hold rear-dial centre to magnify, focus on tray-top/grounds plane, re-check focus after stopping down | MF Assist options + magnification procedure verified in manual [S6]; re-check-after-stop-down **unverified** (focus shift) — do it anyway, it's one look |
| Aperture | **f/8 at 1:1** (f/8 at 1:2; f/11 only if grounds visibly tall/tilted) | **Computed estimate, `unverified` CoC:** macro DOF ≈ `2·c·N·(m+1)/m²` [S11b] with c=0.02 mm gives @1:1 f/8 ≈ 0.64 mm, f/11 ≈ 0.88 mm; @1:2 f/8 ≈ 1.92 mm. Diffraction (Airy Ø = 2.44·λ·N [S11c], λ=550 nm assumed, effective f-number grows ×(1+m) **[`unverified` pupil≈1 assumption]**): marked f/8 @1:1 ≈ 21 µm ≈ 5.7 sensor px blur — below the 38 µm cutoff, acceptable; f/11 ≈ 29 µm, still below. w2's f/8 heuristic, now with numbers |
| ISO | **160** fixed (standard range; never extended 80/100/125) | Verified standard range starts at ISO 160 [S1][S2] |
| Shutter type | **Mechanical only** (never Electronic / Mech+Electronic) | Types verified [S1]; menu path/label **`unverified`** — confirm in manual for this body. Reason: §2.2 rolling-readout × PWM banding [S11] |
| Shutter speed | Start **1/100 s**, mechanical; adjust per blank-frame histogram (white just below clip); slower (to ~1/2 s) permitted on stand if T1 needs it | **Starting value `unverified`** for user's screen/stack — meter it (§2.1/2.2). Sync 1/180 s verified [S1] |
| White balance | **Fixed, custom-measured on the blank lit tray** (manual: frame a white object filling the display, press shutter to measure) — or any single fixed preset; never AUTO | Custom-WB procedure verified in manual [S9]; exact Kelvin for user's screen **`unverified`** and unnecessary for a grayscale pipeline as long as it is fixed per session |
| Image size / quality | **L 3:2 (6240×4160), JPEG FINE** | Verified sizes/options [S1][S9]. (RAW+JPEG was w2's X-T6 advice; this task specifies JPEG fine — RAW is out of MVP scope per synthesis §8) |
| Film simulation | **PROVIA/STANDARD** | Verified "Standard color reproduction" [S9] |
| Grain Effect | **OFF** | Verified OFF option exists [S9] |
| Color Chrome Effect | **OFF** | Verified OFF option [S9] |
| Clarity / Texture | **Not applicable — no such menus on the original X-T30** (absent from the official IMAGE QUALITY SETTING list [S9]; a secondary source states X-T3/X-T30 have no Clarity [S15]) | **Flagged finding:** if the user's camera *has* Clarity/Texture menus, it is not an original X-T30 (likely II/III) — stop and re-verify §1/§4 against that body's manual (**unverified** menu differences) |
| Sharpness | **0** (range −4…+4) | Range verified [S9]; "0 = least edge movement" is **`unverified`** judgement — there is no true "off"; −4 softens, +4 sharpens, both move edges |
| Noise Reduction | **−4** (minimum reduction; range −4…+4, **not** a true off) | Range verified [S9]; magnitude of edge effect **`unverified`** (carried from w2 §2.4) |
| Highlight / Shadow / Color tones | **0 / 0 / 0** | Ranges verified [S9] |
| Dynamic Range / D RANGE PRIORITY | **100% / OFF** | Verified: AUTO would auto-select 100%/200% by subject [S9] — fixed 100% prevents silent per-frame changes; with D-RANGE PRIORITY OFF the manual tones above stay manual [S9] |
| Long Exposure NR | **OFF** | Option verified [S9]; relevance only if shutter >1 s — **unverified** either way at our speeds, OFF avoids a hidden black-frame doubling |
| Lens Modulation Optimizer | **OFF** | Option verified [S9]; effect at macro ground-plane **`unverified`** — OFF chosen for measurement neutrality |
| Colour space | **sRGB** | Manual: "Recommended in most situations" [S9] |
| IS / OIS | Body: **nothing to switch off (no IBIS)** [S1]. Lens OIS switch (if lens has one, e.g. XF80-class) → **OFF** on stand | XF30 has no stabiliser (secondary source [S16], **`unverified`** officially); XF80 OIS presence is in its name/spec listings (w2 §2.2) — check the actual lens |
| Drive / release | Single frame, **2 s self-timer** (or remote/tethered release if available) | Timer options verified [S1] |
| Face/Eye, Advanced Filters, scene modes | **OFF / none** (plain P/A/S/M dial behaviour) | Feature existence verified [S1]; leaving them on with AUTO modes is the risk being removed |

---

## 5. Capture SOP (user-followable, 10 steps)

1. **Stack.** Laptop flat, screen-up, mains power, vents clear;
   diffuser paper + spacer rails + translucent tray (§3.1 diagram).
   Screen hardware brightness **100 %**, auto-brightness/night modes
   off (check OS). Room lights dim.
2. **Template + settings.** Display mode B for today's scale (§3.3),
   fullscreen, 100 %. Camera per §4 card (M, MF+peaking, f/8, ISO 160,
   mechanical shutter, WB fixed, JPEG FINE L). Stand level, sensor
   plane parallel to tray; magnify and focus on the tray-top plane.
3. **Blank first.** Tray empty, in final position. Shoot **mode C
   (pure-white blank field)** — check histogram (white just below
   clip) and zoom in: run T1/T2/T3 (§2.6). Adjust shutter only, never
   screen brightness. Then shoot **mode B (CALIB)** for µm/px (§3.5).
   Don't move camera/tray/screen after this step.
4. **Template off marks.** Switch the screen to **mode A (pure
   white)** before adding grounds (mode B marks must never be under
   grounds, §3.2). Tray stays put.
5. **Sprinkle.** Small pinch of grounds onto the tray from low height
   (w2 §4: ≤~10–20 % frame coverage, heuristic unverified), brushing
   lint/chaff off the tray first.
6. **Tap/roll 5 seconds.** Gently tap the tray edge and roll it in
   small circles for ~5 s *in place* (don't translate/rotate the tray
   off its rails) so shards settle flat and separate; tease clumps
   apart with a toothpick. If clumps survive, re-spread — don't rely
   on software (w2 §4).
7. **Shoot.** 2 s timer per frame. 3–5 frames per spread; between
   frames you may slide the tray *laterally* (same height) to sample
   new area — never lift it (focus/scale plane must not change).
8. **Check one frame on the camera screen** at 100 % zoom: grounds
   sharp, separated, no visible screen grid/stripes (T2). Bad frame →
   re-spread (step 6), don't just shoot more.
9. **Repeat for N.** Re-disperse a fresh pinch and repeat steps 5–8
   until ≥1,000 detected particles/setting across frames (w2 §4.6
   target, heuristic unverified) — at 1:1 expect many frames; that's
   the wide scale's job (w2 §2.3).
10. **Close-out.** If anything moved (camera bump, screen mode change,
    tray lift), return to step 3 and re-shoot blank+CALIB before more
    grounds frames. Note in the session log: scale, stack_id, screen
    profile id, shutter chosen (§3.4 fields + §4 deviations).

---

## 6. Sources actually used

**Fetched in full (TinyFish fetch_content):**

- [S1] Fujifilm, *X-T30 specifications* (official product page):
  https://fujifilm-x.com/en-us/products/cameras/x-t30/
  — sensor 23.5×15.6 mm, 26.1 MP eff., recorded 6240×4160, ISO ranges,
  shutter types/sync, "Supported with OIS type lenses", 2 s timer.
- [S2] Fujifilm, *X-T30 Specifications* (owner's-manual site):
  https://fujifilm-dsc.com/en/manual/x-t30/technical_notes/spec/index.html
  — corroborates sensor/recorded pixels/ISO.
- [S3] Fujifilm, *X-T6 specifications* (official):
  https://www.fujifilm-x.com/en-us/products/cameras/x-t6/specifications
  — 23.5×15.7 mm, 40.2 MP, 7728×5152, 5-axis sensor-shift stabiliser.
- [S4] Fujifilm, *XF30mmF2.8 R LM WR Macro* (official lens page):
  https://fujifilm-x.com/en-us/products/lenses/xf30mmf28-r-lm-wr-macro
  — "1:1 macro capability".
- [S5] Fujifilm, *XF30mmF2.8 Macro specifications* (official):
  https://www.fujifilm-x.com/en-us/products/lenses/xf30mmf28-r-lm-wr-macro/specifications/
  — max. magnification 1x, min. focus 0.1 m, 50.7° diagonal AoV.
- [S6] Fujifilm, *X-T30 Manual Focus / MF Assist*:
  https://fujifilm-dsc.com/en/manual/x-t30/taking_photo/manual-focus/index.html
  — FOCUS PEAK HIGHLIGHT / magnification procedure.
- [S7] Notebookcheck, *These are the five brightest laptops…*:
  https://www.notebookcheck.net/These-are-the-five-brightest-laptops-we-ve-tested-thus-far.316670.0.html
  — mainstream 300–400 nits, cheaper 200–250 nits.
- [S8] Notebookcheck, *Why Pulse-Width Modulation (PWM) is such a headache*:
  https://www.notebookcheck.net/Why-Pulse-Width-Modulation-PWM-is-such-a-headache.270240.0.html
  — PWM mechanism; "PWM only between >0% and <100%" full-brightness
  heuristic; driver-side dimming note.
- [S9] Fujifilm, *X-T30 IMAGE QUALITY SETTING* (manual):
  https://fujifilm-dsc.com/en/manual/x-t30/menu_shooting/image_quality_setting/index.html
  — IMAGE SIZE/QUALITY options, FILM SIMULATION, GRAIN/COLOR CHROME
  OFF, WB custom procedure, DYNAMIC RANGE/D RANGE PRIORITY behaviour,
  tone/sharpness/NR ranges, sRGB. **No Clarity/Texture entries.**
- [S10] EIZO, *How to Check Your LCD's Display Quality*:
  https://eizo.com/library/basics/difference_in_image_quality
  — centre-brightest uniformity, viewing-angle contrast collapse,
  brightness/chromaticity variation.
- [S11] Fujifilm digital-camera support, electronic-shutter readout:
  https://digitalcamera-support-en.fujifilm.com/digitalcameraengpcdetail?aid=000008345
  — row-by-row readout, rolling-shutter time lag.

**Search-snippet sources (cited as such in text):**

- [S12] MDN, *CSS pixel / Device pixel / length units* (search results):
  https://developer.mozilla.org/en-US/docs/Glossary/CSS_pixel ;
  https://developer.mozilla.org/en-US/docs/Glossary/Device_pixel —
  CSS px = 1/96 CSS inch definition.
- [S13] Screen-ruler calibration explainers (search results, e.g.
  https://toolbox365.net/tutorials/on-screen-ruler-calibration-css-pixels-vs-physical-mm ;
  https://ruleronline.net/guides/css-pixels-explained) — CSS mm ≠
  physical mm on real displays; calibrate with a physical object.
- [S14] Notebookcheck PWM frequency examples (search snippets):
  https://www.notebookcheck.net/PWM-Ranking-Notebooks-Smartphones-and-Tablets-with-PWM.163979.0.html
  and individual laptop reviews reporting flicker thresholds at
  99 %-and-below / 75 %-and-below / 100 %-and-below settings, and
  frequencies from ~240 Hz to >25 kHz, model-dependent.
- [S11b] Macro DOF formula `2·c·N·(m+1)/m²` (search snippets):
  http://coinimaging.com/dof_macro_equation.html ;
  https://shuttermath.com/tools/macro-dof.html
- [S11c] Airy disk diameter `2.44·λ·N` (search snippets):
  https://www.edmundoptics.com/knowledge-center/application-notes/imaging/limitations-on-resolution-and-contrast-the-airy-disk/
- [S15] X-Alchemy, *Fujifilm Clarity, Sharpness and Noise Reduction*:
  https://x-alchemy.app/academy/clarity-sharpness-noise-reduction
  — secondary statement that X-T3/X-T30 bodies have no Clarity setting.
- [S16] B&H comparison listing (search snippet): XF30mm macro
  stabilisation "No" vs XF80mm "Yes" —
  https://www.bhphotovideo.com/c/compare/FUJIFILM_XF+30mm+f_2.8+R+LM+WR+Macro+Lens_vs_FUJIFILM_XF+80mm+f_2.8+R+LM+OIS+WR+Macro+Lens

**Local repository documents (read on `main`, not web):**
`research/particle-size-distribution-app.md` §1/§5 (synthesis),
`research/w2-imaging-protocol.md` §2–§6 (rules, lighting, prep,
calibration carried over and re-numbered above).

**Explicitly unverified (consolidated):** user's exact body variant
(original X-T30 vs II/III) and macro lens; user's laptop model/panel
type, nit output, PWM behaviour, heat/vent behaviour; diffuser/tray
material transmission, template legibility, and moiré at 1:4;
starting shutter time and the 1/100 s floor; screen→diffuser gap
optimum; Sharpness −4/0 edge magnitude; Lens Modulation Optimizer and
Long Exposure NR at macro; macro effective-aperture factor (pupil≈1);
c = 0.02 mm circle of confusion; 1 % template-vs-ruler disagreement
threshold (from w2 §5 heuristic); N ≥1,000 and coverage heuristics
(w2 §4, carried). Every §4 row flagged `unverified` needs the user's
own test frame before it is trusted.
