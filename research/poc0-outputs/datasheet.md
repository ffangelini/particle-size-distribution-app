# PARTICLE-SIZE DATASHEET (POC-0 prototype)

**APPROXIMATE-SCALE / APPROXIMATE-PERSPECTIVE**: um/px (46.70) was operator-supplied (fixture: derived from the known 40 mm crosshair span); px/mm varies across the frame and is NOT corrected. All diameters inherit this scale uncertainty.

- run_id: 1
- created_at: 2026-12-29T09:27:08.687351336Z (db_insert_ms=3, one transaction, synchronous=FULL)
- Grinder: unknown-iPhone-fixture  Setting: unknown
- Coffee: unknown 0.1g-pinch  Processing: unknown
- Beans frozen before grinding: NO
- Image: /tmp/opencode/poc0-fixture/fixture.png sha256:f7e044771e649abbdba99fba9af6db054a9c6fdeff560dba5c18f32fe39015b6
- Engine: blood-pure, toolchain blood-0.0.26, stats poc0-v1; diameter = area-equivalent sqrt(4A/pi)
- Segmenter: luma -> self flat-field box=201px (no blank frame in POC-0) -> Otsu(threshold=141) -> crosshair centre-line flood-remove + band-exclude -> connected components -> speck/min-area + sliver-shape + border exclusion
- Crosshair: centre lines at px=(2008,1573) by dark-projection peak in central band; centre-component pixels cleared=33689; +-11px band along detected arms also excluded (particles touching ink are lost, by design)
- Cutoff: min_area=30px = equiv 288.62 um at supplied scale

## QC

QC PASS n_accepted>=100 [PROPOSED] N=332
QC PASS coverage_pct in [0.1,40] [PROPOSED] coverage=0.76%
QC PASS clump_suspect_pct<=20 [PROPOSED] clump=3.36%
QC WARN kde_low_neff n_eff=50.3<100 [PROPOSED] KDE display only
QC WARN cutoff_um>100 fines<100um NOT observed, only >=288.62 um detected

- N accepted: 332  edge-rejected: 0  speck components (<min_area): 911  sliver-rejected (thin: equiv_diam>3*min(bbox) or fill<0.30 & aspect>3.5; e.g. vignette/moire streaks): 0
- Coverage: 0.76% of frame (accepted particle area)
- Clump-suspect: 3.36% of accepted area in components >3000px [PROPOSED proxy]

## Measure (um unless stated)

| Measure | by number | by volume | surface |
|---|---|---|---|
| D10 / D50 / D90 | 316.2 / 534.8 / 1346.8 | 912.8 / 1613.6 / 2578.8 | - / 1310.3 / - |
| D[3,2] Sauter | - | 1388.8 | - |
| D[4,3] De Brouckere | - | 1691.6 | - |
| Span (vol) (Dv90-Dv10)/Dv50 | - | 1.03 | - |
| Fines <100 um (vol % of detected) | - | 0.00 % (n<100=0) | - |
| Oversize >1000 um (vol % of detected) | - | 87.11 % (n>1000=85) | - |
| Sweet spot (vol %) [PROPOSED] band [0.80,1.25]xDv50=[1290.9, 2017.0] um, definition vol_[0.80,1.25]xDv50_v1 | - | 44.58 % | - |
| W60 coarse peak width, coarsepeak60_v1 [PROPOSED endpoint convention] (vol renormalised >100um, n_coarse=332) | - | 1066.3 um | - |
| Main-peak mode (vol, sqrt2 bins >100um) | - | 1902.7 um | - |

- KDE (display only; headline numbers are empirical): Gaussian on ln d, volume-weighted, silverman_nrd0 h=0.157 ln um (floor 0.25*ln(sqrt2)=0.087), n_eff=50.3; see chart.svg panel 2. Flag kde_low_neff if n_eff<100 [PROPOSED].

## Assumptions & method

diameter = area-equivalent sqrt(4A/pi); volume proportional d^3 assumes one shape factor and density (fines/boulders caveat); quantiles log-linear in ln d (poc0-v1), clamped; percentages are of detected >= cutoff only; sweet spot is centred on this run's own Dv50 (width/concentration measure, not a target) [PROPOSED]; W60 endpoints 20/80 percentiles of volume above 100 um [PROPOSED coarsepeak60_v1]; QC thresholds [PROPOSED] in QC block; no flat-field (no blank frame in POC-0); photo method ranks settings repeatably, it does not reproduce laser-diffraction Dv50.
