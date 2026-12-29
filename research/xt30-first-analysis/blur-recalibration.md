# Blur probe recalibration (X-T30 0.15x domain, 2026-12-29)
Metric unchanged: Laplacian variance on luma, box-downscale4 (python replication matches Blood within ~2%: DSCF1551 129.9 vs Blood 132.3).
Values: sharp burst DSCF1555-58 = 201-259; DSCF1551 = 130 (previous session);
GaussianBlur(1.5px full-res) on DSCF1555 = 102; GaussianBlur(3px) = 35.
Empty frames: DSCF1552 blank = 42, DSCF1547 empty calib = 54 (no particles -> probe invalid).
[PROPOSED] new threshold = 140 for this domain, ONLY when N>=100 accepted particles.
注: metric is content-dependent (sparse coverage lowers it); MVP-3 should normalize by edge/dark-pixel fraction and re-derive on validation spreads (DSCF1555-58 burst = sharp reference set, synthetically blurred copies = blur references).
