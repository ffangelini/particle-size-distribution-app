#!/usr/bin/env bash
# Interim capture-setup program — replaced by Blood `psd template` (M1), issue #6.
# Sets brightness 600/600, opens the calibration/blank template fullscreen,
# inhibits idle/sleep, and restores brightness on exit. Never changes Hyprland
# scale or resolution. Dry-run is the tested path; first GUI run is user's.
set -u

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
BACKLIGHT_DIR="/sys/class/backlight/intel_backlight"
BRIGHTNESS_FILE="$BACKLIGHT_DIR/brightness"
MAX_FILE="$BACKLIGHT_DIR/max_brightness"
TARGET=600
STATE_DIR="${XDG_RUNTIME_DIR:-/tmp}"
CALIB_PNG="$SCRIPT_DIR/template_calib_3840x2400.png"
BLANK_PNG="$SCRIPT_DIR/template_blank_3840x2400.png"
PNG=""

MODE="calib"
DRY_RUN=0
MINUTES=""
KEEP=0

usage() {
  cat <<EOF
Usage: $(basename "$0") [calib|blank|check|restore] [options]

Modes:
  calib      (default) set brightness 600/600, open calib template fullscreen
  blank      set brightness 600/600, open blank template fullscreen
  check      report-only: brightness, Hyprland scale/res, night-light, template
  restore    kill leftover viewer/inhibit from state files and restore brightness

Options:
  --dry-run     print the numbered action plan, change nothing, exit 0
  --minutes N   hold for N minutes then restore (default: until Ctrl-C / viewer closes)
  --keep        do not restore saved brightness on exit
  -h, --help    show this help
EOF
}

while [ "$#" -gt 0 ]; do
  case "$1" in
    calib|blank|check|restore) MODE="$1" ;;
    --dry-run) DRY_RUN=1 ;;
    --minutes)
      if [ "$#" -lt 2 ] || ! case "$2" in ''|*[!0-9]*) false ;; *) true ;; esac; then
        echo "Error: --minutes needs a positive integer" >&2
        exit 2
      fi
      MINUTES="$2"
      if [ "$MINUTES" -eq 0 ]; then
        echo "Error: --minutes needs a positive integer" >&2
        exit 2
      fi
      shift
      ;;
    --keep) KEEP=1 ;;
    -h|--help) usage; exit 0 ;;
    *) echo "Error: unknown argument '$1'" >&2; usage >&2; exit 2 ;;
  esac
  shift
done

case "$MODE" in
  calib) PNG="$CALIB_PNG" ;;
  blank) PNG="$BLANK_PNG" ;;
esac

read_brightness() {
  if [ -r "$BRIGHTNESS_FILE" ]; then cat "$BRIGHTNESS_FILE"; else echo "?"; fi
}

read_max() {
  if [ -r "$MAX_FILE" ]; then cat "$MAX_FILE"; else echo "?"; fi
}

png_dims() {
  if command -v python3 >/dev/null 2>&1; then
    python3 -c '
import sys
try:
    from PIL import Image
    with Image.open(sys.argv[1]) as im:
        print("%sx%s" % im.size)
except Exception as e:
    print("dimensions unavailable (%s)" % e)
' "$1"
  elif command -v file >/dev/null 2>&1; then
    file "$1"
  else
    echo "dimensions unavailable (no python3/file)"
  fi
}

hypr_info() {
  if ! command -v hyprctl >/dev/null 2>&1; then
    echo "hyprctl: not available"
    return
  fi
  local info
  info="$(hyprctl monitors -j 2>/dev/null || true)"
  if command -v python3 >/dev/null 2>&1; then
    python3 -c '
import json, sys
try:
    ms = json.loads(sys.stdin.read())
    for m in ms:
        print("monitor %s: %sx%s scale=%s" % (m.get("name","?"), m.get("width","?"), m.get("height","?"), m.get("scale","?")))
except Exception as e:
    print("hyprctl JSON parse failed: %s" % e)
' <<< "$info"
  else
    echo "$info" | grep -E '"(name|width|height|scale)"' || echo "hyprctl: no monitor info parsed"
  fi
}

nightlight_warn() {
  local procs
  procs="$(pgrep -a -f 'hyprsunset|gammastep|wlsunset' 2>/dev/null | grep -v "pgrep -a -f" || true)"
  if [ -n "$procs" ]; then
    echo "WARNING: night-light process(es) running (warn only, not killed):"
    echo "$procs"
  else
    echo "Night-light processes: none detected"
  fi
}

scale_trap_reminder() {
  echo "RULER CHECK (scale trap): measure the 50 mm bar on the physical glass."
  echo "  ~50 mm = good; ~16.7 mm (= 50/3) = logical scale, STOP and fix viewer/scale."
  echo "  This script never changes Hyprland scale or resolution."
}

