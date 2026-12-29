# W12 — Laptop investigation: this machine as the backlight screen

Worker W12 (laptop investigation + W60 doc amendment) for
https://github.com/ffangelini/particle-size-distribution-app/issues/4

Date: 2026-12-29. Branch: `w12-laptop`. Method: **read-only diagnostics on
this laptop only** (the machine typing this file) — no sudo writes, no
brightness changes, no package installs. Screen brightness was observed,
not set (§1: 60/600 at investigation time, unchanged). Web sources were
searched and scraped for the *exact* model/panel found locally; every
nit/PWM number below carries its URL or local command output. Local docs
read first: `research/app-design-v2-ux-pipeline.md` §3/§3.5/§7.1–7.4/§11/§12
and `research/w6-capture-x-t30-backlight.md` §2.5–2.6 (tests T1–T4).

---

## 1. Machine facts

Evidence = local command (output pasted/abridged) or URL. "Typ." = vendor
typical, "measured" = reviewer measurement on the named unit.

| Item | Value | Evidence |
|---|---|---|
| Host / model | Static hostname `omarchy`; Hardware Vendor **Lenovo**, Hardware Model **ThinkPad P1 Gen 4i**, SKU `LENOVO_MT_20Y4_BU_Think_FM_ThinkPad P1 Gen 4i`, Firmware N40ET52W (1.34), 2025-12-08; Chassis: laptop | `hostnamectl` |
| OS / kernel | Omarchy 4.6.1 (`ID_LIKE=arch`, from `/etc/os-release`); `Linux omarchy 7.3.6-17-omarchy #1 SMP PREEMPT_DYNAMIC Wed, 09 Dec 2026 … x86_64 GNU/Linux` | `cat /etc/os-release`; `uname -a` |
| CPU | 11th Gen Intel Core i7-11850H @ 2.50 GHz, 8 cores / 16 threads, 16 CPU(s) on-line; max 4800 MHz | `lscpu \| head` (model line + counts) |
| RAM | 31 GiB total (10 GiB used, 12 GiB free, 20 GiB available); swap 39 GiB, 0 B used | `free -h` |
| Session / display server | `XDG_SESSION_TYPE=wayland`, `WAYLAND_DISPLAY=wayland-1`, `DISPLAY=:0` (XWayland), `XDG_CURRENT_DESKTOP=Hyprland` | `echo $XDG_SESSION_TYPE $WAYLAND_DISPLAY $DISPLAY …` |
| GPUs | Intel TigerLake-H GT1 [UHD Graphics] (driver `i915`) **and** NVIDIA GA107GLM [RTX **A2000 Mobile**] (driver `nvidia`) | `lspci` / `lspci -k` grep VGA\|3D\|display |
| Connectors | Only **card2-eDP-1 connected+enabled**; all others disconnected/disabled (DP-1–DP-8, HDMI-A-1, HDMI-A-2 across card1/card2) | `ls /sys/class/drm/`; `cat …/status`, `…/enabled`, `…/modes` per connector |
| Panel (connected) | **LG Display LP160UQ1-SPB1**, manufacturer LGD, product/model code 1706 (0x06AA), 10 bits/channel, DisplayPort, gamma 2.20; Alphanumeric strings `'LG Display'` / `'LP160UQ1-SPB1'` | `edid-decode /sys/class/drm/card2-eDP-1/edid` (edid at `/usr/bin/edid-decode`; readable as user, 256 bytes; `cpuid` **not installed**: `which edid-decode cpuid` → cpuid missing). Raw fallback also parsed by python: 256 bytes, same strings |
| Native resolution / timing | **3840 × 2400**, 60.000 Hz, pixel clock **592.56 MHz** (148.140 kHz horizontal); Display Range Limits: 48–60 Hz V, max dotclock **600 MHz**; "First detailed timing includes the native pixel format" | `edid-decode` DTD 1 + Range Limits, above |
| Physical active size | EDID DTD: **344 mm × 215 mm**; EDID base "Maximum image size: 34 cm × 21 cm" (rounded cm); CTA HDR block: desired content max luminance 603.666 cd/m² | `edid-decode` (same run) |
| Compositor view of panel | Hyprland: `eDP-1 3840x2400@60.00000`, make `LG Display`, model `0x06AA`, physical size **340 × 210 mm** (rounded from EDID cm — see §4), `scale: 3`, `availableModes: 3840x2400@60.00Hz`, `hdr: yes`, `bt2020: yes` | `hyprctl monitors` and `hyprctl monitors -j` |
| Backlight device | `/sys/class/backlight/intel_backlight/`, `type=raw`, device → `card2-eDP-1`; at investigation time `brightness=60`, `actual_brightness=60`, **`max_brightness=600` → 10%** (observed only, not changed) | `for d in /sys/class/backlight/*/; do … cat brightness max_brightness actual_brightness type; done`; `ls -l …/intel_backlight/` |
| Scale / DPI probes (honest failures) | Authoritative: Hyprland `scale: 3` (config `~/.config/hypr/monitors.lua`: `omarchy_monitor_scale = 3`, `GDK_SCALE=3`). `gsettings get org.gnome.desktop.interface scaling-factor` → `uint32 0`, `text-scaling-factor` → `1.0` — GNOME keys exist but are **not** this compositor's scale. `kscreen-doctor` and `wlr-randr`: **command not found**. `xrandr`: XWayland only ("WARNING: running xrandr against an Xwayland server"), reports `eDP-1 … 340mm x 210mm`, 3840x2400@59.96*+ | commands as named; failures recorded verbatim |
| USB camera | Present: `04f2:b71c Chicony Electronics Co., Ltd Integrated RGB Camera` (built-in webcam); also Synaptics fingerprint `06cb:00f9`; no external camera | `lsusb` |
| Toolchain | `blood` **not on PATH**; pinned toolchain present at `/tmp/opencode/blood-home/toolchains/v0.0.26/` (`blood`, `blood-dev`, `std-store/…`) and `/tmp/opencode/blood-home/toolchains/v0.0.26/blood --version` → `blood 0.0.26 (#9278c48e, store vintage #33f2e756)`; `~/.blood/bin`: absent. `clang`: `/usr/bin/clang`, `clang version 23.1.5`. `python3`: mise `3.15.3`; `import matplotlib, numpy, PIL` OK, matplotlib **3.11.2** | `ls …/toolchains/`; `ls ~/.blood/bin`; `which blood clang python3`; version commands as in brief |
| Panel spec (vendor typ.) | LP160UQ1-SPB1: 16″, **3840×2400 (283 PPI)**, **IPS, Normally Black, Transmissive**, a-Si TFT-LCD, **600 cd/m² (Typ.)**, 1500:1, antiglare hard coating (3H), WLED backlight, 60 Hz, eDP 40-pin; active area **343.99 × 214.99 mm**; listed hosts include "Lenovo ThinkPad P1 G4 / P1 Gen 4i" | https://enlcd.com/products/26276 (panel spec table) |
| Lenovo official display option | ThinkPad P1 Gen 4: `16" WQUXGA (3840x2400) None IPS 600 nits Anti-glare 16:10 1500:1 100% Adobe RGB … Dolby Vision, DisplayHDR 400 … DC dimmimg` [sic — Lenovo's spelling in the spec sheet] | https://psref.lenovo.com/syspool/Sys/PDF/ThinkPad/ThinkPad_P1_Gen_4/ThinkPad_P1_Gen_4_Spec.html (Display table). Summary page: https://psref.lenovo.com/product/ThinkPad/ThinkPad_P1_Gen_4 ("16.0\" (3840x2400) IPS, 600nits …") |
| **Measured brightness — exact model+panel** | Notebookcheck tested a ThinkPad P1 G4 whose display is listed verbatim as `16.00 inch 16:10, 3840 x 2400 pixel 283 PPI, LP160UQ1-SPB1, IPS LED, glossy: no, 60 Hz` (CPU i7-11850H — same CPU as this unit; GPU differs, RTX 3070 vs our A2000, which does not drive the panel differently). Prose: "The brightness value of 600 cd/m² stated by Lenovo is exceeded by the LG panel with an average of **610 cd/m²**". Their measurement table (X-Rite i1Pro 2): **Maximum 658 cd/m², Average 621.8 cd/m²**, Brightness middle **630 cd/m²**, Brightness (average) **622 cd/m²**, centre on battery 629 cd/m². Report both (610 prose / 621.8 table) from the same review; use ~610–622 average, 658 max | https://www.notebookcheck.net/Lenovo-ThinkPad-P1-G4-laptop-review-Success-with-Vapor-Chamber-GeForce-RTX-3070.576820.0.html (Display spec line + "Matte 4K UHD+ display…" section + measurement table) |
| Uniformity (measured, exact model) | Notebookcheck 9-point grid (cd/m²): 590/596/599, 640/630/638, 632/658/613 → **Brightness Distribution: 90%**, centre 630, min grid point 590 (= −6.3% vs centre, computed), min/max = 0.90 (computed) | same Notebookcheck URL (Distribution of brightness table) |
| PWM / dimming evidence | (1) Lenovo PSREF for this exact 600-nit option says **DC dimming** (URL above). (2) LaptopMedia on the **same panel model** (measured in the sibling Lenovo ThinkPad **P16 Gen 1**, panel listed as LG LP160UQ1-SPB1 (LEN41B1)): "**No PWM**", "it doesn't use PWM for brightness adjustment", PWM rating safe / flicker-free in their panel table — https://laptopmedia.com/review/lenovo-thinkpad-p16-gen-1-review-we-need-some-answers/ and https://laptopmedia.com/screen/lg-lp160uq1-spb1/ . (3) Notebookcheck's P1 G4 comparison table leaves the **PWM Frequency cell empty for this panel** (other panels in the same table have values, e.g. 131700 / 240.4 / 26040 Hz) — same Notebookcheck URL above. Caveat: (2) is a sibling chassis, so it corroborates (1); (1) is the exact-model spec. No source reports a PWM frequency/duty for this panel — because none was detected/reported, not a missing measurement we skipped | URLs as above; no PWM Hz number is claimed anywhere in this report |
| Sibling-chassis brightness (do **not** use for this unit) | LaptopMedia lists this panel at **740 cd/m²**, explicitly "Measured in the Lenovo ThinkPad **P16 Gen 1**" — a different host driving the same panel model. It conflicts with the 600 typ. / 610–622 measured in the P1 G4; host backlight drive/measurement method presumably differs. Recorded here only so nobody cherry-picks 740 for *this* laptop | https://laptopmedia.com/screen/lg-lp160uq1-spb1/ ("Measured in the Lenovo ThinkPad P16 Gen 1, the LG LP160UQ1-SPB1 reaches 740 nits") |

No closest-sibling substitution was needed for the headline numbers: the
Notebookcheck review above is the exact laptop family (P1 G4), the exact
CPU (i7-11850H), and the exact panel string (LP160UQ1-SPB1) as this unit.
The one sibling-based claim is PWM corroboration (LaptopMedia/P16), flagged
as such wherever used.

---

## 2. Backlight suitability verdict for THIS screen

**Verdict: suitable as the conditional first-choice backlight (v2 §3.2),
subject only to the two through-stack photo checks T2/T4 in §3. This is
not a generic "laptop screens are 200–400 nits" screen — it is roughly
double that class.**

- **Brightness headroom after diffuser.** Bare panel: 600 cd/m² typ.
  (Lenovo PSREF + panel spec, URLs in §1), 610–622 cd/m² average and
  658 cd/m² grid-max measured in the exact P1 G4 (Notebookcheck URL in §1),
  centre 630 cd/m². W6 §2.1's class-wide expectation was ~200–400 nits bare
  with the stack transmitting an `unverified` fraction; this panel starts
  at ~1.5–3× that. The stack transmission of the user's actual
  diffuser+tray is still `unverified` (W6 §2.1) — no post-stack nit number
  is claimed. Illustrative arithmetic only (computed, not measured):
  *if* a stack transmitted ½ / ⅓ / ¼, the field behind it would be
  ~311 / ~207 / ~156 cd/m²-equivalent from a 622 average. Whatever the
  fraction, exposure is set by shutter (never by dimming the screen,
  W6 §2.2 / v2 §3.2) at ISO 160, f/8, starting 1/100 s and slower on a
  stand as needed (v2 §3.4) — so a dimmer-than-hoped stack costs shutter
  time, not feasibility. At the brightness actually observed during this
  investigation (60/600 = 10%) the same arithmetic gives only ~62 cd/m²
  bare — capture sessions must use hardware brightness **100% (600/600)**
  on mains power, per spec.
- **PWM at 100%.** Evidence in §1: Lenovo specifies **DC dimming** for this
  exact display option (PSREF URL in §1); LaptopMedia measured **No PWM**
  on the same panel model in a sibling chassis (URL in §1); Notebookcheck's
  exact-model table reports no PWM frequency for this panel (URL in §1).
  DC dimming means there is no PWM duty cycle to interact with the X-T30
  readout at *any* brightness, and a fortiori none at the rig-spec 100%.
  No PWM frequency/duty number exists to quote — none is invented here.
  Residual risk is per-unit (ageing/firmware), which is why the mandatory
  per-session mode-C blank (SOP step 3) still gets a 10-second eyeball for
  stripes — but that is a sanity check on a frame already required, not a
  dedicated T1 test (§3).
- **Uniformity expectations.** Bare-panel 9-point grid 590–658 cd/m²,
  90% distribution, worst grid point 6.3% below centre (Notebookcheck URL
  + computed ratios, §1) — a modest, flat-correctable gradient, not a
  gross corner falloff. Expect the mode-C blank to show a gentle
  centre-bright field (W6 §2.1 centre-brightest tendency) that flat-field
  division removes (v2 §4 S2); do not expect a perfectly flat bare field,
  and do not tune the threshold around an uncorrected gradient.
- **Other panel facts in this rig's favour.** Matte/antiglare IPS LED,
  `glossy: no` (Notebookcheck), anti-glare listed by Lenovo PSREF and the
  panel spec (URLs in §1) — specularity under the matte diffuser is a
  non-issue (W6 §2.5). IPS viewing angle 85/85/85/85 (typ., CR≥10) per the
  panel spec (https://enlcd.com/products/26276) suits the overhead
  near-normal camera geometry (W6 §2.4). Pixel pitch is the finest common
  class (0.0896 mm computed from EDID, §4), which gives T2 the best prior
  of any W6 §2.3 example row — still a prior, not a pass (§3).
- **Risks carried over, unchanged.** Heat at 100% brightness over a session
  and vent clearance (W6 §2.4–2.5; keep sessions short, lid unloaded);
  the user's diffuser/tray materials and stack gap remain unknown to this
  investigation; Hyprland scale = 3 must be handled/frozen for template
  display (§4). None of these is a panel defect.

---

## 3. T1–T4 reclassification

Definitions from W6 §2.6 (carried into v2 §3.5), reclassified against the
§1–§2 evidence. "Settled" = no dedicated test needed; the scope of what
was settled is stated honestly in each row.

| Test | W6 definition (abridged) | Classification | Evidence / what remains |
|---|---|---|---|
| **T1 Banding** | 3 blank frames (mode C), 200% centre+corners, no stripes. Fail → slower shutter / 100% fixes, else front-diffuse | **SETTLED-BY-INVESTIGATION** | Banding mechanism removed at the hardware level: Lenovo PSREF specifies **DC dimming** for this exact 3840×2400/600-nit IPS option (https://psref.lenovo.com/syspool/Sys/PDF/ThinkPad/ThinkPad_P1_Gen_4/ThinkPad_P1_Gen_4_Spec.html); LaptopMedia measured **No PWM** on the same panel model LP160UQ1-SPB1 in the P16 Gen 1 (https://laptopmedia.com/review/lenovo-thinkpad-p16-gen-1-review-we-need-some-answers/); Notebookcheck's exact-model P1 G4 table reports no PWM frequency for this panel (https://www.notebookcheck.net/Lenovo-ThinkPad-P1-G4-laptop-review-Success-with-Vapor-Chamber-GeForce-RTX-3070.576820.0.html). At rig-spec 100% brightness there is no PWM duty cycle regardless. Remaining: none as a gate — the SOP mode-C blank (already mandatory) is eyeballed for stripes for free; visible stripes there would reopen T1 |
| **T2 Pixel grid** | Same blank frames at 100% zoom: no visible RGB/screen pattern where grounds will sit. Fail → widen gap / 2nd sheet, else front-diffuse | **STILL-NEEDS-PHOTO** | Investigation proves only the prior: pitch 0.0896 mm computed (3840 px / 344 mm, §4) = 23.8 camera px per screen px @1:1 and 11.9 @1:2 (computed from W6's 3.77/7.53 µm/px), RGB sub-pixel stripe ≈7.9 camera px @1:1 — resolvable in principle (W6 §2.3). Whether defocus (depends on the user's stack gap/tray thickness/focus plane) + diffuser scattering wash it out cannot be seen from sysfs/EDID; the user's materials are unknown here. Needs the user's photo through the real stack (checklist below) |
| **T3 Uniformity** | Blank corners vs centre: gradient flat-field-correctable; no corner grossly darker/coloured. Fail → fix diffuser/room light first | **SETTLED-BY-INVESTIGATION** (bare panel; through-stack flat remains an SOP frame, not a test) | Exact-model measurement: 9-point grid 590–658 cd/m², distribution 90%, centre 630, worst point −6.3% vs centre (Notebookcheck URL in §1 T1 row; ratios computed). A ≤~10% bare gradient is precisely what mode-C flat-field division exists to correct (v2 §4 S2); no corner is grossly darker on this panel. Scope honesty: this settles the *panel's* uniformity; the user's diffuser/room-light contribution is captured by the mandatory per-session mode-C blank, which is eyeballed at the same time as T2 — no dedicated T3 frames are needed |
| **T4 Template legibility** | CALIB template through the full stack: scale-bar end ticks locatable by eye. Fail → narrower stack for calibration, or physical-ruler calibration | **STILL-NEEDS-PHOTO** | Nominal geometry is computable (§4: 0.5 mm strokes ≈5.6 device px at 11.163 px/mm), but legibility-through-stack depends on the user's diffuser+tray blur, which is `unverified` quantitatively (W6 §2.3/§3.5). Only the user's mode-B frame through the real stack can pass/fail this. Needs the user's photo (checklist below) |

(T5 Stability in W6 §2.6 is outside the T1–T4 reclassification asked for;
the second blank in the checklist below, taken minutes after the first,
covers it for free if desired.)

### Minimal photo checklist for the user (T2 + T4 only, < 5 minutes)

You are the only person who can take these — the rig, diffuser stack and
X-T30 are at your desk. Two frames (three if you take the optional repeat
blank). Record pass/fail per frame; filenames are the evidence.

**Setup (once, ~1 min).** Assemble the v2 §3.2 stack screen-up, lid flat,
vents clear, mains power, dim room. Set hardware screen brightness to
**100%** and confirm before shooting (read-only check you can run:
`cat /sys/class/backlight/intel_backlight/brightness` → `600`;
`…/max_brightness` → `600`). Freeze the display path exactly as it will be
for template sessions (Hyprland scale/resolution — see §4; do not change
it between these frames and later calibration). Note in your log: diffuser
material, tray material, screen→diffuser gap (measure it, mm), stack_id.

**X-T30 settings (v2 §3.4 card, unchanged).** M manual · MF with focus
peaking, focus magnified on the **tray-top plane** · **f/8** · **ISO 160
fixed** · **mechanical shutter only** · start **1/100 s**, adjust *shutter
only* until Frame 1's white sits just below clipping · WB **fixed** (custom
measured on the blank lit tray, or any fixed preset — never AUTO) ·
**L 3:2, FINE+RAW** (the app consumes the JPEG Fine) · PROVIA/STANDARD,
Grain OFF, Colour Chrome OFF · Sharpness 0, Noise Reduction −4 · tones
0/0/0, Dynamic Range 100%, D-RANGE PRIORITY OFF · sRGB · 2 s self-timer.
Magnification: **1:2** (the POC primary scale). Shoot on the copy stand,
sensor parallel to the tray; do not move camera/tray/screen between frames.

**Frame 1 — mode C blank (T2).** Empty tray in final position, screen =
mode C pure white fullscreen. Shoot 1 frame. Check on computer at **100%
zoom, centre and all four corners**: pass = no periodic screen/RGB pixel
pattern or colour moiré visible in the tray area; also confirm the JPEG
histogram's white peak sits **just below 255 with no large clipped spike
at 255** (if clipped, close the shutter one step and reshoot — never dim
the screen). Fail → widen the screen→diffuser gap (≈5 mm steps, try
10 mm) and/or add a second diffuser sheet, then reshoot Frame 1 (W6 §2.3);
still failing → front-diffuse fallback (v2 §3.5). *Free by-catch:* eyeball
this frame for stripes (T1 sanity) and corner-vs-centre gradient (T3
through-stack sanity). Optional: shoot a repeat blank minutes later for T5.

**Frame 2 — mode B CALIB (T4).** Same stack/settings, nothing moved;
screen = mode B for **1:2** (47.0 × 31.2 mm border, 40.0 mm horizontal bar)
fullscreen. Shoot 1 frame, focus still on the tray-top plane. Check at
100% zoom: pass = **both end ticks of the horizontal bar (and ideally the
vertical bar) locatable by eye** through the full stack. Fail → narrower
stack for calibration only (diffuser/tray lifted or removed for this
frame), or fall back to physical-ruler-on-tray calibration as primary
(W6 §3.5) — and say so in the log.

**Log lines to record:** gap mm, diffuser/tray materials, shutter chosen,
frame filenames + pass/fail for T2 (pattern?) and T4 (ticks locatable?),
screen brightness reading (600/600), Hyprland scale/mode as frozen.
Only if 1:1 will be used later: repeat Frame 1 once at 1:1 before trusting
1:1 (one extra frame, same checks).

---

## 4. Template implications for this panel

All device-pixel figures computed from the EDID geometry below; re-runnable
arithmetic, labelled `computed` like W6's.

- **Physical width:** EDID detailed timing **344 mm × 215 mm**
  (`edid-decode /sys/class/drm/card2-eDP-1/edid`, §1); cross-check: panel
  spec active area 343.99 × 214.99 mm (https://enlcd.com/products/26276) —
  agreement to 0.01 mm. Hyprland's 340 × 210 mm (§1) is the rounded-cm
  base-EDID size (34 × 21 cm) and should **not** be used for px/mm maths.
- **Native px/mm:** 3840 / 344 = **11.1628 px/mm** (x); 2400 / 215 =
  **11.1628 px/mm** (y) — identical on both axes (computed). Using the
  spec active area gives 11.1631 / 11.1633 px/mm — the same to 3 decimal
  places. Pixel pitch 344/3840 = **0.0896 mm** (283 ppi class, matching
  the 283 PPI listings in §1). Max pixel clock (EDID range limit) 600 MHz;
  native timing runs at 592.56 MHz @60 Hz (EDID, §1).
- **What the template will be at fullscreen native resolution.** Mode A/C
  pure white fills the full 344 × 215 mm active area. Mode B elements
  (nominal mm from W6 §3.3 / v2 §3.3 × 11.1628 device px/mm, computed,
  before ruler correction):

  | Element | 1:1 | 1:2 (POC primary) | 1:4 |
  |---|---|---|---|
  | Outer border (device px) | 23.5×15.6 mm → 262×174 px | 47.0×31.2 mm → 525×348 px | 94.0×62.4 mm → 1049×697 px |
  | Horizontal bar | 20.0 mm → 223 px | 40.0 mm → 447 px | 80.0 mm → 893 px |
  | Vertical bar | 12.0 mm → 134 px | 24.0 mm → 268 px | 48.0 mm → 536 px |
  | 0.5 mm stroke (border/ticks) | ≈5.6 device px (rounds to 6) | same | same |

  Every mode fits easily centred on a 3840×2400 panel; there is no
  resolution obstacle to any W6 template mode on this screen.
- **Scale-=3 caveat (this laptop's display path).** Hyprland currently runs
  this panel at `scale: 3` (§1), i.e. a 1280×800 logical session on a
  3840×2400 device. CSS mm is meaningless here (W6 §3.4, v2 §3.3), and even
  a device-pixel PNG is only true-to-the-glass if the viewer/compositor
  presents it 1 device px : 1 panel px (or a clean integer upscale) —
  which is exactly what the ruler procedure below measures and freezes.
  Simplest robust choice for calibration/capture sessions: run the panel
  at **scale = 1** for those sessions; otherwise freeze scale = 3 *and*
  the exact viewer path, and let the measured effective px/mm be
  authoritative. Either way: one frozen path, recorded in the profile,
  never changed between calibration and use.
- **One-time ruler correction (from v2 §3.3 / W6 §3.4), applied here:**
  1. Freeze res (3840×2400@60 — the only mode), scaling and viewer zoom;
     record them (`os_scaling_pct` = 300 if scale-3 path is kept, 100 if
     scale-1 sessions are adopted; browser zoom n/a for a PNG viewer at
     actual size).
  2. Generate mode B in device pixels using the EDID-derived starting
     value 11.163 px/mm; display fullscreen, no scaling.
  3. Steel ruler on the glass: measure the horizontal bar's true length
     `L_meas` mm to 0.5 mm; `screen_px_per_mm_x = drawn_device_px /
     L_meas_mm`. Repeat for the vertical bar (`_y`). Practical note for
     this panel (computed): measuring the **1:4 template's 80.0 mm bar
     (893 device px)** instead of the 1:1 20 mm bar cuts ruler-reading
     error to ~0.6% (0.5/80) vs ~2.5% (0.5/20) — use the long bar for the
     one-time measurement, whichever template the session uses.
  4. Store the profile JSON `{laptop_id, display_device_px:[3840,2400],
     os_scaling_pct, browser_zoom_pct, screen_px_per_mm_x/y,
     nominal_bar_mm, measured_bar_mm, measured_at, stack_id}` — seeded
     for this laptop as: Lenovo ThinkPad P1 Gen 4i / LP160UQ1-SPB1,
     11.163 px/mm_x/y *pending ruler*, Hyprland scale as frozen in step 1.
  5. Regenerate with the corrected px/mm and **re-measure the bar by ruler
     at its nominal length** — that re-measure is the acceptance test
     (v2 §3.3) before first use.
  6. In-camera calibration thereafter stays per session + per scale with a
     physical ruler/caliper on the tray as primary; the template bar is
     the cross-check (>1% disagreement ⇒ trust the ruler, investigate the
     stack — W6 §3.5 via v2 §3.3). Any res/scaling/zoom change invalidates
     the stored profile.

No template was generated or displayed during this investigation (read-only
brief); steps above are the procedure to run when the Blood template
generator exists (v2 §10 Step 2).

---

## 5. Sources

Local commands (this laptop, 2026-12-29, read-only): `hostnamectl`,
`/etc/os-release`, `uname -a`, `lscpu`, `free -h`, `ls /sys/class/drm/` +
per-connector `status`/`enabled`/`modes`,
`edid-decode /sys/class/drm/card2-eDP-1/edid` (fallback python parse of the
same 256-byte sysfs EDID), `/sys/class/backlight/*` reads,
`lspci [-k]`, `hyprctl monitors [-j]`, `gsettings get …`,
`kscreen-doctor`/`wlr-randr` (absent), `xrandr` (XWayland warning),
`lsusb`, toolchain `which`/version probes (§1 table gives each output).

Web (searched + scraped for this investigation):

1. Notebookcheck, *Lenovo ThinkPad P1 G4 laptop review* (exact model +
   panel LP160UQ1-SPB1; 610 cd/m² prose / 621.8 table average, 658 max,
   90% distribution grid, blank PWM cell):
   https://www.notebookcheck.net/Lenovo-ThinkPad-P1-G4-laptop-review-Success-with-Vapor-Chamber-GeForce-RTX-3070.576820.0.html
2. Lenovo PSREF, *ThinkPad P1 Gen 4* spec (3840×2400 IPS 600 nits
   anti-glare, "DC dimmimg" [sic]):
   https://psref.lenovo.com/syspool/Sys/PDF/ThinkPad/ThinkPad_P1_Gen_4/ThinkPad_P1_Gen_4_Spec.html
   and https://psref.lenovo.com/product/ThinkPad/ThinkPad_P1_Gen_4
3. LaptopMedia, *LG LP160UQ1-SPB1* panel page (740 nits **in P16 Gen 1**,
   No PWM; sibling-chassis caveat in §1):
   https://laptopmedia.com/screen/lg-lp160uq1-spb1/
4. LaptopMedia, *Lenovo ThinkPad P16 Gen 1 review* ("No PWM
   (LG LP160UQ1-SPB1 (LEN41B1))", "doesn't use PWM for brightness
   adjustment"):
   https://laptopmedia.com/review/lenovo-thinkpad-p16-gen-1-review-we-need-some-answers/
5. ENLCD panel listing, *LG Display LP160UQ1-SPB1 16″ 3840×2400* (600
   cd/m² typ., IPS normally-black transmissive, active area
   343.99×214.99 mm, host list incl. ThinkPad P1 G4/Gen 4i):
   https://enlcd.com/products/26276
   (Panelook's LP160UQ1-SPB1 overview was blocked by a bot-check on fetch
   and is not relied on: https://www.panelook.com/LP160UQ1-SPB1_LG_Display_16.0_LCM_overview_51995.html)

In-tree documents read: `research/app-design-v2-ux-pipeline.md` §3, §3.5,
§7.1–7.4, §11, §12; `research/w6-capture-x-t30-backlight.md` §2.1–2.6
(test definitions T1–T4 in §2.6), §3.3–3.5 template/ruler procedure.
