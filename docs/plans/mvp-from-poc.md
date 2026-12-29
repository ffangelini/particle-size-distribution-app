# MVP plan — from POC to a trustworthy filter-grind instrument

GH issue: https://github.com/ffangelini/particle-size-distribution-app/issues/9 (source of truth)
Basis: `research/implementation-plan.md` (v2 roadmap) updated with POC-0/0.1
results and the two real X-T30 sessions (`research/xt30-first-analysis/`).

Visualization layout, terminology, photo protocol and the real-data regression
set are locked separately for MVP in `docs/visualization-lock.md` and
`research/dataset-manifest.json` (issue #10,
`docs/plans/mvp-visual-lock-dataset.md`); implementation must match that lock.

## User decision (2026-12-29)
Tape measure creates more problems (digit glyphs counted as 2.6–3.5 mm
"particles", Dv50 false 2609 µm) than it solves → **drop tape from grounds
frames**. Stop experimenting ad-hoc; lay out POC → MVP.

## KEEP (proven on real frames)
- Blood pure pipeline: JPEG decode → luma → flat-field → Otsu → connected
  components → equiv diameters → stats (Dn/Dv/Ds, D[3,2], D[4,3], span,
  fines, oversize, W60, sweet %, mode, KDE display) → SQLite (one tx,
  synchronous=FULL) → overlay + SVG chart + Markdown datasheet.
  Reruns byte-identical; 26 MP frame ~12 s dev build.
- Laptop screen as backlight + `setup-capture.sh` (600/600, templates,
  restore) and generated templates (calib with border/crosshair/mini-bar,
  blank). Screen scale verified on glass path via in-frame marks.
- X-T30 II + XF18-55 @55 mm, f/4–5, ISO 160–200, 1/100–1/125 s, manual,
  handheld braced-elbows bursts at ~25 cm lens-to-tray (~0.15×, 154×104 mm,
  ~24.7–25.7 µm/px measured in-frame, cutoff ~153 µm at min-area 30 px).
- Burst repeatability: same spread, Dv50 959 vs 962 µm across frames.
- Empty-frame specificity: 2 false particles on a full empty calib frame.
- Kaffeemacher headline trio (Dv50/x50, fines Q<100 flagged cutoff-limited,
  W60) + labelled Dn/Dv table; compare-ready SQLite store.
- Blur QC probe present (metric kept, threshold recalibrated — see below).

## DROP
- **Tape measure in grounds frames** (digit contamination). Scale comes
  from template marks instead (below).
- iPhone HEIC fixture as anything but a dev fixture (done).
- Self flat-field box as primary correction → replaced by real blank frame.
- Calib template *under* the grounds (crosshair clearing deletes centre
  grains, 117k px in session 1) → grounds always on blank template; calib
  is a separate empty-tray shot at the same camera position.
- User’s 5 cm camera-frame idea and 1:2 macro framing for this lens
  (physically incompatible: 0.15× max, 40 cm closest focus).
- Tape-based per-shot scale → replaced by **template v3**: the blank
  grounds template gains a printed tick strip (ticks every 5 mm, no digits)
  in its bottom ~8% strip; the app excludes that ROI strip from particles
  but reads tick spacing for per-frame µm/px. One frame carries its own
  scale, no physical objects in shot.

## DEFER (post-MVP, already gated)
- Fines <100 µm accuracy (needs extension tubes/macro; cutoff today ~153 µm)
- RAW ingest (JPEG is MVP input; TIFF16 gate later per implementation-plan M7)
- Touching-particle *splitting* (watershed/sidecar bake-off) — MVP ships
  clump *classification + sensitivity bracket* instead (see MVP-4)
- GUI (CLI + Markdown/SVG datasheet is the MVP interface)
- ML segmentation sidecar (only via the M5 bake-off gate, unchanged)

