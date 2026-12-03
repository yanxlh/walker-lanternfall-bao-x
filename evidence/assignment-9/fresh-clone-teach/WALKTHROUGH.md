# Fresh-clone walkthrough of teach/TUTORIAL.md: the commands (agent), 2 December 2026

What was done: `git clone --no-local --branch assignment-9` of the local repository into an empty folder, at
`31a04da` (no Godot cache). Every command in `teach/TUTORIAL.md` was run in the order it appears, exactly as written,
from the clone's root. Then the four functions were written from the tutorial's own steps, without looking at the
solution, and each check was run again. Then the extension challenge (section 11) was done. The editor steps (open
`teach/starter/project.godot`, F5, the keys in each scene) were not done here: they need a person at the screen.

## The commands, as written

| # | Command | Exit | Result | Log |
|---|---|---|---|---|
| 1 | `…/Godot --headless --path teach/starter --import --quit` | 0 | imported from an empty cache | `1.log` |
| 2 | `…/Godot --headless --path teach/solution --import --quit` | 0 | imported from an empty cache | `2.log` |
| 3 | `GODOT_PROJECT=teach/starter ./scripts/run-test.sh check_deploy.gd 60` | 1 | 8 checks, 1 failure, the hint printed, no script error | `3.log` |
| 4 | `… check_target.gd 60` (starter) | 1 | 5 checks, 3 failures, hints printed (one is Bao's boundary hint) | `4.log` |
| 5 | `… check_damage.gd 60` (starter) | 1 | 5 checks, 5 failures, hints printed (one is Bao's both-cards hint) | `5.log` |
| 6 | `… check_release.gd 60` (starter) | 1 | 5 checks, 1 failure, Bao's give-up hint | `6.log` |
| 7 | `GODOT_PROJECT=teach/solution ./scripts/run-test.sh check_release.gd 60` | 0 | 5 checks, 0 failures | `7.log` |
| 8 | `./scripts/run-teach-a9.sh` | 0 | solution 4 of 4 pass; starter 4 of 4 fail on assertions, no script error | `8.log` |

## The exercises, written from the tutorial's steps

The edits are in `learner-edits.diff`. They follow the tutorial's text, not the solution:
- X1 uses only the three conditions the tutorial lists (`alive and cooldown == 0 and active == 0`).
- X2 and X5 use the numbers 6 and 8 from objectives 2 and 5 and diagram 2.
- X3 uses the base damage and the bonuses from the section 8 table.

| Check (starter, after writing) | Exit | Result | Log |
|---|---|---|---|
| `check_deploy.gd 60` | 0 | 8 checks, 0 failures | `done_check_deploy.log` |
| `check_target.gd 60` | 0 | 5 checks, 0 failures | `done_check_target.log` |
| `check_damage.gd 60` | 0 | 5 checks, 0 failures | `done_check_damage.log` |
| `check_release.gd 60` | 0 | 5 checks, 0 failures | `done_check_release.log` |

## The extension challenge (section 11)

Two cases were added to the starter's `check_target.gd`: two living enemies 4 tiles away, spawned in one order, then
in the other. Both pass (`challenge_ok.log`, 7 checks, 0 failures). With the tie broken (`d <=` instead of `d <`),
both fail with their hint (`challenge_broken.log`, 7 checks, 2 failures).

## Where the tutorial broke or could mislead

Nothing stopped the commands. Found along the way:
1. **Section 7 (X2), step 5 and the R3 paragraph:** they ask the learner to confirm in the target scene which of two
   enemies at equal distance is chosen. The target scene has no two enemies at equal distance (near, 3.6 tiles; edge,
   6; far, 7), so this cannot be seen there.
2. **Section 2:** the import commands use the macOS path `/Applications/Godot.app/...`. On another system they need the
   local Godot path. `scripts/run-test.sh` falls back to `godot` on the `PATH` and honours `GODOT_BIN`, but the
   tutorial does not say so.
3. **Section 6 (X1):** `can_deploy()` takes four parameters, `alive`, `unlocked`, `active` and `cap`; the tutorial lists
   three conditions. Written from the tutorial alone, X1 ignores `unlocked` and `cap`. That passes in the teaching
   project, where both are fixed, but is not the game's rule.
4. **Sections 7 and 10:** the tutorial does not name the constants in `features/tuning.gd` (`TURRET_ACQUIRE_TILES`,
   `TURRET_RELEASE_TILES`), so a learner may write 6 and 8 into the code. The checks pass either way.
5. **Section 11:** after the challenge, the starter's `check_target.gd` differs from the solution's. A learner working
   in this repository would see the game's `test_teach_sync.gd` fail unless the same cases go into the solution's copy.
