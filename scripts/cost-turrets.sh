#!/usr/bin/env bash
# scripts/cost-turrets.sh [out-dir] [rev]: the turret cost measurement (Assignment 9, Assignment 6's method). Four
# conditions (godot/tests/cost_turrets.gd), each in three fresh processes, interleaved, headless at --fixed-fps 60;
# then scripts/cost_summary.py writes SUMMARY.txt and summary.json against the brief's budget.
cd "$(dirname "$0")/.." || exit 1
out="${1:-evidence/assignment-9/cost}"; rev="${2:-$(git rev-parse --short HEAD)}"
mkdir -p "$out"
godot_bin="${GODOT_BIN:-godot}"
command -v "$godot_bin" >/dev/null 2>&1 || godot_bin=/Applications/Godot.app/Contents/MacOS/Godot
for r in 1 2 3; do
  for c in empty enemies turrets-idle turrets-engaged; do
    "$godot_bin" --headless --path godot --fixed-fps 60 --script res://tests/cost_turrets.gd -- \
      --cond "$c" --out "$PWD/$out/$c-r$r.json" --rev "$rev" > "$out/$c-r$r.log" 2>&1 || { echo "failed: $c r$r" >&2; exit 1; }
    grep -E "^cost_turrets" "$out/$c-r$r.log"
  done
done
python3 -I scripts/cost_summary.py "$out" | tee "$out/SUMMARY.txt"
