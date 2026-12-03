#!/usr/bin/env python3
"""Assignment 9 mutation check for the turret suites. For each mutation: a copy of the working tree's godot/ and
scripts/ in a temporary folder, one text edit, an import from an empty cache, then the named suites through
scripts/run-test.sh. A mutation is caught when a named suite exits 1 (a failed assertion, or a SCRIPT ERROR the
wrapper fails the run on; the log says which).
Usage: python3 -I scripts/mutation-a9.py <out.json>
The working tree you run it from is never edited.
"""
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

GODOT = "/Applications/Godot.app/Contents/MacOS/Godot"
BRAIN = "godot/features/turrets/turret_brain.gd"
TURRET = "godot/features/turrets/turret.gd"
TUNING = "godot/features/tuning.gd"
SESSION = "godot/game/session.gd"
RULES = "test_turret_rules.gd 60"
TIMING = "test_turret_timing.gd 60"
DEBUG = "test_turret_debug.gd 60"
DEPLOY = "test_turret_deploy.gd 60"
DEPLOYER = "godot/features/turrets/turret_deployer.gd"
PROG = "godot/features/progression/progression.gd"
ENGINEER = "test_engineer.gd 60"
SYNC = "test_teach_sync.gd 60"
STARTER_BRAIN = "teach/starter/features/turrets/turret_brain.gd"

