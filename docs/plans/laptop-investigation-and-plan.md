# Plan: laptop investigation + W60 amendment + implementation plan

GH issue: https://github.com/ffangelini/particle-size-distribution-app/issues/4 (source of truth)

## User decisions (2026-12-29)
- §11 defaults CONFIRMED (backlight gated on desk tests, JPEG-Fine POC,
  sidecar only if bake-off passes, sweet-spot default, free-text metadata).
- User correction: we have access to their laptop — WE investigate what the
  screen/rig can do from here, instead of handing T1–T4 home tests to the user.
  Only tests that physically need their X-T30 stay with the user (minimal
  photo checklist); everything software/spec-side is settled by investigation.
- Datasheet must contain Kaffeemacher's critical metrics
  (https://kaffeemacher.de/en/blogs/coffee-knowledge/coffee-particle-distribution):
  x50, fine content Q<100µm, 60% Coarse Peak Width, incremental + cumulative
  log-x curves. Audit found W60 missing from v2 headlines → amend v2 doc:
  print BOTH W60 (µm, absolute width) and sweet-spot % (relative), W60 marked
  [PROPOSED convention] since Kaffeemacher doesn't publish exact endpoints.

## Workstream (single worker, this laptop, read-only diagnostics)
W12: inspect host (model, GPU, session type, resolution/DPI, EDID panel
name/size, /sys/class/backlight caps, CPU/RAM, Blood toolchain + clang
versions, python/matplotlib), web-lookup exact laptop/panel reviews for
measured brightness nits + PWM Hz (Notebookcheck-grade evidence, cited).
Produce research/w12-laptop-investigation.md with:
- facts table (sourced: command output or URL)
- each W6 T1-T4 gate reclassified: SETTLED-BY-INVESTIGATION / STILL-NEEDS-PHOTO
- minimal remaining photo checklist for user (X-T30 blank-frame shots only)
- template implications (physical screen size mm, px/mm at native res,
  fullscreen template sizing)
Amend research/app-design-v2-ux-pipeline.md surgically: §7.1 add W60 bullet,
§7.4 mock add W60 row, §11.1 record both-printed default + user confirmation.

## Coordinator follow-up (same task, after W12)
Coordinator (default planner) drafts `research/implementation-plan.md`:
step-0 spikes (Blood list from v2 §12, with laptop facts applied),
MVP milestones with testable deliverables + unit-test anchors (W4 worked
example), bake-off gate, file/module layout from v2 §8, risks. Validate W12
by re-running key diagnostics personally, merge, close issue.
