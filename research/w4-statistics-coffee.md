# W4 — Particle-size-distribution statistics & coffee/brew interpretation

Research for issue #1. Purpose: decide **which numbers the final app must report** so a home
user can compare grinder settings without being misled by a single "average grind size".

Method: web search + scraping (Firecrawl, TinyFish), not memory alone. Key pages were
actually fetched (see §8). Claims that could not be verified from a fetched primary source
are marked **[unverified]**; app-design recommendations that are ours (not a cited standard)
are marked **[proposed]**.

> Ambiguity warning, taken from a real source: Kaffeemacher defines x50 once as "50% of
> particles are smaller" and in its own summary box as "50% of the **volume** … smaller"
> [S1]. Those are different numbers (see §1.2). The app must never print a bare "D50" —
> always `Dn50` (number) or `Dv50` (volume) [S4][S5][S6].

---

## 1. Definitions and formulas

Let particle *i* have (equivalent) diameter `d_i` (µm) and count weight `n_i` in a size class.
What "diameter" means for an irregular coffee particle depends on the instrument: projected-area
equivalent diameter `d = sqrt(4A/π)`, maximum Feret length, laser-diffraction equivalent sphere,
sieve aperture, etc. These are **not interchangeable** [S2][S3][S9][S10]. Always state which one.

### 1.1 Cumulative undersize Q(d)

`Q(d)` = fraction (count, surface or volume — state which) of the sample with size `≤ d`.
`Q` rises monotonically 0 → 100% [S1][S4]. It is read at three standard points:

| Symbol | Meaning (volume example) |
|---|---|
| `Dv10` (a.k.a. D10) | size below which 10% of total **volume** lies |
| `Dv50` (D50, median) | size below which 50% of total volume lies |
| `Dv90` (D90) | size below which 90% of total volume lies |

Malvern/Horiba define Dv(10/50/90) exactly this way [S4][S6]; ISO 13320 uses the same
cumulative-undersize percentile language for laser diffraction [S15]. By analogy
`Dn50` = median by **number**, `Ds50` = median by **surface area**. Interpolate quantiles on a
log-size axis between bins **[proposed: log-linear interpolation of Q vs ln d, stated in the
report]**, because coffee sizes span decades.

### 1.2 Why Dn50 ≠ Dv50 (the single biggest reporting trap)

Image analysis natively counts particles → number distribution. Laser diffraction natively
reports a volume distribution. Anton Paar: microscopy gives number-weighted results, laser
diffraction volume-weighted; in volume results "a few large particles might outweigh numerous
smaller particles", while number weighting represents fines and coarse equally [S2].
Consequences:

- `Dv50 > Ds50 > Dn50` essentially always for a wide distribution (volume weighting pulls the
  median toward the coarse tail). The gap grows with distribution width (§2, Hatch–Choate).
- A camera app that silently prints its number-median as "D50 ≈ 150 µm" will look ~2× finer
  than a laser-diffraction "Dv50 ≈ 300 µm" for the *same* grounds. Cross-instrument
  comparisons are invalid unless weighting and diameter definition match.

### 1.3 Mean diameters D[3,2] and D[4,3]

Moment-ratio means, `D[p,q] = Σnᵢdᵢᵖ / Σnᵢdᵢᶠ` [S5][S6]:

| Name | Formula (by count) | Formula (by volume class Vᵢ) | Reads as |
|---|---|---|---|
| **D[3,2] Sauter mean** | `Σnᵢdᵢ³ / Σnᵢdᵢ²` | `ΣVᵢ / Σ(Vᵢ/dᵢ)` (harmonic in V) | diameter of sphere with same total volume-to-surface ratio — **surface-area-weighted** mean [S5][S6] |
| **D[4,3] De Brouckère mean** | `Σnᵢdᵢ⁴ / Σnᵢdᵢ³` | `ΣVᵢdᵢ / ΣVᵢ` (arithmetic in V) | **volume/mass-weighted** mean [S5][S6] |

- `D[3,2]` is the extraction-relevant one: surface area per unit mass ∝ `1/D[3,2]`, so it is
  dragged down by fines even when they are little mass. Horiba explicitly maps D[3,2] →
  surface distribution mean, D[4,3] → volume distribution mean [S6].
