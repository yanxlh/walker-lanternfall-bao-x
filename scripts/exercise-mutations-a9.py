#!/usr/bin/env python3
"""Assignment 9: typical wrong answers against the exercise checks. Each one is written into a copy of
teach/solution (one learner function changed, as a learner might write it), the copy is imported from an empty cache,
and the exercise's check runs through scripts/run-test.sh with GODOT_PROJECT pointing at the copy. A wrong answer is
caught when the check exits 1 on assertions (no SCRIPT ERROR) and the expected assertion fails with the expected hint.
These are wrong answers made up to test the checks; they are not observations of a learner.
Usage: python3 -I scripts/exercise-mutations-a9.py <out.json>
"""
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

GODOT = "/Applications/Godot.app/Contents/MacOS/Godot"
BRAIN = "features/turrets/turret_brain.gd"
DEPLOYER = "features/turrets/turret_deployer.gd"

NEAREST_THEN_ALIVE = """	var best = null
	var best_d := INF
	for e in enemies:
		var d := tile_distance(position, e.position)
		if d <= Tuning.TURRET_ACQUIRE_TILES and d < best_d:
			best = e
			best_d = d
	if best != null and best.dead:
		return null
	return best
"""
SOLUTION_SELECT = """	var best = null
	var best_d := INF
	for e in enemies:
		if e.dead:
			continue
		var d := tile_distance(position, e.position)
		if d <= Tuning.TURRET_ACQUIRE_TILES and d < best_d:
			best = e
			best_d = d
	return best
"""

# (id, what it stands for, file, [(old, new)], check, assertion that must fail, text its hint must contain)
WRONG = [
    ("x1-condition-with-or", "Bao's prediction 1", DEPLOYER,
     [("return alive and unlocked and cooldown == 0 and active < cap", "return alive or cooldown == 0 or active < cap")],
     "check_deploy.gd", "deploy-alive-cooldown-over-turret-active", "misses the existing turret"),
    ("x1-existing-turret-forgotten", "the X1 failure message", DEPLOYER,
     [("return alive and unlocked and cooldown == 0 and active < cap", "return alive and unlocked and cooldown == 0")],
     "check_deploy.gd", "deploy-alive-cooldown-over-turret-active", "misses the existing turret"),
    ("x2-boundary-left-out", "Bao's prediction 2 (< 6)", BRAIN,
     [("if d <= Tuning.TURRET_ACQUIRE_TILES and d < best_d:", "if d < Tuning.TURRET_ACQUIRE_TILES and d < best_d:")],
     "check_target.gd", "target-exactly-6-tiles-can-be-chosen", "boundary comparison and the distance unit"),
    ("x2-pixels-for-tiles", "the X2 failure message (distance unit)", BRAIN,
     [("\t\tvar d := tile_distance(position, e.position)\n\t\tif d <= Tuning.TURRET_ACQUIRE_TILES and d < best_d:",
       "\t\tvar d := position.distance_to(e.position)\n\t\tif d <= Tuning.TURRET_ACQUIRE_TILES and d < best_d:")],
     "check_target.gd", "target-exactly-6-tiles-can-be-chosen", "distance unit"),
    ("x2-nearest-first-then-alive", "Bao's prediction 3", BRAIN,
     [(SOLUTION_SELECT, NEAREST_THEN_ALIVE)],
     "check_target.gd", "target-dead-enemy-cannot-be-chosen", "did not choose the living one"),
    ("x3-bonuses-multiplied", "Bao's prediction 4 (3.12)", BRAIN,
     [("\t\tbonus += Tuning.TURRET_CARD_B_BONUS", "\t\tbonus = (1.0 + bonus) * (1.0 + Tuning.TURRET_CARD_B_BONUS) - 1.0")],
     "check_damage.gd", "damage-both-cards", "how the bonuses combine"),
    ("x3-base-damage-changed", "the X3 failure message (base damage)", BRAIN,
     [("return Tuning.TURRET_BASE_DAMAGE * (1.0 + bonus)", "return 10.0 * (1.0 + bonus)")],
     "check_damage.gd", "damage-both-cards", "whether the base damage was changed"),
    ("x3-bonus-kept-between-shots", "the X3 check: repeated shots", BRAIN,
     [("\tvar bonus := 0.0\n\tif has_card_a:", "\tif has_card_a:"),
      ("func calculate_damage(has_card_a: bool, has_card_b: bool) -> float:", "var bonus := 0.0\nfunc calculate_damage(has_card_a: bool, has_card_b: bool) -> float:")],
     "check_damage.gd", "damage-repeated-shots-do-not-accumulate", "6 in all"),
    ("x5-same-threshold-as-acquiring", "the X5 failure message (giving up too early)", BRAIN,
     [("return distance > Tuning.TURRET_RELEASE_TILES", "return distance > Tuning.TURRET_ACQUIRE_TILES")],
     "check_release.gd", "release-keeps-tracking-at-7-tiles", "different thresholds"),
    ("x5-boundary-included-in-release", "the X5 failure message (the boundary)", BRAIN,
     [("return distance > Tuning.TURRET_RELEASE_TILES", "return distance >= Tuning.TURRET_RELEASE_TILES")],
     "check_release.gd", "release-keeps-tracking-at-exactly-8-tiles", "includes the boundary"),
]