# (id, the failure it stands for, file, old text, new text, suites)
MUTATIONS = [
    ("acquire-excludes-the-6-tile-boundary", "R1; Bao's prediction 2 (< 6)", BRAIN,
     "if d <= Tuning.TURRET_ACQUIRE_TILES and d < best_d:", "if d < Tuning.TURRET_ACQUIRE_TILES and d < best_d:", [RULES]),
    ("no-hysteresis-release-at-6-tiles", "R2, F1", BRAIN,
     "return distance > Tuning.TURRET_RELEASE_TILES", "return distance > Tuning.TURRET_ACQUIRE_TILES", [RULES]),
    ("release-on-the-8-tile-boundary", "R2 boundary", BRAIN,
     "return distance > Tuning.TURRET_RELEASE_TILES", "return distance >= Tuning.TURRET_RELEASE_TILES", [RULES]),
    ("tie-goes-to-the-last-spawned", "R3 tie", BRAIN,
     "if d <= Tuning.TURRET_ACQUIRE_TILES and d < best_d:", "if d <= Tuning.TURRET_ACQUIRE_TILES and d <= best_d:", [RULES]),
    # Expected to survive: in Godot 4.7 a freed reference compares equal to null (headless-facts/probe_freed.log),
    # so `target != null` already drops a freed target and is_instance_valid() adds nothing. Kept to show it.
    ("freed-target-read", "R6, F2 (equivalent in 4.7)", BRAIN,
     "if target != null and (not is_instance_valid(target) or target.dead):", "if target != null and target.dead:", [RULES]),
    ("dead-target-kept-until-freed", "R6, F2: a target killed this frame is still in memory", BRAIN,
     "if target != null and (not is_instance_valid(target) or target.dead):", "if target != null and not is_instance_valid(target):", [RULES]),
    ("losing-a-target-skips-the-cooldown", "R6, Revision 2", BRAIN,
     "\tif target == null:\n\t\ttarget = select_target(enemies)\n\tif state == FIRE:",
     "\tif target == null:\n\t\ttarget = select_target(enemies)\n\t\tcooldown = 0\n\tif state == FIRE:", [TIMING]),
    ("aim-error-not-wrapped", "R4, F3", BRAIN,
     "return absf(angle_difference(angle, (target.position - position).angle()))",
     "return absf((target.position - position).angle() - angle)", [TIMING]),
    ("turn-5-degrees-per-tick", "R4", TUNING,
     "const TURRET_TURN_DEG := 4.0", "const TURRET_TURN_DEG := 5.0", [TIMING]),
    ("card-bonuses-multiplied", "R5; Bao's prediction 4 (3.12)", BRAIN,
     "\t\tbonus += Tuning.TURRET_CARD_B_BONUS",
     "\t\tbonus = (1.0 + bonus) * (1.0 + Tuning.TURRET_CARD_B_BONUS) - 1.0", [TIMING]),
    ("fire-cooldown-44-ticks", "R5, F4", TUNING,
     "const TURRET_FIRE_COOLDOWN_TICKS := 45", "const TURRET_FIRE_COOLDOWN_TICKS := 44", [TIMING]),
    ("turrets-decide-outside-playing", "R8, F6", SESSION,
     "func _physics_process(_d: float) -> void:\n\tif test_mode or state.current != GameState.PLAYING:",
     "func _physics_process(_d: float) -> void:\n\tif state.current != GameState.PLAYING and prog != null:\n\t\t_step_turrets()\n"
     "\tif test_mode or state.current != GameState.PLAYING:", [RULES]),
    ("enemies-walk-at-the-turret", "R10 path, boundary: enemy movement", SESSION,
     "\t\te.step(player.position)\n", "\t\te.step(turrets[0].position if not turrets.is_empty() else player.position)\n", [RULES]),
    ("no-turret-hit-gap", "R10 gap", TURRET,
     "\tiframes = Tuning.TURRET_IFRAME_TICKS\n", "\tiframes = 0\n", [RULES]),
    ("destroyed-turret-stays", "R10 removal, F7", SESSION,
     "\t\t\t\tturrets.erase(t)\n\t\t\t\tt.queue_free()\n", "\t\t\t\tpass\n", [RULES]),
    ("debug-view-left-on-across-runs", "D1", SESSION,
     "\tturret_debug.visible = false\n", "", [DEBUG]),
    # Build step 2: deploying.
    ("deploy-condition-with-or", "P2; Bao's prediction 1 (or)", DEPLOYER,
     "return alive and unlocked and cooldown == 0 and active < cap", "return alive and unlocked and (cooldown == 0 or active < cap)", [DEPLOY]),
    ("deploy-cooldown-ignored", "P2", DEPLOYER,
     "return alive and unlocked and cooldown == 0 and active < cap", "return alive and unlocked and active < cap", [DEPLOY]),
    ("cap-ignored", "R7", DEPLOYER,
     "return alive and unlocked and cooldown == 0 and active < cap", "return alive and unlocked and cooldown == 0", [DEPLOY]),
    ("refused-press-kept", "P2", DEPLOYER,
     "\trequested = false\n\tif not can_deploy(alive, unlocked, active, cap):\n\t\treturn false\n",
     "\tif not can_deploy(alive, unlocked, active, cap):\n\t\treturn false\n\trequested = false\n", [DEPLOY]),
    ("press-taken-outside-playing", "P2", SESSION,
     'elif event.is_action_pressed("place_turret") and state.current == GameState.PLAYING:', 'elif event.is_action_pressed("place_turret"):', [DEPLOY]),
    ("deploy-cooldown-runs-outside-playing", "P2, F6", SESSION,
     "func _physics_process(_d: float) -> void:\n\tif test_mode or state.current != GameState.PLAYING:",
     "func _physics_process(_d: float) -> void:\n\tif state.current != GameState.PLAYING and deployer.cooldown > 0:\n\t\tdeployer.cooldown -= 1\n"
     "\tif test_mode or state.current != GameState.PLAYING:", [DEPLOY]),
    ("kit-offered-after-it-is-taken", "P1", PROG,
     '\tif not turret_unlocked:\n\t\tout.append("turret_kit")\n\telse:\n', '\tout.append("turret_kit")\n\tif turret_unlocked:\n', [DEPLOY]),
    ("turret-cards-before-unlock", "P3", PROG,
     '\tif not turret_unlocked:\n\t\tout.append("turret_kit")\n\telse:\n', '\tif not turret_unlocked:\n\t\tout.append("turret_kit")\n\tif true:\n', [DEPLOY]),
    ("mount-offered-a-third-time", "R7, P3", PROG,
     "if turret_mounts < Tuning.TURRET_MOUNT_MAX:", "if turret_mounts <= Tuning.TURRET_MOUNT_MAX:", [DEPLOY]),
    ("damage-card-offered-again", "P3", PROG,
     '\t\tif not turret_damage_a:\n\t\t\tout.append("turret_dmg_a")\n', '\t\tout.append("turret_dmg_a")\n', [DEPLOY]),
    ("destroyed-turret-still-counts", "F7", SESSION,
     "\t\t\t\tturrets.erase(t)\n\t\t\t\tt.queue_free()\n", "\t\t\t\tt.visible = false\n", [DEPLOY]),
    # Build step 3: the post office's courier choice and the Engineer.
    ("engineer-is-the-default", "E1", SESSION,
     'var courier_kind := "courier"', 'var courier_kind := "engineer"', [ENGINEER]),
    ("menu-ignores-left-and-right", "E1", SESSION,
     '\t\tchoose_courier(-1 if event.is_action_pressed("move_left") else 1)\n', "\t\tpass\n", [ENGINEER]),
    ("restart-goes-back-to-the-courier", "E1", SESSION,
     'elif event.is_action_pressed("restart") and state.current != GameState.MENU:\n\t\tstart_run()',
     'elif event.is_action_pressed("restart") and state.current != GameState.MENU:\n\t\tcourier_kind = "courier"\n\t\tstart_run()', [ENGINEER]),
    ("engineer-10-hp", "E3", TUNING,
     '"engineer": {"name": "Engineer", "hp": 14,', '"engineer": {"name": "Engineer", "hp": 10,', [ENGINEER]),
    ("engineer-at-courier-speed", "E3", TUNING,
     '"hp": 14, "speed": 72.0,', '"hp": 14, "speed": 90.0,', [ENGINEER]),
    ("engineer-locked-at-the-start", "E2", SESSION,
     "\t\tprog.turret_unlocked = true\n", "", [ENGINEER]),
    ("engineer-offered-the-dash", "E2, Revision 1", SESSION,
     "\t\tprog.dash_offered = false\n", "", [ENGINEER]),
    ("speed-card-from-the-couriers-speed", "E3", SESSION,
     "player.speed = player.base_speed + int(", "player.speed = Tuning.PLAYER_SPEED + int(", [ENGINEER]),
    # Step 3 of the assignment: the teaching projects.
    ("starter-carries-solution-code", "no solution code in the starter", STARTER_BRAIN,
     "func select_target(enemies: Array):\n\treturn null\n",
     "func select_target(enemies: Array):\n\tfor e in enemies:\n\t\tif not e.dead and tile_distance(position, e.position) <= Tuning.TURRET_ACQUIRE_TILES:\n\t\t\treturn e\n\treturn null\n", [SYNC]),
    ("starter-given-code-changed", "the starter's given parts are the solution's", STARTER_BRAIN,
     "\treturn absf(angle_difference(angle, (target.position - position).angle()))", "\treturn absf((target.position - position).angle() - angle)", [SYNC]),
    ("game-brain-changed-without-teach", "teach/solution is the game's technique", BRAIN,
     "deg_to_rad(Tuning.TURRET_FIRE_ERROR_DEG) + 1e-6", "deg_to_rad(Tuning.TURRET_FIRE_ERROR_DEG) + 1e-5", [SYNC]),
    ("check-differs-between-projects", "the same check in both projects", "teach/starter/tests/check_target.gd",
     "An enemy 6.1 tiles away was chosen; the range is 6 tiles.", "An enemy beyond 6 tiles was chosen.", [SYNC]),
]