- `D[4,3]` is dragged up by boulders. For wide/bimodal coffee the two differ by ~4×
  (espresso example: D[3,2] 81 µm vs D[4,3] 308 µm, §4.2) — reporting only one hides the shape.
- Worked check (this report, computed): 1000 particles @100 µm + 1 @1000 µm → D[3,2]=182 µm,
  D[4,3]=550 µm, even though the count median is 100 µm.

### 1.4 Span and width

- **Span = (Dv90 − Dv10) / Dv50** (volume basis unless stated) — normalised width of the central
  80% [S4][S7]. Unitless; compare only within same weighting/instrument.
- Kaffeemacher's grinder-test metric "60% Coarse Peak Width" = size range containing 60% of the
  coarse (>100 µm) particles only, fines excluded; they report >~300 µm width associated with
  "scattered" espresso flavour in their >70-grinder tests [S1]. The exact percentile endpoints
  (presumably 20th–80th of the coarse-only distribution) are **not** stated in the fetched text —
  **[unverified]** exact definition; if the app adopts it, define it explicitly **[proposed:
  `W60 = Qcoarse⁻¹(0.80) − Qcoarse⁻¹(0.20)`, coarse = renormalised >100 µm volume]**.
- Span misleads for strongly bimodal coffee: Dv10 may sit in the fines peak and Dv90 in boulders,
  so span mixes modes. Always pair span with the histogram (§5).

### 1.5 Fines, boulders, modes

- **Fines %** = volume fraction `< 100 µm` (`Qv(100 µm)`). This is the dominant convention in
  coffee research: Smrke et al. define "share of fines" as volume share <100 µm [S11];
  Kaffeemacher uses Q<100µm and notes a valley near 100 µm between fines peak and main peak
  [S1]; Mo et al. likewise [S12 via S13]. Other cutoffs seen in practice (<50, <200, <500 µm)
  measure different tails — report the cutoff with the number, and export the full curve so
  cutoffs can be recomputed. Note Gagné's image app could *not* resolve ~50 µm fines at normal
  camera distances [S8] — see §6.
- **Boulders %** = volume fraction `> 1000 µm` (common shorthand; Gagné's app used ~2 mm
  "boulders" for a ~1 mm grind [S8]). **[Proposed]** also export `>2× main-peak mode`, because
  for French-press grinds >1000 µm is the *main* population, not outliers — a fixed 1000 µm
  cutoff is only an "oversize tail" metric for espresso/filter grinds.
- **Mode / bimodality:** a mode is a peak of the *incremental* (density) curve. Mode position
  depends on weighting **and** on plotting density vs diameter vs vs ln(diameter) — a peak on a
  log-bin histogram is the mode of `dQ/dln d`, not of `dQ/dd`. Coffee is characteristically
  **bimodal**: a fines peak (~25–70 µm, §4) plus a main/coarse peak that moves with the grind
  setting while the fines peak stays put [S1][S12][S13]. State binning whenever a mode is quoted.

---

## 2. Number → volume/mass conversion

For particles counted by number, assign each the weight of an equivalent sphere of equal density:

```
wᵢ(volume)  ∝  nᵢ · (π/6) · dᵢ³        →   Qv(d) = Σ_{dᵢ≤d} nᵢdᵢ³ / Σ_all nᵢdᵢ³
wᵢ(surface) ∝  nᵢ · π · dᵢ²            →   Qs(d) = Σ_{dᵢ≤d} nᵢdᵢ² / Σ_all nᵢdᵢ²
```

`π/6` cancels; Malvern's guide states the relative contribution in a volume distribution is
proportional to the cube of particle size [S14]; Anton Paar gives the same number/surface/volume
weighting picture [S2]. Gagné's app is explicit that projected 2-D area is measured directly,
while volume/mass require assumptions (constant 3-D-to-projected ratio, or particles lying flat
showing their largest axis) [S8].

**Assumptions (all must be printed with results, §6):**
1. Same shape factor for every size — i.e. a 50 µm fragment and a 1000 µm chunk are both scaled
   copies of one shape. False for coffee (flakes vs chunks), and conversion error grows with span.
2. Same density/porosity for fines and boulders.
3. The measured `d` (projected-area equiv. diameter, Feret, …) is the diameter of that equivalent
   sphere. Using max-Feret instead of area-equivalent diameter inflates coarse/flat particles.
4. Every counted particle is a single particle (touching pairs segmented as one → fake boulder).

