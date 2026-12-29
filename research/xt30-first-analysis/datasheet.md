# PARTICLE-SIZE DATASHEET (POC-0 prototype)

**APPROXIMATE-SCALE / APPROXIMATE-PERSPECTIVE**: um/px (24.70) was operator-supplied (fixture: derived from the known 40 mm crosshair span); px/mm varies across the frame and is NOT corrected. All diameters inherit this scale uncertainty.

- run_id: 1
- created_at: 2026-12-29T11:19:33.368792509Z (db_insert_ms=10, one transaction, synchronous=FULL)
- Grinder: unknown-XT30-test  Setting: unknown
- Coffee: unknown-pinch  Processing: unknown
- Beans frozen before grinding: NO
- Image: /home/fed/particle-size-distribution-app/inbox-first-images/DSCF1551.JPG sha256:aa47f86f66091905a528d069a38290e48a10f7cb495a7f9684d5aa0b6530bbc0
- Engine: blood-pure, toolchain blood-0.0.26, stats poc0-v1; diameter = area-equivalent sqrt(4A/pi)
- Segmenter: luma -> self flat-field box=201px (no blank frame in POC-0) -> Otsu(threshold=167) -> crosshair centre-line flood-remove + band-exclude -> connected components -> speck/min-area + sliver-shape + border exclusion
- EXIF orientation_applied: 1 (JPEG APP1/TIFF applied to decoded raster before luma; 1=upright/none)
- Crosshair: centre lines at px=(3131,2108) by dark-projection peak in central band; centre-component pixels cleared=117775; +-11px band along detected arms also excluded (particles touching ink are lost, by design)
- Cutoff: min_area=30px = equiv 152.66 um at supplied scale

## QC

QC WARN blur 132.34 [PROPOSED thr=400.00]
QC PASS n_accepted>=100 [PROPOSED] N=468
QC PASS coverage_pct in [0.1,40] [PROPOSED] coverage=0.78%
QC PASS clump_suspect_pct<=20 [PROPOSED] clump=13.16%
QC WARN kde_low_neff n_eff=67.5<100 [PROPOSED] KDE display only
QC WARN cutoff_um>100 fines<100um NOT observed, only >=152.66 um detected

- N accepted: 468  edge-rejected: 0  speck components (<min_area): 825  sliver-rejected (thin: equiv_diam>3*min(bbox) or fill<0.30 & aspect>3.5; e.g. vignette/moire streaks): 0
- Coverage: 0.78% of frame (accepted particle area)
- Clump-suspect: 13.16% of accepted area in components >3000px [PROPOSED proxy]

## Measure (um unless stated)

| Measure | by number | by volume | surface |
|---|---|---|---|
| D10 / D50 / D90 | 176.3 / 366.6 / 995.6 | 582.3 / 1149.6 / 1764.8 | - / 975.4 / - |
| D[3,2] Sauter | - | 955.5 | - |
| D[4,3] De Brouckere | - | 1162.9 | - |
| Span (vol) (Dv90-Dv10)/Dv50 | - | 1.03 | - |
| Fines <100 um (vol % of detected) | - | 0.00 % (n<100=0) | - |
| Oversize >1000 um (vol % of detected) | - | 65.97 % (n>1000=46) | - |
| Sweet spot (vol %) [PROPOSED] band [0.80,1.25]xDv50=[919.7, 1437.0] um, definition vol_[0.80,1.25]xDv50_v1 | - | 44.65 % | - |
| W60 coarse peak width, coarsepeak60_v1 [PROPOSED endpoint convention] (vol renormalised >100um, n_coarse=468) | - | 775.7 um | - |
| Main-peak mode (vol, sqrt2 bins >100um) | - | 1345.4 um | - |

- KDE (display only; headline numbers are empirical): Gaussian on ln d, volume-weighted, silverman_nrd0 h=0.153 ln um (floor 0.25*ln(sqrt2)=0.087), n_eff=67.5; see chart.svg panel 2. Flag kde_low_neff if n_eff<100 [PROPOSED].

## Assumptions & method

diameter = area-equivalent sqrt(4A/pi); volume proportional d^3 assumes one shape factor and density (fines/boulders caveat); quantiles log-linear in ln d (poc0-v1), clamped; percentages are of detected >= cutoff only; sweet spot is centred on this run's own Dv50 (width/concentration measure, not a target) [PROPOSED]; W60 endpoints 20/80 percentiles of volume above 100 um [PROPOSED coarsepeak60_v1]; QC thresholds [PROPOSED] in QC block; self flat-field box=201px applied before Otsu (run parameter background_box=201, no blank frame in POC-0); blur QC is Laplacian variance of 1/4-box-downscaled luma before flat-field/threshold; photo method ranks settings repeatably, it does not reproduce laser-diffraction Dv50.
