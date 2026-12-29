# Plan POC-0.1 optimizations (while user shoots first X-T30 photos)

GH issue: https://github.com/ffangelini/particle-size-distribution-app/issues/8 (source of truth)

## Context from POC-0 validation + discussion
- POC-0 works on PNG fixture; real X-T30 input is **JPEG Fine (+RAF)** — app
  must accept JPEG directly before user photos can be analysed.
- Handheld shooting (user dropped frame idea) → blur QC probe needed.
- User spotted template flaw: 50 mm bar at screen bottom is outside a
  centred macro frame → add centre mini scale bar inside the central zone.
- Datasheet assumptions line contradicts actual self flat-field use (fix).
- S3 (stdin prompts for missing metadata) deferred in POC-0.
- EXIF orientation for camera JPEGs unhandled (W3: deliberate non-apply).

## Worker deliverable (branch poc-optimize, on top of merged POC-0)
In psd/ (Blood), priority order:
1. **JPEG ingest**: analyze accepts .jpg/.jpeg via pkg/image jpeg_decode
   (raised Caps), same pipeline; test on JPEG-converted fixture.
2. **EXIF orientation**: minimal JPEG APP1 parser; apply orientation
   1/3/6/8 rotations/flips by transforming the decoded raster (or reject
   with clear flag if a flavour fails + record). Test with a rotated copy.
3. **Blur QC probe**: Laplacian-variance (or gradient-energy) on downscaled
   gray; WARN/PASS line with [PROPOSED] threshold, printed + in datasheet.
   Test: blurred copy of fixture must WARN, original must not (tune threshold
   between the two, record both values).
4. **Template centre mini-bar**: Blood `template` calib PNG gains a 20 mm
   mini scale bar centred ~18 mm below crosshair centre (inside a 47×31 mm
   central zone), ticks every 5 mm; keep existing 50 mm bottom bar.
   Sync PIL kit generator in research/first-image-kit identically.
   Verify pixel spans by scan in test/output.
5. **Datasheet wording fix**: assumptions line correctly states the
   flat-field actually used (self box=201 value from run params).
6. **S3 prompts if time**: missing metadata flags → stdin line prompts
   (test via piped echo); explicit flags always win. Else document deferral.

Tests: `blood test` (existing 3 + new JPEG/blur/orientation cases as feasible),
analyze fixture PNG still reproduces POC-0 stats exactly, analyze JPEG
fixture stats within tolerance (record delta), template pixel-scan checks.
Report `research/poc01-optimizations.md` with before/after verdicts.

## Coordinator validation
Re-run blood test + PNG/JPEG analyzes + template scan personally, confirm
PNG stats unchanged, merge, close issue. User photos are analysed next
with the optimized build.