**Sensitivity / intuition (numbers computed for this report):**

- One 1000 µm particle has the volume of **1000** particles of 100 µm (`10³`). So
  1000×100 µm + 1×1000 µm is 99.9% fines **by number** but exactly 50/50 **by volume**.
  That is why Dn50 (100 µm) and Dv50 (≈100 µm in this contrived case, D[4,3]=550 µm) tell
  opposite stories, and why fines are nearly invisible by volume yet dominate by number/surface.
- Weighting exponent amplifies measurement error: a +10% diameter error ⇒ +33% volume weight.
- For a *lognormal* population only, percentiles shift by fixed factors (Hatch–Choate):
  `ln Dg,V = ln Dg,N + 3·ln²σg`, `ln Dg,S = ln Dg,N + 2·ln²σg` [S17]. With geometric SD
  σg = 1.8 (a wide grind), `Dv50/Dn50 ≈ 2.8×`; σg = 2.0 ⇒ `≈4.2×` (computed). Do **not** apply
  Hatch–Choate to bimodal coffee — use the direct `d³` reweighting of the measured particles.

---

## 3. Distribution models — when each fits coffee

| Model | Cumulative undersize Q(d) | Parameters to report | Linearised fit | Coffee verdict |
|---|---|---|---|---|
| **Lognormal** | `Φ((ln d − μ)/σ)` where μ=ln(geometric mean)=ln(median), σ=ln σg [S17] | median (=geometric mean), σg; span = `2·sinh(1.2816σ)` | probit(Q) vs ln d straight line | Good for a *single* mode (e.g. main peak alone, aerosols [S17]). A single lognormal cannot represent bimodal coffee; a **2-component lognormal mixture** (fines mode + main mode) is the natural parametric form **[proposed, optional]** — cf. Bora & Briesen 2026: a single characteristic diameter is "insufficient to represent a typical bimodal PSD of coffee grounds" and they fit bimodal models instead [S18]. |
| **Rosin–Rammler (Weibull)** | `Q = 1 − exp(−(d/d′)ⁿ)` [S19][S20] | characteristic size `d′` = d63.2 (63.2% undersize), modulus `n` uniformity constant (higher = narrower) [S19][S20] | `ln(−ln(1−Q)) = n·ln d − n·ln d′` | Standard in comminution/crushing; textbook guidance: RR satisfactory for **coarse** distributions [S21]. For coffee it can describe the main peak if fitted above ~100 µm, but one RR curve will miss the fines peak (predicts too few fines). |
| **Gates–Gaudin–Schuhmann** | `Q = (d/k)ᵐ` for `d ≤ k`, 100% at top size k [S22][S21] | top size `k`, distribution modulus `m` | log Q vs log d straight line | Textbook guidance: GGS generally more precise for **fine** distributions [S21]. Hard cap at `k` is wrong for coffee boulder tails; log–log linearity fails across a bimodal valley. |

**Fit-quality check (mandatory if a model is shown) [proposed]:**
1. Fit on the stated weighting (volume), over the stated range (e.g. 5–95% of Q).
2. Report RMSE and max |Qfit − Qdata| in **percentage points**, plus predicted-vs-observed
   Dv10/Dv50/Dv90. R² on a linearised plot alone is not sufficient (it hides tail misfit).
3. Show model curve overlaying data. Never extrapolate outside the measured size range.
4. If RMSE > ~3 pp or Dv50 error > ~5%, label the model "descriptive only" and rely on the
   empirical quantiles. **The empirical Dv10/50/90 are the primary report; models are secondary.**
   **[Proposed thresholds — no coffee-specific standard found.]**

---

## 4. Coffee grounding (cited ranges)

### 4.1 Typical central sizes by brew method

These are *target/typical* central-size ranges from practitioner charts, **not** a standard and
not all Dv50s — measurement basis varies by source, which is exactly why the app must fix one
basis (§1.2). Ranges corroborated across sources:

| Method | Typical central particle size | Sources |
|---|---|---|
| Espresso | ~180–400 µm; Kaffeemacher x50 "several hundred µm, e.g. 200–300 µm" for espresso settings [S1]; Mahlkönig: espresso particles typically 200–400 µm [S23] | [S1][S23][S24][S25] |
| Moka pot | ~360–660 µm [S24]; ~400–600 µm [S25] | [S24][S25] |
| Pour-over / filter | V60 ~400–700 µm [S24]; pour-over ~600–1000 µm [S25]; filter machine 300–900 µm [S24]. UC Davis drip experiments used medians 770 / 928 / 1115 µm (fine/medium/coarse) **[secondary citation]** [S26] | [S24][S25][S26] |
| French press (immersion, coarse) | ~690–1300 µm [S24]; ~1000–1400 µm [S25] | [S24][S25] |

