# W3 — Blood language feasibility for a laptop particle-size-distribution (PSD) app

Issue: https://github.com/ffangelini/particle-size-distribution-app/issues/1
Repo inspected: https://github.com/anomalyco/blood cloned to `/tmp/opencode/blood-inspect`,
HEAD `73ee570cb60ec9e75c1a8ac42b35076f7a96a8bd` ("refactor(bdev): drop guide test
wrapper and test pkg walk (#11530)", 2026-12-29). Web scrape: GitHub repo page and
https://blood-lang.org via Firecrawl; web search via the websearch tool. All
local paths below are relative to that clone unless stated. Date of inspection: 2026-12-29.

## Verdict

**Feasible as a CLI-first laptop app in pure Blood, with the computer-vision
core written by us. Not feasible as a turnkey GUI + RAW + camera-tethering app
without significant own/FFI work.**

- Pure-Blood JPEG/PNG decode, resize/crop, PNG/JPEG encode, CSV/JSON, tasks,
  SIMD and `f32/f64` math all really exist (verified by running a spike, §6).
- Segmentation primitives (threshold/Otsu, morphology, connected components,
  distance transform, watershed, blur, EXIF) **do not exist** in the repo —
  they are small, well-understood algorithms we would write ourselves,
  except watershed which is the one genuinely hard part.
- A native `ui` toolkit exists on paper and is large, but on Linux it needs
  Vulkan + `wgpu-native` v29 (absent on this machine, §5); the MVP must not
  depend on it. CLI + PNG/SVG/CSV/JSON/Markdown outputs avoid the GUI entirely.
- Fujifilm RAF RAW decode and USB/PTP tethering: **missing**; FFI/subprocess
  wrappers (LibRaw, gphoto2) are possible in principle but unverified here.
  Shoot JPEG for the MVP.
- Maturity risk is the dominant risk, not capability: Blood is self-described
  **early pre-alpha, no backward compatibility before 1.0**, daily releases
  (v0.0.19 first public release 2026-12-22 → v0.0.26 on 2026-12-28), and the
  README says outside pull requests are not taken.

## 1. What Blood is

From `README.md` (clone root): "Blood is a general-purpose programming
language. It compiles to native code and WebAssembly." Tagline: "A stupidly
fast language for building anything."

Real hello-world, verbatim from `skills/blood/examples/hello.blood`:

```blood
namespace hello

pub fn greet(name: str) -> str {
    "hello, $name"
}

pub fn main() needs { std.sys.Stdio } fails { std.sys.IoError } {
    std.sys.Stdio.write_out("${greet("world")}\n")?
}

test "greets" {
    assert greet("blood") == "hello, blood"
}
```

**Paradigm / type system** (`docs/guide/language.md`, `docs/guide/ownership.md`):
compiled, statically typed, exhaustive `match`, generics with traits,
`@derive` compile-time code generation (JSON, CLI, HTTP, SoA…), refinement
types (`type Percent = u64 where self <= 100`). No imports — dot paths
(`std.sys.Fs.read(...)`); `//` comments, no semicolons.

**Memory model:** compile-time ownership checking, **no garbage collector, no
lifetime parameters**. Params are read borrows by default; `mut x` is an
exclusive borrow, `move x` takes ownership; slices are views (`v[i]` views,
`.clone()` copies). Zero-RC buffers: `Vec`/`str` are 24-byte `{ptr,len,cap}`.
`std.Unsafe` gates raw pointers. The README and `.github/SECURITY.md` warn the
ownership checker "has known gaps" and still accepts some unsafe programs —
memory safety is a goal, not a guarantee yet.

**Effects as types:** functions declare services and failures, e.g.
`fn f(...) -> R needs { std.sys.Fs } fails { std.sys.IoError }`. Services are
resolved at compile time and supplied with `provide { … } { … }` in `main` or
tests (this is how tests swap in `MemFs`, deterministic tasks, fakes). This
matters for us: image-processing functions should be pure (no `needs`), I/O
only at the edges — the language pushes exactly the architecture in §4.

**Concurrency:** structured tasks (`docs/guide/concurrency.md`, `std/tasks.blood`):
`scope { }`, `fork`, `race`, `all`, `with_timeout`, `par_map` /
`par_for_chunks_mut`, `PoolTasks` on OS threads natively, single-threaded
inline on WebAssembly. Workers only reach `shareable` services/state.

**Numerics:** `u8..u64`, `i8..i64`, `f32`, `f64`, `bool`, `str`, `[T]`,
`[T; N]`, `Vec<T>`, `Option<T>`, `simd<T, N>` (`std/simd.blood`). `std.math`
(`std/math.blood`, `std/math/{trig,exp,round,atan,special}.blood`) provides
sin/cos/exp/ln/pow/sqrt/floor/erf etc. for `f32`/`f64` (no implicit FMA:
`a * b + c` rounds twice; `std.f64.fma` exists). `pkg/math` adds 2D/3D
vectors/matrices/quaternions; `pkg/blas` is pure-Blood BLAS 1/2/3 with an
optional OpenBLAS CBLAS binding in `pkg/blas/cblas`.

**Compilation/runtime:** `blood build` → native binary (Clang/LLVM) or
`wasm32-wasip1` / `wasm32-unknown-unknown` (`docs/targets.md`,
`docs/guide/ffi.md`). The compiler is self-hosting (`compiler/`). Toolchain
pinning per project (`toolchain: "X.Y.Z"`, `blood toolchain use/install`).

**Maturity/activity (as seen 2026-12-29):**

| Fact | Evidence |
|---|---|
| Early pre-alpha, no back-compat before 1.0; crypto/TLS unaudited, "do not use in production" | `README.md` warning banner; `.github/SECURITY.md` |
| Latest release v0.0.26, 2026-12-28; first public pre-alpha v0.0.19, 2026-12-22 | `git tag` in clone; gh releases API |
| 5,809 commits on `dev` HEAD; repo created 2026-12-12 (gh API) | `git rev-list --count HEAD`; `gh api repos/anomalyco/blood` |
| Contributors: Kit Langton 3,717 commits, Adam Hearn 899, then a long tail (`git shortlog -sn`) | clone `git shortlog` |
| 20,846 stars, 890 forks, 3,617 open issues (gh API snapshot) | `gh api repos/anomalyco/blood` |
| "We're not taking outside pull requests" | `README.md`, Issues/license section |
| Large CI suite (`.github/workflows/`: ci, nightly, crypto, windows, ui-dxil, …) | clone `.github/workflows/` |

Interpretation: extremely active but days-to-weeks old as a public project,
single-maintainer-dominated, API churn guaranteed. Pin an exact toolchain
version for the app.

**License:** MIT (`LICENSE`, Copyright (c) 2026 Anomaly).

**Platforms** (`README.md` table):

| Platform | Needs |
|---|---|
| macOS 15+ Apple Silicon | Xcode Command Line Tools |
| Linux x86-64 | glibc 2.27+, Clang 16+, Intel Haswell / AMD Zen or newer |
| Linux arm64 | glibc 2.27+, Clang 16+, AWS Graviton2 or Raspberry Pi 5 or newer |
| Windows 10/11 x86-64 | Experimental (`docs/windows-bootstrap.md`) |

`BLOOD_CPU=generic` for older CPUs; WebAssembly builds need `wasm-ld`.

## 2. Capability audit vs app needs

Status key: **EXISTS** = found in repo with path evidence (✅ = additionally
run in the §6 spike). **MISSING** = searched, not found — must be written by
us, never assumed. **VIA FFI** = achievable through the documented C FFI or
subprocess, but no ready binding in repo.

| Need | Status | Evidence |
|---|---|---|
| 2D arrays / numerics | EXISTS (idiom, not NumPy) | No 2D-array type. Idiom is flat `Vec<u8>` RGBA8 raster in `pkg/image/types.blood` (`pub struct Image { w: u32, h: u32, pixels: Vec<u8> }`), slices `[T]`, `simd<T,N>` (`std/simd.blood`), `std.math`, `pkg/math`, `pkg/blas`. We write our own `Gray`/`Labels` flat-buffer structs with `w`,`h`. ✅ spike indexed `img.pixels[i]` directly. |
| Image load JPEG | EXISTS ✅ | `pkg/image/jpeg.blood`: `jpeg_decode`, `jpeg_decode_with` (Huffman sequential+progressive, L/RGB/YCbCr/CMYK/YCCK, scaled 1/2/4/8-eighths decode), `jpeg_encode`, `jpeg_encode_420`. Verified in spike on PNG-derived and 6000×4000 JPEGs. |
| Image load PNG | EXISTS ✅ | `pkg/image/png.blood`: `png_decode`, `png_decode_16` → `Image16`, `png_encode`, `png_encode_16`; all colour types/depths 1/2/4/8/16, Adam7. Verified in spike (exact pixel counts). |
| Other formats | EXISTS | `pkg/image/README.md` table: GIF, WebP (VP8/VP8L), BMP, QOI, PPM, TGA, TIFF (8/16-bit, `tiff_decode`, `tiff_decode_16`) decode+encode, all pure Blood. |
| Image resize / crop | EXISTS | `pkg/image/resize.blood` `resize` (Lanczos3), `resample.blood` `resample`/`crop`/`resample_region`, `lod.blood` LOD cache. Useful for previews. |
| **Fujifilm RAF RAW** | **MISSING** | `Format` enum (`pkg/image/types.blood`) has no RAF/DNG/CR2/NEF; grep for `RAF\|libraw\|dcraw` finds nothing. Decode only via a wrapper we write: FFI to LibRaw or subprocess `dcraw`/`libraw` conversion (**unverified** — no spike done). MVP: shoot JPEG. |
| EXIF / orientation | MISSING (explicitly) | `pkg/image/types.blood`: "EXIF orientation is deliberately not applied"; `pkg/image/README.md`: "No EXIF rotation, gamma correction, ICC transform…". We must write a small JPEG APP1/EXIF orientation parser or mandate upright shots. |
| Pixel caps for 40 MP photos | EXISTS with footgun | `Caps.default()` allows 32,000,000 px; hard ceiling `MAX_RASTER_PIXELS = 67,108,864` (`pkg/image/types.blood`). A ~40 MP X-T6 JPEG (**exact X-T6 pixel count unverified in W3**) exceeds the *default* cap — pass `Caps { max_pixels: 67_108_864 }` (spike did). One RGBA8 frame at 40 MP ≈ 160 MB; budget gray (uint8) + labels (uint32) buffers too. |
| Image-processing primitives (blur, grayscale, invert, levels) | PARTIAL | No public `blur/threshold/invert` in `pkg/image` (its public fns are decode/encode/resize/resample/crop/flatten/diff/LOD/normalize). `pkg/color` has per-pixel `Rgb` science: luminance (`Rgb.relative_luminance`), exposure, `Levels.apply`, curves, LUTs (`pkg/color/README.md`). Blur/convolution: **must write** (separable box/Gaussian over `Vec<u8>` is straightforward). |
| Thresholding (global/Otsu/adaptive) | MISSING — write it | Grep for `otsu\|threshold` in `pkg/image` finds only unrelated constant names. Otsu = 256-bin histogram + argmax over between-class variance: ~40 lines pure Blood. Adaptive threshold: window sums via integral image (write). |
| Connected components / labelling | MISSING — write it | No labelling in `pkg/image`. `pkg/graph/traversal.blood` has a private DSU used for graph SCC, not a public pixel-labelling API. Write two-pass union-find over a `Vec<u32>` label map, or BFS/DFS with an explicit `Vec<u64>` stack. Well-understood, ~150–250 lines. |
| Morphology (erode/dilate/open/close) | MISSING — write it | Grep finds nothing in `pkg/image`. Simple 3×3 / separable passes over a binary mask are easy; keep structuring elements tiny (speck removal) for MVP. |
| Distance transform + watershed | MISSING — hardest gap | Nothing found. Options in descending purity order: (1) write distance transform (two-pass chamfer or Felzenszwalb EDT) + priority-flood watershed (~300–600 lines, most bug-prone module); (2) FFI to a small C/OpenCV watershed via a C shim (§3); (3) subprocess call to a Python/ImageJ segmentation step (§4 ladder). MVP can ship *without* watershed: report touching-particle clumps as one particle with a `clumped` flag, and prefer a well-dispersed monolayer protocol. |
| FFT | EXISTS (odd home) | `pkg/audio/core/fft.blood`: pub `fft_radix2_inplace`, `ifft_radix2_inplace`, checked variants, `FftPlan`. Radix-2 `f32` only, lives in the audio package — usable if ever needed (PSD does not need FFT for MVP). |
| Statistics | PARTIAL — assemble | No general stats package. Building blocks exist: `std/slice.blood` `sort_f64`/`sort_u64`…, `std/perf/stats.blood` `median_sorted`, `quantile_sorted` (R type-7, but written for perf ratios — read the code before copying), `pkg/sketch` KLL quantile sketch (approximate). D10/D50/D90, mean, span etc. over a sorted `Vec<f64>` of diameters: ~100 lines we write and unit-test. |
| Charts / plotting | MISSING as a library — draw our own | No chart package found (grep `chart\|plot` hits only unrelated words). Three honest routes: (a) render axes/bars/lines ourselves into an `image.Image` RGBA buffer and `png_encode` it (deterministic, GUI-free — recommended); (b) write SVG text directly to a `.svg` file (text only, no library needed; `pkg/svg` is a *parser/renderer*, not a generator); (c) `ui.canvas` strokes — but `pkg/ui/canvas.blood` caps one canvas box at 256 strokes / 128 triangles (`CTX_STROKES`), awkward for histograms. |
| GUI | EXISTS on paper, risky on Linux | `pkg/ui` is a large native GPU toolkit (`docs/guide/ui.md`, examples in `pkg/ui/examples/`, run via `blood run ui.checklist.main`). Linux needs Clang 19+, Vulkan driver, **`wgpu-native` v29 in `/usr/local`**, Wayland/XCB/xkbcommon/FreeType/HarfBuzz/Fontconfig dev packages (`pkg/ui/README.md`). On this machine `wgpu-native` is absent (§5) and the README says without the renderer `ui.run` returns `2` (headless tests still work). `pkg/ui/web` (Wasm + JS host) and `pkg/tui` (terminal UI, `pkg/tui/package.blood`) also exist. **None of the three was run in W3** — treat GUI-in-MVP as unverified; CLI + generated PNG/SVG/HTML reports is the safe MVP. |
| File dialogs | EXISTS API, **Unsupported on Linux** | `pkg/ui/desktop` provides `open_files`/`save_file` (`pkg/ui/desktop/desktop.blood`), but Linux links `desktop_stub.c` returning `BLOOD_DESKTOP_ERR_UNSUPPORTED` (`pkg/ui/README.md`: "On Linux it returns Unsupported"). Fallback: CLI args (spike-proven), or subprocess `zenity`/`kdialog` via `std.sys.Process` (**unverified**). |
| CSV export | EXISTS ✅-adjacent | `pkg/csv` (`caps: []`, pure Blood): `write_field`, `write_record`, `write_row` into `std.bytes.Bytes` (`pkg/csv/csv.blood`, `pkg/csv/README.md`), plus full RFC4180 reader/streaming. Add with `blood pkg add csv`. Not run in spike; manual string-building is the fallback. |
| JSON export | EXISTS | `std/json.blood`: `@derive(std.Json)` + `std.json.encode`/`encode_pretty`, dynamic `Value`, pull/cursor APIs. Config read/write for calibration fits here. |
| Markdown export | Text EXISTS; md *writer* MISSING | `pkg/md` parses Markdown → HTML/ANSI (`md.to_html`, `md.to_ansi`); it does not generate Markdown. Writing a `.md` report is just templated text via `std.sys.Fs.write_atomic`/`write_text` (`std/sys/fs.blood`) — we own the template. |
| File I/O, dirs, atomic writes | EXISTS ✅ | `std/sys/fs.blood`: `Fs.read`, `Fs.read_os`, `Fs.write_atomic`, `write_text`, bounded reads. Spike used `Fs.read` + `Fs.write_atomic`. |
| Subprocess (call Python/ImageJ/gphoto2/zenity) | EXISTS | `std/sys/process.blood`: `std.sys.Process.run(cmd)`, `run_batch`, `which`, shell commands. This is the clean fallback-ladder mechanism (§4) — no FFI needed for out-of-process tools. |
| Camera / USB tethering (PTP) | MISSING — VIA FFI/subprocess only | Grep for `gphoto\|ptp\|tether` finds no camera support anywhere in `pkg/`/`std/` (only unrelated "camera" words in UI tests). Options: write an `extern service` binding to libgphoto2's C API, or subprocess `gphoto2` (**both unverified**). MVP: import JPEGs from card/folder; optionally watch a folder (poll `Fs` ourselves). |
| Threading / performance | EXISTS ✅ | Native OS-thread pool (`std.tasks.PoolTasks`, `par_map`, `par_for_chunks_mut`), SIMD intrinsics (`std/simd.blood`, used heavily inside `pkg/image`). Spike: 6000×4000 JPEG decode + threshold + PNG encode in 0.20 s wall on this laptop (binary built with a Clang miscompile *warning*, §6 — treat absolute numbers cautiously). |
| FFI to C (OpenCV/libjpeg/PNG) | VIA FFI exists, C++ caveat | `docs/guide/ffi.md`: `extern service` declarations, `Ffi { symbols, common/linux: Link { c_sources, libs, lib_dirs } }`, callbacks, `@repr(C)`. Proven pattern: `examples/c-library` (`libs: ["z"]` for zlib, C callback into Blood) and `pkg/blas/cblas` (OpenBLAS). libjpeg/libpng FFI is unnecessary — pure-Blood codecs exist and are fast. OpenCV is C++: Blood FFI is C-ABI, so we would first write a small C-shim (`extern "C"` wrappers compiled as `c_sources` — unverified) or call OpenCV's C core API subset. Effort/risk in §4. |

Anything marked MISSING above must be treated as **to be written**; no
function names should be invented for them in planning documents.

## 3. Install / run on a Linux laptop (as documented, exact commands)

From `README.md` → Get started:

```sh
curl -fsSL https://blood-lang.org/install.sh | sh
export PATH="$HOME/.blood/bin:$PATH"

blood new hello && cd hello
blood test
blood run
```

Prerequisites (same table): Linux x86-64 needs glibc 2.27+, **Clang 16+**,
Haswell/Zen-or-newer CPU. `blood update` installs the latest release on
macOS/Linux; projects can pin a toolchain (`blood toolchain use X.Y.Z`).

Adding first-party packages (`docs/guide/packages.md`):

```sh
blood pkg add image   # --dry-run previews first
blood pkg add csv
```

Running the bundled UI example (README):

```sh
git clone https://github.com/anomalyco/blood && cd blood
blood run ui.checklist.main
```

On Linux that additionally needs Clang 19+, a Vulkan driver, `wgpu-native`
v29 in `/usr/local`, and Wayland/XCB/xkbcommon/FreeType/HarfBuzz/Fontconfig
dev packages (`pkg/ui/README.md`).

**What actually happened here (2026-12-29, this laptop, `x86_64`, glibc 2.44,
Clang 23.1.5):** installed v0.0.26 into `/tmp/opencode/blood-home` with
`sh install.sh --root /tmp/opencode/blood-home`; `blood --version` →
`blood 0.0.26 (#9278c48e, store vintage #33f2e756)`. `blood new`, `blood run`,
`blood pkg add image`, `blood check`, `blood build` all worked. One warning
worth heeding: *"Clang 23.1.5 has a known loop-vectorization miscompile at
-O2/-O3; upgrade to Clang 23.1.8+ or set BLOOD_CC to another Clang 16+
driver"* — pin/upgrade Clang before trusting optimized builds. `wgpu-native`
was **not** present (`/usr/local/lib/libwgpu*` missing), so the native `ui`
path was not run.

## 4. Proposed Blood architecture (if feasible — it is, CLI-first)

One Blood package (`psd`), `entry: "psd.main"`, deps: `image`, `csv`
(JSON/FFI-free via `std`). Pure functions take/return buffers; only `main`
and thin I/O wrappers declare `needs { std.sys.Fs, std.sys.Stdio, std.sys.Env }`.
Tests need no files: feed synthetic `image.Image` buffers in memory (the
`provide {}` service-swap design makes the I/O edges fakeable).

### Data structures (proposed — ours to define, following repo idiom)

```blood
// Flat row-major, mirroring pkg/image's Image { w, h, pixels: Vec<u8> }
pub struct Gray  { w: u32, h: u32, px: Vec<u8> }        // 1 byte/px
pub struct Mask  { w: u32, h: u32, px: Vec<u8> }        // 0 bg / 1 fg
pub struct Labels{ w: u32, h: u32, px: Vec<u32> }       // 0 bg, else particle id

@derive(Copy)
pub struct Particle {
    id: u32, area_px: u64,
    min_x: u32, min_y: u32, max_x: u32, max_y: u32,
    sum_x: f64, sum_y: f64,          // centroid from sums
    perimeter_px: u64,               // boundary-edge count (approx.)
    touches_border: bool,
    equiv_diam_um: f64,              // sqrt(4*area/pi) * um_per_px
    max_feret_um: f64,               // v2 only; needs convex hull (write it)
}
```

Memory at 40 MP: RGBA8 160 MB (transient, from `image.decode`), Gray 40 MB,
Mask 40 MB, Labels 160 MB — ~400 MB peak. Mitigations: decode-then-convert
per stage and drop buffers, `decode_jpeg_into` reuse, or tile/crop to a
calibration ROI. (40 MP figure conditional on the unverified X-T6 size.)

### Module breakdown

| # | Module | Pure Blood vs FFI/subprocess | Effort* / risk |
|---|---|---|---|
| 1 | `ingest` — `Fs.read` → `image.inspect`/`decode` (raised `Caps`), own EXIF-orientation fix, optional downscaled preview via `jpeg_decode` scale 4 | Pure (EXIF parser written by us, ~100 lines) | S / Low. EXIF edge cases are the only risk; test on real X-T6 JPEGs. |
| 2 | `calibrate` — µm/px from a config value or a user-measured ruler length in px; JSON config via `std.json` decode | Pure | S / Low. The *protocol* (W2) decides the UX; code is trivial. |
| 3 | `preprocess` — RGB→gray (own weights or `pkg/color` luminance), optional separable box blur (write), Otsu threshold (write, histogram), speck removal (write) | Pure | S–M / Low–Med. Threshold choice is a metrology decision (W2), not a coding risk. |
| 4 | `segment` — two-pass union-find labelling (write); border-touch rejection; (v2) distance transform + watershed (write) or FFI/subprocess | Pure for labelling; watershed = hardest module | Labelling M / Med. Watershed L / **High** — keep out of MVP, or behind the FFI/subprocess fallback. |
| 5 | `measure` — one pass over label map accumulating `Particle` fields; equiv-diameter; optional Feret via own monotone-chain hull (~80 lines, v2) | Pure | S / Low. |
| 6 | `stats` — collect diameters, sort (`std.slice.sort_f64`), D10/D50/D90 + span + %fines/%boulders (thresholds from W4), number↔volume weighting | Pure | S / Low. Must define interpolation convention explicitly (cf. `quantile_sorted` R-type-7 in `std/perf/stats.blood`). |
| 7 | `render` — overlay image (particles outlined/false-coloured into RGBA → `image.png_encode`); histogram/D-curve PNG rendered by our own rect/line drawing into a buffer; optional hand-written SVG | Pure (no GUI lib) | M / Low. Deterministic and testable headless. |
| 8 | `export` — CSV via `pkg/csv` `write_record`; JSON via `std.json`; Markdown report via templated text + `Fs.write_atomic` | Pure | S / Low. |
| 9 | `cli` — `@derive(cli.Command)` argv (see `skills/blood/examples/cli/main.blood`), progress to stderr | Pure | S / Low. Spike-proven pattern. |
| 10 | `gui` (optional v2) — try `pkg/ui` headless first; needs wgpu-native setup below | Pure Blood over FFI host (theirs) | L / **High** on Linux until wgpu/Vulkan proven on the target laptop. `tui` is the cheaper GUI fallback. |
| 11 | `camera` (optional v2) — folder-watch import (pure, poll `Fs`) → later libgphoto2 FFI or `gphoto2` subprocess | Subprocess/FFI (ours) | M–L / High. Out of MVP scope. |

\* S ≈ ≤2 days, M ≈ 3–7 days, L ≈ 1–3 weeks for a developer already fluent
in Blood; add ~50% while learning the ownership/effects style. These are
W3 estimates, not commitments.

### Fallback ladder (explicit, in order)

1. **Pure-Blood MVP (recommended start):** modules 1–3, 5–9 pure Blood;
   labelling without watershed; clumped particles flagged, not split.
   Everything here is buildable from verified primitives + ~600–900 lines
   of new pure Blood (Otsu, blur, union-find labelling, stats, render).
2. **FFI to C for the hot spots only:** if a stage is too slow in pure Blood,
   wrap a small C kernel (own `c_sources` shim like `examples/c-library`,
   or `libs: ["png","jpeg"]` — though the pure codecs measured fast, so this
   is unlikely to be needed for decode). OpenCV watershed via a C shim is
   the realistic FFI candidate; budget a spike (§6, step 9) before committing.
3. **Subprocess segmentation:** Blood orchestrates (`std.sys.Process.run`)
   and a Python (skimage/OpenCV) or ImageJ/Fiji headless step returns a
   label map (PNG/TIFF) that Blood then measures. Ugly but decouples the
   hardest algorithm from Blood maturity. **Unverified** — needs its own spike.
4. **Reconsider the host language for the CV core** (keep Blood only if the
   user insists on it end-to-end): if watershed + GUI + RAW all become
   requirements simultaneously, the honest recommendation is a Python/OpenCV
   or Rust/image+OpenCV core with Blood, at most, as a shell/frontend.
   Do not let the pre-alpha churn (daily releases, no back-compat) sit on
   the critical path without a pinned toolchain and vendored deps
   (`blood pkg lock`, `.Blood` tag pins).

## 5. Environment facts from this machine (for §6 reproducibility)

- `blood` was **not** on PATH initially; installed 0.0.26 to
  `/tmp/opencode/blood-home` (installer at `/tmp/opencode/install-blood.sh`).
- Clang 23.1.5 triggers the toolchain's own miscompile warning (§3).
- No `/usr/local/lib/libwgpu*` → Linux native `ui` window path untested here.
- Spike project (throwaway, **not** committed): `/tmp/opencode/spike/hello`,
  inputs `/tmp/opencode/spike/test.{png,jpg}`, `/tmp/opencode/spike/big.jpg`,
  output `/tmp/opencode/spike/out.png`, binary `/tmp/opencode/spike/spike`.
  The spike is the whole `main.blood` of that project — ~30 lines using only
  `image.inspect`, `image.decode`, `image.png_encode`, `std.sys.Fs/Stdio/Env`.

## 6. Smallest testable spike — half-day checklist (executed here, beyond the minimum)

Pass/fail criteria were fixed by the synthetic ground truth: a 200×120 image,
white background, two dark discs (r=30 at (60,60), r=20 at (140,60)) →
exactly **4,054** dark pixels at threshold 128.

1. **Install toolchain** — `curl -fsSL https://blood-lang.org/install.sh | sh --root /tmp/opencode/blood-home`; pass = `blood --version` prints a version. ✅ `blood 0.0.26 (#9278c48e…)`. (Recorded the Clang 23.1.5 miscompile warning as a risk note.)
2. **Hello project** — `blood new hello && blood run`; pass = prints greeting. ✅ `hello from hello`.
3. **Add image dep** — `blood pkg add image`; pass = `package.blood` gains `Dep { name: "image", source: .Blood }`, `blood check` clean. ✅ (pinned to that release's tag automatically).
4. **Probe + decode PNG** — read file bytes with `std.sys.Fs.read`, `image.inspect` then `image.decode` with `Caps { max_pixels: 67_108_864 }`; pass = reported format/dimensions match the file. ✅ `probe 200x120 fmt Format.Png`.
5. **Threshold in Blood** — loop over `img.pixels`, gray=(R+G+B)/3, binarize at 128 *in place*, count dark; pass = count == 4,054. ✅ exactly 4054. (Language lessons learned en route: locals are mutable `let` — no `var`/`let mut`; `main` must list every service in `needs` incl. `std.sys.Env` for `std.os.args()`; `std.os.args()` excludes argv0, so the first user arg is index 0.)
6. **Decode JPEG identically** — same code on the JPEG re-encode of the same image; pass = `Format.Jpeg`, same 200×120, dark count within JPEG ringing tolerance. ✅ `Format.Jpeg`, dark=4054 (synthetic was forgiving; real photos will differ — that is a protocol matter, W2).
7. **Write result back** — `image.png_encode(img)` + `Fs.write_atomic`; pass = output is a valid PNG (`file` confirms `PNG image data, 200x120`). ✅ 612 bytes.
8. **Scale sanity** — 6000×4000 JPEG (24 MP) through the same binary; pass = decodes under the raised cap, completes in seconds. ✅ 0.20 s wall (decode+threshold+PNG-encode), probe `6000x4000 Format.Jpeg`. Caveat: binary carried the Clang miscompile warning; re-verify timings after Clang ≥23.1.8.
9. **NOT done (next half-day):** (a) prototype the union-find labeller on the thresholded spike image and check it finds exactly 2 particles with areas π·30²≈2827, π·20²≈1257 (±boundary tolerance); (b) `blood pkg add csv` and emit the two particle rows; (c) `ui` headless smoke (`blood test pkg/ui/...` from the clone) to see if the GUI path is viable without wgpu; (d) FFI spike: `examples/c-library` `blood test` from the clone, then a one-function C shim returning a thresholded mask, to price the OpenCV-watershed fallback. Criteria: (a) 2 labels, areas within 2%; (b) diffable CSV; (c) headless tests pass or a concrete wgpu install path is documented; (d) C shim callable from Blood tests.

## 7. Unverified claims (explicit)

- Native `ui` window on Linux: code exists and is extensive, but **not run**
  (no `wgpu-native` here). `ui.web` (browser/Wasm) and `tui`: **not run**.
- FFI to OpenCV (C++→C shim), LibRaw, libgphoto2: **mechanism exists**
  (`docs/guide/ffi.md`, `examples/c-library`, `pkg/blas/cblas`), but no
  binding was built in W3. Subprocess fallbacks (`gphoto2`, `zenity`, Python)
  likewise **not spiked**.
- X-T6 specifics (full-res pixel count ~40 MP used only conditionally above,
  RAF flavour, JPEG EXIF orientation behaviour): **not verified in W3** —
  W2/coordinator to confirm from primary sources with a real sample file.
  The load-bearing code fact stands either way: default cap 32 MP < any
  full-res X-T6 frame, hard cap 67.1 MP.
- Performance numbers are from one synthetic-image spike on one laptop with a
  warned-about Clang; treat as order-of-magnitude only.
- Star/issue/contributor counts are a 2026-12-29 `gh api` snapshot of a
  fast-moving repo; re-check before quoting downstream.

## 8. Sources

Local inspection (clone `/tmp/opencode/blood-inspect`, HEAD
`73ee570cb60ec9e75c1a8ac42b35076f7a96a8bd`):

- `README.md`, `LICENSE`, `.github/SECURITY.md` — identity, platforms, pre-alpha warnings, install commands.
- `docs/guide/language.md`, `ownership.md`, `concurrency.md`, `ffi.md`, `packages.md`, `ui.md` — paradigm, memory, tasks, FFI, packaging, UI.
- `docs/targets.md`, `docs/windows-bootstrap.md` — targets/prereqs.
- `skills/blood/examples/hello.blood`, `tour.blood`, `cli/main.blood` — real syntax, CLI derive pattern.
- `examples/c-library/{README.md,main.blood,stats.c,package.blood}` — C FFI + callback pattern (`libs: ["z"]`).
- `pkg/image/{package.blood,README.md,types.blood,decode.blood,jpeg.blood,png.blood,probe.blood,resize.blood,resample.blood,lod.blood}` — codec APIs, caps, no-EXIF statement.
- `pkg/color/{README.md,color.blood,correction.blood}` — luminance/levels primitives.
- `pkg/ui/{package.blood,README.md,desktop/README.md,desktop/desktop_stub.c,desktop/desktop.blood}` — GUI prerequisites, Linux file-dialog `Unsupported`.
- `pkg/ui/web/README.md`, `pkg/tui/{package.blood,README.md}` — web/TUI alternatives.
- `pkg/csv/{README.md,csv.blood}`, `pkg/md/README.md`, `std/json.blood` — export formats.
- `pkg/math/`, `pkg/blas/{README.md,cblas/}`, `pkg/audio/core/fft.blood` — numerics/FFT/BLAS.
- `pkg/graph/traversal.blood`, `pkg/sketch/` — checked for labelling/quantiles (private DSU only).
- `std/{simd.blood,tasks.blood,math.blood,math/,sort.blood,slice.blood,perf/stats.blood,sys/fs.blood,sys/process.blood}` — SIMD, tasks, math, sorting, quantiles, I/O, subprocess.
- `git log`/`git tag`/`git shortlog` in clone — 5,809 commits, v0.0.19–v0.0.26, contributor distribution.

Web (searched/scraped 2026-12-29):

- https://github.com/anomalyco/blood — Firecrawl scrape (stars/forks/commits corroborate gh API) + `gh api repos/anomalyco/blood` (created 2026-12-12, MIT, default branch `dev`, 20,846 stars, 890 forks, 3,617 open issues) and releases API (v0.0.26 2026-12-28 … v0.0.19 2026-12-22 "first public pre-alpha release").
- https://blood-lang.org — Firecrawl scrape (positioning, install one-liner, "early pre-alpha" warning; benchmark claims there and in `bench/wasm` are the project's own — **unverified independently**).
- Web search "anomalyco blood programming language github" — corroborated repo identity/README/install table.

Spike artefacts (local, uncommitted): `/tmp/opencode/blood-home` (toolchain
0.0.26), `/tmp/opencode/spike/hello/main.blood` (probe/decode/threshold/encode
program quoted in §5–6), `/tmp/opencode/spike/{test.png,test.jpg,big.jpg,out.png}`.
