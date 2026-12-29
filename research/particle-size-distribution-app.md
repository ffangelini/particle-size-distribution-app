# Measuring coffee particle-size distribution at home — synthesis

Worker W5 (synthesis) for https://github.com/ffangelini/particle-size-distribution-app/issues/1

Date: 2026-12-29. Sources are the four annexes on this branch, copied unchanged:
`w1-prior-art.md` (W1), `w2-imaging-protocol.md` (W2), `w3-blood-language.md` (W3),
`w4-statistics-coffee.md` (W4). Citations below are to those annex sections; every
factual claim traces to a URL in the annexes, collected deduplicated in §13.

## 1. Goal, constraints and verdict

**Goal.** A home user photographs ground coffee on a tray with a Fujifilm X-T6,
imports the JPEGs to a laptop, and gets a particle-size distribution (PSD) they can
use to compare grinder settings — built as a CLI-first app in the Blood language
(https://github.com/anomalyco/blood).

**Constraints.** X-T6 + laptop only (no lab laser/sieve instrument, no phone app);
JPEG import for the MVP (RAW/tethering are not in the MVP — §8); white matte tray;
two magnifications (1:1 and 1:2); pinned Blood toolchain 0.0.26 (W3 §3, §6).

**Verdict (one paragraph).** Build it CLI-first in pure Blood with the
computer-vision core written by us: JPEG/PNG decode, encode, CSV/JSON, tasks and
`f32/f64` math really exist and were spike-verified (W3 §6), while segmentation,
watershed, native GUI, RAF RAW and tethering do not and must be written, avoided,
or wrapped — in that order of preference. The measurement itself is a *projection*
measurement: it counts particle silhouettes by number, reliably only above a stated
pixel cutoff, and it can rank grinder settings repeatably if the protocol in §5 and
validation in §9 pass; it cannot reproduce a laser-diffraction volume Dv50 or a
sieve mass distribution by simply renaming its own number-median "D50" (§4, §7).

---

### Cross-checks done in synthesis (W5)

- **W2 arithmetic re-verified:** 23,500 µm ÷ 7,728 px = 3.0409… → **3.04 µm/px**
  (vertical 15,700 ÷ 5,152 = 3.05 µm/px; the 0.3% x/y mismatch is rounding in the
  published sensor size, W2 §2.1). FOV and µm/px at 1:1, 1:2, 1:4, 1:10 follow
  `µm/px = 3.04/m` (W2 §2.2).
- **W3 pixel-cap footnote resolved by W2:** recorded pixels 7,728 × 5,152 =
  **39,814,656 px (39.8 MP recorded; 40.2 M effective published)** (W2 §2.1). That
  exceeds Blood's default cap of 32,000,000 px and fits under the hard ceiling
  67,108,864 px (W3 §2, pixel-caps row) — so full-size X-T6 JPEGs need
  `Caps { max_pixels: 67_108_864 }`, exactly as the W3 spike did. At 39.8 MP,
  RGBA8 ≈ 159 MB, gray ≈ 40 MB, uint32 labels ≈ 159 MB (W3 §4 memory note,
  recomputed here from 39,814,656 px).
- **W4 worked numbers re-verified:** 1,000 particles @100 µm + 1 @1,000 µm →
  Dn50 = 100 µm, D[3,2] = 181.8 ≈ 182 µm, D[4,3] = 550 µm; Hatch–Choate ratios
  ≈2.8× (σg=1.8) and ≈4.2× (σg=2.0) (W4 §1.3, §2). Minor annex typos found are
  flagged in §12, not silently propagated.

## 2. TL;DR — the app to build (10 lines)

1. CLI-first Blood app (toolchain pinned 0.0.26), no GUI in the MVP — avoid `pkg/ui`.
2. Import X-T6 JPEGs from a folder (raised pixel cap; shoot upright or fix EXIF
   orientation ourselves); PNG input also works.
3. Photograph grounds on a **white matte tray**, shake/roll them into one layer.
4. Two scales only: **1:1** (espresso/fines) and **1:2** (filter/coarse, more particles).
5. Calibrate µm/px **per session and per scale** from an in-plane reference object.
6. Pipeline: grayscale → Otsu threshold → specks out → connected components →
   area-equivalent diameter, edge particles excluded, minimum size stated.
7. Save an outline overlay for every run; if the outlines look wrong, re-spread.
8. Report **Dn10/50/90 (native, by number) and Dv10/50/90 (derived, by volume)**,
   D[3,2], D[4,3], span, fines/boulders — always labelled with weighting,
   diameter definition, N and cutoff, never a bare "D50".
9. Headline charts: cumulative-by-volume (log axis) + volume histogram (log bins).
10. Prove it with calibration beads and sieve fractions before trusting rankings (§9).

## 3. Prior art comparison (all figures as sourced in W1; see annex for per-claim URLs)

| Method | Method / output basis | Weighting stated? | Range (µm, as sourced) | Cost (as sourced) | Main weakness |
|---|---|---|---|---|---|
| CoffeeAdAstra `coffeegrindsize` (Gagné) — static photo on white sheet | Threshold + contour pixel-count → projected area; histogram heights by mass are *derived* under stated assumptions (constant 3-D↔projected ratio, or flat-lying largest axis) [W1 §1.1] (https://github.com/jgagneastro/coffeegrindsize, https://coffeeadastra.com/2019/04/07/an-app-to-measure-your-coffee-grind-size-distribution-2/) | Projected area direct; mass/volume derived | Setup-dependent; ~50 µm fines sub-pixel in his filter setup, smallest element ~3 px on iPhone (blog comments) | Free, MIT | Sample prep/clumping is "the hardest part"; at launch uncorrelated with any reference method; no independent validation found (`unverified` that any exists) |
| Kaffeemacher lab dynamic image analysis (Retsch Camsizer X2, ZHAW) | Particles in motion captured by cameras; also yields shape in principle [W1 §1.2] (https://kaffeemacher.de/en/blogs/coffee-knowledge/coffee-particle-distribution) | **Volume** fractions: x50, Qf<100µm | Fine peak typically 30–70 µm; espresso x50 typically 200–300 µm in their tests | Not stated on scraped page; not a home device | Lab access only; needs a sample divider (fines/coarse segregate); ">300 µm peak width → scattered taste" is the lab's own correlation, `unverified` independently |
| DiFluid Omni | 2-D imaging sensor; base **vibrates to disperse**, photographs several times, keeps highest-count frame; D10/50/90, mode, mean, count on-device [W1 §1.3] (https://digitizefluid.com/products/omni, https://digitizefluid.com/blogs/difluid-resources/omni-complete-guide) | **Not stated — `unverified`** | 100–2500 µm; vendor spec table also says "1 µm Particle Resolution" | $899.99 (official store, scraped) | **The 100 µm floor is the detection floor: "1 µm" beside it is reporting/bin resolution, not detection of 1 µm particles.** Independent test: only 400–800 particles/espresso, vibration ("buzz") changes count and D50 (buzzed vs dusted significant over 23 shots), coarse flung to rim (their own example 709 vs 1722 µm same grounds), max-count frame selection is a bias (https://rmckeon.medium.com/particle-analysis-by-difluid-omni-c2c49f3bfd2b) |
| DiFluid coaster + CoffeeOS (phone) | Phone photo on printed silicone pad, "digital sieve" in app [W1 §1.4] (https://digitizefluid.com/pages/particle-analyzer-tool) | Not stated — `unverified`; seed page states no accuracy/resolution/D-values | "about 100–2500 µm" (coaster spec table, https://digitizefluid.com/en-at/products/difluid-particle-analysis-coaster) | Coaster €28.95 (en-at storefront) + free app (https://digitizefluid.com/pages/coffeeos) | Vendor's own caveat: "isn't as accurate as standardized testing equipment like Omni"; no independent validation found |
| LeBrew ParticleGo | Portable backlit tray (175 mm surface), app grayscale analysis; page claims splitting adherent particles and silver-skin identification [W1 §1.5] (https://lebrewtech.com/products/particlego-coffee-particle-size-analyzer) | Not stated — `unverified` | Claims: "5 µm measurement accuracy" and "50 µm resolution" (product page) | $199.00 (scraped product page) | **Vendor numbers are internally inconsistent:** its blog says "measure particle sizes down to a resolution of 5 µm … accurately to within 5 µm with a 50 µm resolution" (https://lebrewtech.com/blogs/particle-size/particlego-a-complete-revolution-in-coffee-particle-analysis-for-perfect-brews-1). Neither "5 µm" should be copied as a spec; no independent validation found (`unverified`) |
| Kruve sieves (mechanical reference) | Sieve stack, weigh each fraction → mass distribution [W1 §1.6] (https://www.retsch.com/files/5866/the-basic-principles-of-sieve-analysis.pdf) | Mass (weighed fractions) | Base sieves 300/500/800/1100/1400 µm, ±20 µm tolerance (https://www.kruveinc.com/products/sifter-base) | Base $129.99 with 5 sieves | Only as many bins as sieves; <200 µm needs air-jet sieving; oil clumping/clogging and sample loss; sieve "size" ≈ particle **width** (smallest projection through the hole), not length/area |
| Laser diffraction (Malvern / Sympatec / Bettersize) — lab reference | Mie inversion of scattering rings → volume distribution, ISO 13320; dry dispersion (pressure must be titrated) [W1 §1.7] (https://malvernpanalytical.com/en/learn/knowledge-center/application-notes/an121220distributionofcoffee) | **Volume** Dv10/50/90 | e.g. Sympatec HELOS configs 0.1–3500 µm (https://www.sympatec.com/en/applications/coffee-particle-size-analysis); Malvern page: detection up to 3.5 mm | Not stated on lab pages; Gagné: lab laser gear is "multi-hundred thousands of dollars" equipment | Spherical-particle assumption; can miss the rare coarse tail (imaging found particles to ~2 mm where laser showed none >1200 µm in Microtrac's example, W1 §1.8); lab-only, grams per measurement |

Copyable ideas, per W1 §5: Gagné's white-sheet protocol + inspectable outlines;
per-image calibration with the µm/px and resolution floor printed on every result;
projected area first with conversions labelled; touching-particle splitting;
particle-count discipline (Gagné routinely merged 12 photos ≈ 15,000 particles;
Beanloom warns below 100 detected particles — floor, not target); the lab-DIA
**two-magnification** principle (one camera loses fines *or* the coarse tail);
Kaffeemacher-style metrics where resolvable; dispersion logged and bias-checked
with a no-dispersion control; sieve spot-checks above the resolution floor.

Benchmark numbers to sanity-check against (all volume-based unless noted, W1 §4):
Sympatec espresso x50 = 212 µm, filter x50 = 342 µm (single samples);
Malvern fine grade Dv50 ≈ 236–239 µm, coarse ≈ 1470–1510 µm;
Kaffeemacher espresso x50 typically 200–300 µm, fine peak 30–70 µm.
Do not treat these as the same quantity as a photo Dn50 (different weighting *and*
different grind) — W1 §4, W4 §1.2.

## 4. What a photo can and cannot measure

- **Can:** the 2-D projection (silhouette) of each dispersed particle on a tray,
  converted to a size by scale calibration (W2 §1). Copy CoffeeAdAstra's basis:
  projected area directly, area-equivalent diameter from it (§6).
- **Cannot:** volume, mass, or sieve aperture directly. Those need assumptions
  (particles lying flat; constant 3-D↔projected ratio) — Gagné states both
  explicitly (W1 §1.1). A photo "size" is also not a sieve size: sieving sorts
  mainly by width/smallest projection and orientation dynamics (W1 §1.6, W2 §6).
- **Number-weighted by default.** The camera counts particles one by one; raw
  output is a count distribution. Volume/mass weightings are cubic-derived later
  (§7) and are extremely sensitive to the largest particles and shape assumptions
  (W2 §1, W4 §2).
- **Fines truncation is structural.** Below ~10 px across, an outline is mostly
  edge pixels and JPEG/demosaic blur erodes it (W2 §2.3). Everything under the
  chosen cutoff is *defined away*, so "% fines" is always "% of detected ≥ cutoff"
  (W2 §6.4). Commercial tools truncate too (Omni floor 100 µm, §3).
- **Occlusion/orientation.** Shards on edge, stacked, shadowed behind neighbours,
  or resting out of the focal plane are mis-sized or missed; touching/overlapping
  particles are the dominant failure mode and must be prevented at prep, not
  rescued in software (W2 §1, §4; W1 §1.9 forum replies agree).
- **Narrow-ish distributions only, per scale.** Espresso spans ~25 µm fines to
  ~2 mm boulders (~2 decades); no single magnification is optimal at both ends —
  hence two scales (§5). ISO 13322-1:2014 is the static-imaging standard whose
  preview structure matches this checklist; its exact current wording of the
  width limit is `unverified` beyond the preview (W2 §1, §12 below).
- **Honest ceiling (W2 §8):** this rig measures projections of ≥cutoff particles
  on a tray, comparatively and repeatably. That is enough to rank grinder
  settings if §9 passes — not to claim laser/sieve equivalence on occluded,
  sub-30 µm, or truly 3-D quantities.

## 5. Home protocol end-to-end

### 5.1 Camera (X-T6) settings [W2 §2.4]

Overhead copy stand/tripod column, sensor plane parallel to the tray (tilt =
keystone scale error). Manual focus on the tray plane, **manual exposure, fixed
white balance, RAW+JPEG (app imports the JPEG), large 3:2 (7,728 × 5,152), base
ISO 125, film simulation neutral with Clarity/Texture/Grain off** (in-camera
sharpening/noise reduction moves edges and corrupts thresholding — practical
recommendation, magnitude `unverified`). Stop down to ~f/8 for depth of field over
3-D grounds (**heuristic, unverified** — validate in §9). IBIS off on a rigid
stand; 2 s timer or remote release.

### 5.2 Scale arithmetic (verified, §1 above) [W2 §2.1–2.3]

Sensor 23.5 × 15.7 mm, pitch **3.04 µm/px**; `µm/px = 3.04/m` for reproduction
ratio `m`. Rule used: **≥10 px across** for a size accurate to a few percent
(5 px ≈ Nyquist *detection*, not measurement).

| Ratio `m` | FOV (mm) | µm/px | 10 px = | 20 px = | Role |
|---|---|---|---|---|---|
| 2:1 (extension tubes only — unverified for this rig) | 11.8 × 7.8 | 1.52 | 15 µm | 30 µm | not in MVP |
| **1:1** | **23.5 × 15.7** | **3.04** | **30 µm** | **61 µm** | fines + espresso main peak |
| **1:2** (0.5×) | **47.0 × 31.4** | **6.08** | **61 µm** | **122 µm** | boulders, coarse/filter, more N/frame |
| 1:4 | 94.0 × 62.8 | 12.2 | 122 µm | 243 µm | reference only |
| 1:10 | 235 × 157 | 30.4 | 304 µm | 608 µm | reference only |

Consequences: at 1:1, reliable ≥30 µm (good ≥61 µm); a 50 µm fine is 16 px
(borderline), 100 µm is 33 px (good). At 1:2, reliable ≥61 µm (good ≥122 µm);
fines <60 µm disappear, while a filter main peak (~500–1200 µm practitioner
range, §7.4) is still 80–200 px. A 2 mm boulder at 1:1 is 658 px and fits the
15.7 mm FOV height — the wide scale exists for **count statistics on rare large
particles**, not for fit. Any `m` below a lens's 1:1 maximum is available by
backing up; focal length only changes working distance (W2 §2.2).

### 5.3 Lighting [W2 §3]

Light background wins: grounds are the dark object on a bright field (the contrast
thresholding exploits). A dark background compresses contrast for dark roasts and
flips polarity roast-dependently. Use **diffuse, large, frontal** light (LED panel
or softbox behind a diffuser, or window + white diffuser, bounce card opposite).
Point sources cast per-particle shadows that threshold as extra area and merge
neighbours. A light-table under a *translucent matte* tray is the even-bright-field
option (CoffeeAdAstra commenter tip, W1 §3); glossy glass adds specular glare —
prefer matte. Oily dark roasts glint under point light, punching bright holes;
fix with diffusion/angle first. Crossed polarizers are optional (**unverified**
benefit for grounds). Photograph the empty tray each session (§5.5).

### 5.4 Sample prep — dispersion to a monolayer [W2 §4, W1 §3]

1. **Dose small.** CoffeeAdAstra: "do not put too many of them in the picture",
   separate with chopstick/fingers. Home quantification **heuristic, unverified**:
   ≤ ~10–20% of frame area covered, spaced ≥ ~1 particle width apart (a pinch,
   ~0.1–0.3 g at 1:1; scale up at 1:2). Judge by the outline overlay, not grams.
2. **Tray:** matte white card/paper or matte-white ceramic/metal tray; no patterns,
   no fibres/lint (brush first — lint thresholds as false particles). Metal also
   reduces static vs plastic (**unverified**, W2 §4.2).
3. **Monolayer:** grind/sprinkle onto the tray spread thin (Gagné: sprinkle with
   two fingers from a foot or two above, small amount per second, moving around;
   remove chaff with a torn Q-tip — chaff matters). Roll/tilt in small circles,
   tap the edge gently so shards settle flat and roll apart; tease clumps apart
   with chopstick/toothpick; tweezers for stacked doubles. This is ISO 13322-1's
   "appropriately dispersed and fixed" (preview structure, W2 §1).
4. **Static/clumping (rank-1 pitfall, §10):** grinding charges grounds
   electrostatically; fines clump disproportionately and clumps photograph as
   single coarse particles. Home mitigations: metal tray/tools instead of plastic,
   anti-static brush, touch tray to a grounded object, rest the dose ~1 min.
   Do **not** add water/ionizer to the *measured* sample unless validated — it
   changes the sample. If clumps survive, re-spread; do not rely on watershed.
5. **Settle & shoot:** wait for motion to stop; calibration frame (§5.5), then
   3–5 frames per spread (shift tray slightly between frames), then **re-disperse
   and repeat** for reproducibility (§9).

### 5.5 Calibration — per session, per scale [W2 §5, W1 §3 step 4]

Best: a stage micrometer/calibration slide (0.01 mm divisions) on the tray,
photographed with the same settings. Acceptable substitute: steel-ruler mm
divisions, or a coin measured across its flat dimension excluding
thickness/shadow (their manual's warning). Formula:
`µm/px = known_length_µm / length_px`, measured over ≥1,000 px. **Valid only at
that focus distance/reproduction ratio** — recalibrate per scale and whenever the
camera moves; macro magnification drifts with focus and is the most likely silent
error. Across-frame check: reference at centre and corners/edges; if corner µm/px
or sharpness deviates >~1–2% from centre (**heuristic, unverified thresholds**),
restrict analysis to the inner ~70% crop and say so in the output. One empty-tray
frame per session serves as flat-field/gradient reference for thresholding.

### 5.6 How many particles / frames [W2 §4.6, W1 §3 step 10]

Aim **≥1,000 detected particles per grind setting** across all frames at that
scale; ≥300 is a bare MVP floor (**heuristic, unverified** — ISO Annex A derives
N from width and target error, preview only; CoffeeAdAstra flags small-number
Poisson error as limitation #1 and routinely merged ~15,000 particles). Never
quote a by-number D90 from a few hundred particles. At 1:1's small FOV this takes
many frames — the wide scale exists partly to buy N.

### 5.7 Two-scale strategy — and the concatenation warning [W2 §2.3]

| Scale | FOV | Reliable cutoff (≥10 px) | Role |
|---|---|---|---|
| Close-up 1:1 | 23.5 × 15.7 mm | ≥30 µm (≥61 good) | fines + espresso main peak |
| Wide 1:2 | 47 × 31 mm | ≥61 µm (≥122 good) | boulders, coarse filter, N per frame |

⚠️ **Do not naively concatenate counts from both scales.** Different cutoffs and
different sampled areas bias a merged number distribution. Correct stitching (if
ever implemented) is per-size-class count *per mm² imaged*, each scale used only
above its own cutoff — **unverified as a solved problem** (W2). MVP: report the
two scales as separately cutoff-labelled distributions, or pick one scale per
brew method (espresso → 1:1; filter/coarse → 1:2) and always state the cutoff µm.
This copies the lab two-camera DIA principle (W1 §1.8): one magnification loses
fines, the other loses the coarse tail.

## 6. Image pipeline, step by step

Reference workflow in ImageJ/Fiji terms; the Blood app reimplements the same
stages (feasibility §8) [W2 §6].

1. **Grayscale.** Grounds-on-white separates in luminance (RGB→gray weighted
   0.299/0.587/0.114 or plain mean). Keep colour only for the human outline check.
   Very light blond roasts on white have least luma contrast; a saturation/darkness
   fallback is **unverified**.
2. **Threshold (global/Otsu, fixed per session).** Start with Otsu (global,
   histogram-based), then visually verify on the outline overlay for every grind
   type. Uneven illumination breaks any global threshold position-dependently —
   fix the light first (empty-tray frame, §5.5), then consider background division
   or local/adaptive thresholding (**standard practice, unverified for grounds
   specifically**). Note: Gagné's app had a 58% default threshold mentioned in a
   comment; its exact definition is manual-only and `unverified` (W1 §3 step 5).
3. **Morphology / speck removal (write it, §8).** Tiny 3×3 separable passes to
   remove dust/fibre specks before labelling; keep structuring elements tiny (W3 §2).
4. **Connected components (write two-pass union-find or stack BFS).** Reject
   border-touching objects (step 6). Well-understood; W3 estimates the labeller
   at ~150–250 lines (estimate, not commitment).
5. **Touching particles — watershed with restraint.** ImageJ watershed cuts a
   1-px line through narrow necks (Euclidean-distance-map ultimate eroded points
   dilated to watershed lines). Coffee shards are angular, so watershed both
   under-splits clumps and over-splits single elongated shards. Policy: spread
   better (§5.4) → watershed as cleanup only → quantify the touching fraction in
   the outline check; if >~10% of area is in multi-particle blobs (**heuristic,
   unverified**), re-shoot. Gagné's own splitter (darkest-seed / bright-edge path
   test, W1 §3 step 6) is the alternative prior art. Watershed is the hardest
   module in Blood (§8) and is **v2, not MVP** (W3 §4: ship clumps flagged, not split).
6. **Edge exclusion.** Ignore particles touching the image edge (ImageJ "Exclude
   on edges"; ISO asks the same question, §8.2–8.3 of the preview). Edge-cut
   particles are biased small so they are reported as excluded count, not silently
   included.
7. **Size definitions — report both, headline one.**
   - **Area-equivalent (projected-area) diameter** `d_eq = √(4A/π)` — headline:
     it is what the silhouette directly measures, robust for angular shards, and
     closest to CoffeeAdAstra's projected-surface basis.
   - **Feret (max caliper)** — longest distance between any two boundary points,
     plus MinFeret. Tracks the longest axis; for elongated shards it systematically
     overstates "size" vs area/sieve behaviour. Report as shape/length diagnostics
     (v2 in Blood, needs a convex hull — W3 §4), never silently as "the diameter".
   - Neither equals a sieve aperture for shards (§4).
8. **Minimum-size cutoff in px AND µm.** Discard below the 10-px-across equivalent:
   `A_min = π·(10/2)² ≈ 79 px²` (77 px² if the cutoff is applied as ECD < 30 µm at
   1:1 — implement as `d_min_µm` per scale, W2 §6.4). **Always print the cutoff in
   µm** (30 µm at 1:1, 61 µm at 1:2) in every output. Sub-cutoff dust/fibre is
   defined away; "% fines" is "% of detected ≥ cutoff" (§4).
9. **Outline-overlay QA (mandatory).** Save an overlay PNG with counted / merged /
   split flags for every run (CoffeeAdAstra and ImageJ practice, W1 §1.9, W2 §6).
   Re-run with threshold ±a few gray levels and cutoff ±20%; if D50 moves more
   than your reporting precision, the segmentation — not the grind — is the story.

## 7. Statistics to report

Let particle *i* have diameter `d_i` (state which definition, §6.7) and count
weight `n_i`. `Q(d)` = cumulative fraction ≤ d, rising 0→100%. Interpolate
quantiles on a log-size axis between bins **[proposed in W4 §1.1: log-linear
interpolation of Q vs ln d, stated in the report]** — coffee spans decades.

### 7.1 Headline numbers (all labelled; never a bare "D50") [W4 §1, §5.1]

| Number | Basis | Why |
|---|---|---|
| **Dn10 / Dn50 / Dn90** | **by number** (native camera count) | the direct measurement; prevents silent basis-switching |
| **Dv10 / Dv50 / Dv90** | **by volume** (derived, §7.3) | comparable in *kind* to laser-diffraction headlines — still a different diameter definition (§6.7) |
| **Span** `(Dv90−Dv10)/Dv50` (state basis) | volume unless stated | normalised width of central 80%; pair with histogram (misleading for bimodal, §7.2) |
| **D[3,2]** Sauter mean `Σnᵢdᵢ³/Σnᵢdᵢ²` | surface-weighted | extraction-relevant: surface/mass ∝ 1/D[3,2]; dragged down by fines |
| **D[4,3]** De Brouckère mean `Σnᵢdᵢ⁴/Σnᵢdᵢ³` | volume/mass-weighted | dragged up by boulders; differs from D[3,2] by ~4× on espresso (below) |
| **Fines % <100 µm** | volume `Qv(100 µm)` — **of detected ≥ cutoff** (§6.8) | strongest flow/extraction lever found (Smrke et al., Kaffeemacher, W4 §4.3) |
| **Boulders % >1000 µm** | volume — proposed shorthand, §7.2 caveat | oversize tail for espresso/filter |
| **Main-peak mode** (+ fines peak present?) | volume, log bins, bin width stated | shows whether the setting actually moved the main peak |

Also export (not headline): Ds50 (surface median), per-bin number/surface/volume
tables, full curve — so any cutoff can be recomputed (W4 §5.3).

**Why Dn ≠ Dv (the single biggest trap, W4 §1.2, W1 head warning):** image
analysis counts particles; laser diffraction reports volume. `Dv50 > Ds50 > Dn50`
essentially always for a wide distribution, and the gap grows with width. A
camera app printing its number-median as "D50 ≈ 150 µm" will look ~2× finer than
a laser "Dv50 ≈ 300 µm" for the *same* grounds. Beanloom states it plainly: "You
cannot compare their D50 directly with Beanloom's D50"
(https://beanloom.app/guides/measure-coffee-grind-size-from-photo). Kaffeemacher
itself defines x50 once by count and once by volume in the same article (W4
headnote) — define every number in our report.

### 7.2 Modes, fines, boulders — caveats [W4 §1.4–1.5]

- A mode is a peak of the *incremental* curve; its position depends on weighting
  **and** on density-vs-d vs density-vs-ln d. Coffee is characteristically
  **bimodal**: fines peak ~25–70 µm (Kaffeemacher: fine peak typically 30–70 µm)
  plus a main peak that moves with setting while the fines peak stays put. State
  binning whenever a mode is quoted. Span misleads when Dv10 sits in the fines
  peak and Dv90 in boulders — always pair span with the histogram.
- Fines %<100 µm is the dominant coffee convention (Smrke et al. volume share
  <100 µm; Kaffeemacher valley near 100 µm). Other cutoffs (<50, <200, <500 µm)
  measure different tails — report the cutoff with the number. From a photo this
  is always "% of detected ≥ cutoff below 100 µm" (§4, §6.8); at 1:2 (cutoff
  61 µm) the <100 µm band is only partially observed.
- Boulders % >1000 µm is common shorthand; W4 **[proposes]** also exporting
  ">2× main-peak mode", because for French-press grinds >1000 µm is the main
  population, not outliers.
- Kaffeemacher's "60% Coarse Peak Width" (range containing 60% of >100 µm coarse
  mass; >~300 µm associated with "scattered" taste in their >70-grinder tests)
  — exact percentile endpoints **not stated in fetched text, [unverified]**;
  if adopted, define explicitly (W4 proposed form in annex).

### 7.3 Number → volume conversion and its assumptions [W4 §2]

```
w_i(volume)  ∝ n_i · d_i³        Qv(d) = Σ_{d_i≤d} n_i d_i³ / Σ_all n_i d_i³
w_i(surface) ∝ n_i · d_i²        Qs(d) = Σ_{d_i≤d} n_i d_i² / Σ_all n_i d_i²
```

(π/6 and π cancel.) Assumptions — **all printed with results** (§7.5):
1. Same shape factor at every size (false for coffee: flakes vs chunks; error
   grows with span). 2. Same density/porosity for fines and boulders.
3. Measured `d` (area-equivalent) is the equivalent-sphere diameter — using
   max-Feret instead inflates coarse/flat particles. 4. Every counted object is
   a single particle (a touching pair segmented as one becomes a fake boulder,
   and §7.3's cube makes it dominate the volume).

**d³ sensitivity (computed in W4, re-verified §1):** one 1000 µm particle =
1,000 × 100 µm particles by volume (10³). A +10% diameter error ⇒ +33% volume
weight. For a *lognormal-only* population, Hatch–Choate shifts medians by
`ln Dg,V = ln Dg,N + 3·ln²σg` (σg=1.8 ⇒ Dv50/Dn50 ≈ 2.8×) — **do not apply to
bimodal coffee**; use direct d³ reweighting of measured particles.

### 7.4 Models — when each fits, when it doesn't [W4 §3]

| Model | Form | Coffee verdict |
|---|---|---|
| Lognormal | `Φ((ln d − μ)/σ)`; report median, σg | Good for a *single* mode. One lognormal cannot represent bimodal coffee; a 2-component mixture (fines + main) is the natural form **[proposed, optional]** (Bora & Briesen 2026: one characteristic diameter "insufficient" for bimodal coffee PSD) |
| Rosin–Rammler (Weibull) | `Q = 1 − exp(−(d/d′)ⁿ)`; d′ = d63.2, n = uniformity | Standard for coarse comminution; can describe the main peak if fitted above ~100 µm, but one RR misses the fines peak (predicts too few fines) |
| Gates–Gaudin–Schuhmann | `Q = (d/k)ᵐ`, 100% at top size k | Textbook: better for fine distributions; hard cap at k is wrong for boulder tails; log–log linearity fails across a bimodal valley |

Fit-quality check **[proposed — no coffee-specific standard found]**: fit on the
stated weighting over a stated range (e.g. 5–95% of Q); report RMSE and max
|Qfit − Qdata| in percentage points plus predicted-vs-observed Dv10/50/90;
overlay curve on data; never extrapolate. If RMSE > ~3 pp or Dv50 error > ~5%,
label "descriptive only". **Empirical quantiles are primary; models secondary.**
Indicative brew ranges (practitioner compilations, **not** a standard, bases
vary — W4 §4.1): espresso ~180–400 µm, pour-over/filter ~400–1000 µm,
French press ~690–1400 µm. Treat as sanity checks, not acceptance limits.

### 7.5 Mandatory report footer (every report, no exceptions) [W4 §6, W2 §6]

N particles counted (+ rejected/clumped), N images, µm/px + how calibrated,
**minimum size counted (µm and px)**, **diameter definition**, **headline
weighting (number/volume/surface)**, binning + quantile interpolation, scale
(1:1 or 1:2) and any crop restriction, sample protocol (sprinkle/dispersion,
edge-exclusion rule), grinder/setting/coffee/dose. No number without its basis
is a valid number. Charts: cumulative-by-volume Qv(d) on a log µm axis with
Dv10/50/90 markers and a 100 µm line, overlaid per setting; plus log-bin volume
histogram (state bin width, e.g. √2 series) — the only chart where bimodality
shows. Number-basis curves live in export/details, not on the headline chart
**[proposed, W4 §5.2]**.

### 7.6 Worked examples (from W4; re-verified in §1)

- **Toy (computed):** 1,000 × 100 µm + 1 × 1,000 µm → 99.9% fines by number but
  50/50 by volume; Dn50 = 100 µm, **D[3,2] = 182 µm, D[4,3] = 550 µm**. One
  "average" hides everything.
- **Published espresso (Mo et al. 2023, via Coffearium secondary summary —
  primary table not fetched, W4 §4.2 [S13]):** D[3,2] = 81.0 µm, D[4,3] = 308 µm,
  volume <100 µm = 29.21%. Drip filter in the same table: D[3,2] = 214 µm,
  D[4,3] = 673 µm, <100 µm = 9.7%. Lesson: D[3,2] ≪ D[4,3] (factor ~3–4) is the
  signature of bimodality, and even drip carries ~10% volume below 100 µm.

Uncertainty honesty (W4 §6): bin-fraction SE ≈ √(p(1−p)/N) — at N=1,000, SE is
1.6 pp at p=50% but 22% *relative* at p=2%. Volume-weighted tails are worse:
effective N for Dv90/boulders-% is the count of *large* particles, not total N
(W4 proposes bootstrap CIs and printing tail counts). Calibration error scales
all µm values linearly; volume fractions are invariant to a *uniform* scale
error, but fixed cutoffs (100/1000 µm) are not (W4 §6.4).

## 8. Blood feasibility and architecture

**Verdict (W3): feasible as a CLI-first laptop app in pure Blood with the CV core
written by us; not feasible as a turnkey GUI + RAW + tethering app without
significant own/FFI work.** Dominant risk is maturity, not capability: Blood is
self-described early pre-alpha, no backward compatibility before 1.0, daily
releases (v0.0.19 first public 2026-12-22 → **v0.0.26 on 2026-12-28 — pin this**),
outside PRs not taken (W3 §1). Pin the exact toolchain per project and vendor deps.

### 8.1 EXISTS vs MISSING (summarised from W3 §2; ✅ = spike-run)

| Need | Status |
|---|---|
| JPEG decode/encode (incl. progressive, scaled decode), PNG decode/encode, GIF/WebP/BMP/QOI/PPM/TGA/TIFF | **EXISTS ✅** (pure Blood `pkg/image`) |
| Resize/crop/resample, LOD previews | EXISTS |
| Flat `Vec<u8>` RGBA raster idiom, `simd`, `std.math` f32/f64, tasks/threads | EXISTS ✅ (no 2D-array/NumPy type — write own flat-buffer structs) |
| CSV (`pkg/csv`), JSON (`std/json`), Markdown *text* output (own template; `pkg/md` parses, doesn't generate), atomic file writes, subprocess (`std.sys.Process`) | EXISTS (CSV adjacent-not-spiked; manual string-building fallback) |
| Pixel caps | EXISTS with footgun: default 32,000,000 px < any full-res X-T6 frame (39,814,656 px, §1); pass `Caps { max_pixels: 67_108_864 }` |
| Grayscale/blur/levels primitives | PARTIAL (`pkg/color` per-pixel luminance/levels; blur/convolution to write) |
| Otsu/adaptive threshold, morphology, connected components, distance transform, watershed | **MISSING — write it** (watershed = hardest, ~300–600 lines per W3 estimate) |
| EXIF orientation | MISSING explicitly ("deliberately not applied") — write APP1 parser (~100 lines est.) or mandate upright shots |
| Charts/plots | MISSING as library — draw own rects/lines into an RGBA buffer → PNG (recommended), or hand-write SVG text; `ui.canvas` caps strokes (256/canvas) |
| Native GUI (`pkg/ui`) | EXISTS on paper, risky: Linux needs Clang 19+, Vulkan, wgpu-native v29 (absent on W3's machine, not run); TUI and Wasm UI also not run. **CLI-first MVP avoids it** |
| File dialogs | API exists, **Unsupported on Linux** — fallback CLI args |
| Fujifilm RAF RAW decode | **MISSING** (no RAF/DNG/CR2/NEF in `Format`; LibRaw/dcraw wrappers `unverified`, no spike) → shoot JPEG |
| Camera/USB tethering (PTP) | **MISSING** (libgphoto2 FFI or `gphoto2` subprocess both `unverified`) → import from card/folder |
| FFI to C / C++ | Mechanism EXISTS (`extern service`, c_sources/libs; zlib + OpenBLAS patterns proven); OpenCV is C++ → needs own C shim, `unverified` |

Nothing marked MISSING may be assumed to exist under any invented name (W3 §2).

### 8.2 Architecture: CLI-first, pure core, I/O at the edges [W3 §4]

One package (`psd`), deps `image` + `csv` (JSON via std). Pure functions
take/return buffers (no `needs`); only `main` and thin I/O wrappers declare
`needs { Fs, Stdio, Env }`. Tests feed synthetic in-memory images; services are
swapped with `provide {}`. Proposed data structures (ours, following repo idiom):

```blood
pub struct Gray   { w: u32, h: u32, px: Vec<u8> }    // 1 byte/px
pub struct Mask   { w: u32, h: u32, px: Vec<u8> }    // 0 bg / 1 fg
pub struct Labels { w: u32, h: u32, px: Vec<u32> }   // 0 bg, else particle id
pub struct Particle {
    id: u32, area_px: u64, min_x: u32, min_y: u32, max_x: u32, max_y: u32,
    sum_x: f64, sum_y: f64, perimeter_px: u64, touches_border: bool,
    equiv_diam_um: f64,              // sqrt(4*area/pi) * um_per_px
    max_feret_um: f64,               // v2 only; needs convex hull (write it)
}
```

Memory at 39.8 MP (§1): RGBA8 ~159 MB transient + Gray ~40 + Mask ~40 + Labels
~159 ≈ 400 MB peak if all coexist — decode-convert-drop per stage, reuse buffers,
or tile/crop to a calibration ROI.

| # | Module | Pure vs FFI/subprocess | Effort*/risk (W3 estimates) |
|---|---|---|---|
| 1 | `ingest` — read, inspect/decode (raised Caps), own EXIF fix, optional scaled preview | Pure (EXIF parser ours) | S / Low |
| 2 | `calibrate` — µm/px from config or measured ruler span; JSON config | Pure | S / Low |
| 3 | `preprocess` — grayscale, separable blur, Otsu, speck removal | Pure | S–M / Low–Med |
| 4 | `segment` — two-pass union-find labelling; border rejection; (v2) distance transform + watershed | Pure labelling; watershed hardest | M / Med; watershed L / **High** — keep out of MVP |
| 5 | `measure` — one pass over labels; equiv. diameter; (v2) Feret via own hull | Pure | S / Low |
| 6 | `stats` — sort (`sort_f64`), Dn/Dv quantiles, D[3,2], D[4,3], span, fines/boulders | Pure | S / Low (state interpolation convention) |
| 7 | `render` — overlay + histogram/curve PNGs drawn ourselves; optional hand SVG | Pure, no GUI lib | M / Low |
| 8 | `export` — CSV (`pkg/csv`), JSON, templated Markdown report via atomic writes | Pure | S / Low |
| 9 | `cli` — `@derive(cli.Command)` argv, progress to stderr | Pure | S / Low (spike-proven) |
| 10 | `gui` (optional v2) — `pkg/ui` headless first; needs wgpu-native/Vulkan proven | Theirs over FFI host | L / **High** on Linux until proven |
| 11 | `camera` (optional v2) — folder-watch import → libgphoto2 FFI / `gphoto2` subprocess | Subprocess/FFI (ours) | M–L / High; out of MVP |

\* S ≈ ≤2 days, M ≈ 3–7 days, L ≈ 1–3 weeks for a Blood-fluent developer, +~50%
while learning (W3 estimates, not commitments).

### 8.3 Fallback ladder (W3 §4 order)

1. **Pure-Blood MVP (start here):** modules 1–3, 5–9 pure; labelling without
   watershed; clumps flagged, not split. ~600–900 new pure-Blood lines (W3 est.).
2. **FFI to C for hot spots only:** own C shim via `c_sources` (zlib-pattern) or
   libs; realistic candidate = OpenCV watershed via C shim (C++→C, `unverified` —
   spike first). Decode FFI unnecessary (pure codecs measured fast).
3. **Subprocess segmentation:** Blood orchestrates (`Process.run`); Python
   (skimage/OpenCV) or headless Fiji returns a label map Blood measures.
   **Unverified** — needs its own spike.
4. **Reconsider the host language for the CV core** if watershed + GUI + RAW all
   become simultaneous hard requirements — honest fallback is a Python/OpenCV (or
   Rust) core with Blood at most as shell. Never let pre-alpha churn sit on the
   critical path without pinned toolchain + locked deps.

### 8.4 Half-day spike checklist (W3 §6 — executed there, restated with pass/fail)

Ground truth fixed in advance: 200×120 synthetic, white bg, two dark discs
(r=30 @ (60,60), r=20 @ (140,60)) → exactly **4,054** dark pixels at threshold 128.

| Step | Pass criterion | Result (W3, 2026-12-29) |
|---|---|---|
| 1 Install toolchain | `blood --version` prints a version | ✅ `blood 0.0.26`; Clang 23.1.5 miscompile warning recorded as risk |
| 2 Hello project | `blood new` + `blood run` prints greeting | ✅ |
| 3 Add image dep | `package.blood` gains image dep; `blood check` clean | ✅ (pinned to release tag) |
| 4 Probe + decode PNG | format/dims match file, raised Caps | ✅ `200x120 Format.Png` |
| 5 Threshold in Blood | dark count == 4,054 | ✅ exactly 4054 |
| 6 Decode JPEG identically | same image/dims, count within JPEG tolerance | ✅ `Format.Jpeg`, dark=4054 (synthetic was forgiving) |
| 7 Write result back | valid PNG out | ✅ 612-byte PNG 200x120 |
| 8 Scale sanity | 24 MP JPEG (6000×4000) decodes, completes in seconds | ✅ 0.20 s wall — with Clang-miscompile caveat; timings order-of-magnitude only |

**Not done (next half-day, W3 §6 step 9) — pass criteria:** (a) union-find
labeller finds exactly 2 particles, areas π·30²≈2827 / π·20²≈1257 within 2%;
(b) `blood pkg add csv` emits the two particle rows as diffable CSV;
(c) `pkg/ui` headless smoke passes or a concrete wgpu install path is documented;
(d) FFI spike: `examples/c-library` test passes, then a one-function C shim
returns a thresholded mask callable from Blood tests, pricing the OpenCV fallback.

Install/run (W3 §3): `curl -fsSL https://blood-lang.org/install.sh | sh`, then
`blood new hello && cd hello && blood test && blood run`;
`blood pkg add image`, `blood pkg add csv`. Linux x86-64 needs glibc 2.27+,
Clang 16+, Haswell/Zen+. Heed the toolchain's Clang warning (§8.4 step 1):
upgrade to Clang 23.1.8+ or set `BLOOD_CC` before trusting optimized builds.

## 9. Validation plan

[W2 §7 + W4 §5.4, §6; acceptance labels preserved]

1. **Known-size particles (accuracy):** monodisperse glass/steel beads or
   NIST-traceable microspheres at ~100/300/600/1000 µm (note: NIST SRM glass
   beads top out at 40 µm — too small for coffee scales). Spread, photograph, run
   pipeline: recovered mean ECD within a few % of certificate (**acceptance
   threshold unverified — set from your bead results**; ISO §11
   reference-materials/qualification is this step formalised, preview only).
2. **Sieve fractions (ecological validity):** sieve one dose through a stack
   (e.g. 200/400/600/800/1000 µm), photograph each fraction: PSDs mostly inside
   their band, with Feret_max ≥ band and d_eq ≤ band expected for shards —
   tail disagreement is shape information, not necessarily pipeline error.
   Remember sieve ≈ width (§3): expect and document an offset vs d_eq.
3. **Repeatability:** re-photograph the *same* spread 3× (reposition camera
   between shots) → segmentation + scale variance only.
4. **Reproducibility:** re-disperse a fresh dose from the same grind 3× → prep
   variance on top. Expect (3) ≪ (4); if not, fix prep/calibration first.
   Report spread of Dn/Dv quantiles across 3+3, not a single shot.
5. **Scale sanity:** ruler divisions must read 1.000 mm in every frame zone used
   before any grind is measured that session (§5.5).
6. **Setting-comparison acceptance [W4 proposed — home-user rule, not a cited
   standard]:** ≥3 repeats per setting (fresh grind each), accept a comparison
   only if **Dv50 CV ≤ 5%** and fines-% range ≤ 5 pp across repeats; otherwise
   re-sample (more particles / better spreading). Never compare settings
   differing by less than repeatability noise; show error bars. (For scale,
   UC Davis drip medians were reported at CV ≈ 0.3–6.6% — **[secondary]** in
   W4 [S26], primary table not fetched.)

## 10. Pitfalls ranked

Merged ranking from W2 §8 + W1 + W4 §6 (W2 order preserved for 1–4):

1. **Clumping/static + under-spreading** — reads as fake boulders; software
   cannot reliably undo it. Prevent at prep (§5.4); watershed is cleanup only.
2. **Touching/overlapping particles** — merge into one blob (fake boulder, then
   d³-amplified, #6); fines stuck to boulders skew counts/sizes (W1 forum/Gagné).
   Watershed over-splits elongated single shards and under-splits clumps.
3. **Fines below cutoff** — sub-10-px particles erode/vanish in thresholding and
   JPEG; "% fines" silently becomes "% of ≥ cutoff" (W2 §2.3, §6.4).
4. **Shadows / uneven light / vignetting / specular holes** — one global
   threshold gets position-dependent bias; oily dark-roast glints punch holes
   that split one particle into arcs (§5.3, §6.2).
5. **JPEG processing moves edges** — in-camera Clarity/Texture/Grain/sharpening
   and noise reduction corrupt thresholding (magnitude `unverified`, W2 §2.4);
   demosaic/JPEG blur erodes <10 px outlines. Shoot neutral, processing off.
6. **d³ amplification** — +10% diameter error ⇒ +33% volume weight; one fake
   1000 µm clump outweighs 1,000 true 100 µm fines by volume (§7.3, §7.6).
7. **Comparing Dn50 to literature Dv50 (or any bare "D50")** — different
   weighting *and* diameter definition; expect Dn50 ≈ 150 µm vs Dv50 ≈ 300 µm
   for the same grounds (§7.1). Also: bin width ≠ pixel scale ≠ detection limit
   ≠ accuracy (W1 §5 Avoid-1: ParticleGo/Omni/phone-app number-soup).
8. **Focus-distance drift invalidates calibration** + tilted camera keystone +
   corner distortion (§5.5). Recalibrate per scale/position.
9. **Too few particles** — Poisson noise on tails; Dv90/boulders effective N is
   the large-particle count (§7.6). Omni-style 400–800/single-frame and
   "best frame = highest count" selection are the cautionary tale (W1 §1.3).
10. **Background junk** — fibres, lint, chaff, dust counted as fines; brush the
    tray, remove chaff, min-area cutoff, outline audit (§5.4, §6.9).
11. **Treating tasting correlations as validation** — e.g. Kaffeemacher's
    >300 µm peak-width "scattered taste" (their lab correlation, §3) is
    reporting inspiration, not metrology. Likewise encode no burr-type
    stereotype: W4 found no verified universal flat-vs-conical rule (§12).

## 11. Build roadmap — MVP → v2 (each step = one testable deliverable)

**MVP (pure Blood, CLI, JPEG, no watershed, no GUI):**

1. Pinned-toolchain skeleton — `blood 0.0.26` project, `image`+`csv` deps locked;
   imports a real full-res X-T6 JPEG under the raised cap (39,814,656 px) and
   round-trips a PNG. *Test:* §8.4 steps 1–8 pass on a real X-T6 file;
   upright/EXIF behaviour recorded.
2. Calibration — µm/px per session+scale from a measured in-plane span, stored
   as JSON config; centre-vs-corner check with optional inner-crop restriction.
   *Test:* ruler reads 1.000 mm in every used zone (§9.5).
3. Preprocess — grayscale + separable blur + Otsu + speck removal.
   *Test:* synthetic discs → 4,054 dark px (W3 spike); blond/dark roast spreads
   pass outline QA at fixed per-session threshold.
4. Labelling (no watershed) — two-pass union-find, border rejection, clumps
   flagged. *Test:* exactly 2 labels on the spike image, areas within 2%
   (W3 §8.4-9a criterion); touching fraction reported per real spread.
5. Measure — area-equivalent diameter, edge exclusion, `d_min` applied in px
   **and** printed in µm per scale (30 µm @1:1, 61 µm @1:2). *Test:* bead
   recovery within the §9.1 threshold set from bead results.
6. Stats — Dn10/50/90 + Dv10/50/90 (labelled), D[3,2], D[4,3], span, fines/boulders
   with cutoffs, modes with binning stated. *Test:* toy example reproduces
   Dn50=100, D[3,2]=182, D[4,3]=550 µm (§7.6); interpolation convention unit-tested.
7. Render + export — overlay PNG with flags, cumulative + log-bin histogram PNGs
   (our own drawing), CSV/JSON/Markdown report with the §7.5 footer complete.
   *Test:* a report regenerated from exported bin tables reproduces every headline.
8. Validation gate — beads (§9.1) + sieve fractions (§9.2) + repeatability vs
   re-dispersion 3+3 (§9.3–4) recorded against the **[proposed]** Dv50 CV ≤5% /
   fines-range ≤5 pp acceptance rule. *Test:* written pass/fail per criterion.
9. Two-scale reporting — 1:1 and 1:2 runs reported as separately cutoff-labelled
   distributions (no concatenation). *Test:* same grind at both scales; overlap
   band (≥61 µm) distributions agree within §9 repeatability; stitching decision
   documented, not assumed (§5.7).

**v2 (each behind its own spike gate):**

10. Watershed — distance transform + watershed in pure Blood, or FFI C shim /
    subprocess segmentation (§8.3). *Test:* touching-fraction and D50 shift
    before/after on clustered espresso spreads; over-split rate on single shards.
11. Feret diagnostics — max/min Feret via own convex hull, reported beside d_eq.
    *Test:* hull Feret on synthetic rectangles/needles within px tolerance.
12. Optional GUI/TUI — only after `pkg/ui` headless tests pass **and** a native
    window runs on the target laptop (wgpu-native v29 + Vulkan present).
    *Test:* window opens, file-dialog fallback is CLI args on Linux.
13. Optional RAW/tethering — LibRaw/dcraw or libgphoto2/gphoto2 spike first;
    folder-watch import before any USB work. *Test:* one RAF decoded / one PTP
    import on the target machine, or the spike documents why not.
14. Optional model fits — lognormal mixture / Rosin–Rammler with the §7.4
    fit-quality labelling. *Test:* reported RMSE/max-pp and Dv errors on a
    bimodal sample; "descriptive only" labelling fires when thresholds trip.

## 12. Open questions / unverified list (consolidated; hedges preserved)

**Standards (all preview/title-level in the annexes):**
- ISO 13322-1:2014 full text paywalled — structure/scope from preview only;
  exact current wording of the "< ~1 order of magnitude" width caveat
  `unverified` (W2 §1, §9). Clause-level rules for edge particles/segmentation
  beyond preview structure likewise unverified.
- ISO 9276-1 / 9276-2: titles/scopes fetched, clause-level reporting rules
  `unverified`; ISO 13320 laser-diffraction language via sample/search (W4 §5.3, §8).

**Vendor / prior-art claims not to be repeated as specs:**
- DiFluid Omni and coaster weighting basis `unverified` (not stated on scraped
  pages); Omni other-storefront prices differ, `unverified`, not used; meaning
  of Omni "1 µm resolution" beside the 100 µm floor is W1's reading (bin/report
  resolution), not a vendor statement of detection (W1 §1.3).
- LeBrew ParticleGo weighting, true range `unverified`; "5 µm" statements
  internally inconsistent (§3); no independent test found.
- GrindLab / coffeegrind.app method, weighting, resolution floor, validation
  `not stated on scraped page` / `unverified`; GrindLab targets are listing claims.
- Beanloom limits are self-stated ("not validated for physical accuracy") (W1 §1.10).
- Kaffeemacher taste correlations (incl. >300 µm peak width) `unverified`
  independently; exact "60% Coarse Peak Width" endpoints `unverified`.
- Gagné `coffeegrindsize`: no independent validation found (`unverified` any
  exists); 58% default-threshold definition manual-only `unverified` (47.2 MB
  manual PDF failed scrape, HTTP 413); sub-pixel brightness model coded but
  deliberately not enabled pending tests (W1 §3).
- Laser/DIA cost `not stated` on scraped lab pages.

**Imaging heuristics (all `unverified` in W2 unless noted):** f/8 aperture;
magnitude of Clarity/Texture/Grain edge corruption; crossed-polarizer benefit on
grounds; dose/coverage ≤10–20% and ≥1-particle-width spacing; N ≥1,000 target /
≥300 floor; corner >1–2% → 70% crop thresholds; >~10% multi-particle area →
re-shoot; metal-tray static reduction; blond-roast saturation fallback;
adaptive/local threshold and background division effectiveness on grounds;
2:1 extension-tube row; bead acceptance threshold (set from results);
exact N from ISO Annex A (preview only).

**Two-scale stitching:** `unverified` as a solved problem (W2 §2.3) — per-mm²
per-class stitching is a design requirement, not a result. Disagreement to note:
W4 §6.3 phrases minimum detectable size as ~2–3 px (detection), W2 requires
≥10 px for *measurement* (§5.2) — synthesis follows W2 for sizing; the 2–3 px
figure must not be used as a sizing cutoff.

**Annex discrepancies found by W5 (flagged, not silently fixed):**
- W2 §1 calls the Omni a "near-infrared sensing instrument"; W1 §1.3 (detailed
  scrape) says PSD uses a 2-D imaging sensor and NIR is the *separate roast-colour*
  channel, "not PSD". Synthesis follows W1; W2's phrase appears conflated.
- W4 §1.3 prints the moment-mean formula with a typo in the denominator
  exponent (`D[p,q] = sum(n_i d_i^p) / sum(n_i d_i^f)` — the `f` should be `q`);
  the D[3,2]/D[4,3] table formulas beside it are correct and are the ones used
  in §7.1.
- W3 left the X-T6 pixel count "unverified in W3" / "~40 MP"; W2's primary-source
  numbers resolve it (39,814,656 recorded px, §1) — the load-bearing fact
  (default cap exceeded, hard cap OK) holds either way.
- Brief §8 wording orders the fallback ladder pure → subprocess → FFI; W3 §4
  orders pure → FFI → subprocess (§8.3). Synthesis follows the annex (W3).
- Brew central-size ranges differ by source (W4 espresso ~180–400 µm vs
  Kaffeemacher typically 200–300 µm vs Sympatec single-sample x50=212 µm):
  indicative/sample values, not a standard (W4 §4.1).

**Statistics / coffee claims:**
- Mo et al. table (D[3,2]/D[4,3]/fines) is **[secondary]** via Coffearium;
  primary table not fetched. UC Davis medians 770/928/1115 µm **[secondary]**,
  not fetched directly. Lockhart et al. (Matter 2020) search-level only.
- No verified universal flat-vs-conical burr rule — opposite generalisations in
  unfetched blogs are `unverified — do not use` (W4 §4.4); one sourced
  Forté-vs-Lido example only. Fines migration in a percolation bed is *not
  established* (Mo/Coffearium contra-evidence, W4 §4.3) — do not present as fact.
- **[Proposed]** items (ours, not standards): log-linear quantile interpolation;
  2-component lognormal mixture; model fit thresholds (RMSE >~3 pp / Dv50 >~5%);
  number-curves-off-headline-chart; Dv50 CV ≤5% + fines range ≤5 pp acceptance;
  boulders ">2× mode" export; W60 coarse-width definition; bootstrap CIs.

**Blood (W3 §7):** native `pkg/ui` window on Linux not run (no wgpu-native);
`ui.web` and `tui` not run; FFI to OpenCV (C shim), LibRaw, libgphoto2 — mechanism
exists, no binding built; subprocess fallbacks (`gphoto2`, `zenity`, Python
segmentation) not spiked; X-T6 RAF flavour and JPEG EXIF orientation behaviour
not verified in W3 (test on real files, roadmap step 1); spike timings are
synthetic-image, single-laptop, Clang-23.1.5-miscompile-warned — order-of-magnitude
only; blood-lang.org benchmark claims are the project's own, `unverified`
independently; star/issue counts are a 2026-12-29 snapshot — re-check before
quoting; module effort estimates are W3 estimates, not commitments.

**Retrieval failures recorded in annexes (not used):** Gagné manual PDF
(HTTP 413, 47.2 MB); Medium laser-vs-imaging comparison (404); Mettler-Toledo
sieve page (406, Retsch PDF used instead). Search-only names deliberately not
relied on: DOSE app, a 2026 EngrXiv Fiji preprint, a Reddit DIY thread (W1 §6).

## 13. Sources

The 4 seed URLs: https://coffeeadastra.com/2019/04/07/an-app-to-measure-your-coffee-grind-size-distribution-2/ ·
https://lebrewtech.com/products/particlego-coffee-particle-size-analyzer ·
https://digitizefluid.com/pages/particle-analyzer-tool ·
https://kaffeemacher.de/en/blogs/coffee-knowledge/coffee-particle-distribution
— plus https://github.com/anomalyco/blood (project constraint) and every other
URL actually used by W1–W4, deduplicated below (host-variant duplicates and the
three failed retrievals in §12 excluded; snippet-only sources are included as
cited in the annexes with their hedges).

1. https://alex870521.github.io/AeroViz/theory/lognormal
2. https://app.fujifilm-dsc.com/en/manual/x-t6/technical_notes/spec
3. https://apps.apple.com/us/app/grindlab/id6754118114
4. https://arxiv.org/html/2305.03911v2
5. https://bangslabs.com/product-category/size-standards/nist-traceable-particle-size-standards/
6. https://beanloom.app/guides/measure-coffee-grind-size-from-photo
7. https://beansandbarista.com/blog/coffee-grind-size-chart
8. https://blood-lang.org
9. https://blood-lang.org/install.sh
10. https://cdn.standards.iteh.ai/samples/51257/e5956ce29c644e71ad37738bd690a3cf/ISO-13322-1-2014.pdf
11. https://cdn.standards.iteh.ai/samples/69111/ae231f15f03341da9699f3ca7d3e8dcd/ISO-13320-2020.pdf
12. https://coffearium.org/entries/particle-size-and-fines.md
13. https://coffearium.org/entries/particle-size-and-fines/
14. https://coffeeadastra.com/2019/04/07/an-app-to-measure-your-coffee-grind-size-distribution-2/
15. https://coffeeadastra.com/2019/05/27/seasoning-grinder-burrs-and-grind-quality-2/
16. https://coffeegrind.app
17. https://cupengineering.com/wiki/grind-size
18. https://digitizefluid.com/blogs/difluid-resources/omni-complete-guide
19. https://digitizefluid.com/en-at/products/difluid-particle-analysis-coaster
20. https://digitizefluid.com/pages/coffeeos
21. https://digitizefluid.com/pages/particle-analyzer-tool
22. https://digitizefluid.com/products/omni
23. https://en.wikipedia.org/wiki/Macro_photography
24. https://evidentscientific.com/en/insights/breaking-down-the-technical-cleanliness-workflow-part-2
25. https://fujifilm-x.com/en-gb/learning-centre/fujifilm-macro-lens-guide
26. https://fujifilm-x.com/en-us/products/cameras/x-t6/specifications
27. https://github.com/anomalyco/blood
28. https://github.com/Coffee-Grind-Distribution/coffee-grind-distribution
29. https://github.com/ffangelini/particle-size-distribution-app/issues/1
30. https://github.com/jgagneastro/coffeegrindsize
31. https://home-barista.com/grinders/coffee-particle-size-distribution-poor-mans-approach-t28894.html
32. https://honestcoffeeguide.com/coffee-grind-size-chart/
33. https://horiba.com/usa/scientific/products/particle-characterization/particle-education/understanding-and-interpreting-particle-size-distribution-calculations
34. https://horiba.com/usa/scientific/technologies/image-analysis-of-particles/particle-image-analysis
35. https://imagej.net/ij/docs/menus/analyze.html
36. https://imagej.net/imaging/annotating-images
37. https://imagej.net/imaging/particle-analysis
38. https://imagej.net/imaging/watershed
39. https://iso.org/standard/51257.html
40. https://iso.org/standard/57641.html
41. https://kaffeemacher.de/en/blogs/coffee-knowledge/coffee-particle-distribution
42. https://labcanvas.com/blog/analyze-particles-imagej.md
43. https://labcanvas.com/blog/imagej-scale-bar-set-scale
44. https://labcanvas.com/blog/watershed-touching-particles
45. https://labcanvas.com/tools/nanoparticle-size-tem
46. https://learnopencv.com/otsu-thresholding-with-opencv/
47. https://lebrewtech.com/blogs/particle-size/particlego-a-complete-revolution-in-coffee-particle-analysis-for-perfect-brews-1
48. https://lebrewtech.com/products/particlego-coffee-particle-size-analyzer
49. https://link.springer.com/article/10.1007/s00603-016-1131-9
50. https://link.springer.com/doi/10.1007/s10035-022-01278-8
51. https://malvernpanalytical.com/en/learn/knowledge-center/application-notes/an121220distributionofcoffee
52. https://malvernpanalytical.com/en/learn/knowledge-center/application-notes/AN150601RapidMeasurementOfCoffeePSD
53. https://malvernpanalytical.com/en/learn/knowledge-center/whitepapers/wp120620basicguidepartchar
54. https://microtrac.com/files/443019/coffee-grounds-particle-size-and-image-analysis-for-quality-control.pdf
55. https://microtrac.com/files/97980/particle-measurement-of-coffee-powder-with-dynamic-image-analysis.pdf
56. https://millops.community.uaf.edu/amit-135/amit-135-lesson-3/
57. https://myscope.training/Concepts_Nyquist_Sampling
58. https://onlinelibrary.wiley.com/doi/full/10.1111/jfpe.70645
59. https://pmc.ncbi.nlm.nih.gov/articles/PMC10920694/
60. https://pmc.ncbi.nlm.nih.gov/articles/PMC11402325/
61. https://pmc.ncbi.nlm.nih.gov/articles/PMC7536440/
62. https://raw.githubusercontent.com/jgagneastro/coffeegrindsize/master/Help/coffee_grind_size_summarized_manual.pdf
63. https://rmckeon.medium.com/particle-analysis-by-difluid-omni-c2c49f3bfd2b
64. https://sciencedaily.com/releases/2020/01/200122110447.htm
65. https://sciencedirect.com/science/article/pii/B978012803520700013X
66. https://sheets.arte-soft.com/en/learn/rosin-rammler-weibull-particle-size-distribution-retained-pct
67. https://tsapps.nist.gov/srmext/certificates/2066.pdf
68. https://wiki.anton-paar.com/en/particle-size-distribution
69. https://www.cell.com/matter/pdfExtended/S2590-2385(19)30410-2
70. https://www.cospheric.com/polymer_glass_silica_PMMA_microspheres.htm
71. https://www.dpreview.com/news/8885732055/fujifilm-announces-600-30mm-f2-8-1-1-macro-lens
72. https://www.iso.org/standard/16926.html
73. https://www.kruveinc.com/pages/brew-every-particle-sequential-sifter-method
74. https://www.kruveinc.com/pages/kruve-sifter
75. https://www.kruveinc.com/products/sifter-base
76. https://www.mahlkoenig.com/en-ch/blogs/news/microns-grind-consistency
77. https://www.malvernpanalytical.com/en/learn/knowledge-center/insights/a-guide-to-equivalent-spherical-diameter-for-particle-sizing
78. https://www.malvernpanalytical.com/en/learn/knowledge-center/insights/basis-particle
79. https://www.malvernpanalytical.com/en/learn/knowledge-center/insights/d32-vs-d43-which-parameter-should-you-choose-to-report-particle-size
80. https://www.malvernpanalytical.com/en/learn/knowledge-center/insights/d90-d50-d10-and-span-for-dls
81. https://www.malvernpanalytical.com/en/learn/knowledge-center/insights/particle-size-analysis-for-basics-guide-1
82. https://www.nane.pro/wp-content/uploads/DIF_AlimentosBebidas_Bettersizer_Application-of-Laser-Particle-Size-Analyzer-in-Coffee.pdf
83. https://www.nature.com/articles/s41598-024-55831-x
84. https://www.retsch.com/files/5866/the-basic-principles-of-sieve-analysis.pdf
85. https://www.scantips.com/copycalc2.html
86. https://www.sympatec.com/en/applications/coffee-particle-size-analysis
