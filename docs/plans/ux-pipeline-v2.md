# Plan v2: UX, X-T30 capture protocol, and load-photo → datasheet pipeline

GH issue: https://github.com/ffangelini/particle-size-distribution-app/issues/2 (source of truth)

## User's stated UX (2026-12-29, verbatim intent)
- User does ONE thing: take a picture, load the file into the app. App does everything.
- Camera: **Fujifilm X-T30** (correction: previous doc assumed X-T6 from "xt6").
  Laptop only. Language: **Blood** (non-negotiable, user insists it is very fast).
- User idea to evaluate: use the **laptop screen as a backlight**, displaying a
  **generated template file** (borders = frame/alignment guides, possibly scale
  marks) so capture is easier/standardised.
- App must: quality-check the image, isolate particles with advanced CV,
  compute particle sizes + PSD, report D10/D50/D90, "% within the D50 sweet
  spot", and fit a **KDE smoothing curve** when the empirical distribution is noisy.
- Touching particles: user notes physical vibration tools exist — evaluate both
  a physical tray-tap/shake step AND digital separation (watershed etc.).
- Storage: **database**; user can select and **compare different distributions**.
- Run metadata (ONLY these, per user): grinder name · grinder setting ·
  coffee name/type · processing · frozen-vs-room-temperature flag.
  (Capture metadata like camera scale/cutoff is app-derived, not user-typed.)
- Pipeline metaphor: user = person handing samples to a lab; the system
  (staged programs + agent-style QC flags) returns ONE final **datasheet**.
- User asks for explicit confirmation of approach/alignment, and to be
  "incredibly ambitious" on CV accuracy/speed within Blood constraints.

## Coordinator pre-checks (to be verified by workers, not assumed)
- X-T30 ≠ X-T6: different MP/pixel pitch ⇒ µm/px and reliable fines cutoff change.
- Laptop screen backlight: brightness, PWM flicker vs shutter, moiré/pixel grid,
  viewing-angle falloff, need for a diffuser/translucent tray; template-by-Blood
  (draw PNG/HTML with borders + calibration marks) is trivially generatable.
- KDE: on log-diameter, bandwidth choice, raw-vs-smoothed display rule.
- Blood DB support vs SQLite-via-subprocess/FFI — W8 must check repo, not guess.

## Workstreams
- W6 Capture v2: verify X-T30 specs from Fujifilm/official sources; recompute
  µm/px + cutoffs at 1:1/1:2; laptop-screen backlight feasibility + mitigations;
  generated-template spec (exact template: borders, centre scale bar/crosshair,
  corner marks, blank-field frame for flat-field correction); final camera
  settings card (manual focus/exposure/WB, JPEG, processing off, shutter vs flicker).
- W7 CV pipeline (ambitious, Blood-honest): staged pipeline load→QC flags→
  flat-field→segment→split touching→measure→stats→datasheet; classical Blood CV
  (adaptive/Otsu, distance transform + watershed, concave-point splitting) vs
  optional ML (Cellpose/StarDist/U-Net) via subprocess — cost/accuracy/latency,
  what Blood can/cannot run; QC/agent flags with thresholds (blur, crowdedness,
  clumps %, empty/overexposed, no-calibration); tray vibration/tap protocol step.
- W8 Data/UX/datasheet: DB schema + Blood storage options (check repo);
  run/comparison UX flow (select runs → overlay cumulative+histogram(KDE) →
  delta table); datasheet layout (one page per run + comparison sheet);
  exact metric definitions incl. "sweet spot" proposal (e.g. % volume within
  [0.8·Dv50, 1.25·Dv50] — flag as PROPOSED, needs user nod); KDE spec.

## Deliverable
`research/app-design-v2-ux-pipeline.md`: confirmed UX contract, capture
protocol v2 (X-T30 + laptop template), pipeline stage diagram in text,
QC-flag table, DB schema, datasheet mock layout (text), KDE + sweet-spot
definitions, decisions-for-user list (defaults chosen), updated roadmap.
Annexes w6/w7/w8 preserved unchanged.

## Validation
Coordinator: re-verify X-T30 arithmetic, template/backlight claims traced to
sources, Blood DB/ML claims traced to W3-style repo evidence, KDE/sweet-spot
marked proposed not standard. Then merge, close issue, present alignment
verdict + the few decisions needing user's nod.
