#!/usr/bin/env bash
# scripts/run-teach-a9.sh [out-dir]: every exercise check against teach/solution (must exit 0) and teach/starter (must
# exit 1 on assertions, with no SCRIPT ERROR), through scripts/run-test.sh at 60 fps (Assignment 9). Imports each
# project first if it has no cache. Writes <out-dir>/RUN.txt (one line per run) and copies each log.
cd "$(dirname "$0")/.." || exit 1
out="${1:-evidence/assignment-9/teach/run}"; mkdir -p "$out"
godot_bin="${GODOT_BIN:-godot}"
command -v "$godot_bin" >/dev/null 2>&1 || godot_bin=/Applications/Godot.app/Contents/MacOS/Godot
: > "$out/RUN.txt"; bad=0
for p in solution starter; do
  [ -d "teach/$p/.godot/imported" ] || [ -d "teach/$p/.godot" ] || "$godot_bin" --headless --path "teach/$p" --import --quit > /dev/null 2>&1
  for c in check_deploy check_target check_damage check_release; do
    GODOT_PROJECT="teach/$p" ./scripts/run-test.sh "$c.gd" 60 > /dev/null 2>&1; st=$?
    log="logs/${p}_${c}_60fps.log"; cp "$log" "$out/"
    se=$(grep -c "SCRIPT ERROR" "$log")
    summary=$(grep -E "^check_[a-z]+: [0-9]+ checks, [0-9]+ failures" "$log" | tail -1)
    want=$([ "$p" = solution ] && echo 0 || echo 1)
    verdict=$([ "$st" = "$want" ] && [ "$se" = 0 ] && echo ok || echo WRONG)
    [ "$verdict" = ok ] || bad=1
    echo "GODOT_PROJECT=teach/$p ./scripts/run-test.sh $c.gd 60 -> exit $st (want $want), script errors $se | $summary | $verdict" | tee -a "$out/RUN.txt"
  done
done
exit "$bad"
