# W7 — CV pipeline: load photo → datasheet (ambitious, Blood-honest)

Worker W7 (CV pipeline) for https://github.com/ffangelini/particle-size-distribution-app/issues/2
Inputs read first: `main:research/particle-size-distribution-app.md` §6 (pipeline)
+ §8 (Blood feasibility), annex `w2-imaging-protocol.md`, annex
`w3-blood-language.md`, plan `docs/plans/ux-pipeline-v2.md`. Date: 2026-12-29.

**Blood ground truth (W3 §2, respected throughout — nothing invented):**
EXISTS (spike-run ✅): pure-Blood JPEG/PNG decode+encode, resize/crop, flat
`Vec<u8>` rasters, `f32/f64` math, tasks, CSV-adjacent, JSON, atomic writes,
subprocess `std.sys.Process`, scaled JPEG decode (1/2/4/8). PARTIAL:
grayscale/luminance via `pkg/color`; blur/convolution to write. MISSING —
write it: Otsu/adaptive threshold, morphology, connected components,
distance transform, watershed (hardest, ~300–600 lines est.), EXIF
orientation ("deliberately not applied"), charts (draw own into RGBA→PNG).
FFI mechanism EXISTS (`extern service`, C shim pattern proven on zlib) but
an OpenCV binding is **unverified** (C++→C shim nobody has built).
Subprocess mechanism EXISTS; a Python segmentation step is **unverified**
(no spike in W3). Native `pkg/ui` GUI on Linux: not run, wgpu-native absent —
CLI-first. **No ML/neural-net runtime appears anywhere in the W3 audit** —
so in this design Blood never runs a neural net; ML, if used at all, is a
Python subprocess Blood spawns (§3). Pixel-cap footgun: default 32 MP cap;
pass `Caps { max_pixels: 67_108_864 }` (W3 §2).