Measured (not chart) anchors: Sympatec laser-diffraction application note reports x50 = 212 µm
(espresso) and 342 µm (filter) for their example samples — single samples, not population
ranges [S10]. Treat all ranges above as "sanity check your app's output", not acceptance limits.

### 4.2 Published laser-diffraction numbers (Mo et al. 2023, via secondary summary)

Mo et al. measured four grinds of one arabica blend by laser diffraction; values below are as
tabulated by Coffearium's source-checked summary **[secondary — primary table not fetched]** [S13][S12]:

| Grind | D[3,2] | D[4,3] | Volume <100 µm |
|---|---|---|---|
| Espresso (E) | 81.0 µm | 308 µm | 29.21% |
| Capsule espresso (H) | 90.1 µm | 341.6 µm | 27.52% |
| Moka (M) | 116 µm | 372 µm | 20.26% |
| Drip filter (F) | 214 µm | 673 µm | 9.7% |

Two lessons: (1) D[3,2] ≪ D[4,3] (factor ~3–4) — proof that one "average" hides bimodality;
(2) even drip grinds carry ~10% volume below 100 µm. The fines peak stayed at ~25–50 µm
(cell-size fragments) across grinds while the coarse peak moved [S13][S12].

### 4.3 What fines/boulders do in the cup

- **Fines lower bed permeability → slower flow, longer shots** (Smrke et al. 2024, *Sci. Rep.*,
  primary): increasing the <100 µm share at fixed median decreased permeability and flow rate;
  PLS regression on full PSDs confirmed fines, not median size, as the key predictor; effect on
  extraction *efficiency* was marginal, aroma rose non-linearly with yield [S11]. Their intro
  also notes too-fine grinds can cause uneven extraction and *lower* yields [S11] — consistent
  with the 2020 *Matter* modelling result (search-level) [S27].
- **Fines over-extract / boulders under-extract** (Kaffeemacher, >70 grinders tested): high
  fines → more body but bitterness/over-extraction risk and puck clogging, so fines-rich
  grinders must be set coarser to flow; low-fines (unimodal) grinders can be set much finer
  without choking; wide main peak (>~300 µm by their metric) → "scattered" flavour from
  simultaneous over- and under-extraction [S1]. Gagné's analysis of 24 of their grinders found
  baristas effectively dial in total fines to hit flow/pressure [S1].
- **Fines migration** (fines washing down and clogging the filter end) is **not** established:
  Mo et al.'s before/after imaging found porosity *decreasing* from outlet to inlet after
  extraction, opposite to the migration prediction, and Coffearium notes no study has measured
  migration directly in a percolation bed [S13]. Do not present migration as fact in the app.

### 4.4 Bimodality and burr type — only what is sourced

- Bimodal espresso PSD and the fines peak are well sourced [S1][S11][S12][S18].
- **Single sourced flat-vs-conical example:** Gagné's app comparing a Baratza Forté (54 mm flat)
  vs Lido 3 (48 mm conical) at a similar ~1 mm main peak: the Forté produced *less* fines
  (<0.5 mm, by mass in his image analysis) and slightly fewer ~2 mm boulders [S8]. This is one
  pair of grinders at one coarse setting measured by one 2-D imaging method.
- **No universal "flat = X, conical = Y" rule is verified.** Secondary blogs assert opposite
  generalisations (search results, not fetched/verified) **[unverified — do not use]**. The app
  should report measured PSD shape per grinder/setting and let users compare, not encode a
  burr-type stereotype.

---

## 5. Recommended report for a home user comparing settings

### 5.1 Headline numbers (small set, volume basis first)

