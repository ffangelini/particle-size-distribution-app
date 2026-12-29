# POC-0.1 optimizations (issue #8, worker W16)

Branch: `poc-optimize` · Package: `psd/` (Blood 0.0.26, build `--dev --opt 0` per POC-0 S0)
Verdict: **items 1–6 all PASS** (6 was NOT deferred; stdin prompts work via `Stdio.read_in_max`).
All analysis numbers below were produced by the Blood binary (`/tmp/opencode/psd-poc01`).
Python/PIL was used only for fixture conversion/prep (JPEG q92, blurred copies, rotated+EXIF copy,
bad-EXIF copy), template regeneration, and arithmetic/pixel-scan spot-checks on Blood outputs.

## How to verify (exact commands)

```sh
B=/tmp/opencode/blood-home/toolchains/v0.0.26/blood
# fixtures (once; stay at this absolute path, NOT committed, per POC-0 convention):
python3 - <<'PY'
from PIL import Image, ImageFilter
import piexif
im = Image.open("/tmp/opencode/poc0-fixture/fixture.png").convert("RGB")
im.save("/tmp/opencode/poc0-fixture/fixture-q92.jpg", quality=92)
im.filter(ImageFilter.GaussianBlur(2)).save("/tmp/opencode/poc0-fixture/fixture-blur2.png")
im.filter(ImageFilter.GaussianBlur(4)).save("/tmp/opencode/poc0-fixture/fixture-blur4.png")
stored = im.transpose(Image.ROTATE_90)  # stored form that EXIF orientation=6 describes
stored.save("/tmp/opencode/poc0-fixture/fixture-rot-orient6.jpg", quality=92,
            exif=piexif.dump({"0th": {piexif.ImageIFD.Orientation: 6}}))
PY
cd psd
$B test            # 6 passed (3 POC-0 + orientation + blur + exif-parser)
$B check           # ok
$B build --dev --opt 0 -o /tmp/opencode/psd-poc01
/tmp/opencode/psd-poc01 template --out /tmp/kit-check
/tmp/opencode/psd-poc01 analyze /tmp/opencode/poc0-fixture/fixture.png \
  --grinder "unknown-iPhone-fixture" --setting "unknown" --coffee "unknown 0.1g-pinch" \
  --processing "unknown" --room-temp --um-per-px 46.70 --background-box 201 \
  --db psd.db --out /tmp/png-out
/tmp/opencode/psd-poc01 analyze /tmp/opencode/poc0-fixture/fixture-q92.jpg [same flags] --out /tmp/jpg-out
/tmp/opencode/psd-poc01 analyze /tmp/opencode/poc0-fixture/fixture-rot-orient6.jpg [same flags] --out /tmp/rot-out
/tmp/opencode/psd-poc01 analyze /tmp/opencode/poc0-fixture/fixture-blur2.png [same flags] --out /tmp/blur2-out
printf 'PromptGrinder\nPromptSetting\nPromptCoffee\nPromptProc\ny\n' | \
  /tmp/opencode/psd-poc01 analyze /tmp/opencode/poc0-fixture/fixture-q92.jpg \
  --um-per-px 46.70 --background-box 201 --db prompt.db --out /tmp/prompt-out
python3 research/first-image-kit/make_template.py   # regenerates kit PNGs in place
```

Note on the rotated fixture: to simulate a camera file, the stored pixels must be the
90°-CCW form (`Image.ROTATE_90`) tagged orientation=6; the correction (rotate 90° CW) then
recovers the upright original — verified pixel-exactly against `ImageOps.exif_transpose` on a
synthetic image, and by the Blood stats below. (Rotating the stored file 90° CW *and* tagging 6
would "correct" to a 180°-rotated image — pixel areas, hence stats, would coincidentally still
match, which is why the direction was pinned down with PIL first.)

## Item 1 — JPEG ingest: PASS

- Format detected by **magic bytes** (`FF D8` JPEG / PNG signature), not extension. Proof:
  q92 JPEG copied to `mislabelled.png` still decodes as `format=jpeg` with identical stats.
- JPEG branch uses `image.jpeg_decode(bytes, Caps{67_108_864}, 8)` (scale 8 eighths = full size),
  then the identical pipeline (luma → self flat-field → Otsu → …). PNG branch unchanged
  (`image.decode`). `image_format` stamped in stdout/stats.json/datasheet path.
