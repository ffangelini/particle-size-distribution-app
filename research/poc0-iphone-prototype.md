# POC-0 — Blood prototype from iPhone fixture (issue #7, worker W15)

Branch: `poc-from-iphone` · Package: `psd/` (Blood 0.0.26 pinned, deps `image`+`csv`+`sql`+`sql.sqlite`)
Verdict: **end-to-end pipeline runs in pure Blood** (decode → luma → self flat-field → Otsu →
crosshair removal → connected components → stats+KDE params → SQLite one-tx → overlay/SVG/datasheet).
All committed numbers were produced by the Blood binary. Python was used only for HEIC→PNG fixture
conversion, the crosshair-span pre-measure, and independent spot-checks.

## How to verify (exact commands)

```sh
B=/tmp/opencode/blood-home/toolchains/v0.0.26/blood
# fixture (once; stays at this absolute path, NOT committed):
mkdir -p /tmp/opencode/poc0-fixture
python3 -c "import pillow_heif; pillow_heif.register_heif_opener(); from PIL import Image; Image.open('/home/fed/particle-size-distribution-app/IMG_0008.HEIC').save('/tmp/opencode/poc0-fixture/fixture.png')"
cd psd
$B test
$B build --dev --opt 0 -o /tmp/opencode/psd-poc0
/tmp/opencode/psd-poc0 template --out /tmp/opencode/poc0-template-check
/tmp/opencode/psd-poc0 analyze /tmp/opencode/poc0-fixture/fixture.png \
  --grinder "unknown-iPhone-fixture" --setting "unknown" --coffee "unknown 0.1g-pinch" \
  --processing "unknown" --room-temp --um-per-px 46.70 --background-box 201 \
  --db psd.db --out ../research/poc0-outputs
sqlite3 psd.db "select id,n_particles,engine,toolchain_version from runs; select count(*) from particles; select run_id,dn50_um,dv50_um from run_stats; pragma integrity_check;"
/tmp/opencode/psd-poc0 show 1 --db psd.db
```

## Commands implemented

- `psd template [--out DIR]` — blank + calib 3840×2400 PNGs in Blood `image` API, constants from
  `research/first-image-kit/make_template.py` (11.1628 px/mm, border/L-marks/40 mm crosshair/50 mm bar).
  Verified by pixel scan: bar span 558 px, crosshair span 447 px. Numeric tick labels omitted (S2).
- `psd analyze <png> --grinder X --setting Y --coffee Z --processing P --room-temp|--frozen
  --um-per-px <v> [--db psd.db] [--out DIR] [--min-area 30] [--background-box 201]`
  Steps: PNG decode (Caps 67,108,864) → luma → optional self flat-field (see Deviation) → Otsu →
  crosshair centre-lines by dark-projection peak in central 30–70% band, arm spans with ≤12 px gaps,
  flood-remove centre component + ±11 px band exclusion → 4-neighbour connected components →
  speck (`area<min_area`) + sliver-shape (equiv>3·min(bbox) or fill<0.30 & aspect>3.5) + border
  exclusion → equiv diameters → stats → **one `sql.tx_write`** (runs+particles+run_stats,
  `pragma_exec synchronous=FULL`, engine/toolchain stamped) → overlay.jpg (1600 px, outlines by size
  class, excluded ink grey), chart.svg (cumulative-by-volume + KDE panel, hand-written `<text>`),
  datasheet.md (v2 §7.4 layout, APPROXIMATE-SCALE banner), stats.json, particles.csv.
- `psd show <run-id> [--db psd.db]` — prints stored headline table from the DB.

Stats: Dn10/50/90, Ds50, Dv10/50/90 (log-linear in ln d, clamped), D[3,2], D[4,3], span_vol,
fines<100 µm % of detected, oversize>1000 µm %, sweet vol% in [0.80,1.25]×Dv50, W60
`coarsepeak60_v1` (vol renormalised >100 µm, Q80−Q20), mode (fullest √2 vol bin >100 µm),
Gaussian KDE on ln d (volume-weighted, silverman_nrd0, floor 0.25·ln√2; display panel only).
QC probes printed PASS/WARN with [PROPOSED] thresholds: N≥100, coverage∈[0.1,40]%, clump-suspect
(area in components >3000 px) ≤20%, kde_low_neff (n_eff<100), cutoff≤100 µm observable.

## Fixture result (APPROXIMATE-PERSPECTIVE — do not quote without the label)

Fixture HEIC sha256 verified = `8fedbb09…5745` (matches brief). Scale pre-measure (python,
allowed): at luma<50, centre-line runs H=814 px (x 1693–2506 @y1571), V=899 px (y 1059–1957 @x2008),
avg 856.5 px for 40 mm → **46.70 µm/px**. Blood detected crosshair centre (2008,1573), Otsu-mask spans
850/938 px, cleared 33,689 px (centre component incl. ink-merged grounds).