def run(cmd, cwd, timeout=600):
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout)


def main() -> int:
    out = Path(sys.argv[1]).resolve()
    repo = Path(__file__).resolve().parent.parent
    results = []
    for mid, stands_for, rel, old, new, suites in MUTATIONS:
        with tempfile.TemporaryDirectory(prefix="mut-a9-") as tmp:
            work = Path(tmp)
            shutil.copytree(repo / "godot", work / "godot", ignore=shutil.ignore_patterns(".godot"))
            shutil.copytree(repo / "scripts", work / "scripts")
            shutil.copytree(repo / "teach", work / "teach", ignore=shutil.ignore_patterns(".godot"))
            path = work / rel
            text = path.read_text(encoding="utf-8")
            if text.count(old) != 1:
                results.append({"id": mid, "error": f"old text found {text.count(old)} times in {rel}"})
                continue
            path.write_text(text.replace(old, new), encoding="utf-8")
            imp = run([GODOT, "--headless", "--path", "godot", "--import", "--quit"], work)
            runs = []
            for suite in suites:
                file, mode = suite.split()
                r = run(["./scripts/run-test.sh", file, mode], work)
                log = (work / "logs" / f"godot_{Path(file).stem}_{mode}fps.log").read_text(encoding="utf-8", errors="replace")
                failed = [line.split(" ")[1] for line in log.splitlines() if line.startswith("FAIL ")]
                runs.append({"suite": suite, "exit": r.returncode, "failed_checks": failed,
                             "script_error": bool(re.search(r"SCRIPT ERROR", log)),
                             "count_line": next((l for l in log.splitlines() if re.match(r"^[a-z_0-9-]+: \d+ checks", l)), "")})
            caught = any(x["exit"] == 1 for x in runs)
            results.append({"id": mid, "stands_for": stands_for, "file": rel, "import_exit": imp.returncode, "runs": runs, "caught": caught})
            print(f"{mid}: {'caught' if caught else 'NOT CAUGHT'} {[(x['exit'], x['failed_checks'], x['script_error']) for x in runs]}", flush=True)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({"mutations": results, "caught": sum(1 for r in results if r.get("caught")), "total": len(results)}, indent=2))
    return 0 if all(r.get("caught") or "equivalent" in r.get("stands_for", "") for r in results) else 1


if __name__ == "__main__":
    sys.exit(main())
