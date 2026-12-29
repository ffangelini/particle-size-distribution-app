# Plan POC-0: start the Blood app from the iPhone reference photo

GH issue: https://github.com/ffangelini/particle-size-distribution-app/issues/7 (source of truth)

## User decision (2026-12-29)
X-T30 still charging → no macro photo yet. User asks: is the sent picture
(IMG_0008.HEIC, iPhone close-up of grounds centred on the crosshair,
0.1 g pinch) good enough to start creating the app? Proposal: YES to start,
with explicit limits below.

## Good enough for (POC-0 prototype)
- Blood toolchain/DB/chart spikes (S0–S3) on this machine
- Ingest→grayscale→threshold→label→measure→stats→SQLite→datasheet pipeline
  end-to-end on a real photo (converted HEIC→PNG fixture only; Blood has no
  HEIC decoder — X-T30 JPEG is the real input later)
- Overlay proof-view + first datasheet with Kaffeemacher trio + Dn/Dv table
- Approx scale from the known 40 mm crosshair span in the fixture
  (labelled APPROXIMATE: iPhone perspective, px/mm varies across frame)

## NOT good enough for (deferred to X-T30 session)
- True µm/px calibration at 1:2, fines cutoff accuracy, flat-field
  (no blank frame), ruler-verified scale, T2/T4 verdicts, validation vs sieve.
- Crosshair ink contaminates the fixture (lines merge centre particles):
  prototype must mask/exclude template-line pixels and say so.

## Worker deliverable (single branch `poc-from-iphone`, dir `psd/`)
Blood package (pinned 0.0.26): CLI skeleton (`template|add|analyze|show`),
spikes S0 clang/S1 DB-bulk/S2 chart-text-or-SVG/S3 prompts+subprocess as
needed, pure-Blood CV (luma, Otsu, speck clean, connected components,
area-equiv diameter, edge exclusion), stats (Dn/Dv quantiles log-interp,
D[3,2], D[4,3], span, fines, W60, sweet %, mode), SQLite store
(runs+particles+stats, synchronous=FULL), overlay PNG + datasheet MD +
chart (PNG own-drawn or hand-written SVG). Unit anchors: 1000×100µm+1×1000µm
→ Dn50=100, D[3,2]=182, D[4,3]=550. Fixture conversion via python
pillow-heif (installed) — fixture itself stays gitignored; derived
outputs (overlay/datasheet/stats.json) committed for review.
Report `research/poc0-iphone-prototype.md`: what ran, spike verdicts,
fixture stats (labelled approximate), known defects, next steps for X-T30.

## Coordinator validation
Re-run build/tests + CLI analyse on fixture personally, check overlay +
datasheet files exist and numbers labelled approximate, DB readable via
sqlite3 CLI, then merge branch, close issue, report to user with overlay.
