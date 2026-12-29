# Plan: Visual UX walkthrough (hypothetical 5 g filter run)

GH issue: https://github.com/ffangelini/particle-size-distribution-app/issues/3 (source of truth)

## User request (2026-12-29)
Before implementing, show — very visually — what the final UX will feel like,
assuming the app works exactly as designed in
`research/app-design-v2-ux-pipeline.md`. Scenario: grind 5 g at a specific
setting right now, photograph on the laptop-screen template (white field with
borders), load photo, get proof the measurement is correct (template borders,
particle outlines, PSD/KDE datasheet).

## Deliverable
`research/visual-ux-walkthrough.md` + images in `research/visual-ux/`:
1. `01-capture-template.png` — AI-generated scene: copy stand / X-T30 overhead,
   laptop screen showing white template (border rectangle, corner marks,
   scale bar), translucent tray with a monolayer of filter grounds.
2. `02-segmentation-overlay.png` — proof view: grounds with every particle
   outlined/split in colour (touching pair highlighted as split).
3. `03-psd-chart.png` — REAL chart rendered programmatically (matplotlib,
   synthetic bimodal filter PSD): cumulative-by-volume (log x) with
   Dv10/Dv50/Dv90 markers + sweet-spot band 0.8–1.25×Dv50; histogram + KDE.
4. `04-compare-chart.png` — second synthetic setting overlaid (delta visible).
Walkthrough text: step-by-step narration (grind 5 g → pinch subsample → tap/roll
tray → photo → blank template frame → load → terminal transcript mock → QC pass →
datasheet numbers table, ALL values labelled ILLUSTRATIVE/SYNTHETIC, not measured).

## Rules
- Every number marked illustrative; no claim these are real measurements.
- Chart numbers internally consistent (recompute Dv50 etc. from the synthetic
  sample in code, print them in the walkthrough — do not hand-invent).
- Images generated/rendered by worker in its worktree; coordinator validates
  files exist, references resolve, labels present. AI-image text garbling is
  acceptable if captioned as mockup; chart PNG must be programmatic, not AI.