| Metric (µm unless stated) | Value |
|---|---|
| N accepted (≥30 px, ≥288.62 µm cutoff) | 332 (edge 0, speck comps 911, sliver 0) |
| Dn10 / Dn50 / Dn90 | 316.2 / 534.8 / 1346.8 |
| Ds50 | 1310.3 |
| Dv10 / **Dv50** / Dv90 | 912.8 / **1613.6** / 2578.8 |
| D[3,2] / D[4,3] | 1388.8 / 1691.6 |
| Span (vol) | 1.03 |
| Fines <100 µm (vol % of detected) | 0.00 % (n<100=0) — **unobservable: cutoff 288.6 µm > 100 µm** |
| Oversize >1000 µm | 87.11 % (n>1000=85) |
| Sweet spot [0.80,1.25]×Dv50 | 44.58 % ([1290.9, 2017.0] µm) |
| W60 coarsepeak60_v1 | 1066.3 µm (n_coarse=332) |
| Mode (vol, √2 bins >100 µm) | 1902.7 µm |
| Coverage / clump-suspect | 0.76 % / 3.36 % |
| KDE | h=0.157 ln-units, n_eff=50.3 → QC WARN kde_low_neff |

Independent python recompute from Blood's `particles.csv`: Dn50/Dv10/Dv50/Dv90/D[3,2]/D[4,3]
match to 0.01 µm; KDE h≈0.158, n_eff≈50.3 (spot-check only). Analyze wall time 1.9 s (dev build).

## Deviation from brief pipeline (evidence-driven)

Brief pipeline is decode→luma→Otsu. Run literally (`--background-box 0`), global Otsu (153) on the
vignetted iPhone frame segments the vignette ring + screen moiré as particles: N=2750, speck comps
121,883, and 44% of coloured boundary pixels in the overlay sat in the outer ring zone (python
spot-check of overlay.jpg). Plan M3 already mandates flat-field division; POC-0 has no blank frame,
so `--background-box 201` (default 0=off) divides by a 201×201 box-blurred self-background (summed-area
table) before Otsu. Result above: ring gone in overlay, speck comps 911. Datasheet/stats.json record
`background_box_px`. This is a POC substitute, to be replaced by a real blank frame for X-T30 work.

## Spikes

- **S0 Clang — PASS with recorded choice.** Clang 23.1.5 (only clang on host; no `BLOOD_CC` alternative
  installed). Default and `--release` builds print *"Clang 23.1.5 has a known loop-vectorization
  miscompile at -O2/-O3"*; `--dev --opt 0` does not. W3 spike outputs identical across all three builds
  (test.png dark=4054, out.png sha256 `5718231b…2214d`; big.jpg dark=11,827,193, sha256 `fc952ca8…619`).
  Fixture cross-check: dev vs release `stats.json` identical (excl. db_insert_ms) and `particles.csv`
  byte-identical. **Primary numbers from `--dev --opt 0`** regardless; do not trust -O2/-O3 here until
  Clang ≥23.1.8.
- **S1 DB bulk — PASS at POC scale.** 332 particles + run + stats in one `tx_write`, db_insert_ms=3
  (dev) / 0 (release); `synchronous=FULL` pragma accepted; system `sqlite3` reads rows, particle
  count 332 = stats N, `integrity_check` ok. Not tested at the plan's synthetic 15k (POC N is 332).
- **S2 Chart text — NO primitive found; SVG fallback used.** Searched `pkg/image` (v0.0.26) for
  text/font/draw APIs: none (only a GIF "Plain Text Extension" test string). Hand-written SVG with
  `<text>` generated by Blood itself; rendered preview eyeballed legible. Same reason template tick
  numerals are omitted.
- **S3 Prompts/subprocess — DEFERRED.** Not implemented/tested: `analyze` requires explicit flags
  (missing → error) instead of stdin prompts; `std.sys.Process.run` argv form untouched. Reason:
  POC contract is explicit-flag CLI; prompts belong to M2 (`psd add`).

## Tests

`blood test`: 3 passed — anchor (1000×100 µm + 1×1000 µm → Dn50=100, D[3,2]=182, D[4,3]=550, tested
on the stats function directly), Otsu split, equiv-diameter of 30 px. `blood check` ok.
`blood lint`: advice/warnings only (large Copy struct, swappable str params, test-only `near` export).

## Known defects / limits

1. Scale is approximate-perspective at 46.70 µm/px; px/mm varies across frame, uncorrected.
2. Cutoff 288.6 µm > 100 µm: fines are unobserved, oversize/main-peak dominate; Dv50≈1614 µm describes
   only detected ≥288.6 µm grounds from this single pinch photo. N=332, volume n_eff=50 → wide stats.
3. Crosshair exclusion deletes particles touching ink (33,689 px cleared incl. merged centre grounds).
4. Self flat-field may shrink/erase light-brown particles in the dense centre cluster vs a real blank.
5. Touching particles are not split (M5); clump-suspect proxy only. Sliver filter may reject real shards
   (0 rejected in final run, so no effect on committed numbers).
6. Mode is first-max √2 bin (1902.7 µm) — bin-sensitive on N=332.
7. EXIF orientation not applied (Blood image deliberately doesn't); fixture PNG conversion is upright.
   JPEG ingest untested (fixture is PNG; Blood has no HEIC decoder — X-T30 JPEG is the real input).

## Next steps (X-T30 session)

Real 1:2 ruler calibration replacing 46.70; blank-frame flat-field replacing self-estimate;
T2/T4 template gates; JPEG ingest + EXIF orientation (S4); `psd add` prompts (S3/M2);
watershed split bake-off (M5); re-spread validation set at M7 thresholds.