if [ "$MODE" = "check" ]; then
  PNG="$CALIB_PNG"
  echo "=== capture-setup check (report only) ==="
  echo "Brightness: $(read_brightness) / $(read_max) ($BACKLIGHT_DIR)"
  hypr_info
  nightlight_warn
  if [ -f "$PNG" ]; then
    echo "Template: $PNG exists ($(png_dims "$PNG"))"
  else
    echo "Template: $PNG MISSING"
    echo "ERROR: template missing. Generate it first with make_template.py."
    exit 1
  fi
  scale_trap_reminder
  echo "Verdict: report only; nothing changed."
  exit 0
fi

if [ "$MODE" = "restore" ]; then
  state_file="$STATE_DIR/psd-capture-setup.state"
  viewer_pidfile="$STATE_DIR/psd-capture-setup.viewer.pid"
  inhibit_pidfile="$STATE_DIR/psd-capture-setup.inhibit.pid"
  did_something=0

  for pidfile in "$viewer_pidfile" "$inhibit_pidfile"; do
    if [ -f "$pidfile" ]; then
      pid="$(cat "$pidfile" 2>/dev/null || true)"
      if [ -n "$pid" ] && kill -0 "$pid" 2>/dev/null; then
        kill "$pid" 2>/dev/null || true
        echo "Killed leftover PID $pid ($pidfile)"
        did_something=1
      fi
      rm -f "$pidfile"
    fi
  done

  if [ -f "$state_file" ]; then
    saved="$(cat "$state_file" 2>/dev/null || true)"
    if [ -n "$saved" ] && [ -w "$BRIGHTNESS_FILE" ]; then
      echo "$saved" > "$BRIGHTNESS_FILE" 2>/dev/null || echo "WARNING: could not restore brightness to $saved"
      echo "Restored brightness: $(read_brightness) / $(read_max) (saved $saved)"
      did_something=1
    elif [ -n "$saved" ]; then
      echo "WARNING: $BRIGHTNESS_FILE not writable; cannot restore brightness $saved (remedy: sudo chmod u+w $BRIGHTNESS_FILE or use brightnessctl)"
    fi
    rm -f "$state_file"
  fi

  if [ "$did_something" -eq 0 ]; then
    echo "Nothing to restore (no state files in $STATE_DIR). No-op."
  fi
  exit 0
fi

# calib | blank
if [ ! -f "$PNG" ]; then
  echo "ERROR: template missing: $PNG" >&2
  echo "Generate it first with make_template.py in $SCRIPT_DIR." >&2
  exit 1
fi

viewer_fullscreen=0
if command -v loupe >/dev/null 2>&1; then
  viewer_cmd=(loupe --fullscreen "$PNG")
  viewer_fullscreen=1
elif command -v eog >/dev/null 2>&1; then
  viewer_cmd=(eog --fullscreen "$PNG")
  viewer_fullscreen=1
elif command -v omaview >/dev/null 2>&1; then
  # omaview has no fullscreen flag (`omaview help open`); opens in a window.
  viewer_cmd=(omaview open "$PNG")
else
  viewer_cmd=(xdg-open "$PNG")
fi

if [ "$DRY_RUN" -eq 1 ]; then
  echo "=== DRY RUN ($MODE) — nothing will be changed ==="
  echo "1. Save current brightness: $(read_brightness) / $(read_max) to $STATE_DIR/psd-capture-setup.state"
  if [ -w "$BRIGHTNESS_FILE" ]; then
    echo "2. Write $TARGET to $BRIGHTNESS_FILE (sysfs writable)"
  elif command -v brightnessctl >/dev/null 2>&1; then
    echo "2. Run 'brightnessctl set 100%' (sysfs not writable, brightnessctl available)"
  else
    echo "2. ERROR: no writable brightness path (sysfs not writable, no brightnessctl)"
  fi
  echo "3. Read back $BRIGHTNESS_FILE and verify == $TARGET"
  printf '4. Launch detached:'; printf ' %q' "${viewer_cmd[@]}"; echo ' (record PID)'
  if [ "$viewer_fullscreen" -eq 0 ]; then
    echo "   Fullscreen not guaranteed: press F11 / fullscreen button in the viewer, then ruler-check the 50mm bar."
  fi
  if command -v systemd-inhibit >/dev/null 2>&1; then
    echo "5. Launch detached: systemd-inhibit --what=idle:sleep --mode=block ... (record PID)"
  else
    echo "5. Skip idle/sleep inhibit (systemd-inhibit missing)"
  fi
  if [ -n "$MINUTES" ]; then
    echo "6. Hold for $MINUTES minute(s), then restore"
  else
    echo "6. Hold until Ctrl-C or viewer exits"
  fi
  echo "7. On exit: kill viewer + inhibit PIDs, restore saved brightness $(read_brightness) (unless --keep), verify readback"
  scale_trap_reminder
  echo "Ruler reminder: 50 mm bar; ~16.7 mm = scale trap."
  echo "Ctrl-C or timeout restores."
  exit 0
