# Visualization + photo protocol lock (MVP)

GitHub issue (source of truth): https://github.com/ffangelini/particle-size-distribution-app/issues/10
Decision record: `docs/plans/mvp-visual-lock-dataset.md` (commit a26702c, locked 2026-12-29)
Reference figure: `research/xt30-first-analysis/chart-kaffeemacher-style.png` (DSCF1555)

This is normative for MVP implementation and regression checks. Layout,
terminology and locked baseline numbers must not change without a superseding
decision on issue #10. See `research/dataset-manifest.json` for the locked
real-image regression set.

## 1. Chart panels

One figure, stacked vertically, with a figure title stating sample/session,
exclusions and scale (e.g. "DSCF1555 (X-T30, tape strip excluded, scale
25.7 µm/px)").

1. **Incremental distribution panel.**
   - Title: `Incremental distribution — <sample> (<exclusions>)`.
   - Blue bars: incremental volume share per ln(d) (%), volume-weighted,
     on ln(d) bins; y-axis `Volume share per ln d (%)`.
   - Red line: volume-weighted Gaussian KDE on ln(d), overlaid on the bars,
     with bandwidth `h` in the legend. KDE is display-only; empirical
     quantiles are the headline numbers.
   - Legend entries `Incremental share (per ln d)` and `KDE on ln d (h=...)`.
2. **Cumulative distribution panel.**
   - Title: `Cumulative distribution`.
   - Dark line: cumulative volume Qv(d)%; y-axis `Cumulative volume Qv (%)`,
     0–100%.
   - Dashed red vertical markers labelled inline: `Dv10 = ... µm`,
     `Dv50 (x50) = ... µm`, `Dv90 = ... µm`.
   - Shaded sweet-band `[0.80, 1.25] × Dv50` with inline label giving the
     band in µm and its volume percentage (e.g.
     `Sweet spot [767, 1199] µm = 42.6% vol`).
3. **Bottom table — Kaffeemacher terminology first.**
   Two-column table headed `Kaffeemacher terminology` / `Value (this sample)`,
   rows in this order:
   1. `x50 (Dv50, by volume)`
   2. `Fine content Qf <100 µm` (with cutoff caveat: "not observed: cutoff
      N µm" when cutoff >100 µm)
   3. `60% Coarse Peak Width (W60)`
   Then supporting rows: `Dn10 / Dn50 / Dn90 (by number)`, `Span (vol)`,
   `Sweet spot [0.80,1.25]×Dv50 [PROPOSED]`, `N accepted / cutoff`.

## 2. Axes and tick rules

- Both panels share a **logarithmic x-axis** in µm: `Particle diameter d
  (µm, log scale)`.
- Readable log ticks at 100 / 200 / 300 / 500 / 1000 / 2000 / 3000 µm as the
  data range permits (minor ticks/grid optional; major ticks must stay
  legible at the figure's rendered size).
- Incremental y-axis: volume share per ln(d) in %, starting at 0.
- Cumulative y-axis: 0–100% volume.
- All diameters in µm; markers and band labels placed inline near their
  lines without occluding the data.

## 3. Labelling rules (mandatory on every figure/datasheet)

- Every diameter is labelled by **weighting** (Dv for volume, Dn for number;
  x50 = Dv50 by volume), **cutoff** (min-area / µm), **N accepted**,
  **calibration/scale** (µm/px, source of scale), and **exclusions** (ROI or
  strip removed, crosshair/tape/edge exclusions).
- **No bare D50.** Never print an unweighted or unlabelled D50.
- **KDE is display-only**; empirical quantiles headline. Nothing in the
  figure or datasheet may be derived from the KDE curve.
- Always label **approximate-perspective** where applicable (px/mm varies
  across frame, not perspective-corrected).
- Sweet spot is centred on this run's own Dv50 (a width/concentration
  measure, not an absolute target); W60 is the 60% coarse peak width; both
  carry `[PROPOSED]` until validated.
- Locked DSCF1555 corrected baseline (tape strip excluded, 25.7 µm/px):
  N=1235, cutoff=158.84 µm, Dn50=328 µm, Dv50/x50=959 µm, Dv10=458 µm,
  Dv90=1464 µm, W60=652 µm, sweet=42.6%, span=1.05. Burst repeatability
  DSCF1558 cropped: N=1248, Dv50=962 µm (CV ~0.2%).

## 4. Photo protocol lock

Accepted technique with corrections:

- **Blank template under grounds** (never calib template under grounds —
  crosshair clearing deletes centre grains). Calib is a separate empty-tray
  frame at the same camera position.
- **No tape in grounds frames** (tape digit glyphs segment as 2.6–3.5 mm
  "particles" and corrupted full-frame DSCF1555 to a false Dv50=2609 µm).
  Scale comes from the template/calibration frame, not a physical object in
  the grounds frame.
- **Empty blank frame first at the final position**, before grounds; flat-field
  source, camera/tray/stack unmoved thereafter.
- **Even dose edge-to-edge** (spread across the whole tray frame), target
  ~5–10% coverage, judged visually rather than by grams.
- **Focus on the grounds/tray plane** (MF + peaking, magnified focus on
  tray-top plane).
- **Camera electronic framing guideline allowed for aiming**, not recorded in
  the image.
- **Lens-to-tray distance recorded as cross-check only**, not as the primary
  scale source.

## 5. Future, not locked now: plain-language help

Placeholder: plain-language help explaining what the locked measures mean for
non-experts. It must not alter the locked layout, terminology or numbers, and
is out of scope for the MVP lock.