| # | Number | Why |
|---|---|---|
| 1 | **Dv50** (µm) | "average grind size"; moves left/right with setting [S1] |
| 2 | **Dv10, Dv90** (µm) + **span** | width of central 80% [S4] |
| 3 | **Fines % vol <100 µm** | strongest flow/extraction lever found [S11][S1] |
| 4 | **Boulders % vol >1000 µm** | oversize tail (espresso/filter); see §1.5 caveat |
| 5 | **D[3,2]** (µm) | surface-area size; extraction-rate proxy [S5][S6] |
| 6 | **Main-peak mode** (µm, volume, log bins) + fines-peak present? | shows bimodality setting actually moved |
| 7 | **Dn50** (µm, in details) | native camera count median; prevents silent basis-switching |

Also export (not headline): D[4,3], Ds50, Qv at 50/100/200/500/1000 µm, full binned tables
(number, surface, volume per bin) so any cutoff/weighting can be recomputed.

### 5.2 Mandatory charts

1. **Cumulative by volume** `Qv(d)`, log x-axis (µm), 0–100% y-axis, with Dv10/Dv50/Dv90 markers
   and a vertical line at 100 µm (fines) [chart form per S1][S4]. Overlay settings being compared.
2. **Histogram/incremental by volume**, equal-width log bins, same log x-axis — this is the only
   chart where bimodality/fines peak is visible [S1]. State bin width (e.g. √2 series).

Number-basis curves belong in export/details, not overlaid on the headline chart **[proposed]**.

### 5.3 Settings-comparison table / export

One row per measurement (CSV export; identical fields in JSON):

```
run_id, date, grinder, burr_type, setting, coffee_id, roast, dose_g, purge_g,
n_particles, n_images, um_per_px, min_size_um, diameter_def, weighting_headline,
Dv10_um, Dv50_um, Dv90_um, span_v, Dn50_um, D32_um, D43_um,
fines_pct_vol_lt100, boulders_pct_vol_gt1000, main_mode_um, fines_peak_present
```

Plus a per-run bin table (`bin_lo_um, bin_hi_um, n, pct_number, pct_surface, pct_volume`).
ISO 9276-1 covers graphical representation of PSD results [S15]; ISO 9276-2 covers calculation
of average sizes/moments from distributions [S16]; ISO 13322-1 covers static image analysis
for PSD [S28]. Exact clause-level reporting rules were **not** verified (standard texts are
paywalled; only titles/scopes fetched) **[unverified]** — the fields above follow the
titles/scopes plus Malvern/Horiba practice [S4][S5][S6][S7].

### 5.4 Repeatability acceptance **[proposed — home-user rule, not a cited standard]**

- ≥3 repeats per setting (fresh grind each, same protocol §6), report mean ± SD/CV.
- Accept a setting comparison only if **Dv50 CV ≤ 5%** and fines-% range ≤ 5 pp across repeats;
  otherwise re-sample (usually: more particles / better spreading, §6). For scale: the UC Davis
  drip medians were reported as 770±10, 928±3, 1115±74 µm (CV ≈ 0.3–6.6%) **[secondary]** [S26].
- Never compare settings differing by less than repeatability noise; show error bars on charts.

---

## 6. Uncertainty — what the camera app must not hide

1. **Particle count (small-number statistics).** Gagné: Poisson/small-number error is "the #1
   limitation" of photo-based measurement; merging images reduces it [S8]. For a bin fraction
   `p` from `N` particles, `SE ≈ sqrt(p(1−p)/N)` (computed for this report):

   | N | SE at p=50% | SE at p=10% | SE at p=2% (tail bin) |
   |---|---|---|---|
   | 100 | 5.0 pp | 3.0 pp (30% rel.) | 1.4 pp (70% rel.) |
   | 1,000 | 1.6 pp | 0.95 pp (9.5% rel.) | 0.44 pp (22% rel.) |
   | 10,000 | 0.5 pp | 0.30 pp (3% rel.) | 0.14 pp (7% rel.) |

   Volume-weighted tails are worse: a handful of boulders carry the volume, so *effective* N for
   Dv90/boulders-% is the count of large particles, not total N. **[Proposed]** bootstrap over
   particles/images for Dv-quantile CIs and always print tail counts.
2. **Sampling/segregation.** Fines sift down and cling to large particles; a heap sample is not
   representative. Kaffeemacher use a mechanical sample divider for exactly this reason [S1];
   Gagné notes fines sticking to boulders and sub-pixel fines being lost [S8]. Protocol:
   sprinkle a thin monolayer, don't pour a pile; multiple fields; exclude touching clumps by a
   stated rule.