fi

state_file="$STATE_DIR/psd-capture-setup.state"
viewer_pidfile="$STATE_DIR/psd-capture-setup.viewer.pid"
inhibit_pidfile="$STATE_DIR/psd-capture-setup.inhibit.pid"
viewer_pid=""
inhibit_pid=""
saved_brightness=""

cleanup() {
  if [ -n "$viewer_pid" ] && kill -0 "$viewer_pid" 2>/dev/null; then
    kill "$viewer_pid" 2>/dev/null || true
    echo "Stopped viewer PID $viewer_pid"
  fi
  if [ -n "$inhibit_pid" ] && kill -0 "$inhibit_pid" 2>/dev/null; then
    kill "$inhibit_pid" 2>/dev/null || true
    echo "Stopped inhibit PID $inhibit_pid"
  fi
  rm -f "$viewer_pidfile" "$inhibit_pidfile"

  if [ "$KEEP" -eq 0 ] && [ -n "$saved_brightness" ]; then
    if [ -w "$BRIGHTNESS_FILE" ]; then
      echo "$saved_brightness" > "$BRIGHTNESS_FILE" 2>/dev/null || echo "WARNING: restore write failed"
    elif command -v brightnessctl >/dev/null 2>&1; then
      brightnessctl set "$saved_brightness" >/dev/null 2>&1 || echo "WARNING: brightnessctl restore failed"
    else
      echo "WARNING: cannot restore brightness $saved_brightness (no writable path)"
    fi
    echo "Restored brightness: $(read_brightness) / $(read_max) (saved $saved_brightness)"
  else
    echo "Brightness left at: $(read_brightness) / $(read_max) (--keep or nothing saved)"
  fi
  rm -f "$state_file"
}
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM

saved_brightness="$(read_brightness)"
if [ "$saved_brightness" = "?" ]; then
  echo "ERROR: cannot read $BRIGHTNESS_FILE" >&2
  exit 1
fi
echo "$saved_brightness" > "$state_file"

if [ -w "$BRIGHTNESS_FILE" ]; then
  echo "$TARGET" > "$BRIGHTNESS_FILE" 2>/dev/null || {
    echo "ERROR: could not write $BRIGHTNESS_FILE" >&2
    exit 1
  }
elif command -v brightnessctl >/dev/null 2>&1; then
  brightnessctl set 100% >/dev/null 2>&1 || {
    echo "ERROR: brightnessctl set 100% failed" >&2
    echo "Remedy (no silent sudo): sudo chmod u+w $BRIGHTNESS_FILE, then re-run." >&2
    exit 1
  }
else
  echo "ERROR: no way to set brightness (not writable: $BRIGHTNESS_FILE; brightnessctl missing)" >&2
  echo "Remedy (no silent sudo): sudo chmod u+w $BRIGHTNESS_FILE, then re-run." >&2
  exit 1
fi

now="$(read_brightness)"
if [ "$now" != "$TARGET" ]; then
  echo "WARNING: brightness readback is $now, expected $TARGET" >&2
else
  echo "Brightness: $now / $(read_max)"
fi

"${viewer_cmd[@]}" >/dev/null 2>&1 &
viewer_pid="$!"
echo "$viewer_pid" > "$viewer_pidfile"
echo "Viewer launched (PID $viewer_pid): ${viewer_cmd[*]}"
if [ "$viewer_fullscreen" -eq 0 ]; then
  echo "Fullscreen not guaranteed: press F11 / fullscreen button in the viewer, then ruler-check the 50mm bar."
fi

if command -v systemd-inhibit >/dev/null 2>&1; then
  systemd-inhibit --what=idle:sleep --mode=block --why="PSD capture setup" sleep infinity >/dev/null 2>&1 &
  inhibit_pid="$!"
  if kill -0 "$inhibit_pid" 2>/dev/null; then
    echo "$inhibit_pid" > "$inhibit_pidfile"
    echo "Idle/sleep inhibited (PID $inhibit_pid)"
  else
    echo "WARNING: systemd-inhibit failed to start; continuing without it" >&2
    inhibit_pid=""
  fi
else
  echo "WARNING: systemd-inhibit not available; continuing without idle/sleep inhibit" >&2
fi

scale_trap_reminder
echo "Ruler reminder: 50 mm bar; ~16.7 mm = scale trap."
echo "Ctrl-C or timeout restores."

if [ -n "$MINUTES" ]; then
  ( sleep "$((MINUTES * 60))" ) &
  timer_pid="$!"
  wait "$timer_pid" 2>/dev/null || true
else
  wait "$viewer_pid" 2>/dev/null || true
fi
