# Debugging the turret

Every entry below happened while this turret, its tests and its tutorial were built for Lanternfall (1–8 December
2026). Each gives the symptom, the output that showed it, the cause and the fix. The tryout of 8 December reported no
stuck point, so no entry comes from it. Unless an entry says otherwise, the mistake was the agent's (Claude Code),
caught by a check or by reading the output.

## In the technique

### A turret should fire across the ±180° seam, and the test passed with the seam check removed

**Symptom.** A mutation that stopped wrapping the aim error, `absf(target_angle - angle)` instead of
`absf(angle_difference(angle, target_angle))`, did not make any test fail.

**What showed it** (`scripts/mutation-a9.py`, first run):

```text
aim-error-not-wrapped: NOT CAUGHT [(0, [], False)]
```

**Cause.** The only seam case put the barrel at 179° and the target at −179°. `rotate_toward()` turns the short way
and reaches the target within the same tick, so the aim error is 0 either way and the unwrapped subtraction was never
reached.

**Fix.** A second case: the barrel at 175° and the target at −179°, 6° apart across the seam. The turret must fire on
the first tick, before the barrel crosses the seam. With the unwrapped subtraction the error reads 354°, the shot comes
a tick late, and the check fails (`R5-within-6-degrees-across-the-seam-fires-before-the-barrel-crosses`). Lesson:
compare angles with `angle_difference()`, and test a case where the difference really wraps.

### "Reading a freed target" cannot happen in Godot 4.7, but a dead one can

**Symptom.** Removing `is_instance_valid(target)` from the lost-target test changed nothing; no test failed.

**What showed it** (`evidence/assignment-9/headless-facts/probe_freed.log`):

```text
freed: held == null -> true, held != null -> false, is_instance_valid -> false
queued, same frame: later != null -> true, is_instance_valid -> true
queued, next frame: later != null -> false, is_instance_valid -> false
```

**Cause.** In Godot 4.7 a reference to a freed object compares equal to `null`, so `target != null` already drops a
freed target. An enemy killed this frame is still in memory until the frame ends (`queue_free()`), so it can still be
held.

**Fix.** Keep the `target.dead` test: it is the one that matters. A mutation that keeps a dead target until it is
freed is caught (`R6-idle-when-the-target-dies-and-none-is-left`).

## In the checks

### A check that failed for the wrong reason

**Symptom.** With the turret's hit gap removed, the rule suite failed, but on a script error instead of an assertion.

**What showed it:**

```text
no-turret-hit-gap: caught [(1, [], True)]
```

(`[]` lists the failed assertions; `True` means a `SCRIPT ERROR`.)

**Cause.** Without the gap the turret died within a few ticks, and the test read `turret_at(49)["hp"]` from a tick
that had no turret row. Indexing an empty dictionary is a script error.

**Fix.** Lookups with `.get("hp")`, so a missing row fails the assertion that expected it. A check has to fail on an
assertion; a script error says only that the check broke.

### The check took the wrong card

**Symptom.** The damage-card check expected one shot of 2.4 after card A (Reinforced Ammo), and saw none.

**What showed it:**

```text
FAIL P3-damage-cards-read-by-the-turret-at-60fps {"shot_amounts":[2.0,3.0,3.0,3.0]}
```

**Cause.** While waiting for card A to be offered, the helper took the first card of each other offer. One of those
was card B, so A arrived on top of B and the next shot was already 3.0.

**Fix.** The helper takes a list of cards to avoid while it waits (`take_card("turret_dmg_a", 40, ["turret_dmg_b"])`).
The game was right; the test's setup was not.

### "Cannot infer the type"

**Symptom.** A new test did not run at all.

**What showed it:**

```text
SCRIPT ERROR: Parse Error: Cannot infer the type of "pressed_before" variable because the value doesn't have a set type.
```

**Cause.** `var pressed_before := game.tick_count`: `game` is untyped, so GDScript cannot infer a type for `:=`.

**Fix.** Give the type: `var pressed_before: int = game.tick_count`.

### A helper that called itself

**Symptom.** Every case of the Engineer suite failed, the first ones with a stack overflow.

**What showed it:**

```text
SCRIPT ERROR: Stack overflow. Check for infinite recursion in your script.
```

**Cause.** A search-and-replace that turned every `send_key(KEY_ENTER)` into `enter_run()` also rewrote the one inside
`enter_run()` itself.

**Fix.** That one line restored to `send_key(KEY_ENTER)`. Read a bulk replacement before running it.