- Fixture: PIL `fixture.png → fixture-q92.jpg` (quality 92; sha256 `375eed41…c57`).

| Metric | PNG (POC-0) | JPEG q92 | Δ |
|---|---|---|---|
| N accepted | 332 | 333 | +1 (speck comps 911→915) |
| Otsu / crosshair | 141 / (2008,1573) | 141 / (2008,1573) | identical |
| Dn50 | 534.80 | 532.20 | −0.49% |
| **Dv50** | **1613.62** | **1614.13** | **+0.032%** |
| Dv10 / Dv90 | 912.81 / 2578.76 | 912.91 / 2577.63 | ≤0.05% |
| D[3,2] / D[4,3] | 1388.81 / 1691.57 | 1388.02 / 1690.90 | ≤0.06% |

## Item 2 — EXIF orientation: PASS (all 8 flavours)

- Minimal JPEG APP1 scanner + TIFF/IFD0 parser (`exif_parse`, endian-aware, bounds-checked,
  SHORT or LONG orientation tag `0x0112`). Returns `(orientation, status)`:
  0 = absent (default 1, silent), 1 = parsed, 2 = present-but-unparseable (**fail-soft WARN**,
  proceeds unrotated). Correction applied to the decoded RGBA raster before luma
  (`apply_orientation`); `orientation_applied` stamped in stdout line, stats.json, datasheet.
- Transform mapping for 1–8 verified against PIL `ImageOps.exif_transpose` on a synthetic
  3×2 (all 8 match). Blood tests assert 1, 2, 3, 6, 8 transforms + LE/BE/bad EXIF parsing.
- Rotated fixture (`fixture-rot-orient6.jpg`, stored 3024×4032, orientation=6,
  sha256 `d521373e…77f`): Blood prints `exif orientation=6 applied…`, recovers 4032×3024,
  crosshair (2008,1573), N=332, **Dv50=1610.69 (−0.18% vs PNG, −0.21% vs upright JPEG)**,
  Dn50=534.80 (identical to PNG), speck 927 (JPEG re-encode on rotated blocks).
- Bad-EXIF fixture (APP1 `Exif\0\0` + garbage TIFF inserted into q92): prints
  `WARN exif_orientation unparseable (JPEG APP1/TIFF); proceeding unrotated orientation_applied=1`
  and reproduces the upright JPEG stats exactly (N=333, Dv50=1614.13).

## Item 3 — Blur QC: PASS (Laplacian variance, downscale4)

Metric (documented in code + datasheet): computed on the luma **before** flat-field/threshold
on a 1/4 box-downscaled copy (`downscale4`); value = variance of the 4-neighbour Laplacian
`[0 1 0; 1 −4 1; 0 1 0]` over interior pixels (`laplacian_variance`). Printed as
`QC PASS|WARN blur <value> [PROPOSED thr=400.00]` (first QC line), and stamped in
datasheet QC block + stats.json (`blur_laplacian_var_downscale4`, `blur_threshold_proposed`).
Read-only w.r.t. the pipeline (PNG stats below unchanged).

Calibration (Blood binary, this fixture): **original 929.30 → PASS; GaussianBlur(2) 200.81 → WARN;
GaussianBlur(4) 31.67 → WARN**. Proposed threshold **400.00** sits between original and blur2.
JPEG q92 blur = 930.36 (PASS); rotated-EXIF blur = 930.31 (PASS). Caveat: single-fixture
calibration — treat 400 as [PROPOSED] until handheld X-T30 frames set the spread (M7).

## Item 4 — Centre mini scale bar: PASS (Blood + PIL in sync)

20 mm bar, span `round(20×11.1628)=223` px between outer tick faces, centred at screen centre
x=1920, y = 1200 + `round(18×11.1628)` = **1401** (18 mm below crosshair centre), 17 px thick,
5 ticks every 5 mm (6 px stroke, tick_half = 8+mm(2) as the bottom bar). Existing bottom
50 mm bar / crosshair / border untouched in both generators (mini code appended after them).
Pixel-scan verification (python scan of both PNGs, tick row y=1373 and bar row y=1401):

| Scan | Blood `template` | PIL kit |
|---|---|---|
| mini tick row 1373 | x 1809–2031 = **223 px** | x 1809–2031 = **223 px** |
| mini bar row 1401 | x 1809–2031 = **223 px** | x 1809–2031 = **223 px** |
| bottom tick row 2093 | x 1641–2198 = **558 px** | **558 px** |