## MVP scope (v1.0 definition)
One grind setting → one datasheet, trustworthy for *comparing settings*:
session = calib shot (empty tray, calib template) + blank shot (empty tray,
blank template) + 1–3 grounds burst frames (blank template, dose spread
evenly over the 154×104 mm frame, target coverage 5–10%). App: per-frame
scale from template v3 tick strip (fallback: calib-frame scale at same
position), real flat-field from blank frame, Otsu, labelling, per-particle
shape metrics, clump-suspect flagging, full labelled stats, SQLite store,
overlay + chart + datasheet, `compare` across runs. Metadata: only the
user's 5 fields (prompts exist since POC-0.1).

## Milestones (each: issue → worktree worker → coordinator re-run → merge)
- **MVP-1 Template v3 + ROI/scale:** blank template gains bottom tick strip
  (5 mm ticks, no digits, bottom ~8%); app excludes ROI strip from particles
  and reads tick spacing for per-frame µm/px (fallback: calib-frame scale).
  Sync Blood template + PIL kit. *Test:* pixel-scan tick span on generated
  PNG + analyze a session frame with strip excluded (regression: DSCF1555
  cropped stats reproduced within tolerance).
- **MVP-2 Real flat-field + session ingest:** `psd add` takes calib+blank+
  grounds file set; blank-frame division (marks masked); session QC block
  if scale disagrees calib vs tick strip >3%. *Test:* DSCF1552 blank +
  DSCF1555 grounds (tape strip ROI-excluded) end-to-end; empty-frame
  false positives ≤10.
- **MVP-3 Shape metrics + blur recalibration:** store per-particle area,
  equiv + Feret approx, bbox, fill ratio, solidity approx, distance-peak
  count. Blur threshold recalibrated on X-T30 domain (blank baseline +
  burst spread, [PROPOSED] until M7 validation). 15k-particle bulk-insert
  timing test (plan S1 at scale). *Test:* schema v2 migration, anchor
  unit tests still exact.
- **MVP-4 Clump classification + sensitivity:** suspect = solidity below
  threshold AND ≥2 distance peaks (thresholds [PROPOSED], tuned on a
  hand-labelled subset of ~30 components the user confirms from overlay
  crops). Datasheet prints Dv50_all, Dv50_excl_suspects, clump volume %.
  No splitting yet. *Test:* labelled subset precision/recall recorded.
- **MVP-5 Datasheet/compare polish:** overlay at full-res crop option,
  compare overlay charts + Δ table (ΔDv50/ΔW60/Δfines), export CSV.
  *Test:* golden-file datasheets for DSCF1551 vs DSCF1555 sessions.
- **MVP-6 Validation freeze (user shoot):** one grind, 3 independent
  spreads × burst-2, full session protocol; acceptance [PROPOSED]:
  Dv50 CV ≤5%, fines-range ≤5pp, scale calib-vs-tick ≤3%. Freeze
  datasheet v1 + SOP card (settings, dose by coverage, tape-free).

## Decisions for user nod (defaults in plan if silent)
1. Template v3 tick strip replaces tape/ruler in grounds frames — approve?
2. Dose target: coverage 5–10% (~0.3–0.5 g at 0.15×, titrated by live view)
   vs current sparse ~2% — approve aiming higher for N in the thousands?
3. Handheld braced-elbows for MVP (stand later if CV% fails at MVP-6)?
4. Clump handling in v1.0 = flag + sensitivity bracket (split in v1.1)?
5. Extension tubes for true macro/fines: deferred post-MVP (cost decision later)?

## Risks carried knowingly
Volume-median sensitivity to rare large/clumped particles (mitigated by
MVP-4 bracket, not eliminated); handheld scale drift (mitigated by
per-frame tick-strip scale); blur metric domain shift (MVP-3); Blood
pre-alpha churn (pin 0.0.26, rebuilt+retested per milestone).

## Next action on nod
Launch MVP-1 (template v3 + ROI/scale) as first build issue; user shoots
one validation session only at MVP-6 (no more ad-hoc photo experiments).