### A white square instead of the Engineer on the menu

**Symptom.** On the post office screen, the Engineer's preview was a white square. It stayed after switching couriers
back and forth; in the game and on the level-up screen the Engineer's art was normal. Bao found it in a play check.

**What showed it.** A windowed capture of the menu (`godot/tests/capture_menu_couriers.gd`): the 96 px preview box was
100% white pixels with the Engineer selected (`evidence/assignment-9/menu-white-square/before/menu-engineer.png`).

**Cause.** `hud.gd` drew the preview with `Art.texture(...)` called inside `_draw_view()`. Nothing kept the loaded
texture, so it was freed before the frame was rendered, and the draw used a texture that no longer existed. The
courier's sheet never showed the problem because the HUD always held it in `portrait`; in play, `player.sheet` holds
the Engineer's.

**Fix.** The HUD loads the Engineer's sheet once in `setup()` and holds it in `engineer_portrait`. The check
`hud-holds-the-engineer-preview-it-draws` fails if any HUD drawing function loads a texture. Lesson: in `_draw()`,
draw only textures that something holds.

## In the tools

### Restoring the evidence files overwrote a result

**Symptom.** After a full run, the mutation results on disk were the previous commit's.

**What showed it.** The list of changed evidence files printed before the restore included
`evidence/assignment-9/mutations/mutations.json`, with the previous step's counts on the old side of its diff.

**Cause.** The suites rewrite the tracked `evidence/*.json` files with new time stamps, and restoring them with
`git checkout` also restored the newly rewritten mutation results to the old commit's. An earlier attempt failed
differently: `git checkout -- evidence/*.json` matched new, untracked files and stopped with
`error: pathspec 'evidence/turret_debug.json' did not match any file(s) known to git`, restoring nothing.

**Fix.** The new results were copied back from the run's own folder. The restore now lists tracked files with
`git ls-files` and leaves out this assignment's own evidence.

### The art pipeline's Python was gone

**Symptom.** The image generation stopped at once.

**What showed it:**

```text
(eval):1: no such file or directory: …/gen/.venv-art/bin/python
generate exit 127
```

**Cause.** The Assignment 2 environment pointed at a uv-managed CPython 3.12 that was no longer installed.

**Fix.** With Bao's permission, `uv python install 3.12` (CPython 3.12.14). The environment then ran unchanged.

### The Engineer came out half again as tall as the courier

**Symptom.** Side by side with the Lamp-Head's sheet, the Engineer filled its 32 px cell.

**What showed it:**

```text
pc_sheet idle:19x11 …   engineer_sheet idle:30x13 …
```

(height × width in pixels of each pose's visible pixels)

**Cause.** Each frame was scaled to fill the cell, and the Engineer's figure has no lamp head to measure, unlike
the courier's.

**Fix.** One scale for every frame, chosen so the idle figure is 20 px tall (`scale_reference_px` in
`gen/mappings/ART-PC-02.json`).

### One cost measurement over the budget

**Symptom.** In the first cost run, one process measured 138.8 µs per turret per tick, over the 100 µs budget, while
the other two measured 32 µs.

**What showed it** (`evidence/assignment-9/cost/SUMMARY.txt`):

```text
per turret per tick, turrets-engaged: pooled 34.3 us; per run 138.8, 32.0, 31.7 us; budget 100 us -> OVER
```

**Cause.** Not found. Every condition's first process in that run was noisy.

**Fix.** None to the code. The whole measurement was run again unchanged, and every process was within the budget
(`evidence/assignment-9/cost-run2/`). Both runs are kept.

### The combined check called a finished starter WRONG

**Symptom.** After finishing every exercise in a fresh clone, `./scripts/run-teach-a9.sh` reported all four starter
checks as WRONG, although each had passed. Bao found it in a walkthrough of the tutorial from a fresh clone (8 December).

**What showed it** (the same run on a copy of that clone):

```text
GODOT_PROJECT=teach/starter ./scripts/run-test.sh check_deploy.gd 60 -> exit 0 (want 1), script errors 0 | check_deploy: 8 checks, 0 failures | WRONG
```

**Cause.** The script checks the release package: it expects every check to fail on the unfinished starter (`want 1`).
A finished starter passes, so the script calls it wrong. The script was right about what it checks; the tutorial did
not say what that was.

**Fix.** None to the script. The tutorial, after the command, and the README now say that it checks the unmodified
package, and that after the exercises each exercise's own check command is the one to use.
