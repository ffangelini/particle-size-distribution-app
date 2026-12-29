# MVP lock: visualization, photo protocol, real-data set

GitHub issue (source of truth): https://github.com/ffangelini/particle-size-distribution-app/issues/10

Date locked: 2026-12-29

## Locked chart
Reference: `research/xt30-first-analysis/chart-kaffeemacher-style.png` (DSCF1555).

1. Figure title with sample/session/exclusions/scale.
2. Incremental panel: volume density per ln(d) bars + volume-weighted Gaussian KDE on ln(d); log-x ticks readable (100/200/300/500/1000/2000/3000 µm as range permits).
3. Cumulative panel: Qv(d)% vs log diameter; Dv10/Dv50(x50)/Dv90 dashed markers; shaded [0.80,1.25]×Dv50 sweet-spot band + %.
4. Bottom table in Kaffeemacher terminology first: x50 (Dv50 by volume), Fine content Qf<100 µm (with cutoff caveat), 60% Coarse Peak Width W60; then Dn10/50/90, span, sweet spot, N/cutoff.
5. Every diameter labelled by weighting, cutoff, N, calibration/scale and exclusions. No bare D50. KDE is display only; empirical quantiles headline.

## Locked photo protocol
Accepted technique with corrections: blank template under grounds; no tape in grounds frames; empty blank frame first at final position; even dose edge-to-edge (target ~5–10% coverage, judge visually); focus on grounds/tray plane; camera electronic framing guideline allowed for aiming (not recorded); lens-to-tray distance recorded as cross-check only.

## Locked regression dataset (inbox-first-images/ on this laptop; originals gitignored)
- DSCF1547.JPG empty calib; DSCF1551.JPG session-1 grounds
- DSCF1552.JPG blank empty; DSCF1555.JPG primary session-2 grounds; DSCF1556–1558 same-spread burst
- IMG_0007.HEIC / IMG_0008.HEIC iPhone references only

DSCF1555 corrected baseline (tape strip excluded, 25.7 µm/px): N=1235, cutoff=158.84 µm, Dn50=328 µm, Dv50/x50=959 µm, Dv10=458 µm, Dv90=1464 µm, W60=652 µm, sweet=42.6%, span=1.05. Always label approximate-perspective where applicable.

## Future, not locked now
Plain-language help explaining measures for non-experts; must not alter locked layout/terminology/numbers.

## Rule
MVP implementation must match this lock. Changes require a superseding decision on the issue.