def main() -> int:
    out = Path(sys.argv[1]).resolve()
    repo = Path(__file__).resolve().parent.parent
    results = []
    for wid, stands_for, rel, edits, check, must_fail, hint_text in WRONG:
        with tempfile.TemporaryDirectory(prefix="wrong-a9-") as tmp:
            proj = Path(tmp) / "wrong"
            shutil.copytree(repo / "teach" / "solution", proj, ignore=shutil.ignore_patterns(".godot"))
            path = proj / rel
            text = path.read_text(encoding="utf-8")
            bad = [old for old, _ in edits if text.count(old) != 1]
            if bad:
                results.append({"id": wid, "error": f"old text not found once in {rel}: {bad[0][:60]}"})
                continue
            for old, new in edits:
                text = text.replace(old, new)
            path.write_text(text, encoding="utf-8")
            imp = subprocess.run([GODOT, "--headless", "--path", str(proj), "--import", "--quit"], capture_output=True, text=True)
            r = subprocess.run(["./scripts/run-test.sh", check, "60"], cwd=repo, capture_output=True, text=True,
                               env={"GODOT_PROJECT": str(proj), "PATH": "/usr/bin:/bin:/usr/sbin:/sbin:/opt/homebrew/bin"})
            log = r.stdout
            lines = log.splitlines()
            fails = [l.split(" ")[1] for l in lines if l.startswith("FAIL ")]
            hints = {}
            for i, l in enumerate(lines):
                if l.startswith("FAIL ") and i + 1 < len(lines) and lines[i + 1].strip().startswith("hint:"):
                    hints[l.split(" ")[1]] = lines[i + 1].strip()[len("hint: "):]
            script_error = bool(re.search(r"SCRIPT ERROR", log))
            caught = r.returncode == 1 and not script_error and must_fail in fails and hint_text in hints.get(must_fail, "")
            results.append({"id": wid, "stands_for": stands_for, "file": rel, "check": check, "import_exit": imp.returncode, "exit": r.returncode,
                            "script_error": script_error, "failed": fails, "hint_on_expected": hints.get(must_fail), "caught_with_the_expected_hint": caught})
            print(f"{wid}: {'caught' if caught else 'NOT CAUGHT'} exit {r.returncode} failed {fails}", flush=True)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({"wrong_answers": results, "caught": sum(1 for r in results if r.get("caught_with_the_expected_hint")), "total": len(results)}, indent=2))
    return 0 if all(r.get("caught_with_the_expected_hint") for r in results) else 1


if __name__ == "__main__":
    sys.exit(main())
