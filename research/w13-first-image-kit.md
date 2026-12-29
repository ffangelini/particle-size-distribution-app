# W13 — First-image kit: templates, grams, iPhone vibration

Worker W13 (first-image kit) for
https://github.com/ffangelini/particle-size-distribution-app/issues/5

Date: 2026-12-29. Kit in `research/first-image-kit/` (`make_template.py`,
both PNGs, `README-shot-script.md`). Inputs read on main: W12 laptop
investigation (ThinkPad P1 Gen 4i, LP160UQ1-SPB1, 3840×2400, EDID active
344×215 mm, Hyprland scale=3, `intel_backlight` max 600, T2/T4 still need a
photo), v2 design §3.3/§3.4/§3.5 (template spec, settings card, SOP), W2
imaging protocol §4 (sample prep, coverage heuristic). Every number below is
`computed` from shown formulas, sourced with a URL, or labelled
`unverified`/assumption. No invented specs.

**Headlines:** start dose ≈ **0.05 g** (0.03–0.10 g working range, titrated
by coverage, §A). iPhone vibration: **worth an A/B test only**, phone beside
the tray rim, Shortcuts Repeat+Vibrate burst 10–20 s, never under the FOV
centre (§B). Templates verified 3840×2400, bar 558 px (Part C).

---

## Part A — Grams arithmetic

### A.1 Frame, coverage target, particle area

- FOV @1:2 (X-T30, W6/v2 §3.1): 47.0 × 31.2 mm → area
  `47.0 × 31.2 = 1466.4 mm²` (computed).
- Coverage target (W2 §4.1 heuristic, **labelled heuristic, unverified**):
  10–20% of frame area covered, sparse monolayer, gaps between most
  particles. Covered area = `0.10–0.20 × 1466.4 = 147–293 mm²`; mid 15% =
  220.0 mm² (computed). (v2 §4 QC flags `too-crowded` >20% WARN / >35% BLOCK —
  same direction, also [PROPOSED].)
- Mean filter particle: use area-equivalent diameter d ≈ 500–800 µm
  (indicative main-peak range, v2 §1 — orientation, not a limit). Projected
  area of the silhouette the camera/app measures:
  `A = π(d/2)²` →

  | d (µm) | d (mm) | A (mm²) | N in frame @10% / 15% / 20% coverage |
  |---|---|---|---|
  | 500 | 0.50 | 0.196 | 747 / 1120 / 1494 |
  | 650 | 0.65 | 0.332 | 442 / 663 / 884 |
  | 800 | 0.80 | 0.503 | 292 / 438 / 583 |

  (computed: `N = coverage_area / A`.)
  **Caveat (irregular flakes):** real shards are concave/elongated; for a
  given Feret length their projected area is smaller than the circle above,
  so true N at fixed coverage is higher and mass/particle lower. The table
  is an envelope, not a prediction for a specific grind — which is exactly
  why coverage, not grams, is the control variable (A.4).
  Note the tension with "1000–2500 particles": at 15% coverage a coarse
  (650–800 µm) spread holds only ~440–660 particles/frame. ≥1000 detected
  per setting (W2 §4.6 heuristic) then needs repeat spreads/frames — do not
  chase the count by raising coverage past 20%.

### A.2 Densities — particle ≠ bulk (sourced)

