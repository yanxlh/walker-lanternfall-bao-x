#!/bin/bash
# Assignment 9 film takes, recorded from the terminal. It never touches the repository's projects: it unpacks
# `git archive <rev> godot teach` into capture/copy/, sets each copy's window to 3840 x 2160 so Movie Maker writes 4K,
# adds the drivers, imports each project once, records each take in a window, then repeats the same script headless
# (dry run). Each take's stale frames (logged while the window could not draw) are dropped by tools/clean_take.py; the
# remaining rows are compared with the dry run, and tools/check_take_frames.py checks that the pictures moved when the
# log says the game moved. The window stays on top so it is rarely occluded; it takes no focus, so no real key
# reaches it.
cd "$(dirname "$0")" || exit 1
REV="$(cat ../FILM-SOURCE-REVISION.txt)"
REPO="$(git rev-parse --show-toplevel)"
G=/Applications/Godot.app/Contents/MacOS/Godot
OUT="$(pwd)"
rm -rf copy && mkdir -p copy
git -C "$REPO" archive "$REV" godot teach | tar -x -C copy || exit 1
for p in copy/godot copy/teach/starter copy/teach/solution; do
  sed -i '' 's/^window\/size\/window_width_override=1280$/window\/size\/window_width_override=3840/; s/^window\/size\/window_height_override=720$/window\/size\/window_height_override=2160/' "$p/project.godot"
  grep -q "window_width_override=3840" "$p/project.godot" || { echo "window override not set in $p" >&2; exit 1; }
  "$G" --headless --path "$p" --import > "$OUT/import-$(basename "$p").log" 2>&1 || exit 1
done
cp film_driver.gd film_main.tscn copy/godot/
cp teach_driver.gd teach_main.tscn copy/teach/starter/
cp teach_driver.gd teach_main.tscn copy/teach/solution/
take() {  # take <project dir> <scene> <name>
  "$G" --path "$1" "res://$2" --always-on-top --write-movie "$OUT/take-$3.avi" --fixed-fps 30 -- "$3" "$OUT/take-$3-log.jsonl" || exit 1
  "$G" --headless --path "$1" "res://$2" --fixed-fps 30 -- "$3" "$OUT/take-$3-dryrun.jsonl" > /dev/null 2>&1 || exit 1
}
take copy/godot film_main.tscn turrets
take copy/godot film_main.tscn engineer
take copy/teach/starter teach_main.tscn starter-release
take copy/teach/solution teach_main.tscn solution-release
ok=1
for name in turrets engineer starter-release solution-release; do
  python3 -I ../tools/clean_take.py "$name" || exit 1
done
python3 -I - <<'PY' || ok=0
import json, sys
same = True
for name in ["turrets", "engineer", "starter-release", "solution-release"]:
    a = [json.loads(l) for l in open(f"clean/take-{name}-log.jsonl")]
    b = [json.loads(l) for l in open(f"take-{name}-dryrun.jsonl")]
    print("%-17s rows: take %d (stale dropped), dry run %d, identical: %s" % (name, len(a), len(b), a == b))
    same = same and a == b
sys.exit(0 if same else 1)
PY
for name in turrets engineer starter-release solution-release; do
  v="clean/take-$name.mov"; [ -f "$v" ] || v="take-$name.avi"
  python3 -I ../tools/check_take_frames.py "$v" "clean/take-$name-log.jsonl" || ok=0
done
shasum -a 256 take-*.avi take-*-log.jsonl clean/* > takes.sha256
[ $ok = 1 ] || { echo "FAILED"; exit 1; }
echo "Done"