3. **Cutoffs and edges.** Minimum detectable size (≈2–3 px; a 50 µm fine needs `µm/px ≤ ~17–25`
   to be counted at all) truncates the left tail → Dn50/span/D[3,2] biased coarse, fines-%
   biased low. Frame-edge particles are preferentially large; the include/exclude-edge rule must
   be fixed and stated. Camera resolution cannot resolve micron dust for espresso at normal
   working distances [S8] — say so in the report instead of implying fines = 0.
4. **Calibration.** All diameters scale linearly with µm/px error; volume *fractions* are
   invariant to a uniform scale error, but µm values and fixed cutoffs (100/1000 µm) are not.

**Print on every report:** N particles counted (+ rejected), N images, µm/px + how calibrated,
minimum size counted (µm and px), diameter definition, headline weighting (number/volume),
binning + quantile interpolation, sample protocol (divider/sprinkle), grinder/setting/coffee/dose.
No number without its basis (§1) is a valid number.

---

## 7. Bottom line for the app

Report **Dv10/Dv50/Dv90 + span, fines %<100 µm (vol), boulders %>1000 µm (vol), D[3,2], main-peak
mode**, with cumulative-by-volume (log axis) + log-bin volume histogram as mandatory charts,
full number/surface/volume bin tables in export, ≥3 repeats with CV acceptance, and the §6
metadata block on every report. Empirical quantiles first; lognormal/Rosin–Rammler/GGS fits
optional, labelled with fit error, never extrapolated. No burr-type stereotypes.

---

## 8. Sources actually used

Fetched/scraped and relied on above (S-numbers refer to in-text citations):

- [S1] Kaffeemacher (ZHAW Camsizer protocol), *Coffee particle distribution decoded* —
  https://kaffeemacher.de/en/blogs/coffee-knowledge/coffee-particle-distribution
- [S2] Anton Paar Wiki, *Particle size distribution* (weightings, means table) —
  https://wiki.anton-paar.com/en/particle-size-distribution
- [S3] Malvern Panalytical, *Definition and Measurement Methods of Particle Size Distribution*
  (search + fetch) — https://www.malvernpanalytical.com/en/learn/knowledge-center/insights/basis-particle
- [S4] Malvern Panalytical, *D90, D50, D10 and span* — https://www.malvernpanalytical.com/en/learn/knowledge-center/insights/d90-d50-d10-and-span-for-dls
- [S5] Malvern Panalytical, *D[3,2] vs D[4,3]* — https://www.malvernpanalytical.com/en/learn/knowledge-center/insights/d32-vs-d43-which-parameter-should-you-choose-to-report-particle-size
- [S6] Horiba, *Understanding & Interpreting PSD Calculations* (D[3,2]/D[4,3]/ASTM E799) —
  https://horiba.com/usa/scientific/products/particle-characterization/particle-education/understanding-and-interpreting-particle-size-distribution-calculations
- [S7] Malvern Panalytical, *Basic Guide to Particle Analysis* (number vs volume) —
  https://www.malvernpanalytical.com/en/learn/knowledge-center/insights/particle-size-analysis-for-basics-guide-1
- [S8] Gagné / Coffee Ad Astra, *An app to measure your coffee grind size distribution*
  (Forté flat vs Lido 3 conical example; projected-area assumptions; Poisson-error and
  sub-pixel-fines discussion in author replies) —
  https://coffeeadastra.com/2019/04/07/an-app-to-measure-your-coffee-grind-size-distribution-2/
- [S9] ISO 13320:2020 sample (laser diffraction; D50,3 notation) — search result:
  https://cdn.standards.iteh.ai/samples/69111/ae231f15f03341da9699f3ca7d3e8dcd/ISO-13320-2020.pdf
- [S10] Sympatec, *Coffee Particle Size and Shape Analysis* (x50=212 µm espresso / 342 µm filter
  examples; laser diffraction standard in coffee) —
  https://www.sympatec.com/en/applications/coffee-particle-size-analysis
- [S11] Smrke et al. 2024, *The role of fines in espresso extraction dynamics*, Sci. Rep. 14:5612 —
  https://pmc.ncbi.nlm.nih.gov/articles/PMC10920694/ (also https://www.nature.com/articles/s41598-024-55831-x)
- [S12] Mo et al. 2023, coffee-bed microstructure/microCT+flow, arXiv:2305.03911 —
  https://arxiv.org/html/2305.03911v2 (bimodal, fines peak; some values via [S13])
