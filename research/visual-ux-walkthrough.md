# Visual UX walkthrough — what one run looks like, end to end

Worker W11 for issue #3. This is a **narrative mock**: every number, photo and
transcript below is illustrative. The charts (03/04) are computed by
`visual-ux/make_charts.py` from synthetic lognormal mixtures — **no real
measurement exists anywhere in this document**. Design contract:
`app-design-v2-ux-pipeline.md` §2 (UX contract), §3 (capture template / X-T30),
§7.2–7.3 (sweet spot / KDE), §7.4 (datasheet layout, reused as the base).

> **Image 01/02 provenance (honest note):** both were first requested via the
> `generate_image` tool (prompts as specified in the W11 brief). Generation was
> attempted with two image models (`opencode/muse-image-2.0`,
> `opencode/seedream-5.5`, looked up via the models tool); both failed with
> "balance is empty" for the OpenCode API wallet
> ([add balance](https://opencode.ai/console/wrk_01KXEGRMFAMH6G30DTCGSY4ZAW/billing?credits=1)).
> The files below are therefore **programmatically drawn illustrative mockups**
> (PIL, seed-fixed) built to the same prompts — schematic, not photographs.
> Regenerate them as AI photos when the balance is topped up; the captions say
> "mockup", never "photo of a real rig".

---

## Step 1 — Grind, pinch, spread, shoot

I grind **5.0 g** on an example grinder (medium-fine, "Setting A" in the
synthetic charts below). From that dose I take a **~0.5 g pinch onto the tray —
the tray holds only a subsample**; the rest (~4.5 g) goes straight in the
brewer. I tap/roll the tray for ~5 s so the pinch settles into a sparse
monolayer (physical dispersion is my one physical job — software cannot undo
stacking, v2 §2/§3.5).

On the copy stand, the X-T30 (1:2, the POC-primary scale) points straight down
at the laptop screen, which shows the generated template fullscreen at 100%
hardware brightness in a dim room. **Photo 1 is of the empty white template
(blank field, mode C)** — the app uses it for flat-field correction. **Photo 2
is of the grounds** on the pure-white capture template (mode A: no marks at
all, so nothing under the tray can be miscounted as a particle; the border /
corner marks / scale bar belong to the separate CALIB frame, mode B, shot once
per session+scale — the mockup below draws them in so the rig reads at a glance).

![01-capture-template](visual-ux/01-capture-template.png)

*Figure 1 — Illustrative mockup (programmatically drawn; AI photo generation
attempted, balance-blocked — see note above) of the capture rig: Fujifilm-style
camera on a copy stand over a laptop screen showing the white template (thin
black border, corner registration marks, scale bar at bottom), with a
translucent tray holding a sparse monolayer of medium-brown grounds. In the
real SOP the grounds frame itself is pure white with no marks (v2 §3.3).*

## Step 2 — Load the file, answer five fields, app does the rest

Back at the laptop I load photo 2 and answer the only five metadata fields the
app ever asks for (v2 §2): grinder, setting, coffee, processing,
frozen-vs-room-temperature. The transcript below is a **mock** — the `psd` CLI
does not exist yet; the shape follows v2 §8:

```text
$ psd add DSCF0451.JPG --grinder "Example K-Max" --setting 12 \
    --coffee "Huila Pink Bourbon" --processing "washed" --room-temp
QC  focus ......... PASS
    coverage ...... PASS  (sparse monolayer)
    clumps ........ PASS  (clump area 3%)
    calibration ... PASS  (7.53 µm/px @1:2, ruler, this session)
    cutoff ........ 10 px = 75 µm @1:2  (fines_partially_observed)
Run #1 stored.  Datasheet: datasheets/datasheet-run1.md
```

If a QC line had failed, the datasheet would say which in plain words
("re-spread with less; tap/roll 5 s", "retake: refocus on tray plane") instead
of numbers (v2 §4). I did nothing else: no µm/px, no threshold, no weighting
choice — Dn and Dv are always printed labelled.

## Step 3 — The proof view: check the outlines before trusting the numbers

The app writes an overlay QA image with every run. I open it before reading
anything:

![02-segmentation-overlay](visual-ux/02-segmentation-overlay.png)

*Figure 2 — Illustrative mockup (programmatically drawn; see provenance note)
of the app's outline QA view: top-down grounds on white, each particle outlined
in cyan or magenta; the touching pair at centre is split into a cyan particle
and a magenta particle with a visible dividing line.*

> **This is the proof view — the touching pair at centre (cyan + magenta halves)
> is the split; if outlines look wrong you re-spread and retake.**

In the real overlay, counted/merged/split particles are colour-coded (v2 §4
S10); here cyan vs magenta marks the two halves of the one touching pair the
splitter separated. If outlines hug particles loosely, swallow clumps, or chop
single elongated shards, I don't edit anything by hand — I re-spread the tray
and retake the photo. The overlay is the contract that the numbers came from
the particles I actually photographed.

## Step 4 — Read the datasheet (synthetic example)

Chart pair for this run first. These are **not** drawn by the future Blood
app: they are rendered by `visual-ux/make_charts.py` from a synthetic bimodal
sample (fines mode ~60 µm + main mode ~700 µm lognormal mixture, N=4000
generated, seed 11), truncated below 75 µm — the 1:2 X-T30 10 px cutoff — with
Dn/Dv quantiles, span, fines %, sweet-spot % ([0.80,1.25]×Dv50 by volume,
v2 §7.2) and a Gaussian KDE on ln(d) with Silverman (`silverman_nrd0`, v2 §7.3)
bandwidth.

![03-psd-chart](visual-ux/03-psd-chart.png)

*Figure 3 — 03-psd-chart.png: left, cumulative by volume vs log diameter with
Dv10/Dv50/Dv90 lines and the shaded sweet-spot band; right, volume histogram
(√2 log bins, density per ln µm) + Gaussian KDE on ln d. Title inside the chart:
"ILLUSTRATIVE SYNTHETIC DATA — not a measurement".*

Datasheet table (structure per v2 §7.4; **every number below is from the
synthetic script output and is an illustrative synthetic example, not a
measurement**):

| Measure (µm unless stated) | Value* |
|---|---|
| N detected ≥75 µm (of 4000 generated) | 3309 |
| Cutoff | 75 µm (10 px @1:2) |
| Dn10 / Dn50 / Dn90 (by number) | 280.8 / 669.6 / 1091.4 |
| Dv10 / Dv50 / Dv90 (by volume, derived) | 652.7 / 1033.3 / 1629.3 |
| Span (vol) = (Dv90−Dv10)/Dv50 | 0.945 |
| Fines <100 µm (vol % of detected ≥75 µm) | 0.01 % (n<100 = 192) |
| D[3,2] Sauter / D[4,3] De Brouckère | 969.1 / 1097.9 |
| Sweet spot [PROPOSED] (vol % in [0.80,1.25]×Dv50 = [826.6, 1291.6] µm) | 47.99 % |
| KDE on ln d (vol-weighted) | h = 0.0866 ln µm (Silverman nrd0, v2 floor active), n_eff = 1005.1 |

\* Illustrative synthetic example — footnote applies to every row: diameter =
area-equivalent √(4A/π) by construction in the script; volume figures derive
from d³ under one shape factor/density; % are of detected ≥75 µm only (fines
<100 µm only partially observed at 1:2, band [75,100) µm); sweet spot is
centred on the run's own Dv50, so it measures width/concentration, not
closeness to any correct grind (v2 §7.2); KDE is display-only smoothing, the
quantiles above are empirical.

Real script output for Setting A (verbatim from `make_charts.py` stdout;
full machine-readable copy in `visual-ux/stats.json`):

```json
{
  "sample": "Setting A (finer)",
  "N_generated": 4000,
  "N_detected_ge_75um": 3309,
  "cutoff_um": 75.0,
  "cutoff_label": "10 px @1:2 (75 um)",
  "Dn10": 280.8, "Dn50": 669.6, "Dn90": 1091.4,
  "Dv10": 652.7, "Dv50": 1033.3, "Dv90": 1629.3,
  "span_vol": 0.945,
  "fines_pct_vol_lt100_of_detected": 0.01,
  "n_lt100": 192,
  "sweet_spot_pct_vol_0.80-1.25xDv50": 47.99,
  "sweet_lo_um": 826.6, "sweet_hi_um": 1291.6,
  "D32_um": 969.1, "D43_um": 1097.9,
  "kde_bandwidth_ln_h": 0.0866,
  "kde_weighting": "volume, Gaussian on ln d",
  "kde_n_eff": 1005.1,
  "sd_ln_d_vol_weighted": 0.353, "iqr_ln_d_vol_weighted": 0.4704
}
```

Reading it the way the datasheet footer intends: by number the typical particle
sits near 670 µm, but volume weighting (d³) pulls the median to 1033 µm — that
gap is exactly why every number carries its weighting label. Fines look nil by
volume (0.01 %) yet 192 detected particles sit below 100 µm: at 1:2 only the
[75,100) µm slice of the fines band is even observable, and the script's fines
mode (median 60 µm) mostly falls under the cutoff — the label
`fines_partially_observed` exists so nobody reads "0.01 %" as "no fines".

## Step 5 — Second run, coarser setting, compare

Same coffee, same tray ritual, grinder opened to "Setting B" (mock transcript
identical in shape, `--setting 18`, Run #2 stored). The synthetic companion
sample (main mode ~950 µm, seed 22) goes through the same script:

![04-compare-chart](visual-ux/04-compare-chart.png)

*Figure 4 — 04-compare-chart.png: cumulative-by-volume curves for both
synthetic settings, Dv50 dashed per curve, ΔDv50 annotated. Also synthetic —
"ILLUSTRATIVE SYNTHETIC DATA — not a measurement" is in the chart title.*

Setting B computes to Dn10/50/90 = 485.1/919.6/1465.3 µm, Dv10/50/90 =
868.9/1347.1/2005.6 µm, span 0.844, fines 0.0 % (n<100 = 146), sweet spot
48.95 % in [1077.7, 1683.9] µm, KDE h = 0.0866, n_eff = 1162.0 — again, every
one of those numbers is an illustrative synthetic example, not a measurement
(full record in `visual-ux/stats.json`).

**Delta interpretation (one sentence):** in this synthetic example Setting B is
a genuinely coarser grind than A — its whole volume curve sits right of A's
(Dv50 1347 vs 1033 µm, Δ = +313.8 µm) with a slightly narrower span — rather
than a difference manufactured by a fatter tail.

## Step 6 — What will vary run-to-run in real life

Nothing above should be read as a promised number. In real runs the **cutoff
label** changes with scale (75 µm @1:2 vs 38 µm @1:1, and 1:1 runs are not
like-for-like with 1:2 runs — v2 §7.5), **QC flags** fire differently (focus,
coverage, clumps %, lint, threshold stability), **N** varies with pinch size
and spread, and calibration (µm/px) is re-measured per session+scale — a
0.5 g subsample is a sample, so repeat spreads of the *same* grind will move
Dv90 and the fines tail more than Dv50. All of that is gated before any
measurement is trusted: see `app-design-v2-ux-pipeline.md` §10, Step 0
(desk tests T1–T4 + Blood spikes) — no code, and no datasheet, is trusted until
those physical gates pass on the actual desk.

---

*Files: `visual-ux/01-capture-template.png`, `02-segmentation-overlay.png`
(programmatic illustrative mockups — AI generation attempted, balance-blocked,
see provenance note), `03-psd-chart.png`, `04-compare-chart.png` (computed
synthetic charts), `visual-ux/make_charts.py`, `visual-ux/make_mockups.py`
(mockup drawing script), `visual-ux/stats.json`.
Reproduce charts: `python3 research/visual-ux/make_charts.py` (needs
matplotlib + numpy; seeds fixed, output deterministic).*
