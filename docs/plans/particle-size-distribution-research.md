# Plan: Best home particle size distribution app for coffee

GH issue: https://github.com/ffangelini/particle-size-distribution-app/issues/1 (source of truth)

## Goal
Produce a final markdown document with all research needed to build the best
home-use particle size distribution (PSD) app for coffee grounds, so the user
can see particle distribution at different grinder settings.

## Constraints (from user)
- Camera: Fujifilm X-T6 (user wrote xt6) — photos, not phone-only.
- Runtime: laptop only, does NOT need to run on phone.
- Language: Blood — https://github.com/anomalyco/blood ("blood language")
- Must use web search + scrape sources (not memory only).

## Starting articles (must scrape in full)
1. https://coffeeadastra.com/2019/04/07/an-app-to-measure-your-coffee-grind-size-distribution-2/
2. https://lebrewtech.com/products/particlego-coffee-particle-size-analyzer
3. https://digitizefluid.com/pages/particle-analyzer-tool
4. https://kaffeemacher.de/en/blogs/coffee-knowledge/coffee-particle-distribution

## Workstreams (parallel workers, isolated worktrees)
- W1 Methods & prior art: scrape 4 seed URLs + find CoffeeAdAstra method details,
  ParticleGo, DigitizeFluid, Kaffeefahrer/Kaffeepartner particle distribution,
  Kruve/sieve, laser diffraction (real PSD), DiFluid Omni, etc. Compare accuracy,
  cost, throughput, what each measures (number vs volume), limitations.
- W2 Image-analysis science & home protocol: ISO 13322-1 static image analysis,
  sample prep (monolayer dispersion, background, lighting, scale calibration,
  macro lens / reproduction ratio for X-T6 APS-C sensor, depth of field, pixel
  size in µm/px, fines cutoff resolution limit, segmentation thresholding,
  watershed for touching particles, Feret diameter, area-equivalent diameter,
  anti-agglomeration, static/clumping, colour of grounds vs background,
  validation with known microspheres / sieve fractions, repeatability stats).
- W3 Blood language feasibility: scrape https://github.com/anomalyco/blood README,
  docs, examples — language paradigm, types, numerics, stdlib, image/PNG/JPEG,
  camera/USB, GUI options, file IO, charts/plotting, CSV/JSON/Markdown export,
  speed, bindings to C/OpenCV possibility, maturity, install/run on Linux laptop.
  Honest gap analysis: what exists vs what must be written / wrapped.
- W4 Statistics & coffee interpretation: D-values (D10/D50/D90, D[3,2], D[4,3]),
  span, % fines <100µm / boulders >1000µm, bimodality, Rosin-Rammler / lognormal /
  Gates-Gaudin-Schuhmann fits, number- vs volume-weighted conversion and its
  assumptions (sphericity), uncertainty, comparing grinder settings, brew relevance
  (extraction, fines migration, espresso vs filter ranges in µm), chart types.

## Deliverable
`research/particle-size-distribution-app.md` — single final document containing:
executive recommendation, comparison table of existing solutions, the physics/
metrology, an end-to-end home protocol (X-T6 settings, lighting rig, sample prep,
calibration object), the image-processing pipeline step-by-step, statistics to
report, a concrete Blood architecture (modules, data structures, algorithms,
dependencies/wrappers, GUI/CLI flowchart), validation plan, pitfalls & limits
(what a photo can never measure as well as laser diffraction), build roadmap
(MVP → v2), and full source list with URLs.

## Coordinator validation
Read every worker's GH issue comment + diff, re-scrape check key claims,
verify all 4 seed URLs cited, verify Blood claims against its repo,
verify µm/FOV/resolution arithmetic, then merge/close issues.

## Non-goals
No app code in this task (research + design doc only). No phone app.
No purchase recommendation without caveats.
