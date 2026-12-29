# W1 — Prior art: measuring coffee particle size distribution (PSD) at home

Worker W1 (prior art) for https://github.com/ffangelini/particle-size-distribution-app/issues/1

Method: the 4 seed URLs were scraped in full (TinyFish `fetch_content`, 2026-12-29),
plus the additional full scrapes and TinyFish searches listed in §6. Every factual
claim below carries the URL it came from. Specs/prices that are **not** on a scraped
page are marked `not stated on scraped page` or `unverified` — nothing was filled in
from memory.

> **Weighting warning (read first).** "D50" means different things depending on
> weighting. Laser diffraction reports volume percentiles (Dv10/Dv50/Dv90)
> (https://malvernpanalytical.com/en/learn/knowledge-center/application-notes/AN150601RapidMeasurementOfCoffeePSD);
> a photo detector natively counts particles (number percentiles); sieving weighs
> fractions (mass percentiles). Beanloom, a recent web photo analyzer, states this
> explicitly: its percentiles are number-based, "many laboratory distributions use
> volume weighting instead. You cannot compare their D50 directly with Beanloom's
> D50" (https://beanloom.app/guides/measure-coffee-grind-size-from-photo).
> A number-D50 and a volume-Dv50 of the same sample will differ systematically.

---

## 1. Per-source summaries

### 1.1 CoffeeAdAstra / Jonathan Gagné — `coffeegrindsize` (static photo, the direct ancestor of this project)

- **What/how:** Static image analysis. Grounds spread on a white sheet, photographed
  with any camera (phone or other), analysed afterwards on a computer — it is
  explicitly *not* a phone app: "You can use your phone or any other camera to take
  pictures of your ground coffee, but then you need to install the application on
  either OS X or through Python (on any operating system) to analyze the data"
  (https://coffeeadastra.com/2019/04/07/an-app-to-measure-your-coffee-grind-size-distribution-2/).
  Repo: https://github.com/jgagneastro/coffeegrindsize — "Detects the individual
  coffee grounds in a white-background picture to determine particle size
  distribution", MIT licence (same URL). Precursor: the same white-sheet photos
  analysed in ImageJ (NIH microscope software), which "worked decently well"
  (blog, same URL).
- **Weighting:** The direct measurement is **projected 2-D surface area** (pixel
  count inside the detected contour, no circularity assumption). The published
  histogram's bar heights are "total contribution of these kinds of particles, **by
  mass**", so mass/volume are *derived*: Gagné states volume/mass require assuming
  (a) a constant 3-D-surface-to-projected-surface ratio for all particles, or
  (b) particles lie flat so the largest axis is seen (blog comments, same URL).
- **Sample prep / output:** see the step-by-step in §3. Output: histogram by mass,
  mean diameter, "characteristic width" covering ~68% of the distribution (blog),
  per-particle circularity in CSV on Save Data (blog comments), and a "Q-factor"
  = mean particle surface / std-dev of particle surface, used as a grinder-quality
  index (typical values 1.45–1.76 in his table)
  (https://coffeeadastra.com/2019/05/27/seasoning-grinder-burrs-and-grind-quality-2/).
- **Cost / platform:** Free/open-source (blog + GitHub above). macOS app originally;
  Windows installer added by a contributor; Python 3 source elsewhere (blog edits).
- **Accuracy vs independent validation:** At launch he had **not** correlated his
  results with other methods: "I have not correlated these results with other
  methods, but it would be an interesting experiment" (blog comments, same URL).
  His confidence instead rests on visually inspectable particle-outline images:
  projected surface can be checked visually, volume/mass cannot (same comments).
  No independent validation of `coffeegrindsize` was found in the sources scraped
  for W1 — `unverified` that any exists.

### 1.2 Kaffeemacher (Benjamin Hohlmann) — lab dynamic image analysis, grinder test protocol

- **What/how:** Dynamic image analysis (DIA) with a Retsch Camsizer X2 at the
  Coffee Excellence Center, ZHAW: particles are guided through a shaft and captured
  by cameras in motion; unlike laser diffraction this also yields shape information
  in principle (https://kaffeemacher.de/en/blogs/coffee-knowledge/coffee-particle-distribution).
- **Weighting:** Reported fractions are **volume** fractions: x50 is where "50% of
  the volume of ground coffee consists of particles smaller than this value", and
  fine content Qf<100µm is "the percentage volume fraction of particles smaller
  than 100 micrometers" (same URL).
- **Sample prep:** Representative sampling with a **sample divider** because fines
  and coarse particles separate in a container; same reference coffee (Brazilian,
  APAS cooperative) and fixed recipes T4–T7 for all grinders (same URL).
- **Output metrics:** x50/D50, fine content Qf<100µm (fine peak typically
  30–70µm), and "60% Coarse Peak Width" = size range containing 60% of the
  >100µm coarse mass; incremental + cumulative curves on a **logarithmic** size
  axis (same URL). Espresso x50 "typically … 200–300µm" in their tests (same URL).
- **Claims:** >70 grinders tested; once the main peak is wider than ~300µm,
  espressos often taste "scattered" (same URL) — this is the lab's own reported
  correlation from its test series, `unverified` independently.
  Secondary claim attributed to Gagné: across 24 espresso grinders in their series,
  optimal settings produced surprisingly similar fines amounts regardless of mean
  diameter (same URL, paraphrasing Gagné).
- **Cost:** Not stated on the scraped page. Not a home device.

### 1.3 DiFluid Omni (DigitizeFluid) — dedicated 2-D imaging box + vibration dispersion

- **What/how:** Benchtop unit with a 2-D imaging sensor. Grounds are scooped into
  the Particle Analysis Base; the base **vibrates to disperse** them and the device
  photographs the spread several times, keeping the frame with the highest particle
  count (https://digitizefluid.com/blogs/difluid-resources/omni-complete-guide).
  Roast colour uses separate near-infrared imaging (same guide) — not PSD.
- **Weighting:** Not stated on the scraped official pages — `unverified`.
- **Sample prep:** Start from a 1/64-tsp scoop, less with many fines, never
  overfill ("too much coffee crowds the finer particles and skews the reading");
  auto-disperse can fling coarse particles to the rim and read far finer than the
  grind (their own worked example: 709µm vs 1722µm for the same grounds), so they
  advise several tests per sample and averaging in CoffeeOS (same guide).
  FAQ sample size: 3–5g of grounds (https://digitizefluid.com/products/omni).
- **Output:** D50 median, std-dev, particle count, full distribution on-device
  (guide); product page adds D10/D50/D90, mode, mean ("Full Particle Distribution:
  Measures grind sizes from 100-2500µm, providing detailed metrics like
  D10/D50/D90, mode, standard deviation, and mean") and Bluetooth sync to the
  CoffeeOS app (https://digitizefluid.com/products/omni).
- **Cost:** $899.99 on the scraped official product page (same URL). Prices on
  other storefronts seen in search snippets differ — `unverified`, not used.
- **Calibration:** Particle size "calibrated at the factory and is fixed, so it
  does not need to be calibrated" (product FAQ, same URL as above).
- **Accuracy vs independent validation:** One independent-style user test
  (Robert McKeon Aloe, device sent by DiFluid, no payment — disclosure at end of
  article): Omni typically counts only **400–800 particles for an espresso grind**,
  vs 1,000–10,000 in his own paper-sheet imaging; the vibration "buzz" changes
  particle count (604→648 in one series) and D50, and "buzzed vs dusted" differed
  statistically significantly across 23 shots; he was still waiting for raw-data
  export to compare properly (https://rmckeon.medium.com/particle-analysis-by-difluid-omni-c2c49f3bfd2b).
  Vendor "1µm Particle Resolution" (product spec table,
  https://digitizefluid.com/products/omni) sits next to a 100µm minimum range —
  i.e. 1µm is a reporting/bin resolution, not detection of 1µm particles.

### 1.4 DiFluid Particle Analysis Coaster + CoffeeOS (phone camera, "digital sieve")

- **What/how:** Silicone coaster/pad printed with a standard pattern; spread
  grounds on it, photograph with a phone, analyse in the CoffeeOS Particle
  Analyzer. Seed page: "Using just your smartphone camera and a standard-sized
  particle analysis pad, you've got professional-grade analysis software in your
  pocket" and "works like a digital sieve stack … Zoom in and out on particular
  sections of your distribution by changing your sieve choices"
  (https://digitizefluid.com/pages/particle-analyzer-tool).
- **Weighting / resolution / D-values:** Coaster spec table: "Measures: Particle
  size distribution, about 100–2500 μm"; page text mentions seeing "the
  distribution and D50 behind your grind setting" (https://digitizefluid.com/en-at/products/difluid-particle-analysis-coaster).
  Weighting basis not stated — `unverified`. The seed page itself states no
  accuracy, resolution or D-values — `not stated on scraped page`.
- **Cost:** €28.95 on the scraped en-at storefront (coaster page above);
  CoffeeOS itself is "Free on iOS and Android" (https://digitizefluid.com/pages/coffeeos).
- **Accuracy:** Vendor's own caveat: "It isn't as accurate as standardized testing
  equipment like Omni, but it shows you clearly how your grind changes" (coaster
  page). No independent validation found in scraped sources.

### 1.5 LeBrew ParticleGo — large-format backlit imaging tray + phone/desktop app

- **What/how:** Portable desktop device (200×200×32mm, ≈550g); **backlit imaging
  with app-based grayscale analysis**, 175mm measuring surface, sample tray
  (https://lebrewtech.com/products/particlego-coffee-particle-size-analyzer).
  Page image-text claims "Splitting of adherent particles" and "Identify and
  remove silver skin" (same URL).
- **Weighting:** Not stated on the scraped product page — `unverified`.
- **Output:** App-based distribution analysis/reporting, single records and data
  comparisons, professional report export (same URL).
- **Cost:** $199.00 regular/sale price on the scraped product page (same URL).
- **Accuracy claims vs validation:** Product page claims "5 μm measurement
  accuracy" and "50 μm resolution" (same URL). Its own blog worsens/confuses this:
  "measure particle sizes down to a resolution of 5μm and particle size
  distribution (175mm inspection area) accurately to within 5μm with a 50μm
  resolution" (https://lebrewtech.com/blogs/particle-size/particlego-a-complete-revolution-in-coffee-particle-analysis-for-perfect-brews-1).
  No independent test vs laser/sieve was found in the searched sources
  (`unverified`); the two vendor statements above are internally inconsistent
  about what "5µm" means, so neither number should be copied as a spec.

### 1.6 Kruve Sifter / sieve analysis (the mechanical reference method)

- **Principle:** Sieve analysis divides material into size fractions and weighs
  them: "The particle size distribution is defined via the mass or volume. Sieve
  analysis is used to divide the granular material into size fractions and then to
  determine the weight of these fractions"
  (https://www.retsch.com/files/5866/the-basic-principles-of-sieve-analysis.pdf).
  Evaluation: residues per sieve weighed and expressed as % of total; cumulative
  curve Q3 vs nominal mesh; sieving loss >1% ⇒ repeat per DIN 66 165 (same PDF).
- **Kruve specifics:** Photo-etched stainless sieves in a two-tier sifter — select
  sieves, pour grounds in, shake to sift
  (https://www.kruveinc.com/pages/kruve-sifter). Sifter Base $129.99 with 5 sieves
  (300/500/800/1100/1400µm), tolerance **±20µm**, sized for 10–80g / 1–4 cups
  (https://www.kruveinc.com/products/sifter-base). The sequential method uses two
  sieves to split a dose into coarse/medium/fines and brews them in sequence
  (https://www.kruveinc.com/pages/brew-every-particle-sequential-sifter-method).
- **What a sieve "size" is:** Microtrac's comparison (below) finds sieve data
  match the particle-**width** definition, because grains align to pass with their
  smallest projection. Gagné: sieving measures mass vs "which particles can pass
  through a circular hole, and there's no guarantee all particles have passed
  unless you shake for a very long time" (CoffeeAdAstra comments,
  https://coffeeadastra.com/2019/04/07/an-app-to-measure-your-coffee-grind-size-distribution-2/).
- **Weaknesses for coffee:** Oil-driven clumping/adhesion/clogging; below 200µm
  air-jet sieving should be used; a sieve set yields ≤8 data points
  (https://microtrac.com/files/97980/particle-measurement-of-coffee-powder-with-dynamic-image-analysis.pdf).
  In CoffeeAdAstra's comments a user sifting through 12 Kruve sieves reported
  losing ~0.7g of a 10g sample (same blog URL as above).

### 1.7 Laser diffraction (Malvern Mastersizer / Sympatec HELOS / Bettersize) — lab reference

- **Principle:** Laser light scattered by particles in a disperser forms rings on a
  focal plane (smaller angle = larger particle); Mie inverse modelling gives a
  **volume-weighted** distribution (Dv10/Dv50/Dv90) per ISO 13320
  (https://malvernpanalytical.com/en/learn/knowledge-center/application-notes/an121220distributionofcoffee
  and https://www.nane.pro/wp-content/uploads/DIF_AlimentosBebidas_Bettersizer_Application-of-Laser-Particle-Size-Analyzer-in-Coffee.pdf).
  It assumes spherical particles (Microtrac, §1.8).
- **Sample prep:** Dry dispersion with compressed air (Aero S); dispersion pressure
  must be titrated — too little leaves agglomerates, too much can crush particles;
  Bettersize found D50/D90 stable over 0.1–0.15MPa for their coffee, with
  reproducibility meeting ISO 13320 targets (D50 ≤3% RSD) (Bettersize PDF, same URL
  as the nane.pro link above). Malvern: 5–6g aliquots, 2bar dispersion, ~2min per
  measurement cycle incl. cleaning (https://malvernpanalytical.com/en/learn/knowledge-center/application-notes/AN150601RapidMeasurementOfCoffeePSD).
  Sympatec RODOS dry dispersion claims up to 100g samples and up to 60
  measurements/hour (https://www.sympatec.com/en/applications/coffee-particle-size-analysis).
- **Published reference numbers (volume-based):**
  - Malvern fine grade (15 aliquots): Dv10 ≈33–35µm, **Dv50 ≈236–239µm**, Dv90
    ≈485–500µm; coarse grade: Dv10 ≈765–792µm, **Dv50 ≈1470–1510µm**, Dv90
    ≈2550–2570µm; Dv50 RSD ≈0.64% (fine) / 0.67% (coarse) (Malvern AN150601 URL above).
  - Sympatec: espresso **x50 = 212µm**, filter **x50 = 342µm**; their framing:
    dust <100µm, optimum powder 100–1000µm, skins >1000µm (Sympatec URL above).
  - Bettersize Bettersizer 2600, one grinder: lever 4 → D10 29.4 / **D50 250.7** /
    D90 706.4µm; lever 10 → 37.2 / **430.3** / 1096µm; lever 16 → 119.1 /
    **639.9** / 1516µm (Bettersize PDF, nane.pro URL above).
- **Range / cost:** Sympatec HELOS/KR configurations list 0.1–3500µm
  (https://www.sympatec.com/en/applications/coffee-particle-size-analysis);
  Malvern page states detection "up to 3.5mm" (AN121220 URL above). Price not
  stated on those pages; Gagné describes laboratory laser equipment as
  "multi-hundred thousands of dollars kinds of equipment"
  (https://coffeeadastra.com/2019/04/07/an-app-to-measure-your-coffee-grind-size-distribution-2/).
- **Home feasibility:** No (lab/industrial instrument, dispersion unit, sample
  volumes in grams, minutes per measurement).

### 1.8 Dynamic image analysis, lab two-camera (Retsch/Microtrac CAMSIZER X2; Sympatec QICPIC)

- **Principle (ISO 13322-2):** A particle stream passes cameras; particles are
  recorded in motion as shadow projections and sized by software. CAMSIZER X2 uses
  **two cameras at different magnifications** (basic + zoom) so fines and coarse
  particles are captured simultaneously — with one camera, the zoom loses coarse
  particles (steps on the coarse tail) and the basic camera loses fines. Up to 310
  images/s, typical measurement 2–5min; dry dispersion at 80kPa in their coffee
  examples (https://microtrac.com/files/97980/particle-measurement-of-coffee-powder-with-dynamic-image-analysis.pdf).
  Kaffeemacher's Camsizer X2 protocol is described in §1.2.
- **Size definitions:** DIA outputs width, length and circle-equivalent diameter
  as separate distributions — for irregular coffee they differ significantly,
  while laser diffraction (spherical assumption) gives one averaged result closest
  to circle-equivalent diameter but with a larger span.
  `d50` values and % fines <200µm were "well comparable" between CAMSIZER and
  laser in their two examples, but laser missed the coarse tail: image analysis
  found particles to 2mm where laser showed **none >1200µm** (Microtrac PDF above).
  Sample characterisation: fine fraction <200µm always present, coarse fraction to
  ~2mm (same PDF). Sympatec QICPIC: ~1 million particles in 1 minute, listed
  range for one configuration 0.9–4000µm (https://www.sympatec.com/en/applications/coffee-particle-size-analysis).
- **vs sieving:** Sieve ≈ particle width (see §1.6) (Microtrac PDF above).
- **Cost / home feasibility:** Not stated on scraped pages (`unverified`); lab
  instrument — not home feasible. Its *two-magnification* idea is copyable (§5).

### 1.9 Generic static image analysis: ImageJ/Fiji (+ home "poor man's" coffee use)

- **Generic workflow (Fiji documentation):** Convert to binary by thresholding
  (manual or automatic, e.g. Otsu/max-entropy/mixture modelling), separate touching
  objects with **watershed** on a Euclidean distance map (ultimate eroded points
  dilated to watershed lines), then Analyze Particles with min/max area and
  roundness filters and outline/mask overlays, automatable by macro/plugin
  (https://imagej.net/imaging/particle-analysis).
- **Coffee use on a home forum (2014):** Print a faint 5×5cm scale square on A4,
  sprinkle grinds evenly avoiding clumping, remove chaff (it fools results), take a
  well-lit macro photo avoiding shadows, run free ImageJ, export diameter/area/
  count to a spreadsheet; the author averaged each particle's min+max **Feret
  diameters**; example counted 677 particles (https://home-barista.com/grinders/coffee-particle-size-distribution-poor-mans-approach-t28894.html).
  Forum replies flag the failure modes that still apply: touching particles become
  one blob, fines bound to larger particles skew counts/sizes, and the fines peak is
  under-represented by inadequate resolution/overexposure (same thread).

### 1.10 Phone/web camera apps beyond DiFluid (GrindLab, Coffee Grind/Burrista, Beanloom)

- **Coffee Grind (coffeegrind.app):** "Analyze coffee particle size with your
  smartphone camera … measures the particle size distribution of your coffee
  grounds" — the scraped homepage states no method, resolution, weighting, price
  or validation (`not stated on scraped page`) (https://coffeegrind.app).
- **GrindLab (iOS App Store listing):** Claims computer-vision detection of
  individual particles giving median size, uniformity score, fines % and boulders
  %, calibration with a coin or ruler, and built-in target profiles (espresso
  170–300µm, filter 400–800µm, French press 750–1000µm, cold brew 800–1200µm);
  listing shows 5.0★ from **1 rating** (https://apps.apple.com/us/app/grindlab/id6754118114).
  Weighting, resolution floor and validation not stated there — vendor claims,
  `unverified` independently.
- **Beanloom (web tool guide):** Area-equivalent-circle diameter per detected
  particle, **explicitly number-based** percentiles, an estimated "resolution
  floor" (smallest reliably resolvable diameter at the calibrated scale), a ≥30
  detected-particle minimum with warnings below 100, and the honest limits:
  "Beanloom has not been validated for physical accuracy or reliable ordering of
  grinder settings" and its D50 must not be compared directly with volume-based
  lab D50s (https://beanloom.app/guides/measure-coffee-grind-size-from-photo).

---

## 2. Direct comparison table

Costs/range figures are exactly as scraped (see §1 for citations); "not stated"
means the scraped product/lab pages gave no number.

| Method | Principle | Home feasible? | Cost (as scraped) | Range / resolution (µm) | Main weakness |
|---|---|---|---|---|---|
| Static photo, white sheet (Gagné `coffeegrindsize`, ImageJ/Fiji DIY) | Threshold + contour pixel-count → projected area; touching-particle split; area-equivalent diameter | Yes — any camera + paper; laptop analysis (https://github.com/jgagneastro/coffeegrindsize) | Free (MIT app / ImageJ) (GitHub + https://home-barista.com/grinders/coffee-particle-size-distribution-poor-mans-approach-t28894.html) | Setup-dependent pixel scale; Gagné: ~50µm fines sub-pixel in his filter setup, smallest element ~3px on iPhone (blog comments, https://coffeeadastra.com/2019/04/07/an-app-to-measure-your-coffee-grind-size-distribution-2/) | Sample prep/clumping is the hard part; no sub-pixel fines; at launch uncorrelated with any reference method (same blog) |
| Phone pad/coaster (DiFluid CoffeeOS) | Phone photo on calibrated pad → app detection | Yes — phone only (https://digitizefluid.com/pages/particle-analyzer-tool) | Coaster €28.95 (en-at storefront) + free app (https://digitizefluid.com/en-at/products/difluid-particle-analysis-coaster, https://digitizefluid.com/pages/coffeeos) | "about 100–2500µm" (coaster specs) | Vendor admits less accurate than Omni; weighting/accuracy not stated |
| Phone apps (GrindLab / Coffee Grind) | Phone photo → CV detection | Yes — phone only (https://apps.apple.com/us/app/grindlab/id6754118114, https://coffeegrind.app) | Not stated on scraped pages | Not stated on scraped pages (`unverified`) | Marketing claims ("micron-level"), tiny evidence base (1 App Store rating for GrindLab) |
| LeBrew ParticleGo | Backlit tray imaging (175mm), grayscale app analysis, adherent-particle splitting, silver-skin removal claim | Yes — portable 550g desktop box (https://lebrewtech.com/products/particlego-coffee-particle-size-analyzer) | $199.00 (same URL) | Claims 50µm resolution + 5µm accuracy — internally inconsistent vendor wording (§1.5) | No independent validation found; weighting & true size range not stated |
| DiFluid Omni | 2-D imaging sensor; vibration auto-dispersion, multi-frame best-count selection | Yes — benchtop 290g unit (https://digitizefluid.com/products/omni) | $899.99 official store (same URL) | 100–2500µm, "1µm resolution" (spec table, same URL) | Low particle counts (400–800/espresso, independent test); dispersion bias (buzz shifts D50, flings coarse to rim); weighting not stated |
| Sieve stack (Kruve / lab sieves) | Shake through mesh stack; weigh each fraction → mass distribution (https://www.retsch.com/files/5866/the-basic-principles-of-sieve-analysis.pdf) | Yes — hand sifter (https://www.kruveinc.com/products/sifter-base) | Base $129.99 / 5 sieves (same URL) | Base sieves 300–1400µm, ±20µm tolerance (same URL) | Only as many bins as sieves; fines <200µm need air-jet (Microtrac PDF); oil clogging + sample loss; measures particle width through square holes |
| Laser diffraction (Malvern/Sympatec/Bettersize) | Mie inversion of scattering rings → volume distribution, ISO 13320 (https://malvernpanalytical.com/en/learn/knowledge-center/application-notes/an121220distributionofcoffee) | No — lab/industrial, dry-dispersion unit, 5–6g aliquots (https://malvernpanalytical.com/en/learn/knowledge-center/application-notes/AN150601RapidMeasurementOfCoffeePSD) | Not stated on lab pages; "multi-hundred thousands of dollars" for lab laser gear per Gagné (blog, §1.1) | HELOS configs 0.1–3500µm (https://www.sympatec.com/en/applications/coffee-particle-size-analysis) | Spherical-particle assumption; can miss rare coarse tail (>1200µm example, Microtrac §1.8) |
| Dynamic image analysis (CAMSIZER X2 / QICPIC) | Falling-stream shadow imaging, dual magnification cameras, ISO 13322-2 (https://microtrac.com/files/97980/particle-measurement-of-coffee-powder-with-dynamic-image-analysis.pdf) | No — lab instrument (Kaffeemacher/ZHAW use, §1.2) | Not stated on scraped pages | QICPIC config 0.9–4000µm (Sympatec URL above); coffee fines <200µm to ~2mm in examples (Microtrac PDF) | Cost/access; still needs dispersion (air/vibrating chute) and representative splitting |

---

## 3. What CoffeeAdAstra (Gagné) actually did, step by step

Sources: the blog post **including Gagné's own comment replies**
(https://coffeeadastra.com/2019/04/07/an-app-to-measure-your-coffee-grind-size-distribution-2/),
the follow-up seasoning post (https://coffeeadastra.com/2019/05/27/seasoning-grinder-burrs-and-grind-quality-2/),
the app repo (https://github.com/jgagneastro/coffeegrindsize) and the community
open-DB protocol that encodes his workflow
(https://github.com/Coffee-Grind-Distribution/coffee-grind-distribution).
Attribution is marked: **[Gagné]** = his words, **[DB]** = open-DB instructions,
**[commenter]** = other people in the thread (not his method).

1. **Origin.** He first photographed grounds "spread on a white sheet" and used
   ImageJ; it "worked decently well"; Scott Rao pushed for a standalone coffee app
   **[Gagné]** (blog post). The repo describes itself as detecting grounds "in a
   white-background picture" (repo URL above).
2. **Sample prep — grind onto the sheet.** Single-dose/single-bean grind directly
   onto white A4 (210×297mm) or US Letter paper, moving paper or grinder to spread
   grinds evenly; brush stuck grinds onto the paper; gently separate clusters with
   a fork/chopstick **[DB]**. His own tips: sprinkle with two fingers from a foot
   or two above the sheet, a small amount per second, moving around; tear the tip
   of a Q-tip to grab chaff (chaff removal matters) **[Gagné, comments]**. He
   repeatedly calls sample preparation "the hardest part of imaging" **[Gagné,
   comments]**; espresso grinds cluster easily and rubbing between fingers makes
   it worse **[Gagné, comments]**, and fines stick to boulders with (then) no
   un-sticking solution **[Gagné, comments]**.
3. **Camera/lighting/geometry.** Any camera/phone ≥8MP is acceptable for the DB,
   but the photo must have **good lighting, no shadows, perpendicular to the
   paper, as much of the entire paper in frame as possible**; submissions not
   meeting this are rejected **[DB]**.
4. **Calibration.** In-app: *Select Reference Object* = the paper's two opposite
   diagonal corners; enter the paper diagonal as Reference Physical Size —
   **364mm for A4, 353mm for US Letter** **[DB]**. Then *Select Analysis Region*
   just inside the paper corners **[DB]**. (A metal ruler with 1mm markings is an
   alternative scale object users brought to the thread **[commenter]**.)
5. **Thresholding.** *Threshold Image* → *Launch Particle Detection* **[DB]**.
   Default threshold 58% is mentioned in a comment reply, in the context of a
   not-yet-enabled sub-pixel mode; the exact definition of that 58% is only in the
   manual PDF — `unverified` (the 47.2MB manual at
   https://github.com/jgagneastro/coffeegrindsize/blob/master/Help/coffee_grind_size_manual.pdf
   could not be scraped: Firecrawl returned HTTP 413 RESPONSE_TOO_LARGE).
   No flat-field/distortion correction in that version: "I don't do distortions
   or image treatments for now – it would be easy to also flat field by taking a
   first image without the particles" **[Gagné, comments]**. (A light-table phone
   trick and empty-frame flattening were suggested by commenters **[commenter]** —
   suggestions, not his implementation.)
6. **Touching-particle separation (his algorithm, in his words).** "I made an
   algorithm that is dedicated to being able to calculate the surface of highly
   non spherical particles, and at the same time separate two particles that are
   touching to mimick a large one. The last part is done by selecting a reference
   pixel (darkest one) and see if all paths from that reference toward a given
   region of the particle always has to pass through some bright (i.e. edge)
   pixels. If that's the case then the region in question is dropped." **[Gagné,
   comments]**
7. **Projected area + circularity.** Area = pixels inside the non-circular
   contour (no circularity assumption). Circularity per particle = projected area
   ÷ area of the smallest enclosing circle; output in the CSV on Save Data
   **[Gagné, comments]**.
8. **Clusters.** If clumps are detected, use *Erase Clusters* to omit that part of
   the image — or retake the photo **[DB]**.
9. **Histogram / mass conversion.** *Create Histogram*; the blog's example figure
   shows bars by particle diameter with heights = contribution **by mass**, a mean
   diameter marker, and a "characteristic width" covering ~68% **[Gagné, blog]**.
   Mass/volume conversion assumptions as in §1.1 (constant 3-D↔projected ratio, or
   flat-lying largest-axis) **[Gagné, comments]**.
10. **Statistics / merging.** Errors are Poisson small-number statistics — "the
    #1 limitation of this software" at launch, with image-merging planned
    **[Gagné, comments]**; by the seasoning post he routinely combined **12 photos
    ≈ 15,000 particles** per sample and calls the Poisson error "the fundamental
    limit in precisely measuring the average particle surface from the limited
    number of particles" (https://coffeeadastra.com/2019/05/27/seasoning-grinder-burrs-and-grind-quality-2/).
11. **Known limits he states.** Not made for particles smaller than one pixel;
    ~50µm fines would be sub-pixel for most filter grinds "unless a crazy
    resolution camera is used"; an iPhone can't resolve micron-sized dust;
    macro close-ups of fines need a separate sample collection and shrink the
    field of view **[Gagné, comments]**. A surface-vs-brightness sub-pixel model
    was coded but deliberately not enabled by default pending zoom tests
    **[Gagné, comments]**.
12. **Validation status then.** Uncorrelated with other methods (§1.1). His
    argument for trustworthiness is inspectability of outline images **[Gagné,
    comments]**.

---

## 4. Reference PSD numbers worth benchmarking against (all volume-based unless noted)

- Espresso x50 ≈212µm, filter x50 ≈342µm — Sympatec laser examples
  (https://www.sympatec.com/en/applications/coffee-particle-size-analysis).
- Malvern fine grade Dv50 ≈236–239µm (Dv10 ≈34, Dv90 ≈490µm); coarse grade
  Dv50 ≈1470–1510µm (https://malvernpanalytical.com/en/learn/knowledge-center/application-notes/AN150601RapidMeasurementOfCoffeePSD).
- Bettersize lever 4/10/16 on one grinder: D50 250.7 / 430.3 / 639.9µm, D90
  706 / 1096 / 1516µm (Bettersize PDF, https://www.nane.pro/wp-content/uploads/DIF_AlimentosBebidas_Bettersizer_Application-of-Laser-Particle-Size-Analyzer-in-Coffee.pdf).
- Kaffeemacher espresso: x50 typically 200–300µm, fine peak 30–70µm, Qf<100µm is
  the headline fines metric (https://kaffeemacher.de/en/blogs/coffee-knowledge/coffee-particle-distribution).
- DIA vs laser on the same coffee: d50 and %<200µm comparable, but laser missed
  >1200µm particles that imaging found to ~2mm (Microtrac PDF,
  https://microtrac.com/files/97980/particle-measurement-of-coffee-powder-with-dynamic-image-analysis.pdf).

Note the spread: laser "espresso D50 ≈212–250µm" vs Gagné's filter-grind
"average diameter ≈1.25mm" target in the open DB
(https://github.com/Coffee-Grind-Distribution/coffee-grind-distribution) — different
grinds *and* different weightings/averages; do not treat them as the same quantity.

---

## 5. Verdict for a Fujifilm X-T6 (camera, not phone) laptop app in Blood

### Copy

1. **Gagné's core protocol, upgraded by the fixed-camera rig:** matte white sheet,
   grounds sprinkled from height with two fingers, chaff removed, photographed
   perpendicular with even shadow-free lighting, full in-frame scale reference —
   but on a copy stand/tripod with **manual exposure and manual focus locked**,
   so an empty-background flat-field frame *is* practical (the commenter idea
   Gagné didn't implement, §3 step 5). Shoot RAW or fixed JPEG; never auto-framing.
   (Protocol sources: §3 steps 2–5.)
2. **Per-image in-plane calibration** (paper diagonal 364mm A4 / 353mm Letter, or a
   ruler/coin in the same plane as the grounds) and a **reported pixel scale in
   µm/px + resolution floor on every result** (Beanloom's honest-field pattern,
   §1.10). Camera height may vary; calibration must not be assumed from EXIF alone
   — GrindLab's quarter-in-frame is the same idea, but vendor-verified nothing.
3. **Projected area first, conversions labelled.** Primary output = detected
   projected areas + area-equivalent diameters; number-, area- and
   (assumption-flagged) mass-weighted percentiles as *separate, labelled* series.
   Never present a converted mass-% as a direct measurement (Gagné's own
   assumptions, §3 step 9; Beanloom's weighting warning, §1.10).
4. **Inspectable outlines + erase/retake workflow** (Gagné outline images,
   ImageJ *Show: Outlines*, Beanloom "inspect the marks before reading D50"):
   every result ships with an overlay the user can reject. (§3 step 8; Fiji,
   https://imagej.net/imaging/particle-analysis.)
5. **Touching-particle splitting** — implement Gagné's darkest-seed/bright-edge
   path idea *or* Fiji watershed (Euclidean-distance-map ultimate eroded points),
   and validate visually on clustered espresso samples (Fiji URL above; §3 step 6).
6. **Particle-count discipline:** merge multiple frames, report N detected
   particles and Poisson-style uncertainty, refuse/treat cautiously small N —
   Gagné's 12-photo/~15k-particle practice and Beanloom's ≥30/minimum-warning
   fields are the floor, not the target (§3 step 10; §1.10).
7. **Two-magnification capture (copy the CAMSIZER principle, not the instrument):**
   one wide frame for boulders/coarse tail + one macro series for the fine end,
   merged carefully — because single-camera DIA demonstrably loses fines *or*
   coarse tail (Microtrac Fig. 3, §1.8). Report a censored "< resolution floor"
   fraction instead of inventing a <100µm fines % from a wide shot.
8. **Kaffeemacher-style reporting metrics** where resolvable: D10/D50/D90 *by
   stated weighting*, %<100µm only if the resolution floor supports it, and a
   main-peak-width statistic (their 60% coarse peak width, §1.2) alongside Gagné's
   mean±characteristic-width/Q-factor (§3, §1.1).
9. **Controlled dispersion, measured for bias:** vibration/air-puff/brush-dusting
   all help separation (Omni buzz, Gagné sprinkle tips, McKeon's dusting) — but
   log which dispersion was used and re-run a no-dispersion control, because
   dispersion moves D50 and ejects coarse particles (Omni guide's 709 vs 1722µm
   example; McKeon buzz-vs-dusted significance, §1.3).
10. **Sieve spot-checks as ground truth for coarse bins:** a 2-sieve Kruve split
    (e.g. 400/800µm) weighed on a kitchen scale gives mass-% above/below cut
    sizes to sanity-check the image percentiles *above the resolution floor*
    (Kruve sequential method + Retsch weighing principle, §1.6). Remember sieve
    ≈ particle width (Microtrac, §1.8), so expect — and document — an offset.

### Avoid

1. **Vendor number-soup:** ParticleGo's mutually contradictory "5µm" claims
   (§1.5), Omni's 1µm "resolution" beside a 100µm floor (§1.3), phone apps'
   "micron-level" claims with no stated floor (GrindLab, §1.10). In our app,
   *bin width ≠ pixel scale ≠ detection limit ≠ accuracy* — name all four separately.
2. **Direct D50 comparisons across weightings** (number vs volume vs mass) and
   across size definitions (Feret max/min-mean, width, length, area-equivalent are
   different distributions for irregular grounds — Microtrac §1.8, home-Barista
   thread §1.9). Print the definition next to every number.
3. **Small-N precision theatre:** single-frame Omni-style readings (400–800
   particles) or "best frame = highest count" selection (Omni auto-disperse picks
   the max-count frame — a selection bias, §1.3). No merging, no uncertainty, no claim.
4. **Sub-pixel fines by brightness** until validated: Gagné coded it and
   deliberately left it off pending tests (§3 step 11).
5. **Claiming <100µm fines from a full-sheet wide photo:** Gagné and the forum
   thread both show the fines peak is the first casualty of pixel scale (§3
   step 11; §1.9). Measure fines with a dedicated macro series or don't report them.
6. **Spherical/Mie language for grounds:** laser percentiles are volume-equivalent
   spheres; say so when benchmarking, and expect imaging (area-equivalent) to
   differ in span even when d50 agrees (Microtrac §1.8).
7. **Uncorrected geometry:** Gagné's no-distortion-correction pipeline relied on
   "perpendicular, good lighting" discipline (§3 steps 3, 5). With a fixed X-T6
   rig we can do better (flat-field, fixed stand) — not copying his shortcut is a
   deliberate upgrade, and it should be validated with a grid/ruler photo.
8. **Treating tasting correlations as validation:** Kaffeemacher's >300µm-peak-
   width "scattered taste" and similar claims are lab experiential correlations
   (§1.2), not metrology. Use them as reporting inspiration, not targets.

### Bottom line

The credible home lineage is Gagné (static white-sheet imaging, projected area,
inspectable outlines, honest limits) → ImageJ/Fiji generic segmentation →
Kaffeemacher/lab DIA for *reporting metrics and two-scale capture*. The
commercial boxes (Omni $899.99, ParticleGo $199) automate dispersion and
reporting but publish no weighting basis and no independent validation in the
sources scraped here; laser diffraction remains the volume-weighted reference
(and is not home-feasible). For X-T6 + Blood: build the Gagné protocol with a
fixed rig, two magnifications, labelled weightings, count/uncertainty reporting,
and sieve spot-checks — and publish the resolution floor with every chart.

---

## 6. Source list

### Scraped in full (TinyFish fetch_content; Firecrawl attempted for the manual PDF and the dead Medium link)

Seed URLs (all 4):
1. https://coffeeadastra.com/2019/04/07/an-app-to-measure-your-coffee-grind-size-distribution-2/
2. https://lebrewtech.com/products/particlego-coffee-particle-size-analyzer
3. https://digitizefluid.com/pages/particle-analyzer-tool
4. https://kaffeemacher.de/en/blogs/coffee-knowledge/coffee-particle-distribution

Additional full scrapes:
5. https://github.com/jgagneastro/coffeegrindsize
6. https://github.com/Coffee-Grind-Distribution/coffee-grind-distribution
7. https://coffeeadastra.com/2019/05/27/seasoning-grinder-burrs-and-grind-quality-2/
8. https://digitizefluid.com/products/omni
9. https://digitizefluid.com/blogs/difluid-resources/omni-complete-guide
10. https://digitizefluid.com/en-at/products/difluid-particle-analysis-coaster
11. https://digitizefluid.com/pages/coffeeos
12. https://lebrewtech.com/blogs/particle-size/particlego-a-complete-revolution-in-coffee-particle-analysis-for-perfect-brews-1
13. https://www.kruveinc.com/pages/kruve-sifter
14. https://www.kruveinc.com/products/sifter-base
15. https://www.kruveinc.com/pages/brew-every-particle-sequential-sifter-method
16. https://malvernpanalytical.com/en/learn/knowledge-center/application-notes/an121220distributionofcoffee
17. https://malvernpanalytical.com/en/learn/knowledge-center/application-notes/AN150601RapidMeasurementOfCoffeePSD
18. https://www.sympatec.com/en/applications/coffee-particle-size-analysis
19. https://microtrac.com/files/97980/particle-measurement-of-coffee-powder-with-dynamic-image-analysis.pdf
20. https://www.nane.pro/wp-content/uploads/DIF_AlimentosBebidas_Bettersizer_Application-of-Laser-Particle-Size-Analyzer-in-Coffee.pdf
21. https://www.retsch.com/files/5866/the-basic-principles-of-sieve-analysis.pdf
22. https://imagej.net/imaging/particle-analysis
23. https://home-barista.com/grinders/coffee-particle-size-distribution-poor-mans-approach-t28894.html
24. https://rmckeon.medium.com/particle-analysis-by-difluid-omni-c2c49f3bfd2b
25. https://coffeegrind.app
26. https://apps.apple.com/us/app/grindlab/id6754118114
27. https://beanloom.app/guides/measure-coffee-grind-size-from-photo

Attempted but failed to retrieve content (recorded honestly):
- https://github.com/jgagneastro/coffeegrindsize/blob/master/Help/coffee_grind_size_manual.pdf
  — 47.2MB PDF; Firecrawl scrape (PDF parser) failed HTTP 413 RESPONSE_TOO_LARGE.
  Manual-only details (e.g. the exact meaning of the 58% default threshold) are
  therefore `unverified` in this report.
- https://medium.com/data-science/comparing-laser-diffraction-to-imaging-of-coffee-particles
  — returns 404 PAGE NOT FOUND via both TinyFish and Firecrawl; not used.
- https://www.mt.com/us/en/home/applications/Laboratory_weighing/sieve-analysis.html
  — TinyFish target_http_error 406; the Retsch sieve PDF (21) was used instead.

### Searched (TinyFish search; snippets only — no claim rests solely on a snippet except where marked `unverified`)

- "CoffeeAdAstra coffee grind size app manual github Gagne method white sheet"
- "DiFluid Omni coffee particle analyzer specifications resolution price"
- "Kruve sifter sieve analysis coffee particle size distribution microns"
- "laser diffraction coffee particle size distribution espresso D50 microns published"
- "ImageJ Fiji coffee grounds particle analysis diameter"
- "CoffeeOS DigitizeFluid particle analyzer pad smartphone DiFluid Omni"
- "Retsch Camsizer X2 dynamic image analysis particle size principle"
- "ParticleGo LeBrew review test accuracy laser diffraction comparison" (no independent test found)
- "DiFluid Omni how does it measure particle size camera principle"
- "KRUVE Sifter price buy sieves 400 800 micron"
- "phone app measure coffee grind size distribution camera analyzer"
- "Mastersizer laser diffraction espresso coffee D50 200 µm fines percent"
- "analytical sieve analysis weigh mass retained each sieve particle size distribution percent"

Search-only names seen but **not** used for any factual claim (not scraped):
DOSE app (doselab.app / App Store id6775009587), a 2026 EngrXiv Fiji/ImageJ preprint
(engrxiv.org/preprint/view/7507), and a Reddit DIY ParticleGo/Omni thread — listed
here only so the coordinator knows they exist and were deliberately not relied on.