- **Particle density ≈ 0.91 g/cm³:** Nakilcioğlu-Taş & Ötleș (2019),
  toluene-pycnometer particle density of ground Arabica was
  0.91 ± 0.006–0.008 g/cm³ at every roast degree (raw 0.92, light/medium/
  dark all 0.91), while **bulk** density of the roasted grounds was only
  0.28 (dark) – 0.39 (light) g/cm³ and tapped 0.34–0.51 g/cm³
  (https://www.scielo.br/j/aabc/a/F44XMrhpdQtMbjCySbg3pBM/?lang=en).
  Caveats: Turkish-fine grind (<300 µm), toluene displacement — method
  matters (below). Bulk density includes inter-particle voids and must
  **not** be multiplied by a single-particle volume; doing so undercounts
  mass by ~0.91/0.33 ≈ 2.8× (computed from the values above).
- **Helium-pycnometry values are higher:** intrinsic/particle density
  1337 kg/m³ = 1.34 g/cm³ reported for roast-and-ground coffee (J. Food
  Engineering 2014, https://doi.org/10.1016/j.jfoodeng.2014.11.006 — search
  snippet), and ~1.27 g/cm³ for <100 µm sieved material in a Leeds thesis
  on extraction kinetics (helium pycnometry; same snippet family). Helium
  accesses open pores that toluene pycnometry may not, so the methods
  bracket rather than contradict.
- Corroboration at bean scale: roasted-bean true density 0.85–0.88 g/cm³,
  bulk 0.28–0.34 g/cm³ (Indonesian Arabica study,
  https://doi.org/10.5614/j.eng.technol.sci.2023.55.1.1 — beans, not
  grounds; order-of-magnitude support only).

**Density used below: ρ = 0.91–1.30 g/cm³** (0.91 = sourced ground-coffee
particle density; 1.30 ≈ helium-method end). 1 g/cm³ = 1 mg/mm³, so
`mass_mg = V_mm3 × ρ` numerically.

### A.3 Particle mass two ways (computed)

**Way 1 — sphere-equivalent volume:** `V = πd³/6` (upper bound; a flake is
not a sphere of its projected diameter).

**Way 2 — flake volume:** `V = A × t`, `t = 0.25d–0.40d` (**assumption,
unverified** — no sourced grounds-thickness distribution was found; the
band is the honest uncertainty and is why the answer is a range).

| d | route | V (mm³) | m/particle @ρ0.91 / ρ1.30 (mg) | 1000 particles (g) | 2500 particles (g) | mass @15% coverage (g) |
|---|---|---|---|---|---|---|
| 500 µm | sphere | 0.065 | 0.060 / 0.085 | 0.060 / 0.085 | 0.149 / 0.213 | 0.067 / 0.095 |
| 500 µm | flake t=0.25–0.40d | 0.025–0.039 | 0.022–0.051 | 0.022–0.051 | 0.056–0.128 | 0.025–0.057 |
| 650 µm | sphere | 0.144 | 0.131 / 0.187 | 0.131 / 0.187 | 0.327 / 0.467 | 0.087 / 0.124 |
| 650 µm | flake t=0.25–0.40d | 0.054–0.086 | 0.049–0.112 | 0.049–0.112 | 0.123–0.280 | 0.033–0.074 |
| 800 µm | sphere | 0.268 | 0.244 / 0.349 | 0.244 / 0.349 | 0.610 / 0.871 | 0.107 / 0.153 |
| 800 µm | flake t=0.25–0.40d | 0.101–0.161 | 0.091–0.209 | 0.091–0.209 | 0.229–0.523 | 0.040–0.092 |

(All computed from the formulas above; "1000 particles" column =
`1000 × V × ρ / 1000 g`. The 2500-particle cells at 800 µm would need
>100% coverage in one frame — physically impossible in a single spread;
they exist only as multi-frame totals.)

**Coverage-first cross-check (independent of d):** in a monolayer,
`mass = covered_area × mean_thickness × ρ`. At 15% coverage (220 mm²),
t̄ = 0.15–0.30 mm, ρ = 0.91–1.30:
`220 × t̄ × ρ / 1000 = 0.030–0.086 g` (computed) — inside the table's
per-frame envelope.

**Converged per-spread range (10–20% coverage, one frame): ≈ 0.02–0.11 g.**

> **Start dose: ~0.05 g — order tens of mg. Working range 0.03–0.10 g.**
> Weigh only if you have a 0.01 g scale (0.01 g resolution is already
> ±20% of a 0.05 g dose); otherwise pinch-and-titrate by coverage:
> >25% → less next pinch, <5% → add a pinch (shot-script §2).

Flagged discrepancy: W2 §4.1's "pinch (~0.1–0.3 g) at 1:1, scale up at 1:2"
is an unverified heuristic with no shown arithmetic; the density-based
calc here gives ~0.008–0.03 g at 1:1 (¼ of the 1:2 area) for the same
coverage — roughly 10× lower. Trust the coverage titration on the first
photo, not either gram figure.

### A.4 Why grams are secondary

At fixed coverage, mass moves by a factor ~3–5 across the table because
thickness (×1.6 band), density method (×1.4), and the d²-vs-d³ weighting
of a wide PSD all act at once — while coverage is exactly what the
pipeline/QC consumes (`too-crowded` flag, v2 §4) and what determines
touching/stacking losses. Grams cannot tell a fine grind from a coarse
one at the same coverage; the first photo's coverage can. Weigh/record
if convenient, control by coverage.

---

## Part B — iPhone vibration as a dispersion aid

### B.1 What is sourced

- **Trigger mechanism (Apple, primary):** Shortcuts has a **Vibrate Device**
  action, and Apple documents placing it inside a **Repeat** loop — their
  example: Vibrate Device with Repeat 3 "vibrates your iOS device three
  times" (https://support.apple.com/guide/shortcuts/use-repeat-actions-apdc11deb2c1/ios).
  Apple states Shortcuts offers **no repeat-forever action**; an endless
  loop can only be emulated by a shortcut calling itself via Run Shortcut
  (same page). Practical consequence: build a **finite** Repeat loop, and
  **bench-measure its duration** — Apple does not publish seconds-per-pulse,
  so a Repeat count is not a known burst length (`unverified` until timed
  on the user's phone).
- **Custom patterns (Apple, primary):** Settings → Sounds & Haptics →
  Haptics → "Create New Vibration" records a tap-and-hold pattern tied to an
  alert category (https://support.apple.com/guide/iphone/change-sounds-and-vibrations-iph07c867f28/ios).
  It plays when that alert fires; it is not an on-demand sustained-vibration
  mode. Not recommended for this use.
- **Motor type/frequency (secondary, model-dependent):** the Taptic Engine
  is a linear resonant actuator (LRA). Lofelt's actuator analyses place
  resonance at **110–130 Hz** for iPhone X onwards (Lofelt, Medium —
  search snippet; direct fetch was bot-blocked, so this is snippet-sourced,
  https://medium.com/lofelt/an-evaluation-of-relative-actuator-sizes-in-apple-ios-and-android-devices-669595ea8bd7),
  corroborated by a secondary guide citing the same Lofelt figures and
  noting iPhone 8 resonance ≈160 Hz in an 80–230 Hz band
  (https://gadgetscompass.com/guides/taptic-engine-what-it-is-and-what-it-does-on-iphone).
  The user's iPhone model is unknown to this kit, so treat 110–130 Hz as
  "typical recent iPhone, unverified for their unit".
- **Amplitude: unverified — no number claimed.** Apple publishes no Taptic
  stroke/displacement spec, and the secondary "stroke" figures circulating
  in low-authority pages were not relied on. Internal LRA mass travel is
  in any case not the whole-phone surface displacement at the tray, which
  depends on phone mass, case, and coupling. That quantity is exactly what
  the A/B photos measure indirectly (clump% before/after).

### B.2 Assessment for ~0.5–0.8 mm grounds (particles 0.02–0.35 mg, Part A)

- At ~110–130 Hz the period is ~8 ms; individual flakes do not ride the
  waveform — the useful effect at tray level is high-frequency jitter/
  micro-slip: breaking static clumps and letting flakes roll flat, the
  same job as tap/roll (v2 §3.5 step 6) but hands-free and repeatable in
  duration. This mechanism is **plausible, unverified for grounds** — hence
  A/B, not adoption.
- Risks, in expected order: (1) **tray walking** — in-plane LRA motion on a
  smooth diffuser can creep the tray; the calib border/L-marks exist to
  show it (log it, re-spread if it left the template area). (2) **Fines
  migration/segregation & bounce** — the lightest fines (~0.02 mg) are the
  most mobile under jitter; vibration-induced size segregation would bias
  the FOV sample even if clumps break. Unverified for coffee grounds;
  the A/B overlay + fines% comparison is the detector. (3) **Stacking** —
  over-long bursts can compact rather than disperse at high coverage;
  keep coverage ≤20% and bursts ≤20 s.
- **Placement:** beside the tray with its edge against the tray rim couples
  into the rim without covering backlight in the FOV. Under the tray
  **edge** is stronger but can tilt the tray/patch the backlight. Under the
  tray **centre** is disqualified: an opaque phone under a translucent tray
  blocks the backlight and prints a dark patch into both flat-field and
  grounds frames. Bezel/desk placement shakes the whole stack indirectly.
- **Heat/battery:** a 10–20 s burst is short; repeated sessions will warm
  the phone and drain battery — expected general behaviour, unmeasured
  here, and another reason bursts are finite and timed, not endless loops.

### B.3 Verdict

**Worth an A/B test — with placement beside the tray rim only.**
Spread #1 hand tap/roll vs Spread #2 iPhone vibration (same pinch source,
same coverage target); the app compares clump% (v2 §4 residual-clump
estimator) and fines% between the two. Adopt only if Spread #2 wins on
clumps without losing fines or walking the tray. If the phone model turns
out to be pre-X (different resonance), the A/B verdict still stands — it
tests the user's actual phone, not the spec sheet.

---

## Part C — Template spec + verification

Generator: `research/first-image-kit/make_template.py` (PIL only,
deterministic: fixed constants, no randomness, `compress_level=6`).
Panel constants from W12: 3840×2400 device px, EDID 344×215 mm,
`PX_PER_MM = 3840/344 = 11.1628` (2400/215 identical on y — asserted).

| Element | Spec (this kit) | Device px (computed) |
|---|---|---|
| Canvas | 3840×2400 exactly | — |
| Blank template | pure white 255,255,255 everywhere (grounds + flat-field; no marks, per v2 §3.3 mode A/C rule) | extrema verified (255,255) |
| Border | black rectangle inset 15 mm from edges; nominal inner rect 314×185 mm; stroke 6 px (0.54 mm) | corners (167,167)–(3673,2233) |
| Corner L-marks | at the 4 border corners, outside: 4 mm arms, 6 px strokes, 1.5 mm gap (v2 §3.3) | gap 17 px, arm 45 px |
| Centre crosshair | screen centre (1920,1200); **40 mm total span (20 mm each way)** — interpretation of the brief's "40 mm arms", stated here; 6 px strokes | arm 223 px each way |
| Scale bar | bottom, inside border (10 mm above bottom border line), centred horizontally; 50 mm long; bar thickness ~1.5 mm; ticks every 10 mm (0,10,20,30,40,50), 6 px wide, extending 2 mm above/below bar | outer-face span **558 px** (x 1641–2198), thickness 17 px, tick height 61 px, tick centres 110.4 px apart nominal |
| Labels | `0 10 20 30 40 50` + `mm` under ticks, PIL `load_default(size=48)` (~4.3 mm font) — every stroke ≥6 px / ≥0.5 mm | label top 2 mm below ticks |

**Self-check (run output, `python3 make_template.py`):**

```
scale bar: 558 px for 50 mm -> 11.1600 px/mm (nominal PX_PER_MM=11.1628)
template_blank_3840x2400.png: 3840x2400, 32624 bytes, sha256=cd3b152a8bf7f716e8c01dfbb34974d98469519dfab60dff83779896bd49b894
template_calib_3840x2400.png: 3840x2400, 38933 bytes, sha256=d77b1e8564b139217d6054a27b831bf82ed4ba09cd7bb11a9507ef6a2ea35976
```

Independent re-open check (PIL, after generation): both PNGs reopen at
3840×2400 RGB; blank extrema ((255,255),(255,255),(255,255)); calib border
pixel (167,167)=0, crosshair pixels (1920,1000)=0 and (1700,1200)=0; tick-row
scan span = 558 px (ticks placed by outer faces). SHA-256 (also
`sha256sum`): blank `cd3b152a…b894`, calib `d77b1e85…5976` (full values
above).

**Hyprland scale note:** at `scale: 3` a device-pixel PNG is true-to-glass
only if the viewer presents it 1:1 device px (W12 §4). The shot script
therefore requires the ruler check: measure the 50 mm bar **on the physical
screen**, log actual mm (correction factor app-side = 50/measured), and
treat ~16.7 mm as "viewing at logical scale — fix the path before shooting"
(simplest: scale=1 session per W12, or one frozen scale-3 fullscreen path).

**T2/T4 (W12 §3 checklist):** the kit *enables* both tests; it cannot pass
them without the user's photos, and none is claimed passed here.
T2 (pixel grid): shot 2 BLANK is a clean pure-white field through the full
stack — any periodic screen pattern at 100% zoom is the fail signal
(fail → widen gap/2nd diffuser sheet per W12). T4 (template legibility):
shot 1 CALIB puts 6 px (0.54 mm) end ticks 558 px apart plus 48 px labels
through the same stack — pass = both end ticks locatable by eye at 100%
zoom (fail → narrower stack for calibration or physical-ruler calibration,
W12 §3). Geometry/stroke minimums for both are satisfied by construction
above; the verdicts belong to the user's two frames.

**Assumptions stated:** crosshair "40 mm arms" implemented as 40 mm total
span (20 mm each way); flake thickness 0.25–0.40×d unverified (Part A);
iPhone resonance model-dependent, amplitude unverified (Part B).

### Sources

Local docs: `research/w12-laptop-investigation.md`;
`research/app-design-v2-ux-pipeline.md` §3.3–§3.5, §4;
`research/w2-imaging-protocol.md` §4.

Web (searched + scraped/fetched where noted):
1. Nakilcioğlu-Taş & Ötleș, *Physical characterization of Arabica ground
   coffee with different roasting degrees*, An. Acad. Bras. Ciênc. 2019 —
   particle density 0.91 g/cm³, bulk 0.28–0.39, tapped 0.34–0.51 g/cm³
   (fetched full text): https://www.scielo.br/j/aabc/a/F44XMrhpdQtMbjCySbg3pBM/?lang=en
2. *A new methodology to estimate the steady-state permeability of roast
   and ground coffee in packed beds*, J. Food Eng. 2014 — intrinsic density
   1337 kg/m³ (search snippet): https://doi.org/10.1016/j.jfoodeng.2014.11.006
3. *Physical and Chemical Properties of Indonesian Coffee Beans…*, J. Eng.
   Technol. Sci. 2023 — roasted bean true 0.85–0.88, bulk ~0.3 g/cm³
   (search snippet): https://doi.org/10.5614/j.eng.technol.sci.2023.55.1.1
4. Apple Support, *Use Repeat actions in Shortcuts* — Repeat + Vibrate
   Device example, no repeat-forever (fetched):
   https://support.apple.com/guide/shortcuts/use-repeat-actions-apdc11deb2c1/ios
5. Apple Support, *Change iPhone sounds and vibrations* — Create New
   Vibration tied to alerts (fetched):
   https://support.apple.com/guide/iphone/change-sounds-and-vibrations-iph07c867f28/ios
6. Lofelt, *An Evaluation of Relative Actuator Sizes in Apple iOS and
   Android Devices* — Taptic resonance typically 110–130 Hz (search
   snippet; fetch bot-blocked):
   https://medium.com/lofelt/an-evaluation-of-relative-actuator-sizes-in-apple-ios-and-android-devices-669595ea8bd7
7. Gadgets Compass, *Taptic Engine…* — LRA type; iPhone 8 ≈160 Hz vs
   iPhone X+ 110–130 Hz per Lofelt (fetched; secondary):
   https://gadgetscompass.com/guides/taptic-engine-what-it-is-and-what-it-does-on-iphone

Skipped/not checked: no photo was taken (T2/T4 verdicts pending the user's
shots 1–2); flake thickness and iPhone amplitude/resonance-for-this-unit
remain unverified as labelled. Risk: a scale=3 mis-viewed template silently
shrinks the bar to ~16.7 mm — mitigated by the mandatory ruler check.