- [S13] Coffearium, *Particle size and fines* (source-checked summary tabulating Mo et al. /
  Smrke et al. / Moroney et al. values; fines-migration open question) —
  https://coffearium.org/entries/particle-size-and-fines.md and
  https://coffearium.org/entries/particle-size-and-fines/
- [S14] Malvern Panalytical whitepaper, *A basic guide to particle characterization*
  (volume ∝ d³) — https://malvernpanalytical.com/en/learn/knowledge-center/whitepapers/wp120620basicguidepartchar
- [S15] ISO 9276-1:1990, *Representation of results of particle size analysis — Part 1:
  Graphical representation* — https://www.iso.org/standard/16926.html
- [S16] ISO 9276-2:2014, *…Part 2: Calculation of average particle sizes/diameters and moments*
  — https://iso.org/standard/57641.html (title/scope via ISO listing; text not fetched)
- [S17] AeroViz theory page, *Log-Normal Distribution* (pdf, GMD/GSD, Hatch–Choate, d³ conversion;
  refs Seinfeld & Pandis, Hinds) — https://alex870521.github.io/AeroViz/theory/lognormal
- [S18] Bora & Briesen 2026, *Characterization of Bimodal PSD of Ground Coffee Powder*,
  J. Food Process Eng. (abstract fetched) — https://onlinelibrary.wiley.com/doi/full/10.1111/jfpe.70645
- [S19] Springer (Rock Mech. 2016), Rosin–Rammler/Weibull CDF — search result:
  https://link.springer.com/article/10.1007/s00603-016-1131-9
- [S20] Arte-Schramm, *Rosin-Rammler (RRSB) formula* (d63.2 definition) — search result:
  https://sheets.arte-soft.com/en/learn/rosin-rammler-weibull-particle-size-distribution-retained-pct
- [S21] Univ. Alaska Fairbanks AMIT 135 Lesson 3 (RR vs GGS when-to-use guidance; GGS/Rosin–Rammler
  formulas) — https://millops.community.uaf.edu/amit-135/amit-135-lesson-3/
- [S22] Stoyan et al., *Point process statistics improves particle size analysis*, Springer 2022
  (GGS `Q3G=(x/x′)^k`) — search result: https://link.springer.com/doi/10.1007/s10035-022-01278-8
- [S23] Mahlkönig, *Microns & Grind Consistency* (espresso 200–400 µm; wide-distribution flavour) —
  https://www.mahlkoenig.com/en-ch/blogs/news/microns-grind-consistency
- [S24] Honest Coffee Guide, *Coffee Grind Size Chart* (espresso 180–380, V60 400–700,
  filter 300–900, moka 360–660, French press 690–1300 µm; practitioner-compiled) —
  https://honestcoffeeguide.com/coffee-grind-size-chart/
- [S25] CupEngineering wiki, *Grind Size and Particle Distribution* (espresso 200–400, moka
  400–600, pour-over 600–1000, French press 1000–1400 µm; self-described indicative practice) —
  https://cupengineering.com/wiki/grind-size
- [S26] UC Davis drip medians 770/928/1115 µm — **secondary only** (Batali et al. 2020, Sci. Rep.,
  via https://beansandbarista.com/blog/coffee-grind-size-chart and
  https://pmc.ncbi.nlm.nih.gov/articles/PMC7536440/); primary table not fetched **[unverified directly]**
- [S27] Lockhart et al. 2020, *Systematically Improving Espresso* (Matter) + ScienceDaily summary —
  **search-level only**: https://www.cell.com/matter/pdfExtended/S2590-2385(19)30410-2 ,
  https://sciencedaily.com/releases/2020/01/200122110447.htm **[unverified directly]**
- [S28] ISO 13322-1:2014, *Particle size analysis — Image analysis methods — Part 1: Static image
  analysis* — https://www.iso.org/standard/51257.html

Searches run (TinyFish/Firecrawl) additionally covered: D10/D50/D90/D[3,2]/D[4,3] definitions,
span, Rosin–Rammler, lognormal/GGS, ISO 9276, number↔volume conversion, laser-diffraction coffee
PSD, fines/clogging/extraction, flat-vs-conical bimodality, and µm-by-brew-method charts.
Computed values in §1.3, §2 and §6 were calculated for this report (Python, binomial SE formula).
