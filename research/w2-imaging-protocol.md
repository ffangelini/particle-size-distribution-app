# W2 — Static image analysis for coffee PSD: home protocol (Fujifilm X-T6, laptop)

Worker W2 for https://github.com/ffangelini/particle-size-distribution-app/issues/1.
Scope: imaging science + a concrete photo protocol. Statistics/weighting are W4's
topic; this file only states which weightings the camera natively produces.

## 1. Metrology basics

- **What the camera measures:** the 2-D projection (silhouette) of each particle
  lying on a tray, converted to a size via scale calibration. It does *not*
  measure volume, mass, or sieve aperture directly. CoffeeAdAstra's app makes
  the same point: the direct measurement is projected surface; volume/mass
  need assumptions (particles lying flat, constant 3-D↔projected ratio) [1][2].
- **ISO 13322-1:2014** covers static image analysis: particles "appropriately
  dispersed and fixed in the object plane", velocity zero [3]. Its structure
  (from the standards preview, full text paywalled — **unverified beyond
  preview**) is exactly the checklist for a home rig: sample splitting (§5.1),
  touching particles (§5.2/§8.4), particle distribution (§5.3), number to be
  counted (§5.4 + Annex A estimation), pixels per particle (§6.2), edge-cut
  particles (§8.3), segmentation (§Annex B), calibration/traceability (§10),
  reference materials/qualification (§11) [4].
- **Number-weighted by default.** The camera counts particles one by one, so
  raw output is a count (number) distribution. Volume/mass weightings are
  derived later by cubed-diameter assumptions (W4) and are extremely sensitive
  to the largest particles and to shape assumptions.
- **Static image analysis is for narrow-ish distributions** (< ~1 order of
  magnitude width is the classic ISO caveat in the 2004 preview **snippet**)
  [3]. Espresso PSD spans ~25 µm fines to ~2 mm boulders (~2 decades), so a
  *single* magnification cannot be optimal for both ends — see §2.3.
  **Unverified:** ISO 13322-1:2014's exact current wording of that limit.
- **Projection/occlusion limits:** particles are 3-D shards. Only the outline
  facing the camera is sized; particles resting on edge, stacked, or shadowed
  behind neighbours are mis-sized or missed. Touching/overlapping particles
  are the dominant failure mode and must be prevented at prep (§4), not
  rescued in software (§6).

### Prior-art methods this rig copies

- **CoffeeAdAstra / Gagné (coffeegrindsize):** grounds spread on a plain white
  sheet, a known-size reference object (e.g. a coin) in frame, well-lit photo,
  threshold on dark-grounds-vs-white contrast, particle splitting, then an
  **outline image must be visually inspected** to catch merged particles;
  particles "smaller than a few pixels" are undetectable [1][2]. Limitations
  he names: small-number (Poisson) statistics are limitation #1 [1].
- **DiFluid Particle Analyzer (CoffeeOS)** [5]: marketed as a "digital sieve
  stack" using a smartphone camera + a standard particle-analysis pad; the
  page itself carries **no numeric specs** (everything below the fold is
  imagery/JS — verified by two scrapes; treat any spec claim as unverified).
  The separate **Omni** hardware is a different method (near-infrared sensing
  instrument, 100–2500 µm particle range, 1 µm resolution, factory-calibrated,
  3–5 g grounds sample [6]) — useful as a benchmark range, not as an imaging
  protocol to copy. Note its range *starts* at 100 µm: commercial tools also
  truncate fines.

## 2. X-T6 arithmetic (verified)

### 2.1 Sensor numbers — verified from Fujifilm

- Image sensor **23.5 × 15.7 mm (APS-C), X-Trans CMOS 6 HR, 40.2 M effective
  pixels** [7].
- Recorded pixels, large 3:2: **7728 × 5152** [7] (cross-checked in search
  snippets [8]).
- Pixel pitch (derived, not a Fujifilm-published number):
  `pitch = 23 500 µm / 7728 px = 3.04 µm/px` (vertical: 15 700/5152 = 3.05).
  Use **3.04 µm/px**; the 0.3% x/y mismatch is rounding in the published
  sensor size.

### 2.2 Field of view and µm/px vs reproduction ratio

Reproduction ratio `m` = image size ÷ object size (linear). For any lens:

```
FOV_w = sensor_w / m        FOV_h = sensor_h / m
µm/px = pitch / m = 3.04 / m
px across a particle of size d µm = d / (µm/px) = d·m / 3.04
```

| Ratio | m | FOV (mm) | µm/px | 5 px | 10 px | 20 px |
|---|---|---|---|---|---|---|
| 2:1 (extension tubes only — unverified for this rig) | 2.0 | 11.8 × 7.8 | 1.52 | 7.6 µm | 15 µm | 30 µm |
| **1:1** | 1.0 | **23.5 × 15.7** | **3.04** | 15 µm | **30 µm** | **61 µm** |
| **1:2** | 0.5 | **47.0 × 31.4** | **6.08** | 30 µm | **61 µm** | **122 µm** |
| 1:4 | 0.25 | 94.0 × 62.8 | 12.2 | 61 µm | 122 µm | 243 µm |
| 1:10 | 0.1 | 235 × 157 | 30.4 | 152 µm | 304 µm | 608 µm |

Available X-mount macros reach 1:1 (XF 80 mm f/2.8 Macro, "true 1×
magnification" [9][10]; XF 30 mm f/2.8 Macro also 1:1 [11]) — but `m` is set
by focus distance, so **any ratio below the maximum is available by backing
the camera up**; focal length only changes working distance. No lens change
is needed between scales, only a recalibration (§5).

### 2.3 Minimum reliably measurable particle

Rule used across particle imaging: **≥10 px across** a particle for a size
accurate to a few percent; at 3–5 px the outline is mostly edge pixels and
JPEG/demosaic blur erodes it [12][13]. (5 px ≈ Nyquist *detection*, not
measurement [13].)

- At **1:1**: reliable ≥ **30 µm** (10 px), good ≥ **61 µm** (20 px).
  Espresso fines: 100 µm = 33 px (good), 50 µm = 16 px (borderline), 30 µm =
  10 px (limit). Everything below ~30 µm is truncated/undercounted.
- At **1:2 (0.5×)**: reliable ≥ **61 µm**, good ≥ **122 µm**. A 100 µm fine is
  only 16 px; fines <60 µm disappear. Filter main peak (~500–1200 µm) is
  still 80–200 px — no problem.
- Reference points: "fines" in coffee literature ≈ **<100 µm** [14][15];
  espresso target zone ~200–400 µm, filter ~500–1200 µm (practitioner
  compilations [15] — treat as indicative, W4 owns ranges).
- **Boulder end:** at 1:1 a 2 mm boulder is 658 px and FOV height is 15.7 mm,
  so boulders *fit*; the wide scale is needed for **count statistics**
  (rare large particles need large sampled area), not for fit.

**Two-scale strategy (recommended):**

| Scale | Setting | FOV | Reliable cutoff | Role |
|---|---|---|---|---|
| Close-up | 1:1 | 23.5 × 15.7 mm | ≥30 µm (≥61 good) | fines + espresso main peak |
| Wide | 1:2 (0.5×) | 47 × 31 mm | ≥61 µm (≥122 good) | boulders, coarse filter grinds, bigger N per frame |

⚠️ **Do not naively concatenate counts from both scales.** Different cutoffs
and different sampled areas bias a merged number distribution. Correct
stitching (if the app does it) is per-size-class count *per mm² imaged*
using each scale only above its own reliable cutoff — design requirement for
W3/W4, **unverified as a solved problem here**. MVP alternative: report the
two scales as two_cutoff-labelled distributions, or pick one scale per brew
method (espresso → 1:1; filter/coarse → 1:2) and always state the cutoff µm.

### 2.4 Camera settings (X-T6)

- Overhead copy stand / tripod column, sensor plane parallel to tray
  (tilt = keystone scale error across frame).
- Manual focus on the tray plane, **manual exposure, fixed WB**, RAW+JPEG,
  large 3:2 (7728×5152), base ISO 125, film simulation neutral with
  Clarity/Texture/Grain **off** (in-camera sharpening/noise reduction moves
  edges and corrupts thresholding — practical recommendation, unverified
  magnitude). Stop down to ~f/8 for depth of field over 3-D grounds
  (**heuristic, unverified** — validate in §7). IBIS off on a rigid stand,
  2 s timer or remote release.

## 3. Lighting rig (laptop-desk)

- **Light background wins for coffee.** Grounds are mid/dark brown (light
  roast tan, dark roast near-black); on matte white they are the dark object
  on a bright field — the exact contrast CoffeeAdAstra's threshold exploits
  [1][2]. A dark background compresses contrast for dark roasts and flips
  polarity roast-dependently. A black/dark-field setup is the microscopy
  choice for *transparent/reflective* particles, not opaque brown shards.
- **Diffuse, large, frontal:** LED panel or softbox behind a diffuser sheet,
  or a window + white diffuser, aimed at the tray from above/side; bounce
  card opposite. Point sources cast per-particle shadows (CoffeeAdAstra:
  "very important… grounds don't create visible shadows", uniform white
  background [2]) — shadows threshold as extra particle area and merge
  neighbours conceptually.
- **Backlight/light-table option:** a white phone/rtablet screen under a
  *translucent* tray gives even bright-field and kills shadows (a tip in the
  CoffeeAdAstra comments [1]). Grounds are opaque, so backlight only helps if
  the tray above the light is matte-white transmissive; grounds resting on
  glossy glass over a lightbox add specular glare — prefer matte.
- **Specular control:** oily dark roasts glint under a point light, punching
  bright holes in silhouettes. First fix is diffusion + light angle. Optional
  crossed polarizers (polarizing film on light + circular polarizer on lens)
  suppress specular at the cost of ~2 stops and contrast — **unverified
  benefit for grounds; try only if highlights persist**.
- **Evenness check:** photograph the empty tray each session (§5); the
  background must be flat enough for one global threshold (§6) — this is also
  the flat-field reference image.

## 4. Sample-prep protocol (step by step)

1. **Dose small.** CoffeeAdAstra: "do not put too many of them in the
   picture", separate with chopstick/fingers [2]. Home quantification —
   **heuristic, unverified**: fill ≤ ~10–20% of the frame area with grounds,
   spaced ≥ ~1 particle width apart. At 1:1 that is a pinch (~0.1–0.3 g);
   scale up at 1:2. Judge by the outline overlay (§6), not by grams.
2. **Tray:** matte white card/paper or matte-white ceramic/metal tray on the
   desk (metal also reduces static vs plastic — **unverified**). No patterns,
   no fibres/lint (brush tray first — lint thresholds as false particles).
3. **Disperse to a monolayer:** pour from low height, roll/tilt the tray in
   small circles, tap the tray edge gently so shards settle flat and roll
   apart; tease clumps apart with a chopstick/toothpick; pick out stacked
   doubles with tweezers. ISO 13322-1's "appropriately dispersed and fixed"
   [3] is this step.
4. **Static/clumping (coffee-specific, rank-1 pitfall):** grinding charges
   grounds electrostatically; fines clump disproportionately and clumps
   photograph as single coarse particles [16][17]. Mitigations available at
   home: metal tray/tools instead of plastic, anti-static brush, touching
   the tray to a grounded object, letting the dose rest ~1 min, and — for the
   *grind* itself — the usual anti-static grind measures (W1/W4 may cover;
   do **not** add water/ionizer to the *measured* sample unless validated:
   it changes the sample). If clumps survive, re-spread; do not rely on
   watershed (§6).
5. **Settle & shoot:** wait for motion/vibration to stop; shoot the
   calibration frame (§5) at the same distance, then 3–5 frames per spread
   (shift tray slightly between frames to sample new area), then
   **re-disperse and repeat** for reproducibility (§7).
6. **How many particles:** aim **≥1,000 detected particles per grind setting**
   across all frames at that scale; ≥300 is a bare MVP floor.
   **Heuristic, unverified** — ISO Annex A gives N from distribution width
   and target error [4], and CoffeeAdAstra flags small-number Poisson error
   as the #1 limitation [1]; W4 should set the final N rule. At 1:1's small
   FOV this typically means many frames — the wide scale exists partly to
   buy N. Never quote a by-number D90 from a few hundred particles.

## 5. Calibration (per session, per scale!)

- **Reference object in the same plane as the grounds.** Best: a stage
  micrometer / calibration slide (0.01 mm divisions) laid on the tray —
  the standard ImageJ spatial-calibration route: photograph it *with the
  same settings* and set scale from it [18][19]. Acceptable home substitute:
  a steel ruler's mm divisions, or a coin (CoffeeAdAstra [2]) — measure the
  coin's flat dimension *perpendicular to the viewing tilt*, excluding its
  thickness/shadow (their manual's explicit warning [2]).
- **Formula:** `µm/px = known_length_µm / length_px` (measure over the
  longest available span, ≥1,000 px, to average edge error). Calibration is
  valid **only at that focus distance/reproduction ratio** — recalibrate if
  the camera moves at all. This is the most likely silent error in a macro
  rig whose magnification drifts with focus.
- **Across-frame check:** place the micrometer/ruler (or a printed dot grid)
  at centre and at the four corners/edges; compute µm/px in each zone.
  Cheap macro lenses vignette and distort; grounds are 3-D so edge blur also
  grows. **Rule (heuristic, unverified thresholds):** if corner µm/px or
  edge sharpness deviates >~1–2% from centre, restrict analysis to the inner
  ~70% crop (and say so in the output) rather than trusting one global scale.
- **Flat-field/vignetting:** one empty-tray frame per session; inspect for
  gradients (affects threshold, §6) and keep it as the background reference.

## 6. Image pipeline (segmentation)

Reference workflow (ImageJ/Fiji terms; the Blood app must reimplement the
same stages — W3 owns feasibility):

1. **Grayscale:** grounds-on-white separates in luminance. ImageJ converts
   RGB→gray with weighted (0.299/0.587/0.114) or plain mean [20]. Colour is
   *not* needed as primary signal; keep the RAW/JPEG colour only for the
   human outline check. (Very light blond roasts on white have the least
   luma contrast — if thresholding fails there, saturation/darkness channel
   is the fallback; **unverified**.)
2. **Threshold:** binary image required for particle analysis [21]. Start
   with **Otsu** automatic threshold (global, histogram-based [22]) at a
   *fixed* setting per session, then **visually verify on the outline
   overlay** for every grind type (CoffeeAdAstra's mandatory check [1][2]).
   Otsu fails gracefully nowhere: with uneven illumination the same particle
   crosses threshold on one side of the frame and not the other [22] — if the
   empty-tray frame (§5) shows a gradient, fix the light first, then consider
   background division (divide by empty-tray frame) or local/adaptive
   thresholding (**standard practice, unverified for grounds specifically**).
3. **Touching particles — watershed with restraint.** ImageJ watershed cuts
   a 1-px line through narrow necks between touching roundish objects [23];
   the standard advice is fewer touching objects *before* watershed —
   automatic counting "can be done if the image does not have too many
   individual particles touching" [21]. Coffee shards are angular, so
   watershed both under-splits clumps and over-splits single elongated
   shards. Policy: spread better (§4) → watershed as cleanup only → quantify
   the touching fraction in the outline check; if >~10% of area is in
   multi-particle blobs (**heuristic, unverified**), re-shoot the spread.
4. **Min-area cutoff tied to pixels-per-particle:** discard objects below
   the 10-px-across equivalent area, `A_min = π·(10/2)² ≈ 79 px²` at the
   working scale (77 px² if using ECD<30 µm at 1:1 — just implement as
   `d_min_µm`), and **always print the cutoff in µm** in every output.
   Sub-cutoff dust/fibre is *defined away*, so "% fines" is always
   "% of detected ≥ cutoff" — state it.
5. **Edge exclusion:** enable "Exclude on edges" (ImageJ: ignore particles
   touching the image/selection edge [20]) — ISO asks the same question
   explicitly (§8.2–8.3 [4]). Edge-cut particles are biased small.
6. **Size definitions — report both, headline one:**
   - **Area-equivalent (projected-area) diameter:**
     `d_eq = √(4A/π)` — diameter of a circle with the particle's projected
     area [24][25]. Headline metric: it is what the silhouette directly
     measures, robust for angular shards, and closest to CoffeeAdAstra's
     projected-surface basis [1].
   - **Feret (max caliper) diameter:** longest distance between any two
     boundary points [20][25]; plus MinFeret (minimum caliper). Feret_max
     tracks the longest axis — for elongated shards it systematically
     overstates "size" vs area/sieve behaviour. Report as shape/length
     diagnostics, never silently as "the diameter".
   - Neither equals a sieve aperture for shards (a sieve sorts mainly by the
     second-largest dimension and orientation dynamics) — cross-method
     differences are expected, see §7.
7. **Repeatability checks in-pipeline:** re-run with threshold ±a few gray
   levels and cutoff ±20%; if D50 moves more than your reporting precision,
   the segmentation — not the grind — is the story. Always save the outline
   overlay PNG with counted/merged/split flags (CoffeeAdAstra [2]).

## 7. Validation plan

1. **Known-size particles (accuracy):** monodisperse glass/steel beads or
   NIST-traceable microspheres at ~100/300/600/1000 µm [26][27] (note NIST
   SRM glass beads top out at 40 µm [26] — too small for coffee scales, a
   useful reminder that "certified" ≠ "coffee-sized"). Spread, photograph,
   run pipeline: recovered mean ECD should sit within a few % of certificate
   (**acceptance threshold unverified — set from your bead results**).
   ISO §11 (reference materials + qualification test [4]) is this step
   formalised.
2. **Sieve fractions (ecological validity):** sieve one dose through a stack
   (e.g. 200/400/600/800/1000 µm), photograph each fraction: PSDs should sit
   mostly inside their sieve band, with Feret_max ≥ band and d_eq ≤ band
   expected for shards — disagreement in the *tails* is information about
   shape, not necessarily pipeline error.
3. **Repeatability:** re-photograph the *same* spread 3× (reposition camera
   between shots) → segmentation+scale variance only.
4. **Reproducibility:** re-disperse a fresh dose from the same grind 3× →
   prep variance on top. Expect (3) ≪ (4); if not, fix §4/§5 first.
   Report spread of D10/D50/D90 (W4 definitions) across 3+3, not a single shot.
5. **Scale sanity:** ruler divisions must read 1.000 mm in every frame zone
   used (§5) before any grind is measured that session.

## 8. Pitfalls ranked by impact at home

1. **Clumps/overlaps from static + under-spreading** — reads as fake
   boulders; software cannot reliably undo it [16][17][21].
2. **Fines truncation** — sub-10-px particles erode/vanish in thresholding
   and JPEG; "% fines" silently becomes "% of ≥cutoff" [12][13].
3. **Uneven light / shadows / vignetting** — one global threshold then has
   position-dependent bias across the frame [22].
4. **3-D orientation & depth** — shards on edge or stacked project smaller
   or merged; out-of-focus particles threshold-thin. Mitigated partly by
   §4 rolling-to-flat + f/8 zone focus.
5. **Focus-distance drift invalidates calibration** — macro m changes with
   focus; recalibrate per scale/position (§5).
6. **Specular holes** in dark oily roasts split one particle into arcs.
7. **Too few particles** — Poisson noise on tails/D90 [1]; buy N with the
   wide scale and more frames (§4).
8. **Background junk** — paper fibres, lint, dust counted as fines; brush
   tray, min-area cutoff, outline audit.
9. **Watershed over/under-split** of angular shards (§6.3).
10. **Tilted camera** — keystone: µm/px varies across frame; level the stand.

What this rig can never match: laser diffraction/sieving on occluded,
sub-30 µm, or truly 3-D quantities — it measures projections of ≥cutoff
particles on a tray, comparatively and repeatably, which is enough to rank
grinder settings if §7 passes.

## 9. Sources actually used

**Scraped in full:**
1. CoffeeAdAstra, *An app to measure your coffee grind size distribution* —
   https://coffeeadastra.com/2019/04/07/an-app-to-measure-your-coffee-grind-size-distribution-2/
2. Gagné, *Coffee Grind Size Short Manual* (PDF, GitHub raw) —
   https://raw.githubusercontent.com/jgagneastro/coffeegrindsize/master/Help/coffee_grind_size_summarized_manual.pdf
   (repo: https://github.com/jgagneastro/coffeegrindsize)
3. DiFluid, *Particle Analyzer Tool* —
   https://digitizefluid.com/pages/particle-analyzer-tool (specs absent on page)
4. DiFluid Omni product page —
   https://digitizefluid.com/products/omni
5. Fujifilm X-T6 specifications (official) —
   https://fujifilm-x.com/en-us/products/cameras/x-t6/specifications
6. ISO 13322-1:2014 preview (iTeh sample PDF; structure + scope only) —
   https://cdn.standards.iteh.ai/samples/51257/e5956ce29c644e71ad37738bd690a3cf/ISO-13322-1-2014.pdf
   and https://iso.org/standard/51257.html
7. ImageJ wiki, *Particle Analysis* — https://imagej.net/imaging/particle-analysis
   and *Analyze Menu* (Feret/Exclude-on-edges definitions) —
   https://imagej.net/ij/docs/menus/analyze.html
8. ImageJ wiki, *Watershed Separation* — https://imagej.net/imaging/watershed
9. Malvern Panalytical, *Equivalent spherical diameter guide* —
   https://www.malvernpanalytical.com/en/learn/knowledge-center/insights/a-guide-to-equivalent-spherical-diameter-for-particle-sizing
10. HORIBA, *Particle Image Analysis* (overview) —
    https://horiba.com/usa/scientific/technologies/image-analysis-of-particles/particle-image-analysis

**Search-snippet sources (cited as such in text):**
11. Fujifilm X-T6 manual spec page (40.2 MP, 23.5×15.7) —
    https://app.fujifilm-dsc.com/en/manual/x-t6/technical_notes/spec
12. ≥10 px-across rule: Nadimi et al. 2025 (ScienceDirect snippet) via
    search; LabCanvas ImageJ guides —
    https://labcanvas.com/blog/analyze-particles-imagej.md and
    https://labcanvas.com/tools/nanoparticle-size-tem
13. Nyquist minimum (~2.3–4 px for detection) —
    https://myscope.training/Concepts_Nyquist_Sampling
14. Fines <100 µm definition — *The Grind* chapter (ScienceDirect snippet):
    https://sciencedirect.com/science/article/pii/B978012803520700013X
15. Coffeearium, *Particle size and fines* (laser-diffraction table) —
    https://coffearium.org/entries/particle-size-and-fines.md ;
    practitioner ranges https://cupengineering.com/wiki/grind-size
16. Harper et al. 2024, electrostatic charging/clumping in coffee (PMC) —
    https://pmc.ncbi.nlm.nih.gov/articles/PMC11402325/
17. Microtrac, *Coffee grounds — PSD & image analysis QC* (dispersion/air) —
    https://microtrac.com/files/443019/coffee-grounds-particle-size-and-image-analysis-for-quality-control.pdf
18. ImageJ annotating/spatial calibration — https://imagej.net/imaging/annotating-images
19. LabCanvas, *Set the scale in ImageJ* —
    https://labcanvas.com/blog/imagej-scale-bar-set-scale
20. ImageJ grayscale conversion + measurements — see [7]
21. ImageJ particle analysis threshold prerequisite — see [7]
22. LearnOpenCV, *Otsu thresholding* (uneven-illumination caveat) —
    https://learnopencv.com/otsu-thresholding-with-opencv/
23. LabCanvas, *Watershed in ImageJ* —
    https://labcanvas.com/blog/watershed-touching-particles
24. Evident, *Equivalent circle diameter* —
    https://evidentscientific.com/en/insights/breaking-down-the-technical-cleanliness-workflow-part-2
25. Horiba/Malvern Feret & ECD definitions — see [9][10]
26. NIST SRM 2066 glass microspheres 1–40 µm —
    https://tsapps.nist.gov/srmext/certificates/2066.pdf
27. NIST-traceable microsphere suppliers (search snippets) —
    https://www.cospheric.com/polymer_glass_silica_PMMA_microspheres.htm ,
    https://bangslabs.com/product-category/size-standards/nist-traceable-particle-size-standards/
28. XF 80 mm 1:1 macro (Fujifilm guide, snippet) —
    https://fujifilm-x.com/en-gb/learning-centre/fujifilm-macro-lens-guide ;
    XF 30 mm 1:1 (DPReview snippet) —
    https://www.dpreview.com/news/8885732055/fujifilm-announces-600-30mm-f2-8-1-1-macro-lens
29. Reproduction-ratio/FOV relation — https://www.scantips.com/copycalc2.html ;
    https://en.wikipedia.org/wiki/Macro_photography

**Explicitly unverified:** ISO 13322-1:2014 full text (paywalled preview
only); numeric specs on the DiFluid Particle Analyzer page (none found);
dose/coverage/N/aperture/crop heuristics marked inline; polarizer benefit on
grounds; two-scale stitching formula (needs W4 design); 2:1 extension-tube
row; acceptance thresholds in §7 (to be set from bead results).
