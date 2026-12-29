# Plan: capture-setup program (one-command laptop prep for photos)

GH issue: https://github.com/ffangelini/particle-size-distribution-app/issues/6 (source of truth)

## User request (2026-12-29)
A very small program that sets the laptop parameters before sprinkling coffee:
opens the calibration screen (our template), sets brightness and everything
right, so he does not manually check everything every session. Extended by
user: "you can just set it up for me" — build it now, before first photos.

## Deliverable (worker W14)
`research/first-image-kit/setup-capture.sh` (bash; interim until Blood
`psd template` in M1 replaces it — same CLI shape):
- Modes: `calib` (default), `blank`, `check` (report only), `restore`.
- `check`: prints brightness now/max (sysfs intel_backlight), Hyprland
  scale + monitor res (`hyprctl monitors -j` if available), whether
  night-light tools are running (hyprsunset/gammastep/wlsunset — warn only),
  template file presence + dims (python PIL or `file`), verdict lines.
- `calib|blank` run: save current brightness → set 600/600 (sysfs write if
  permitted, else `brightnessctl set 100%`, else clear error) → read back
  verify → launch template PNG fullscreen detached (eog if present else
  xdg-open; record PID) → inhibit idle/sleep while running
  (`systemd-inhibit --what=idle:sleep` bg, if available) → print ruler
  reminder (50 mm bar; ~16.7 mm = scale trap) → hold until Ctrl-C /
  `--minutes N` timeout → trap EXIT: kill viewer+inhibit, restore saved
  brightness, print restored values.
- `--dry-run`: print every command/value it WOULD change, change nothing,
  exit 0. `--no-restore` off by default (restore always unless `--keep`).
- Never touches Hyprland scale/resolution (warns if scale != 1 with the
  ruler instruction; changing scale is user's explicit manual choice).
- Safety: refuse if template missing; refuse brightness write if sysfs
  not writable (print exact permission remedy, no sudo silently).

Also update `research/first-image-kit/README-shot-script.md` §0 to use the
program (one command replaces manual steps), keep manual fallback noted.

## Validation
Worker tests: `bash -n`, `--dry-run` (exit 0, no brightness change:
before/after cat sysfs equal), `check` (exit 0, sane output), help text.
Real fullscreen launch NOT required in test (would pop the user's screen);
flag GUI path as user-first-run-verified. Coordinator re-runs dry-run+check
personally, verifies brightness untouched by tests, merges, closes issue.