**Camera change vs synthesis (issue #2):** X-T6 (W2/synthesis) → **X-T30**.
Fujifilm official spec (fetched this session): 26.1 MP effective,
23.5×15.6 mm sensor, large 3:2 = 6240×4160 = 25,958,400 px
(https://fujifilm-dsc.com/en/manual/x-t30/technical_notes/spec/index.html).
Derived pitch ≈ 23500/6240 = **3.77 µm/px at 1:1** (vertical 3.75; rounding,
as W2) → `µm/px = 3.77/m`; ≥10 px-across reliable cutoff ≈ **38 µm at 1:1,
75 µm at 1:2** (good ≥20 px: 75 / 150 µm). W6 owns capture verification;
these are W7 derivations from the fetched spec, to be confirmed there.
Speed/memory figures below use ~26 MP as briefed.

Tag key per stage: `[pure-EXISTS]` shipped in Blood · `[write-pure]` we
write it in pure Blood · `[write-pure-hard]` the risky module ·
`[FFI-spike]` C-shim route, unverified · `[subprocess]` Blood spawns an
external program (mechanism exists, step unverified).

---

## 1. Pipeline stages

Input is one folder-load event: 1+ X-T30 JPEGs (+ optional session
empty-tray/flat frame + calibration value). Output per run: a datasheet
(Markdown/text + PNG charts/overlay + per-particle CSV) with QC flags (§4)
printed on it. Two resolutions are used deliberately (§5): **downscaled
(≤1/4) for QC/preview/sensitivity, full-res for measurement.**

### S1. Ingest + pre-QC
- **In→Out:** JPEG bytes → decoded image(s) + probe record (fmt, w/h, px
  count) + pre-QC verdicts.
- **Algorithm:** `image.inspect` first (reject >cap / wrong format before
  decoding); scaled decode (1/4 or 1/2) for QC; own minimal JPEG APP1/EXIF
  orientation parser (~100 lines est., W3 §4) applied before anything
  geometric, else mandate+verify upright shots and flag `orientation-fixed`.
  Full-res decode only after pre-QC passes (saves the big allocation on
  junk frames).
- **Blood:** `[pure-EXISTS]` decode/inspect/scaled-decode/encode;
  `[write-pure]` EXIF parser. Raised `Caps` mandatory.
- **Failure mode:** EXIF edge cases (Fujifilm flavour unverified in W3 —
  test on real X-T30 files); orientation wrong ⇒ calibration/template
  marks land rotated; 26 MP RGBA ≈ 104 MB transient — decode-convert-drop.

### S2. Flat-field correction + calibration
- **In→Out:** gray sample + gray empty-tray frame (same session/scale/
  lighting) → corrected gray; calibration span → µm/px (+ zone check).
- **Algorithm:** `corrected = sample / (flat / mean(flat))`, flat strongly
  smoothed first (large box/Gaussian, e.g. downsample×16→upsample) so tray
  dust in the flat doesn't print holes into every sample; no dark frame at
  JPEG brightfield (NEUBIAS recipe subtracts dark then divides —
  https://neubias.github.io/training-resources/flatfield_correction).
  Fallback if no flat frame: retrospective background (very large median/
  box blur of the sample itself) — marked `[unverified]` for grounds,
  biased where particles are dense. Calibration: `µm/px = known_µm /
  span_px`, span ≥1000 px, per session+scale (W2 §5); centre-vs-corner
  check, >~1–2% deviation ⇒ restrict to inner ~70% crop and say so.
- **Blood:** `[write-pure]` (division pass + smoothing; a 256×256 LUT
  `corrected = lut[sample][flat]` or float pass — either is trivial pure
  Blood; no FFI needed).
- **Failure mode:** flat taken under different light/exposure than sample
  ⇒ correction *adds* a gradient; laptop-screen backlight (issue #2) is
  exactly the non-uniform source this fixes — and the source of the
  vignetting flag (§4). Wrong-scale calibration is silent ⇒ §4
  plausibility BLOCK.

### S3. Grayscale + denoise
- **In→Out:** RGB(A) → `Gray{Vec<u8>}`; light denoise.
- **Algorithm:** fixed luminance weights (0.299/0.587/0.114, ImageJ
  convention) everywhere (pick one; `pkg/color` relative luminance exists
  but consistency with the threshold story matters more than the choice);
  separable Gaussian/box blur σ≈0.8–1.5 px **[PROPOSED]** — enough to tame
  JPEG/demosaic noise, far below the 10 px cutoff so fines aren't eroded.
  Optional 3×3 median only if specular speckle proves a problem (costlier).
- **Blood:** `[pure-EXISTS]` luminance primitives in `pkg/color`;
  `[write-pure]` separable blur over flat `Vec<u8>`.
- **Failure mode:** over-blur shrinks/thins sub-20 px particles (area bias,
  worst exactly at the fines end); blond roasts on white have least luma
  contrast — saturation fallback is `[unverified]` (W2 §6).

### S4. Threshold
- **In→Out:** corrected gray → binary `Mask` (fg=grounds).
- **Algorithm:** Otsu global histogram threshold as default, computed on
  the flat-corrected image, then **held fixed per session** (recompute per
  frame only as a diagnostic; drift = lighting drift). Fallback when the
  vignetting flag trips and no flat exists: local/adaptive threshold via
  integral image (window ≳50–100 px **[PROPOSED]**, offset tuned on
  overlay). Sensitivity pass (S9/QC): re-run at threshold ±3–5 levels on
  the downscaled copy; if D50 moves beyond reporting precision, the
  segmentation — not the grind — is the story (W2 §6.7).
- **Blood:** `[write-pure]` (~40 lines Otsu per W3 §2; integral image
  likewise). No library threshold exists — do not invent one.
- **Failure mode:** Otsu with uneven light = position-dependent bias
  (fix light/flat first); histogram skew at high coverage; oily-roast
  specular holes punching through particles (→ S5 hole-fill).

### S5. Clean specks (morphology + area/hole rules)
- **In→Out:** `Mask` → cleaned `Mask` (specks gone, holes filled).
- **Algorithm:** 3×3 close (plug 1 px JPEG gaps/holes) then hole-fill
  (flood background from border; interior bg regions smaller than
  `A_hole_max` **[PROPOSED: <25% of A_min-equivalent? set from overlay QA]** reclassified fg);
  *prefer area-opening after labelling (S6) over morphological opening* —
  opening erodes every real particle, area-opening deletes only specks.
- **Blood:** `[write-pure]` tiny 3×3 separable passes + flood fill.
- **Failure mode:** close merges particles 1–2 px apart (manufactures the
  touching problem §2 must then solve); hole-fill swallows the genuine
  gap inside a ring-shaped clump. Keep kernels ≤3×3 (W3 §2).

### S6. Label (connected components)
- **In→Out:** `Mask` → `Labels{Vec<u32>}` + per-component stats skeleton
  (area, bbox, border-touch flag).
- **Algorithm:** two-pass union-find, 8-connectivity fg / 4-connectivity
  bg (topological complement pairing); border-touching components recorded
  now, excluded from stats at S8 but reported. Specks < `A_min`
  (π·5²≈79 px², the 10-px-across rule) deleted here and counted as
  "sub-cutoff specks" for the lint flag (§4).
- **Blood:** `[write-pure]` (~150–250 lines est., W3 §2). `Labels` at
  26 MP = ~104 MB — the largest single buffer; crop-DT/watershed (S7) must
  work on component crops, not full-frame copies.
- **Failure mode:** diagonal-only contact (1 px corner touch) merges two
  particles under 8-connectivity — that's honest (they *are* touching in
  projection) but S7 must expect many small necks.

### S7. Split touching particles — see §2 (deep-dive)
- **In→Out:** `Labels` → refined `Labels` (suspect multi-particle blobs
  split; provably-single components untouched).
- **Algorithm (default):** distance-transform + h-minima marker watershed
  **applied only to suspect blobs, on their crops**. Concave-point
  splitting as second opinion on elongated blobs (§2).
- **Blood:** `[write-pure-hard]` DT (two-pass chamfer) + priority-flood
  watershed; `[FFI-spike]` OpenCV-via-C-shim fallback; `[subprocess]`
  skimage watershed fallback. This is the module W3 rates L/High.
- **Failure mode:** over-splitting elongated single shards; under-splitting
  stacked/occluding clumps. Both directions are real for angular coffee;
  §2 is honest about the ceiling.

### S8. Measure
- **In→Out:** `Labels` → per-particle records.
- **Algorithm:** one pass accumulating area, centroid (Σx,Σy), bbox,
  perimeter (boundary-edge count, Crofton-style approx); headline
  **area-equivalent diameter** `d_eq=√(4A/π)·µm/px`; **Feret max/min**
  from a monotone-chain convex hull of the component's boundary points
  (v2 in synthesis §6.7 — included here because the brief asks for it;
  hull is ~80 lines est. per W3 §4 and is pure Blood). Report Feret as
  shape/length diagnostic beside d_eq, never silently as "the diameter".
  Edge-touching excluded from stats, counted in footer. Cutoff applied in
  px here and printed in µm (38 µm @1:1 X-T30 derived, §head).
- **Blood:** `[write-pure]` (accumulation + hull). No sub-pixel edge
  model in v1 (Gagné coded one, deliberately not enabled pending tests).
- **Failure mode:** Feret on a noisy boundary is outlier-driven (one stray
  px = longer Feret); perimeter of a binary mask overestimates smooth
  shapes — diagnostics only, never headline.

### S9. Stats (+ KDE display curve)
- **In→Out:** diameters → Dn10/50/90 (native), Dv10/50/90, D[3,2], D[4,3],
  span, fines/boulders % — definitions per synthesis §7/W4 (not re-litigated
  here). KDE: Gaussian kernel on **ln d**, Silverman bandwidth
  `h=0.9·min(sd, IQR/1.34)·n^(−1/5)` evaluated on a log grid; KDE is a
  *display smoothing only* — quantiles always from the empirical
  distribution **[PROPOSED rule; W8 owns KDE spec]**.
- **Blood:** `[pure-EXISTS]` `sort_f64`, `f32/f64` math incl. exp/ln
  (W3 §1); `[write-pure]` quantile/weighting code (~100 lines, W3 §2).
  KDE cost O(N·grid) with N≲10⁵, grid≈256 — negligible.
- **Failure mode:** Silverman assumes ~Gaussian data; coffee is bimodal,
  so one global h over-smooths the fines/main valley — print h on the
  chart, and never read modes off the KDE without binning stated.

### S10. Datasheet / render
- **In→Out:** stats + flags + overlay → one datasheet per run.
- **Algorithm:** outline overlay PNG (counted/merged/split colour-coded,
  downscaled default, full-res optional) — mandatory QA, not decoration;
  cumulative-by-volume + log-bin histogram PNGs drawn by our own
  rect/line code into an RGBA buffer (no chart library exists in Blood);
  Markdown report via templated text + `Fs.write_atomic`; per-particle
  CSV via `pkg/csv`. Datasheet header carries the §4 flag verdict and the
  synthesis §7.5 mandatory footer (N, cutoff µm+px, µm/px+how calibrated,
  diameter definition, weighting, scale/crop).
- **Blood:** `[pure-EXISTS]` PNG encode/CSV/JSON/atomic write;
  `[write-pure]` drawing + template. No GUI (`pkg/ui` not in MVP, W3 §4).
- **Failure mode:** a datasheet without flags/footer is a bare "D50" —
  the exact trap synthesis §7.1 warns about. BLOCK flags (§4) suppress
  headline µm numbers on the sheet (preview overlay still issued).

---

## 2. Touching-particle separation — deep-dive

### 2.1 Physical prep first (the app cannot do this step)
Commercial DIA tools expend real effort here: DiFluid Omni's base
**vibrates to disperse** the sample and photographs repeatedly
(https://digitizefluid.com/products/omni, via synthesis §3). The home
analogue the user performs, per W2 §4 / synthesis §5.4:

1. Dose small (≤~10–20% coverage heuristic), metal tray (static).
2. **Tap/roll/vibrate ~5 s:** tap tray edge gently, roll in small circles
   so shards settle flat and roll apart; tray on a vibrating surface
   (e.g. beside/on a running appliance) is the closest DIY Omni analogue
   **[PROPOSED home trick — unverified for grounds; validate by overlay]**.
3. Tease survivors apart with chopstick/toothpick; settle; shoot.

The app **cannot** vibrate the tray and cannot see stacked particles — a
still silhouette of two overlapping shards is information-theoretically
one blob. Software splitting is cleanup, never a substitute (W2 §1, §6).

### 2.2 Method A (default): distance-transform + h-minima marker watershed
Recipe (ImageJ Distance Transform Watershed / OpenCV coins tutorial):
binary blob → chamfer/euclidean distance transform (DT) → markers =
regional maxima of DT after **h-minima suppression** (minima shallower
than `h` px merged) → priority-flood watershed on `−DT` confined to the
blob mask; the cut lands at the neck equidistant from both centres.
Sources: https://imagej.net/plugins/distance-transform-watershed (DT +
"dynamic"/extended-minima control: higher dynamic ⇒ more merges, lower ⇒
more splits), https://docs.opencv.org/4.13.0/d3/db4/tutorial_py_watershed.html
(Otsu→open/close→DT markers→watershed), scikit-image watershed API
https://scikit-image.org/docs/stable/api/skimage.segmentation.html
(search-snippet level for details).
- `h` **[PROPOSED]:** `h = max(2 px, 0.1–0.2 × blob DT peak)` — must be
  set from validation spreads, not theory; print it on the datasheet.
- **Wins when:** particles are roundish/compact and touch at a neck
  narrower than either body (two discs, bead-like fragments, fines stuck
  on a boulder edge). The classic, well-understood case.
- **In Blood:** `[write-pure-hard]` — chamfer DT is easy (two-pass);
  priority-flood watershed is the bug-prone part (W3: hardest module).
  Restrict to suspect-blob crops (speed + limits blast radius). Suspect =
  area > cutoff AND (DT has ≥2 h-minima **or** solidity <0.9 **[PROPOSED]**).

### 2.3 Method B (second opinion): concave-point splitting
Recipe: extract blob contour → smooth/polygon-approximate → find concave
vertices (interior angle ≳270°-ish, depth-ranked) → pair concavities
across the blob (shortest interior path / ellipse-fit scoring in the cell
literature) → cut along the pair line. Sources: Bai et al. concave-point
+ ellipse fitting for touching cells
(https://www.sciencedirect.com/science/article/abs/pii/S0031320309001435,
abstract via search), MDPI region-based concave-point matching
(https://www.mdpi.com/2076-3417/15/17/9712, search-snippet).
- **Wins when:** two **elongated** shards touch side-by-side and DT has
  one ridge (no two peaks) but the outline has two deep opposing
  concavities — watershed sees one object, concavity sees the join.
- **Loses when:** single shards are themselves concave/angular — coffee
  shards routinely are — so concavity false-fires on singles. Ellipse
  fitting, standard for cells, is wrong-shaped for shards.
- **In Blood:** `[write-pure]` contour tracing + polygon approx + cut —
  more code than DT/watershed and less robust here. **Recommendation:
  implement A first; B only as a flagged "maybe-split" annotation until
  validation on real spreads shows it earns its keep.**

### 2.4 How the app estimates residual clump %
After S6, before/after S7, per run:
- `clump_area_% = fg area in suspect blobs (≥2 DT markers at h, or
  solidity<0.85 **[PROPOSED]**) / total fg area` — primary estimator.
- `clump_count_%` = suspect blobs / all blobs ≥cutoff (secondary).
- After splitting: `residual_%` = area in blobs that stayed multi-marker
  unsplit (no valid neck found) / total fg area.
These are printed on the datasheet and drive the §4 clump flag. They are
**estimates with known biases**: stacked-on-top particles (no neck, no
concavity) are invisible to all three ⇒ true clump % ≥ estimate;
elongated singles inflate it. Cross-check is the S10 overlay, mandatory.

### 2.5 Honest accuracy limits
- **No sourced % accuracy exists for coffee shards** — any number here
  would be invented. `[unverified]` until measured. Validation required
  (synthesis §9): synthetic overlapping-disc images (exact ground truth),
  bead spreads (known single-particle sizes; touching fraction induced
  deliberately), sieve fractions, and hand-counted subsamples.
- Expected behaviour from the literature + W2: watershed **over-splits**
  long thin single shards (multiple DT ridges), **under-splits** clumps
  of ≥3 and any face-to-face stack. d³ volume weighting amplifies every
  error: one unsplit pair reads as one fake boulder outweighing ~2× its
  true volume share (synthesis §7.3).
- Policy (carried from synthesis §6.5): spread better → split as cleanup
  → quantify → re-shoot if clump flag BLOCKs. Ship A in v2 behind its
  spike gate; MVP ships clumps flagged, not split (W3 §4 ladder).

---

## 3. ML option — assessed honestly

**Blood runs no neural net.** W3's repo audit lists no ML/NN runtime;
the only honest ML route is Blood spawning Python via
`std.sys.Process` (`[subprocess]`, mechanism EXISTS, pipeline unverified)
which returns a label map Blood then measures with S8. Candidates:

| | Cellpose | StarDist | U-Net-class (custom) |
|---|---|---|---|
| What it is | Generalist cell segmentation; predicts flows→masks, separates touching cells by learned dynamics (Stringer et al., *Nat Methods* 2021, https://nature.com/articles/s41592-020-01018-x) | Predicts star-convex polygons (distance-to-boundary along rays + objectness, NMS) via TensorFlow (https://github.com/stardist/stardist, fetched) | Semantic mask net; needs boundary/watershed head for instances |
| Install | `pip install cellpose` (docs: https://cellpose.readthedocs.io/en/latest/models.html); PyTorch stack underneath | `pip install stardist` **after installing TensorFlow 1/2 + matching CUDA/cuDNN for GPU** (repo README, fetched) | Full training stack + own labelled dataset |
| Pretrained fit to coffee | Models fetched list SAM/DINO backbones trained at diameters **7.5–120 px, mean 30 px** — coffee at full-res spans 10–650 px across; must tile/downscale to ~30 px mean, throwing away fines boundary precision. Domain (fluorescence cells) ≠ brown shards on white tray | Pretrained = fluorescent nuclei/DSB models; star-convex assumption **wrong-shaped for concave shards** (polygon cuts concavities, biases area low) | None — training on hand-labelled coffee spreads required |
| Expected gain vs classical | Real for touching *roundish* cells in benchmarks; for coffee: `[unverified]` — plausible help on clumps, plausible harm (hallucinated splits) on singles. Must A/B on our validation set before trusting | Same `[unverified]`; star-convex mismatch is a structural concern, not a tuning one | Only route to a coffee-specific model; cost is labelling hundreds of particles/frames `[unverified]` effort |

- **Install weight / speed `[estimate, unverified]`:** PyTorch- or
  TensorFlow-class installs are multi-GB with CUDA; CPU-only inference on
  tiled 26 MP frames is minutes-scale, GPU tens-of-seconds. Classical
  pure-Blood full pipeline is seconds (§5). ML is 1–2 orders slower and
  the heaviest thing in the project to install/support on a home laptop.
- **When to invoke (proposed policy):** never by default. Invoke
  automatically **only** if (a) a coffee-validated model exists (A/B gate
  passed on beads+sieve+hand counts), (b) the run's clump flag is WARN+
  (§4), and (c) the user opted in per study — then run **both**
  classical and ML on the same frame, print ΔDv50/Δclump% on the
  datasheet, and use the frozen policy choice. Never silently swap
  segmenters mid-comparison-series (that manufactures setting differences).
  If Python/model absent or crashes ⇒ classical result + `ml-unavailable`
  note. Fallback ladder order follows W3 §4: pure → FFI → subprocess.
- **FFI alternative:** OpenCV watershed via own C shim `[FFI-spike]` is
  cheaper than ML and deterministic; price it before reaching for ML.

---

## 4. QC / agent flags

Verdict semantics: **BLOCK** = no headline µm datasheet numbers (overlay
preview issued, sheet stamped BLOCKED with reasons); **WARN** = datasheet
issued with flags in the header. All thresholds **[PROPOSED]** — ours,
to be tuned against validation spreads; none is a cited standard.

| Flag | Metric (how computed) | Threshold [PROPOSED] | Verdict | User action |
|---|---|---|---|---|
| `blurry` | Variance of Laplacian on 1/4-scale gray, centre crop (low = blurry; canonical formula `var(Laplacian(gray))`, e.g. https://pypi.org/project/qualityvision/0.1.1 search-snippet; thresholds are image-dependent, https://voxel51.com/glossary/image-blurriness) | <50% of session reference median ⇒ WARN; <25% ⇒ BLOCK. Absolute cutoffs do **not** transfer between rigs (search sources show 25–10000 ranges for different images) — rig-calibrated ratio only | WARN/BLOCK | "Retake: refocus on tray plane, f/8, timer release" |
| `overexposed` | % px ≥250 in gray (clipped) | >0.5% WARN; >2% BLOCK | WARN/BLOCK | "Retake: lower exposure / kill backlight glare" |
| `underexposed` | Background (flat-corrected) median gray; Otsu separability η (between/total variance) | bg median <150 WARN, <100 BLOCK; η<0.6 WARN | WARN/BLOCK | "Retake: raise exposure/light; check blond-roast contrast" |
| `too-crowded` | Coverage = fg px / analysed px (inner crop) | >20% WARN, >35% BLOCK (W2 heuristic ≤10–20%) | WARN/BLOCK | "**Re-spread with less** (smaller dose); tap/roll 5 s" |
| `clumps` | `clump_area_%` (§2.4), residual after split | >10% WARN, >25% BLOCK (W2: >~10% multi-particle area ⇒ re-shoot) | WARN/BLOCK | "**Re-spread**; tease clumps apart; consider ML/second-opinion run (§3)" |
| `too-few-particles` | N ≥cutoff counted over the run (all frames) | <1000 WARN; <300 BLOCK (heuristic floors, W2 §4.6; ≥1000 target) | WARN/BLOCK | "Add frames / use wider scale; don't quote Dv90" |
| `calibration-missing` | µm/px present for this session+scale? | absent ⇒ BLOCK (px-only preview allowed, stamped UNCALIBRATED) | BLOCK | "Photograph ruler/micrometer at this scale and set µm/px" |
| `calibration-implausible` | µm/px vs session history at same scale label; span length | deviation >10% from stored same-scale value, or span <1000 px ⇒ BLOCK; absolute sanity band 0.5–50 µm/px [PROPOSED] | BLOCK | "Camera moved / wrong scale label — recalibrate per scale" |
| `vignetting` | Empty-tray (or bg) 3×3 grid medians: corner/centre ratio; post-correction residual range | ratio <0.85 WARN, <0.70 BLOCK without correction; residual >±10% after correction ⇒ WARN | WARN/BLOCK | "Fix light/backlight evenness; shoot fresh flat frame; inner-crop applied" |
| `lint-specks` | Sub-cutoff speck area / fg area; speck count / counted N (pre-cutoff, S6) | speck area >2% of fg or speck count >10% of N ⇒ WARN | WARN | "Brush tray, remove chaff/lint; specks below cutoff were excluded — accept with warning if overlay clean" |
| `threshold-unstable` | ΔDv50 between threshold and ±4-level rerun (downscaled) | >5% ⇒ WARN; >10% ⇒ BLOCK [PROPOSED] | WARN/BLOCK | "Segmentation-limited: fix light/contrast, retake; treat D50 as indicative" |
| `edge-heavy` | Border-touching fg area / total fg area | >15% WARN [PROPOSED] | WARN | "Shift tray / widen frame; edge particles excluded, N is biased" |

Every flag also fires *per frame* internally; the datasheet shows the
worst verdict + the metric values (an agent-style summary line, e.g.
`QC: WARN clumps=14% crowded=18% blur=0.71×ref — datasheet valid, re-spread advised`).

---

## 5. Speed budget (~26 MP X-T30 JPEG, laptop)

**All figures are `[ESTIMATE — order of magnitude]`, not measurements.**
Anchor: W3 spike decoded+thresholded+encoded a 24 MP JPEG in 0.20 s wall
(synthetic image, Clang-miscompile caveat — treat cautiously). Real
per-stage passes over 25.96 M px in pure Blood, single-threaded unless
tasks (`par_map` exists, W3) parallelise rows:

| Stage | Full-res [ESTIMATE] | Notes / knob |
|---|---|---|
| S1 scaled decode 1/4 (QC) | 0.1–0.3 s | QC/preview path; never blocks on full decode |
| S1 full decode | 0.3–1 s | anchor: W3 spike total 0.20 s on synthetic |
| S2 flat-field divide + smooth | 0.2–0.8 s | LUT or float pass; flat downsampled×16 first |
| S3 gray + separable blur | 0.3–1 s | σ small; 2 passes over 26 MB |
| S4 Otsu (histogram) | 0.05–0.2 s | histogram pass dominates; argmax trivial |
| S5 close + hole-fill | 0.3–1.5 s | flood fill is the unpredictable one |
| S6 union-find labelling | 0.5–2 s | labels buffer ~104 MB; reuse/drop promptly |
| S7 DT+watershed (suspect crops only) | <0.1 s typical, ≤1 s clump-heavy | **crops, not full frame** — the key knob |
| S8 measure + hull Feret | 0.2–1 s | one labels pass; hull over boundary pts only |
| S9 stats + KDE | <0.05 s | N≲10⁵ vs image 26 Mpx |
| S10 overlay PNG (downscaled) | 0.1–0.5 s | full-res PNG encode 1–3 s ⇒ optional |

**Classical total [ESTIMATE]: ~3–10 s per full-res frame; a 5-frame run
~15–50 s** — comfortably interactive, no FFI needed for speed. Memory
peak at 26 MP: RGBA ~104 MB + Gray 26 + Mask 26 + Labels ~104 ≈ 260 MB
if stages overlap; decode-convert-drop keeps it near that (synthesis §8.2
arithmetic at 39.8 MP scaled down).
**Knobs:** (1) QC/preview/threshold-sensitivity always downscaled;
(2) measurement always full-res (downscaling biases area + cutoff);
(3) split only suspect blobs, on crops; (4) row-parallel tasks for
S3/S6 first passes if profiling demands; (5) ML subprocess = minutes CPU
`[unverified]` — opt-in only (§3).

---

## 6. Recommended default pipeline + upgrade path

**Default (ambitious-but-shippable, v1→v2):**
Load folder → S1 scaled-decode pre-QC (blur/exposure/coverage on 1/4) →
flat-field (session empty-tray) + calibration gate → gray+light blur →
Otsu fixed-per-session → 3×3 close + hole-fill → union-find labelling +
area cutoff → **DT/h-minima watershed on suspect crops only** →
measure d_eq headline + Feret diagnostic, edge-excluded → stats + KDE
display curve → datasheet with overlay, flags (§4), footer. Physical
tap/roll/vibrate-5 s instruction shown whenever `too-crowded`/`clumps`
WARN+. Validation gates (synthesis §9) before trusting rankings: beads,
sieve fractions, 3+3 repeatability, synthetic touching-disc ground truth
to set `h` and the §4 thresholds.

**Upgrade path (each behind its own spike, W3 ladder):**
1. Concave-point second opinion (§2.3) — only if validation shows wins.
2. FFI C-shim OpenCV watershed if pure-Blood watershed is slow/buggy
   `[FFI-spike]`; or subprocess scikit-image watershed `[subprocess]`.
3. ML (Cellpose first — no TensorFlow install; StarDist only with a
   coffee-trained/star-convex-justified model) after a labelled coffee
   dataset exists and A/B validation passes (§3 policy).
4. In-frame scale-bar/template detection for calibration (depends on
   W6 template) — `[unverified]`, manual span remains default.
5. Retrospective flat-field for flat-less sessions — validate against
   measured flats before enabling.

Never on the critical path: native GUI, RAF RAW, tethering (all W3-risky);
Blood ML runtime (does not exist per W3 audit).

## 7. Sources

Fetched in full this session:
- Fujifilm X-T30 official specifications (26.1 MP, 23.5×15.6 mm, 6240×4160) — https://fujifilm-dsc.com/en/manual/x-t30/technical_notes/spec/index.html
- ImageJ Distance Transform Watershed (DT + dynamic/extended minima) — https://imagej.net/plugins/distance-transform-watershed
- ImageJ Watershed Separation tutorial — https://imagej.net/imaging/watershed
- OpenCV watershed tutorial (Otsu→DT markers→watershed, coins) — https://docs.opencv.org/4.13.0/d3/db4/tutorial_py_watershed.html
- NEUBIAS flat-field correction (dark-subtract, divide by normalized flat) — https://neubias.github.io/training-resources/flatfield_correction
- Cellpose models documentation (pip install, SAM/DINO models, 7.5–120 px training diameters) — https://cellpose.readthedocs.io/en/latest/models.html
- StarDist repo/README (star-convex polygons, TensorFlow install prerequisite) — https://github.com/stardist/stardist
- Kernel density estimation (Silverman rule of thumb) — https://en.wikipedia.org/wiki/Kernel_density_estimation

Search-snippet level (details `[unverified]` beyond the snippet):
- scikit-image watershed docs — https://scikit-image.org/docs/stable/api/skimage.segmentation.html
- Cellpose paper, *Nat Methods* 2021 — https://nature.com/articles/s41592-020-01018-x ; pip install — https://pypi.org/project/cellpose/
- StarDist pretrained models/TensorFlow — https://pypi.org/project/stardist/0.9.1
- Laplacian-variance blur (formula; image-dependent thresholds) — https://pypi.org/project/qualityvision/0.1.1 , https://voxel51.com/glossary/image-blurriness , https://github.com/thesimon82/Laplacian-Blur-Detector
- Flat-field overview (NI) — https://www.ni.com/docs/en-US/bundle/ni-vision/page/introduction-to-flat-field-correction.html
- Silverman bandwidth formula — https://stats.stackexchange.com/questions/6670/which-is-the-formula-from-silverman-to-calculate-the-bandwidth-in-a-kernel-density-estimation
- Concave-point splitting — https://www.sciencedirect.com/science/article/abs/pii/S0031320309001435 , https://www.mdpi.com/2076-3417/15/17/9712
- H-minima marker extraction for clustered nuclei — https://pubmed.ncbi.nlm.nih.gov/20656653/

Inherited from `main` synthesis/annexes (not re-fetched): W2 imaging
protocol (coverage/N/cutoff heuristics, flat-frame, overlay QA), W3 Blood
audit (EXISTS/MISSING, spike timings, module estimates), synthesis §6/§7/§9
(pipeline, weighting trap, validation plan), DiFluid Omni dispersive
vibration — https://digitizefluid.com/products/omni .

**Explicitly unverified in W7:** all §4 thresholds and §2 `h` (PROPOSED,
await validation spreads); §5 timings (estimates anchored to W3 spike);
ML accuracy on coffee and exact install sizes; retrospective flat-field
on grounds; concave-point value on shards; X-T30 derived pitch pending
W6 confirmation; Blood subprocess Python step (needs its own spike).
