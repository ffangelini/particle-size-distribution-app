# W9 — Image format + existing-library evaluation (filter/coarse POC)

Worker W9 (image format + existing-library evaluation) for
https://github.com/ffangelini/particle-size-distribution-app/issues/2

Date: 2026-12-29. Inputs read first: `research/w3-blood-language.md` (Blood
audit on `main`), `origin/w6-capture:research/w6-capture-x-t30-backlight.md`
(X-T30 + laptop backlight), `origin/w7-cv:research/w7-cv-pipeline.md`
(classical pipeline + ML assessment), plus `w1-prior-art.md`,
`w4-statistics-coffee.md` and the synthesis `particle-size-distribution-app.md`
on `main` for the laser/sieve ceiling. Web sources are cited as [F#] in §6;
local-file claims cite the file. Anything not sourced is marked `unverified`
or computed (arithmetic shown).

**Changed scope (user, this task):** POC is **filter/coarse grinds only**,
main peak roughly 300–1500 µm. Espresso-fines accuracy (<100 µm) is
secondary. Image format may be a top priority; a ~80% Blood / ~20% other
language split is allowed **only if** an existing library demonstrably
improves accuracy — the “10×” hypothesis is tested in §3, not endorsed.

## Verdict (up front)

1. **Shoot `FINE+RAW` (JPEG Fine + RAF RAW), L 3:2. The POC app consumes
   JPEG Fine; RAF is archived untouched** (checksumed) so the format
   question can be re-opened with data instead of opinion. Converting
   RAF→16-bit TIFF is a bake-off experiment (§1.5), not the default ingest:
   Blood TIFF/PNG decode exists (W3), but X-Trans demosaic + 26 MP TIFF16
   geometry are unspiked on this project.
2. **JPEG Fine is very unlikely to be the Dv50 bottleneck at filter sizes**
   — particles are tens to hundreds of px across, while focus, flat-field/
   lighting, threshold and above all dispersion/clumping move results by
   more (§1.4). Likely move on Dv50: order ≤1–2% between Fine and TIFF16
   for the main peak — **`unverified`, this is the §1.5 test’s job to prove
   or refute.** JPEG *Normal* is not recommended for measurement frames.
3. **“10× accuracy from a library”: No, as a total-accuracy claim (§3).**
   The one place a library-sized gain is plausible is *touching-particle
   splitting vs a no-split baseline* — but that gain belongs to the
   watershed algorithm (W7 Method A), which pure Blood is already planned
   to implement; a library mainly de-risks that implementation. No library
   fixes calibration, prep/occlusion, projection physics, or d³ weighting.
4. **Recommended 80/20 split (single choice, §4): Blood does everything;
   a Python sidecar using scikit-image 0.25.2 does distance-transform +
   marker watershed on suspect-blob crops only**, spawned via the existing
   `std.sys.Process` mechanism (W3), returning 16-bit PNG label crops.
   Fallback is W7’s pure-Blood classical path, stamped on the datasheet.
   Adoption is gated by the §4.3 bake-off, not by faith.

### Correction to the brief’s pixel arithmetic (computed)

Brief says “particles 80–400 px across at 1:2”. From W6’s verified X-T30
numbers (6240×4160 over 23.5 mm ⇒ 3.77 µm/px at 1:1, 7.53 µm/px at 1:2):

```
300 µm  @1:1 = 79.7 px   @1:2 = 39.8 px
1500 µm @1:1 = 398 px    @1:2 = 199 px
```

So 80–400 px is the **1:1** range; at 1:2 the main peak is **40–200 px**
across. Either way it is 2–20× above the ≥10 px “reliable” / ≥20 px “good”
particles-across rules (W2/W6 §1.2) — which is exactly why format
priorities change vs espresso.

---

## 1. Format study

### 1.1 What the X-T30 can write, and what happens to each

| Format | What it is | Loss / rendering | Blood ingest today (W3) |
|---|---|---|---|
| **JPEG NORMAL** | Camera-rendered JPEG, higher compression ratio [F1] | Lossy DCT; strongest blocking/ringing of the JPEG options here | Native decode ✅ (spike-run, W3 §2/§6) |
| **JPEG FINE** | Camera-rendered JPEG, **lower** compression ratio than NORMAL for “higher-quality JPEG images” [F1] | Lossy DCT, less aggressive; still 8-bit, still tone/sharpen/NR-rendered in camera (W6 §4: Sharpness 0 and NR −4 are ranges with **no true “off”**) | Native decode ✅ |
| **RAF RAW** | Sensor data, X-Trans CFA (see §1.3) | No demosaic, no tone curve, no JPEG loss in the file itself | **MISSING in Blood** (W3 §2); needs LibRaw/dcraw conversion or FFI |
| **16-bit TIFF (converted)** | What a converter writes from RAF | Depends entirely on converter flags: demosaiced+linear = lossless container of a *rendered-from-RAW* image; document-mode mosaic = sensor values, not a normal picture (§1.3) | `tiff_decode` / `tiff_decode_16` EXIST in pure Blood (W3 §2) — decode unspiked at 26 MP/filter scenes |
| **PNG / PNG16 (converted)** | Lossless container; sample depths 1–16 bits [F7][F8] | Lossless *for whatever pixels you feed it* — JPEG→PNG adds nothing; TIFF-batch conversion preserves 16-bit | `png_decode`, `png_decode_16` EXIST ✅/spike-adjacent (W3 §2) |

`unverified`: Fujifilm does not publish numeric JPEG quality factors for
FINE vs NORMAL in the manual page fetched [F1] — only the relative
compression statement. Any “FINE ≈ Q90” style number for this body would
be invented; do not use one.

### 1.2 JPEG artifacts vs particle size at filter scale

JPEG codes 8×8 px blocks independently; coarse quantisation of DCT
coefficients produces blocking (block-boundary disagreement) and ringing/
mosquito noise at edges, worse at lower quality [F9][F10]. Camera JPEG
picture effects compound this: in-camera sharpening/noise-reduction move
edges before JPEG ever sees them, and on the X-T30 neither can be fully
off (W6 §4 settings card).

Sizing the effect (computed, edge-error model — order of magnitude only):

- One JPEG block = 8 px. Smallest main-peak particle at 1:2 (300 µm) =
  40 px still spans 5 blocks across; at 1:1, 10 blocks.
- If segmentation edge placement moves by δ px (diameter error 2δ if both
  sides move), diameter relative error = 2δ/d:
  - d=40 px (300 µm @1:2), δ=0.5 px ⇒ 2.5% diameter, ⇒ (1.025³−1)=+7.7%
    volume weight for that particle.
  - d=200 px (1500 µm @1:2), same δ ⇒ 0.5% diameter, +1.5% volume.
  - d=13 px (100 µm @1:2, fines — deprioritised in POC), same δ ⇒ 7.7%.
- So a sub-pixel-to-1 px JPEG-attributable edge bias is a **few-percent
  effect on the fine end of the main peak and <1% on the coarse end**,
  and it partially averages out across hundreds of particles in Dv50
  unless it is systematically one-sided (e.g. ringing consistently
  expanding dark particles past threshold — testable, §1.5).

External evidence, handled carefully: a digital-pathology study found
deep-learning segmentation was almost unaffected by compression until the
compressed size fell below ~5% of original, then F-score collapsed
0.83→0.3 [F11]. That is a *learned* segmenter on nuclei, not thresholding
on coffee — cite it only for the qualitative pattern “compression matters
suddenly, not linearly, and mostly at extreme ratios” [F11]. It does
**not** give a coffee Dv50 number. `unverified` for this rig until §1.5.

### 1.3 RAF / X-Trans: why “just decode RAW in Blood” is not a POC task

- X-Trans is a **6×6** CFA (20 green / 8 red / 8 blue per 36 photosites),
  not Bayer’s 2×2 [F3][F4]. LibRaw encodes this as `filters == 9` with an
  explicit `xtrans[6][6]` row/col→colour matrix [F4], and ships a dedicated
  directional demosaic (`xtrans_interpolate`, Frank Markesteijn’s algorithm)
  [F5]. Bodies including **X-T30 and X-T30 II are in LibRaw 0.22’s official
  supported list** [F2].
- Crop alignment is a real gotcha: LibRaw must align the crop to the 6×6
  period before demosaicing, which can shift/lose ~2 rows/cols vs the
  camera EXIF crop [F6]. For measurement that means **TIFF16 geometry ≠
  JPEG geometry until proven otherwise** — recalibrate µm/px per ingest
  format; don’t assume the JPEG calibration transfers pixel-for-pixel.
- Demosaic *quality* choice (LibRaw’s X-Trans path vs dcraw AHD/VNG etc.)
  invents the two missing colours at every pixel from neighbours [F5];
  for a grayscale threshold task, a bad demosaic can hurt edges (false
  colour/doubled edges) more than JPEG Fine does. Which converter+flags
  give the best edges on *this* body is `unverified` — hence bake-off.
- Converter routes to a Blood-readable file (dcraw flags are documented:
  `-T` write TIFF, `-4` linear 16-bit, `-D` document mode = raw values no
  interpolation/scaling, `-d` document mode [F12]):
  - **Demosaiced linear TIFF16 (candidate):** e.g. `dcraw -T -6 -W -g 1 1`
    plus a demosaic quality flag — *candidate only, exact X-Trans flag
    combination `unverified` on X-T30 RAFs until one file is converted
    and inspected.* Output is a normal RGB/gray picture Blood can threshold.
  - **Document-mode mosaic (`dcraw -D -4 -T`) [F12]:** preserves sensor
    numbers (12/14-bit values in a 16-bit file), but the “image” is a CFA
    mosaic, not a scene picture — luminance varies with the 6×6 pattern.
    A naive threshold pipeline will read pattern modulation as texture.
    **Not recommended as app ingest for POC**; keep only as a research
    curiosity for a CFA-aware future pipeline.
  - **LibRaw CLI (`dcraw_emu` etc.):** LibRaw is the maintained engine
    behind many converters [F2][F5]; exact flag equivalence to dcraw
    above is `unverified` here — check the installed binary’s help at
    spike time, don’t copy-paste dcraw flags blindly.
  - **ExifTool is NOT a RAW developer.** It extracts metadata and the
    camera-rendered embedded JPEG preview (`JpgFromRaw`/`PreviewImage`)
    byte-for-byte [F13]; it does not demosaic sensor data into a 16-bit
    TIFF. Useful for preview/orientation probing, zero quality gain over
    the JPEG you shot. (Any “RAW→TIFF via exiftool” claim is wrong.)
- File-size cost of the TIFF16 experiment (computed): uncompressed RGB
  16-bit at 6240×4160×3×2 B = **155.7 MB/frame** (PNG16/TIFF compression
  reduces this by a content-dependent amount — `unverified` per frame).
  Fine for a bake-off subset; painful as default ingest for 5-frame runs.

### 1.4 Format error vs the errors that actually dominate

Ranked expectation for filter POC (direction from W2/W6/W7/synthesis;
magnitudes are the projects’ own gates where stated):

1. **Dispersion/clumping (prep).** Stacked/occluding particles are
   invisible in a 2D projection — no format or library recovers an
   occluded particle. W7 §4 flags `clumps` BLOCK/WARN at proposed
   >25%/>10% suspect-blob area; one unsplit equal pair becomes one fake
   particle of d_eq = √2·d (computed from doubled area) with 2.83× the
   single-particle volume weight — a Dv90/Dv50 poison that dwarfs JPEG.
2. **Focus.** W6 computes macro DOF at f/8 ≈0.64 mm @1:1 / 1.92 mm @1:2;
   focus error blurs every edge by more than JPEG ringing does.
3. **Lighting/flat-field.** Laptop-screen backlight is centre-brightest
   with panel-dependent variation (W6 §2.1, [F14]-class sources via W6);
   uncorrected, Otsu threshold becomes position-dependent. W7’s
   `threshold-unstable` flag fires at proposed ΔDv50 >5% for ±4 levels.
4. **Calibration.** A wrong/stale µm/px scales *every* diameter by the
   same % (W4/synthesis §7). Library-independent.
5. **JPEG Fine vs TIFF16.** Affects edge pixels only; expected smallest
   term at 40–400 px particle sizes (§1.2). JPEG *Normal* moves up this
   list (more ringing/blocking at same edges) — still probably below
   prep/focus, but there is no reason to accept it: NORMAL saves card
   space, not accuracy.

### 1.5 Recommendation + the test that settles it

**POC capture: `FINE+RAW`, L 3:2 6240×4160, all other W6 §4 settings
unchanged (M, MF, f/8, ISO 160, mechanical shutter, fixed WB, PROVIA,
Sharpness 0, NR −4). App consumes the JPEG Fine sidecar file. RAF files
are archived untouched with checksums next to the session.**

Rationale: (a) Blood JPEG decode is spike-proven, RAF decode is missing
(W3); (b) shooting RAW costs only card/disk space, while *not* shooting it
destroys the option irreversibly — for a user who ranks image quality
first, the asymmetry decides; (c) this overrides W6’s JPEG-FINE-only card
—which was scoped “RAW out of MVP” by the earlier task—without changing
what the MVP *consumes*.

**Format bake-off (proves JPEG is/isn’t the bottleneck):**

1. Rig locked per W6 SOP. Shoot `FINE+RAW` pairs (one shutter press writes
   both — the pair is the *same scene by construction*, tray untouched).
   Optionally one batch at `NORMAL+RAW` to price NORMAL too.
2. Convert RAF→demosaiced linear TIFF16 with one pinned converter
   command (recorded verbatim; verified on one file by eye + histogram
   before the batch).
3. Run the *identical* pipeline (same Blood binary, flat-field from the
   same session blank, Otsu recomputed per image as-shipped) on JPEG-Fine
   and TIFF16 versions. Also re-run at fixed normalised threshold as a
   sensitivity arm.
4. Compare, per frame and aggregated: Dv10/50/90, Dn50, fg area %,
   particle count ≥cutoff, and (strongest) per-particle matched area
   ratio/IoU for particles ≥300 µm after aligning the two label maps
   (mind the §1.3 crop-offset — match by centroid proximity, not raw px).
5. Controls: repeat pairs on the *same untouched spread* (isolates format
   — spread noise ≈ 0) and on *re-spreads* of the same dose (prep noise
   floor). Format is the bottleneck only if JPEG↔TIFF16 Δ exceeds the
   re-spread repeatability.
6. **Decision rule [PROPOSED]:** if median |ΔDv50| (Fine vs TIFF16) <2%
   *and* < re-spread Dv50 CV, JPEG Fine stays default ingest and RAF
   stays archive-only. If |ΔDv50| >5% (W7’s threshold-unstable scale)
   consistently, promote TIFF16 ingest (Blood already decodes it, W3)
   and re-run calibration per format. Between 2–5%: keep JPEG default,
   re-examine converter demosaic quality before blaming JPEG.

---

## 2. Library evaluation

Evidence standard for this table: “accuracy evidence” means peer-reviewed
benchmark or documented algorithm behaviour — **not** vendor claims. No
published coffee-shard benchmark for any candidate was found in this
search (`unverified` in the literature sense: absence of evidence in W9’s
search, not proof none exists). Speeds on the user’s laptop are
`unverified` estimates unless a source is given; W7 §5 gives the pure-Blood
classical estimate (~3–10 s/frame at 26 MP) as the anchor.

### 2.1 Facts: maintenance, licence, install, speed

| Library | Maintained? / Licence | Install on Linux laptop | CPU speed expectation |
|---|---|---|---|
| **OpenCV (Python `opencv-python-headless`; C++ same core)** | Actively released (PyPI 5.1.0.95, Nov 2026 in search results [F16]); **Apache-2.0** for ≥4.5 [F15] | Headless wheel ≈61 MB download / ≈160 MB installed (Linux x86_64, measured by a downstream project [F17] — version-dependent, `unverified` for the exact pin) | C++ core; `distanceTransform`/`watershed`/`connectedComponents` are the documented segmentation recipe [F18]. Full-26 MP timing on user laptop `unverified`; crop-only use (W7) removes the question |
| **scikit-image (+ SciPy)** | Actively released (0.25.2, Feb 2025 [F20]); **BSD-3-Clause** main licence [F21]; PeerJ paper 2014 [F20] | `pip` wheels; deps include numpy, scipy, networkx, pillow, imageio, tifffile [F20] — total installed size `unverified` (order: few hundred MB with numpy/scipy — estimate, not measured here). Requires Python ≥3.10 for 0.25.2 [F20] | `segmentation.watershed` is Cython heap code [F21]; `scipy.ndimage.distance_transform_edt` is exact EDT. Full-frame float64 EDT at 26 MP = 208 MB for the distance array alone (computed) ⇒ **crop-only** (see §4) |
| **Fiji / ImageJ (headless)** | Long-lived community project; Fiji GPL, ImageJ2 core BSD-2, ImageJ1 public-domain parts — mixed licences [F23] | Single zip ≈519 MB (stable Linux JDK) to ≈672 MB (latest) download [F24] — version-dependent; bundles Java | Java; macro batch over 26 MP frames `unverified` on this laptop. Startup/JVM per run adds seconds |
| **Cellpose** | Active (4.x releases through 2026 [F26]); code BSD-3-Clause per GitHub/PyPI classifier [F26] (**note:** PyPI README badge says GPLv3 — licence discrepancy `unverified`, check LICENSE at pin time); **pretrained-model training data CC-BY-NC** [F26] | `pip install cellpose` + PyTorch stack [F26]; CPU-only or CUDA builds — multi-GB risk with CUDA wheels (`unverified` exact size) | PyTorch CPU inference tiled over 26 MP: minutes-scale estimate (W7 §3, `unverified`); GPU tens-of-seconds class estimate (W7) |
| **StarDist** | Releases to 0.9.2 (Dec 2025) [F28]; code BSD-3-Clause [F28]; weights repo also BSD-3 per secondary source [F29] (`unverified` primary) | **Requires TensorFlow 1/2 installed separately first** [F28]; TF wheel/Python-version coupling is the install pain | TF CPU/GPU inference; 26 MP tiling cost `unverified` on this laptop |
| **ilastik** | Releases 1.4.2 (2026) + 1.5 betas [F31]; **GPLv2+ with plugin exception** [F30] | Linux regular build **650 MB** download (1.4.2); GPU build 4.6 GB [F31] | Interactive training + prediction; per-frame CPU prediction on 26 MP `unverified`; ≥8 GB RAM recommended [F32] |

### 2.2 Suitability for irregular coffee shards, integration, evidence

| Library | Shard suitability (NOT round cells) | Integration into Blood | Evidence quality |
|---|---|---|---|
| **OpenCV** | No shape assumption — generic morphology/DT/watershed. The official tutorial recipe is exactly threshold→distance transform→markers→watershed for touching objects [F18]. Caveat: OpenCV `watershed` floods a gradient image from markers; for a binary mask you synthesise the topography (−distance). Workable, slightly indirect | **Python subprocess: easy. Blood C-FFI shim: hardest** — Blood FFI is C-ABI, OpenCV is C++; a hand-written `extern "C"` shim is required and unverified (W3 §2). Never call C++ from Blood directly | Strong docs/tutorial [F18]; **no coffee benchmark found**. Evidence = algorithm is standard, accuracy on shards = ours to measure |
| **scikit-image** | No shape assumption. Its watershed example is literally “two overlapping circles” split by `peak_local_max(distance)` markers + `watershed(-distance, markers, mask=...)` [F19] — the exact W7 Method-A shape, with the mask keeping floods out of background. `peak_local_max(min_distance=...)` gives the seed-suppression knob shards need | **Python subprocess: easiest** (same route as OpenCV, cleaner API for this one job). FFI: same C-ABI problem as OpenCV, no reason to attempt | Documented reference/example [F19], peer-reviewed library paper [F20]; no coffee benchmark found |
| **Fiji/ImageJ** | Home turf is particle analysis: `Analyze Particles` + Watershed using Euclidean distance map + ultimate eroded points [F22]. Same algorithm family as W7 Method A. Macro language + JVM is the cost, not the algorithm | **Headless macro: medium.** Headless scripting is documented [F25], but ROI-manager/headless quirks are a known forum topic (search result, `unverified` severity) and label-map export via macro is fiddly | Decades of bioimage use/docs [F22][F25]; no coffee benchmark found |
| **Cellpose** | Flow-to-centre model trained at ~30 px mean diameter (7.5–120 px range in docs via W7) — coffee at 1:1 is 80–400 px, at 1:2 40–200 px (computed §0), so tiling/downscaling is mandatory and boundary precision is thrown away or paid for in compute. Learned compact-blob prior may hallucinate splits on concave shards — `unverified` on coffee either way | Python subprocess (mechanism exists, W3) but heaviest runtime + model-licence caveat (CC-BY-NC weights [F26]) | **Strong for cells** (Nat Methods 2021 [F27]). **Zero coffee evidence found** — cell accuracy does not transfer by assertion |
| **StarDist** | **Structurally wrong-shaped for shards:** predicts star-convex polygons (radial distances from one centre); non-star-convex (concave/elongated) objects *cannot be represented properly* [F33]. Coffee shards are routinely concave/angular (W7 §2.3) ⇒ systematic area bias (concavities cut). Reject for POC | Python + TensorFlow subprocess; install coupling is the worst of the classical options | Strong for nuclei (MICCAI 2018 [F34]); shape-family mismatch is a *structural* disqualifier here, not a tuning problem |
| **ilastik** | Pixel-classification is domain-agnostic (interactive scribble training) — its plausible niche is a *semantic* mask where Otsu fails (blond roast, specular glare), not instance splitting per se (still needs a watershed/object step after). Object-classification workflow exists [F32] but needs labelled objects | Headless prediction from a trained project: `unverified` workflow in this search; expect project-file + CLI plumbing effort. Training burden (annotated frames) is real | Peer-reviewed bioimage tool, GPL [F30][F32]; no coffee benchmark found |

Also considered via W7 §3: a **custom U-Net** is the only ML route that
could learn *coffee* shapes, at the cost of hand-labelling hundreds of
particles/frames — out of POC scope, revisit only if the bake-off shows
classical splitting is the dominant error *and* hand labels exist anyway.

---

## 3. The “10× accuracy” verdict

**Verdict: unsupported as stated. A library plausibly gives a large gain
in exactly one error component — clump splitting vs a no-split baseline —
and that gain is mostly the watershed algorithm, not the brand of library
running it.**

Where a large gain is plausible (and where it is not):

| Error source | Can a library fix it? | Honest expectation |
|---|---|---|
| **Touching particles merged into one** (neck narrower than bodies) | **Yes — this is the one big win.** DT/h-minima marker watershed is the textbook cure [F18][F19][F22]; W7 Method A. Vs W3/W7’s MVP “flag clumps, don’t split”, correct splitting removes fake-boulder volume (one merged pair = one 1.41d-equivalent particle at 2.83× volume weight, computed) | On a clumpy spread (e.g. 20% of fg area in multi-particle blobs), clump-attributable Dv error can fall by a large factor — “10× on that component” is *plausible but `unverified`* until §4.3 measures split precision/recall on coffee. On a well-spread monolayer (W6 SOP + teasing), the same library gains ~nothing |
| Over-splitting elongated singles | Library makes this *easier to do wrong at scale* — same failure exists in every watershed implementation (W7 §2.5). `min_distance`/h parameters are the control | Must be measured as a first-class metric (§4.3); a segmenter that splits clumps but shreds singles can net *lose* |
| Calibration (µm/px) | **No.** Scale is measured from a ruler/template (W2/W6), not segmented | 0% gain. Wrong scale = wrong Dv50 at any segmentation quality |
| Prep / occlusion / stacking | **No.** A photo is a 2D projection; a particle under another casts no separable pixels. Dispersion is physical (tap/roll/tease, W6 SOP; commercial tools vibrate to disperse — synthesis §3) | 0% gain. Better prep beats any software |
| Projection physics / shape-to-volume | **No.** d_eq from projected area is not a sieve width nor a laser volume-equivalent sphere (below); d³ weighting then amplifies every residual error (+10% d ⇒ +33% volume, computed, synthesis §7.3) | Libraries move the *segmentation* term only |
| Threshold/lighting (blond roast, glare, gradient) | Classical libraries ≈ our own Otsu (same algorithm). ML pixel-classifiers (ilastik/Cellpose) *might* beat Otsu on nasty frames — `unverified`, and W7/W2 flat-field + fixed threshold is the cheaper first fix | Unknown; bake-off secondary metric |
| Fines (<100 µm) boundary precision | Mostly **no** at POC scope — and Cellpose-class downscaling would actively harm it | Out of POC scope by user constraint |

**Accuracy ceiling vs laser/sieve (from w1/w4 annexes + synthesis):**
the three methods measure *different diameters*. Laser diffraction
(ISO 13320) reports a volume distribution via Mie inversion under a
spherical-particle model; sieving sorts by the width that passes a square
aperture; tray photography reports projected-area-equivalent diameter of
particles lying as they fell. W1 §1.8 records Microtrac’s comparison where
imaging found particles to ~2 mm where laser showed **none >1200 µm** —
method disagreement on the coarse tail despite both being “correct”
instruments. Therefore:

- No segmentation library converges a photo Dv50 onto a laser or sieve
  Dv50; chasing that target would corrupt the method. The honest ceiling
  is a **repeatable, calibrated ranking of grinder settings** (W2 §8 /
  synthesis §1): the W4-proposed gate is Dv50 repeatability CV ≤5% and
  fines-% range ≤5 pp across re-spreads (UC Davis drip CVs 0.3–6.6%
  secondary-cited in W4 for scale).
- Lab dynamic image analysis (ISO 13322-2, falling-stream) is the
  legitimate imaging reference class (W1 §1.8) — but its dispersion
  (air/vibrating chute) is not our tray, so even “perfect” segmentation
  shares the prep gap.
- Bottom line for the 10× hypothesis: if today’s baseline is *no split +
  mediocre prep*, almost any correct watershed looks transformative; if
  prep is good and splitting is already implemented (whoever wrote it),
  the remaining error budget is calibration/prep/physics, and a library
  purchase — in accuracy terms — buys approximately nothing beyond
  implementation-risk reduction. That risk reduction is still worth
  something in Blood (W3 rates watershed the hardest pure-Blood module),
  which is why §4 recommends the sidecar *behind a bake-off gate*, not
  on faith.

---

## 4. Recommended 80/20 split (single choice)

### 4.1 The sidecar

**Blood (80%) does ingest, flat-field, threshold, labelling, suspect-crop
selection, validation, measurement, stats and reporting. A Python 3.12
sidecar (20%) does exactly one job: distance-transform + `peak_local_max`
markers + watershed splitting of suspect-blob crops, using
`scikit-image==0.25.2` [F20] and SciPy’s `distance_transform_edt`
(the documented pairing in scikit-image’s own watershed example [F19]).**

- Why scikit-image over OpenCV for *this* job: the mask-based
  `watershed(-distance, markers, mask=…)` + `peak_local_max(min_distance)`
  API is the direct expression of W7 Method A [F19]; OpenCV’s watershed
  floods a gradient image and needs a synthesised topography + separate
  seed-labelling recipe [F18]. Both are BSD/Apache-class licences
  ([F15][F21]); scikit-image’s exact-EDT + peak-suppression knobs map
  1:1 onto the shard-splitting parameters we must tune.
- Why not Fiji: same algorithm [F22] wrapped in a ~0.5–0.7 GB JVM/macro
  stack [F24] with headless plumbing risk [F25] — medium-effort
  integration for zero algorithmic gain.
- Why not Cellpose/StarDist/ilastik in POC: Cellpose = cell prior +
  CC-BY-NC weights + PyTorch weight [F26], StarDist = wrong shape family
  [F33] + TensorFlow coupling [F28], ilastik = 650 MB + training-project
  burden [F31] for a semantic-mask problem Otsu may not even have.
  Revisit ML only via §4.3 evidence.

**Pinning contract:** the sidecar ships as a venv with a frozen lockfile.
Target pin: `scikit-image==0.25.2` (requires Python ≥3.10 [F20]) on
CPython 3.12; numpy/scipy/networkx/pillow/imageio/tifffile resolved from
scikit-image’s declared dependencies [F20] and frozen with `pip freeze`
into `sidecar/requirements.lock` **at install-spike time** (that generated
lockfile is the pin — hand-typing transitive versions here would be
`unverified`). Blood runs the sidecar’s `--selftest`, which must print
`scikit-image==0.25.2` (match on major.minor.patch); any mismatch ⇒
fallback (§4.2), never a silent run.

### 4.2 Interface contract (files in/out)

Blood spawns the sidecar **once per run** (not per crop — Python startup
once), via `std.sys.Process` (EXISTS, W3 §2), with a wall-clock timeout
(W3 concurrency provides `with_timeout`; exact Process-timeout plumbing
is `unverified` — spike it).

Workdir layout per run (`<run>/sidecar/`):

```
in/
  manifest.csv      crop_id,x0,y0,w,h,src_label,min_distance_px,threshold_abs_px
  crop_<id>.png     8-bit binary mask crop (fg=255), pad P=8 px [PROPOSED]
out/
  crop_<id>_labels.png   16-bit grayscale PNG label crop (0=bg, 1..k new ids)
  splits.csv             crop_id,src_label,n_labels
  sidecar.json           status, versions, params echoed, crops_in, crops_split
```

- **Blood side (pure):** threshold (W7 S4) → union-find labelling (S6) →
  suspect selection *without* a distance transform (Blood has none yet):
  component is suspect if `area_px ≥ A_cutoff` **and** (bbox fill ratio
  `area/(w·h) < 0.75` **or** `area > 4×` session median particle area)
  **[PROPOSED thresholds — tune in bake-off]**. Non-suspect components
  never leave Blood.
- **Sidecar per crop:** `distance = distance_transform_edt(mask)`;
  `coords = peak_local_max(distance, min_distance=<from manifest>,
  threshold_abs=<from manifest>, labels=mask)` [F19];
  `labels = watershed(-distance, markers, mask=mask)` [F19].
  `min_distance_px` is Blood-computed per session from the cutoff
  diameter (candidate formula
  `max(3, round(0.4 × cutoff_diameter_px))` **[PROPOSED]**) so the
  sidecar stays scale-agnostic; sidecar echoes every parameter it used
  into `sidecar.json`.
- **Why crop PNG16 labels:** Blood decodes PNG at 8/16-bit (not 32-bit)
  [W3 §2], and a full-frame label map could exceed 65535 ids — a crop
  splitting one blob into a handful of labels cannot. PNG is lossless
  [F7], so the label map arrives bit-exact.
- **Blood validation (all must pass, else fallback):** output dims ==
  input crop dims; `labels==0` exactly where mask==0; every fg pixel
  labelled ≥1; `n_labels ≥1`; sidecar.json versions match pin. Blood then
  renumbers crop labels to new global ids in its own `Vec<u32>` label map
  and measures everything downstream in pure Blood (W7 S8–S10).

**Fallback (explicit):** python missing (`Process.which` fails — mechanism
EXISTS, W3), sidecar/selftest missing, version mismatch, nonzero exit,
timeout **[PROPOSED 120 s/run]**, or any validation failure ⇒
**pure-Blood classical path exactly as W7 MVP**: no splitting, clumps
flagged via `clump_area_%`, datasheet stamped
`segmenter=blood-classical (sidecar-unavailable: <reason>)`. A
comparison series must never silently mix segmenters (W7 §3 policy); the
stamp is what makes mixing visible. `--segmenter blood|sidecar` config
forces either path for the bake-off.

### 4.3 Bake-off protocol (decides adoption, format, and the 10× question)

**Samples:** 5 filter/coarse settings spanning the main peak (grinder
steps and/or sieve fractions landing ~300–1500 µm). Per sample: 3
re-spreads × 2 frames = 30 frames total. Same saved frames run through
both segmenters (paired comparison — the image file doesn’t change).

- **(a) Pure-Blood classical** (W7 pipeline; if Method-A watershed is not
  yet implemented in Blood, (a) = no-split baseline — state which).
- **(b) Blood + scikit-image sidecar** (§4.2 contract, params logged).
- **(c) Sieve reference (if Kruve/lab stack available):** sieve one dose
  per sample (e.g. 300/500/800/1100/1400 µm stack, W1 §1.6), weigh
  fractions. Compare by *rank* and by mass-fraction-vs-photo-volume
  mapping — expect a documented width-vs-d_eq offset (synthesis §9.2).
- **Format arm (nested, §1.5):** for ≥2 samples, `FINE+RAW` pairs →
  TIFF16 conversions also run through (a) and (b).

**Hand-labelled subset:** from the 30 frames, take all suspect crops in
3 frames/sample; a human annotator (overlay review mandatory) labels each
crop *single* vs *multi (true count k where visually separable)*.
Ambiguous/stacked crops are labelled *unresolvable* and excluded from
precision/recall denominators (they are the physics ceiling, §3).

**Metrics that decide (pre-registered):**

| Metric | Definition | Adoption rule [PROPOSED] |
|---|---|---|
| Dv50 repeatability CV | CV of Dv50 across 3 re-spreads/sample | Sidecar must not worsen CV vs (a); target ≤5% (W4 gate) |
| Split precision/recall | On hand-labelled crops: correct single/multi calls + count accuracy | (b) beats (a) split-F1 by ≥0.20 **and** over-split rate on true singles ≤5% |
| Dv50/Dv90 shift (b)−(a) | Per sample, paired by frame | Report, don’t judge alone — a shift toward sieve-rank agreement (c) supports (b) |
| Sieve rank agreement | Spearman rank of the 5 samples by Dv50 vs by sieve mass-median | Both segmenters must rank 5/5 correctly to claim setting discrimination |
| Runtime | Median s/frame incl. subprocess | (b) ≤30 s/frame [PROPOSED] on the laptop, else crops-only tuning or reject |
| Failure rate | Fallback invocations / runs | >10% ⇒ sidecar not shippable as default |

**Two-phase honesty rule:** Phase 1 (sidecar vs no-split (a)) tests
*whether splitting helps on coffee at all*. It does **not** prove
scikit-image > a future pure-Blood watershed — if/when W7 Method A lands
in Blood, re-run this protocol as (a′) Blood-watershed vs (b) sidecar,
and only then decide whether the 20% sidecar earns its keep permanently
or is retired to a bootstrap aid. Format arm decision per §1.5 rule.

---

## 5. Unverified claims (consolidated)

- Numeric JPEG quality factors for X-T30 FINE/NORMAL (not published in
  the manual page fetched [F1]); any resulting % edge-error figure for
  JPEG-vs-TIFF16 on this rig — §1.5 test must measure it. §1.2 magnitudes
  are computed order-of-magnitude from an assumed sub-pixel edge bias.
- Exact dcraw/LibRaw demosaic flag combination + quality for X-T30 RAF,
  and LibRaw CLI flag equivalence to dcraw [F12]; TIFF16 crop offset vs
  JPEG geometry on this body (X-Trans 6-px alignment effect [F6] is
  documented for X-Pro2-class bodies — X-T30 offset `unverified`).
- All laptop runtimes/install sizes marked estimate/`unverified` in §2
  (Cellpose/StarDist/ilastik 26 MP CPU times; scikit-image total installed
  MB; Fiji macro runtime). OpenCV wheel sizes are a downstream project’s
  measurement [F17], version-dependent.
- Cellpose licence discrepancy (BSD-3 classifier/code vs GPLv3 README
  badge [F26]) — resolve from the LICENSE file at pin time; pretrained
  weights CC-BY-NC per README [F26].
- StarDist weights licence (BSD-3 per secondary source [F29] — `unverified`
  primary; moot given §2.2 rejection).
- ilastik headless-prediction workflow details; Blood `std.sys.Process`
  timeout plumbing (§4.2); all **[PROPOSED]** thresholds/params/gates in
  §1.5/§4 (suspect criteria, min_distance formula, 120 s timeout, CV/F1/
  runtime adoption rules) — these are this document’s proposals, not
  cited standards.
- Absence of a coffee-shard benchmark for every library in §2: a
  statement about W9’s search, not a proof that none exists anywhere.

## 6. Sources

Web (searched/scraped via TinyFish search+fetch and web search, 2026-12-29):

- [F1] Fujifilm, *IMAGE QUALITY* manual (X30-series manual site; FINE vs
  NORMAL compression-ratio statement; same wording family as X-T30 manual
  used in W6 [S9]): https://fujifilm-dsc.com/en/manual/x30/menu_shooting/image_quality/index.html
- [F2] LibRaw, *Supported cameras* (X-T30, X-T30 II listed; fetched full page):
  https://www.libraw.org/supported-cameras
- [F3] LibRaw forum, *Fuji X-Trans* 6×6 CFA discussion (20G/8R/8B):
  https://www.libraw.org/node/2872
- [F4] LibRaw docs, *Data Structures and Constants* (`filters==9` X-Trans 6×6,
  `xtrans[6][6]`): https://www.libraw.org/docs/API-datastruct-eng.html
- [F5] LibRaw source, `xtrans_demosaic.cpp` (Markesteijn X-Trans interpolation):
  https://raw.githubusercontent.com/LibRaw/LibRaw/master/src/demosaic/xtrans_demosaic.cpp
- [F6] LibRaw forum, *X-Trans — 6-pixel margin alignment…* (crop shifted to
  6×6 period, ~2 rows/cols lost vs EXIF crop):
  https://libraw.org/node/2872
- [F7] W3C, *PNG Specification* (lossless; sample depths 1–16 bits):
  https://www.w3.org/TR/PNG
- [F8] Library of Congress, *PNG format description* (lossless, 1–16 bit):
  https://loc.gov/preservation/digital/formats/fdd/fdd000153.shtml
- [F9] *Artefact Characterisation for JPEG and JPEG 2000 Codecs: Edge Blur
  and Ringing* (quality factor vs edge blur/ringing):
  https://reference-global.com/download/article/10.4038/engineer.v40i3.7143.pdf
- [F10] Póth et al., *Analysis and Improvement of JPEG Compression…*
  (8×8-block blocking artifacts below ~0.5 bpp):
  https://acta.uni-obuda.hu/Poth_Trpovski_Loncar-Turukalo_103.pdf
- [F11] *Quantitative Assessment of the Effects of Compression on Deep
  Learning in Digital Pathology* (PMC; segmentation collapse below ~5%
  compressed size; fetched full text):
  https://pmc.ncbi.nlm.nih.gov/articles/PMC7113072/
- [F12] dcraw man page (Arch): `-T` TIFF, `-4` linear 16-bit, `-D/-d`
  document mode, `-6` 16-bit:
  https://man.archlinux.org/man/dcraw.1.en
  (mirror: https://dechifro.org/dcraw/dcraw.1.html)
- [F13] *How to Extract the JPEG Preview From RAW Files With ExifTool*
  (embedded JPEG extraction; exiftool ≠ RAW developer):
  https://www.rawtojpg.com/blog/exiftool-extract-jpg-from-raw
- [F14] (via W6 §6 [S7][S8][S10], not re-fetched here) Notebookcheck
  laptop brightness (300–400 nits mainstream):
  https://www.notebookcheck.net/These-are-the-five-brightest-laptops-we-ve-tested-thus-far.316670.0.html ;
  Notebookcheck PWM explainer:
  https://www.notebookcheck.net/Why-Pulse-Width-Modulation-PWM-is-such-a-headache.270240.0.html ;
  EIZO LCD uniformity/viewing-angle guide:
  https://eizo.com/library/basics/difference_in_image_quality
- [F15] OpenCV, *License* (Apache-2.0 for ≥4.5):
  https://opencv.org/license/
- [F16] OpenCV Python on PyPI (`opencv-python-headless`, Apache-2.0):
  https://pypi.org/project/opencv-python-headless/
- [F17] LibrePhotos docs, *The OpenCV wheel* (headless wheel ≈61.2 MB
  download / 159.5 MB installed, Linux x86_64, v5.0.0.93 — downstream
  measurement): https://docs.librephotos.com/docs/development/contribution/backend/opencv-wheel/
- [F18] OpenCV docs, *Image Segmentation with Distance Transform and
  Watershed Algorithm*: https://docs.opencv.org/4.x/d2/dbd/tutorial_distance_transform.html
- [F19] scikit-image docs, *Watershed segmentation* example
  (`peak_local_max(distance…)` + `watershed(-distance, markers, mask=…)`):
  https://scikit-image.org/docs/stable/auto_examples/segmentation/plot_watershed.html
- [F20] scikit-image on PyPI, 0.25.2 (BSD, Python ≥3.10, dependency list):
  https://pypi.org/project/scikit-image/0.25.2
- [F21] scikit-image 0.25.2 docs, *License* (BSD-3-Clause main; watershed
  Cython files listed): https://scikit-image.org/docs/0.25.x/license.html
- [F22] ImageJ User Guide, *Watershed* (Euclidean distance map + ultimate
  eroded points): https://imagej.net/ij/docs/guide/146-29.html
  (see also https://imagej.net/imaging/watershed )
- [F23] Fiji, *Licensing* (GPL; ImageJ2 core BSD-2; ImageJ1 public domain):
  https://imagej.net/software/fiji
- [F24] Fiji downloads index (Linux JDK zip sizes, stable ≈519 MB):
  https://downloads.imagej.net/fiji/stable
- [F25] ImageJ wiki, *Scripting Headless*:
  https://imagej.net/scripting/headless
- [F26] Cellpose: GitHub https://github.com/MouseLand/cellpose ;
  PyPI https://pypi.org/project/cellpose (install via pip, torch deps;
  README training-data CC-BY-NC note; licence badge/classifier
  discrepancy flagged in §5).
- [F27] Stringer et al., *Cellpose: a generalist algorithm for cellular
  segmentation*, Nat Methods 2021: https://nature.com/articles/s41592-020-01018-x
- [F28] StarDist on PyPI (install TensorFlow 1/2 first; BSD-3):
  https://pypi.org/project/stardist
  (repo: https://github.com/stardist/stardist )
- [F29] Secondary summary of StarDist weights licence (BSD-3,
  `unverified` primary): https://hivebook.wiki/wiki/stardist-star-convex-nucleus-and-cell-detection
- [F30] ilastik license page (GPLv2+ with exception):
  https://ilastik.github.io/license.html
- [F31] ilastik download page (1.4.2: Linux 650 MB regular, 4.6 GB GPU;
  1.5 betas): https://www.ilastik.org/download
- [F32] ilastik installation/docs (pixel/object classification workflows;
  ≥8 GB RAM guidance): https://www.ilastik.org/documentation/basics/installation
- [F33] ResearchGate figure caption, *Limitations of StarDist…*
  (“Non-star-convex shapes cannot be segmented properly by StarDist” —
  snippet-level source, flagged): https://www.researchgate.net/figure/Limitations-of-StarDist-segmentations-and-unknown-truth-A-Non-star-convex-shapes_fig7_361291409
- [F34] Schmidt et al., *Cell Detection with Star-Convex Polygons*
  (MICCAI 2018): https://arxiv.org/abs/1806.03535

Local repository documents (read in-tree, not web):

- `research/w3-blood-language.md` — Blood JPEG/PNG/TIFF decode EXISTS
  (incl. `tiff_decode_16`, `png_decode_16`), RAF MISSING, FFI-to-C
  mechanism + unverified OpenCV C++ shim, `std.sys.Process` EXISTS.
- `origin/w6-capture:research/w6-capture-x-t30-backlight.md` — X-T30
  6240×4160, pitch/cutoffs, §4 settings card (JPEG FINE L, Sharpness/NR
  ranges with no true off), laptop-backlight uniformity/PWM, SOP.
- `origin/w7-cv:research/w7-cv-pipeline.md` — S1–S10 pipeline, Method A
  DT+watershed on suspect crops, ML-subprocess assessment (§3), QC flags
  incl. `threshold-unstable`, speed budget.
- `research/w1-prior-art.md` §1.6–§1.8 — sieve ≈ width; laser ISO 13320
  volume/spherical model; imaging-to-2 mm vs laser-none->1200 µm example.
- `research/w4-statistics-coffee.md` — Dv definitions; proposed acceptance
  Dv50 CV ≤5%.
- `research/particle-size-distribution-app.md` (synthesis) — §7.3 d³
  amplification, §9 validation gates, honest-ceiling statements.
- `research/w2-imaging-protocol.md` — ≥10/≥20 px rules, prep/dispersion.
