# MVP plan — from POC to a trustworthy filter-grind instrument

GH issue: https://github.com/ffangelini/particle-size-distribution-app/issues/9 (source of truth)
Basis: `research/implementation-plan.md` (v2 roadmap) updated with POC-0/0.1
results and the two real X-T30 sessions (`research/xt30-first-analysis/`).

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
- Fines <100 µm accuracy (needs extension tubes/macro; cutoff today 153 µm)
- RAW inge
...[truncated 8184 chars]