Regenerated kit (`python3 make_template.py`, self-checks 558/223 pass):
`template_blank_3840x2400.png` sha256 `cd3b152a…b894` (unchanged bytes);
`template_calib_3840x2400.png` sha256 `96b08981…3912` (was `d77b1e85…5976`).
Blood template sha256 `75a272cb…21dc` differs from PIL as before (PNG encoder + PIL bottom-bar
numeric labels, pre-existing S2 divergence) — **geometry** is identical, bytes are not.

## Item 5 — Datasheet wording fix: PASS

Assumptions line contradicted the run (`no flat-field (no blank frame in POC-0)` while the
segmenter line correctly used `self flat-field box=201px`). Now both lines are driven by the
same run parameter: with `background_box=201` the assumptions read
"…; self flat-field box=201px applied before Otsu (run parameter background_box=201, no blank
frame in POC-0); blur QC is Laplacian variance of 1/4-box-downscaled luma before
flat-field/threshold; …", and with `background_box=0` they read "no flat-field applied
(run parameter background_box=0, …)". Verified in the PNG fixture datasheet output.

## Item 6 — S3 stdin prompts: PASS (implemented, not deferred)

Stdlib at 0.0.26 has `std.sys.Stdio.read_in_max(mut Bytes, u64) -> u64`, so `prompt_line`
reads one byte at a time until `\n`/EOF (works for pipes and terminals; no subprocess).
Missing `--grinder/--setting/--coffee/--processing` prompt in that order; missing
`--frozen|--room-temp` prompts `frozen before grinding? [y/n]:` accepting
`y/Y/yes/Yes/YES` or `n/N/no/No/NO` (anything else/EOF-empty falls through to the existing
required-flags error). Explicit flags always win (no prompt issued for supplied flags).
Verified: `printf 'PromptGrinder\nPromptSetting\nPromptCoffee\nPromptProc\ny\n'` piped into
analyze (JPEG, only `--um-per-px` given) stores exactly those values with frozen=YES
(datasheet + `show`); mixed run (`--grinder ExplicitGrinder --room-temp` + 3 prompted lines)
keeps the explicit values and prompts only for the rest. `--um-per-px` still required.

## Tests & regression

- `blood test`: **6 passed** — POC-0's 3 (anchor stats, Otsu, equiv-diameter) + orientation
  transforms on synthetic 3×2 RGBA, blur metric sharp-vs-blurred synthetic stripes
  (+ downscale4 dims), EXIF parser LE orientation=6 / BE orientation=3 / truncated-BAD / PNG-absent.
- `blood check`: ok. `blood lint`: advice/warnings only, same pre-existing classes as POC-0
  (large Copy Stats, swappable str params, test-only helpers `near`/`synth_*`/`r_seq`).
- **PNG fixture stats unchanged = YES (core values)** vs POC-0 committed
  `research/poc0-outputs/stats.json`: every POC-0 field identical (N=332, Dv50=1613.62,
  Otsu=141, crosshair, cleared=33689, all quantiles/KDE), and `particles.csv` is
  **byte-identical**. The stats.json *file* differs only in `db_insert_ms` (3→2, allowed) plus
  the fields items 2–3 require to be stamped (`image_format`, `orientation_applied`,
  `blur_laplacian_var_downscale4`, `blur_threshold_proposed`) — literally-byte-identical output
  is impossible once those stamps exist; the underlying stats are unchanged.
- Blurred fixture WARNs (blur2/blur4 above); JPEG and rotated runs recorded in items 1–2.

## Deferred / risks (honest)

- No real X-T30 JPEG yet: ingest proven on PIL-encoded baseline JPEG only. If the camera writes
  progressive JPEGs, `jpeg_decode` behaviour on those is untested here (add a camera sample to
  the M7 re-spread set).
- EXIF parser reads IFD0 only (standard for orientation); no GPS/thumbnail handling.
- Blur threshold 400 is single-fixture calibrated [PROPOSED]; handheld spread may move it.
- `jpeg_decode` uses the Scalar YCC conversion (the `jpeg_decode` API per brief); the Pillow-
  conversion variant (`jpeg_decode_with`) was not needed — stats match PNG to +0.03% Dv50.
- Prompts read byte-at-a-time from stdin; a piped EOF mid-prompt yields empty → required-error.
