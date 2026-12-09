# Turret AI: a finite state machine for a character the player does not control

## 1. Who this is for

This tutorial is for learners who have finished A7, can run a Godot project and change a GDScript function, and have
worked with a player state machine.

After the tutorial, learners can implement the Engineer's deploy condition, the turret's target selection, the card
damage calculation and the target release condition, and verify the results with the automatic checks and by trying
them out. Learners also need to explain why, once the deploy cooldown is over, the Engineer may still be unable to
deploy a turret.

The learning objectives, in full:

1. implement the Engineer's deploy condition: a turret may be deployed only when the Engineer is alive, the deploy cooldown is over and no turret is active (at the starting cap of one); the check passes for every combination of the conditions. (Exercise X1)
2. implement the turret's target selection: choose the nearest living enemy no more than 6 tiles away; return nothing when no enemy qualifies. (X2)
3. implement the turret's damage: the base damage is 2, the two cards add 20% and 30%, and the bonuses add together; with no card, one card and both cards a shot deals 2, 2.4 or 2.6, and 3. (X3)
4. explain in your own words why "the cooldown is over" does not always mean "a turret can be deployed again", and give an example where the cooldown is over but a turret is still active; the explanation must say why several conditions are checked together. (X4)
5. implement the turret's hysteresis between Idle and Track: the turret starts tracking when an enemy comes within 6 tiles (boundary included); once tracking, it gives up only when the enemy is more than 8 tiles away, so it does not switch back and forth around 6 tiles. (X5)

## 2. What you see when the starter opens

Run everything from the repository's root folder. Each project needs one import after you clone it.

**Importing:** in the Godot 4.7 Project Manager, choose Import and open the project's `project.godot`. The commands
below do the same from a terminal, on macOS:

```bash
/Applications/Godot.app/Contents/MacOS/Godot --headless --path teach/starter --import --quit
```

```bash
/Applications/Godot.app/Contents/MacOS/Godot --headless --path teach/solution --import --quit
```

If this is your first time using Godot, check that the project you open is `teach/starter/project.godot`. F5 runs the
whole project; when the game appears, click the game window first, then use the scene keys. The check commands must be
run in a terminal from the repository's root folder, the folder where you can see `teach` and `scripts`.

Open `teach/starter/project.godot` in the Godot 4.7 editor and press F5.

When the starter opens, it shows a menu. Press 1–4 to enter the four exercise scenes, and Esc to return to the menu.

| Key | Scene | What to do |
|---|---|---|
| 1 | deploy | Use T and K to test deploying; watch the deploy result and the status display. X removes the turret |
| 2 | target | Watch which target the turret chooses. E creates two targets at equal distance and switches their spawn order; R restores the starting targets |
| 3 | damage | Use A and B to switch the two cards; watch the damage change |
| 4 | release | Use the left and right arrow keys to change the distance; watch when the turret keeps or gives up its target |

The automatic checks run in a terminal. Each exercise's check command is in that exercise's section below.

## 3. The turret's state machine

A state machine divides behaviour into a finite number of states and decides by rules when to switch between them.
The turret in this project has four states:

- **Idle:** no target, waiting to acquire one.
- **Track:** following the target and turning towards it.
- **Fire:** firing.
- **Cooldown:** waiting for the attack cooldown to end.

**R6:** when the target is lost during Cooldown, the target is cleared at once, but the cooldown still runs to its end;
only if there is still no target then does the turret return to Idle. Acquiring a target again in that time cannot
make it fire early.

Switching is decided by conditions such as whether the target is valid, the distance, the turning and the attack
cooldown. This project has no line-of-sight condition.

The turret makes one decision per physics step, that is, 60 times per second. The turret itself does not move; the
per-tick loop updates the target, the turning, firing, the cooldown and the state.

A state machine makes the conditions for these behaviours explicit, and makes it easier to check "why is it not
firing right now?" or "why did it give up its target?".

The A7 player state machine mainly responds to the player's input and the character's movement; the turret state
machine here decides by itself from game data such as targets and cooldowns. Both organise behaviour with states and
switching rules, but they read different information and control different actions.

## 4. The two diagrams

This tutorial uses two diagrams:

1. **The turret's state diagram:** Idle, Track, Fire and Cooldown, with the switching conditions of the actual project,
   to help you map the state shown on screen to the code.
2. **Target distance and hysteresis:** the distance boundaries for acquiring and for releasing a target, and why the
   turret should not keep acquiring and releasing the same target as it moves near a boundary.

The states, thresholds and conditions in the diagrams are the project's rules; there are no guards, patrols or
line-of-sight checks.

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Track: a living enemy within 6 tiles (R1, R3)
    Track --> Fire: aim error 6 degrees or less (R5)
    Fire --> Cooldown: the next tick
    Cooldown --> Track: 45 ticks after the shot, target still held (R6)
    Cooldown --> Idle: 45 ticks after the shot, no target (R6)
    Track --> Idle: target dead or beyond 8 tiles, and no other within 6 (R2, R6)
```

```mermaid
flowchart LR
    A["0 to 6 tiles: an idle turret starts tracking"] --- B["6 to 8 tiles: a tracking turret keeps its target; an idle one stays idle"] --- C["beyond 8 tiles: a tracking turret lets go"]
```

## 5. What the starter provides

The starter already provides:

- the menu and the four scenes deploy, target, damage and release;
- the per-tick update loop;
- the distance function `tile_distance()`;
- the turret's turning, firing and cooldown;
- the on-screen status display;
- the automatic checks and their failure hints.

Do the exercises in this order:

| Exercise | What you write |
|---|---|
| X1 | `can_deploy()` |
| X2 | `select_target()` |
| X3 | `calculate_damage()` |
| X4 | a 2–3 sentence explanation of the deploy condition |
| X5 | `should_release_target()` |

Change only the function the current exercise names. The default implementations run; behaviour you have not written
yet should make assertions fail, not cause script errors.

The files (the same paths in `teach/starter/` and `teach/solution/`):

| File | What it holds |
|---|---|
| `features/turrets/turret_brain.gd` | the turret's state machine, with `select_target()` (X2), `calculate_damage()` (X3) and `should_release_target()` (X5) |
| `features/turrets/turret_deployer.gd` | deploying, with `can_deploy()` (X1) |
| `features/tuning.gd` | the numbers, the same as the game's |
| `sandbox/sandbox.gd` | the scenes' tick: it calls the deployer and each turret's brain, as the game does |
| `tests/check_*.gd` | the checks |

Every check prints one PASS or FAIL line per assertion, and a hint under each FAIL.

**Where the constants are:** distances use `TURRET_ACQUIRE_TILES` and `TURRET_RELEASE_TILES`; damage uses
`TURRET_BASE_DAMAGE`, `TURRET_CARD_A_BONUS` and `TURRET_CARD_B_BONUS`, all in `features/tuning.gd`.

## 6. X1: deciding whether the Engineer can deploy

The Engineer can deploy only when all of these hold at once:

- the Engineer is alive;
- the deploy cooldown is over;
- there is no turret on the field.

**The deploy parameters:** `alive` means the Engineer is alive, `unlocked` that the Turret Kit is unlocked, `active` is
the number of turrets already on the field, and `cap` the maximum number. `cooldown` is the deployer's own field. In
the teaching scenes deploying is unlocked and the cap is 1, so the exercise checks the three conditions that can
change.

Save your change before you run a check. On the unfinished starter, FAIL is the expected result: read the failing
case and its hint first, then change the function the exercise names. If you see SCRIPT ERROR, fix the script error
first; it is not the failure the exercise expects.

File: `teach/starter/features/turrets/turret_deployer.gd`. Steps:

1. Open `can_deploy()`.
2. Fill in the return value from these three conditions.
3. Run the X1 check in a terminal, and confirm that deploying is refused whenever any condition fails:

   ```bash
   GODOT_PROJECT=teach/starter ./scripts/run-test.sh check_deploy.gd 60
   ```

4. Enter the deploy scene, use T and K, and watch the actual result.

If it fails, read the hint the check prints, and go through the Engineer's state, the cooldown and the turret on the
field one by one.

## 7. X2: choosing a target

In `select_target()`, the turret chooses the nearest target among the qualifying enemies. Distances are computed with
the provided `tile_distance()`.

**R3 says: on equal distance, choose the enemy spawned first.** The current X2 check does not cover this rule, so after
the check passes, also confirm which target is chosen between enemies at equal distance.

File: `teach/starter/features/turrets/turret_brain.gd`. Steps:

1. Open `select_target()`.
2. Filter, by the rules, the enemies that are valid and within the acquire range.
3. Compare the distances and keep the nearest; on equal distance, keep the one spawned first.
4. Return nothing (`null`) when no enemy qualifies.
5. Run the X2 check, then enter the target scene and watch:

   ```bash
   GODOT_PROJECT=teach/starter ./scripts/run-test.sh check_target.gd 60
   ```

If it fails, use the hint the check prints, and check the targets' validity, the distance unit, the order of filtering
and the equal-distance case.

## 8. X3: calculating the damage

The turret's base damage is 2. The two cards add 20% and 30%, and the bonuses add together. Card A is Reinforced
Ammo and adds 20%; card B is Overload Core and adds 30%.

| Cards | Damage |
|---|---|
| no card | 2 |
| A only | 2.4 |
| B only | 2.6 |
| A and B both on | 3 |

File: `teach/starter/features/turrets/turret_brain.gd`. Steps:

1. Open `calculate_damage()`.
2. Compute the total bonus from the two cards' states.
3. Return the damage without changing the base damage.
4. Run the X3 check:

   ```bash
   GODOT_PROJECT=teach/starter ./scripts/run-test.sh check_damage.gd 60
   ```

5. Enter the damage scene, switch the cards with A and B, and confirm the four results.

If it fails, compare with the hint the check prints: check that the bonuses are added, and that repeated calls do not
wrongly accumulate damage.

## 9. X4: explaining the deploy condition

After the four code checks pass, X4's explanation still has to be done. Say whether a turret can be deployed when the
cooldown is over but the old turret is still on the field, and why. Passing the code and explaining the reason are two
separate requirements for finishing.

Question:

> The Engineer's deploy cooldown is over, but the old turret is still on the field. Can a new turret be deployed now?
> Explain why in 2–3 sentences, and say what goes wrong if only the cooldown is checked.

A good answer says:

- Deploying is not possible now.
- The cooldown being over is only one of the deploy conditions; the Engineer must also be alive and there must be no
  turret on the field.
- Checking only the cooldown would allow deploying again while the old turret still exists, which breaks the deploy
  rule.

My answer:

>
>

A real person reads this answer and asks follow-up questions; an automatic check cannot judge whether the learner has
explained the reason clearly.

## 10. X5: deciding when to give up a target

`should_release_target()` decides whether the turret releases its current target. Handle the distance by R2's
hysteresis rule, and keep the boundary for acquiring a target apart from the boundary for releasing it.

File: `teach/starter/features/turrets/turret_brain.gd`. Steps:

1. Open `should_release_target()`.
2. Fill in the release condition by the project's rules.
3. Run the X5 check, and confirm the results at the release boundary and on both sides of it:

   ```bash
   GODOT_PROJECT=teach/starter ./scripts/run-test.sh check_release.gd 60
   ```

4. Enter the release scene and change the distance with the left and right arrow keys.
5. Watch whether the turret keeps its target while the target moves near the acquire boundary, and whether, once the
   target crosses the release boundary, the turret releases it on the next physics step.

If it fails, go by the hint the check prints, and check the distance comparison, whether the boundary is included, and
whether the acquire and release thresholds are mixed up.

To compare with the solution, run any check on it, or all four checks on both projects at once:

```bash
GODOT_PROJECT=teach/solution ./scripts/run-test.sh check_release.gd 60
```

```bash
./scripts/run-teach-a9.sh
```

This script checks the unmodified release package: it expects every check to fail on the unfinished starter, so after
you finish the exercises it marks your passing starter checks WRONG. Once the exercises are done, use each exercise's
own check command.

## 11. Extension challenge: add the equal-distance check

Add one case to the repository's existing X2 check:

1. Spawn two valid enemies in order, at the same distance from the turret.
2. Run one tick, and assert that the turret holds the enemy spawned first.
3. Swap the spawn order and verify again.
4. Temporarily break the equal-distance handling, confirm that the new check fails, then restore the correct
   implementation.

This challenge covers the R3 rule that the current X2 check does not.

Add the equal-distance check in your own copy of the starter. Afterwards, that check file differs from the
solution's, as expected; the original checks and the new ones should all pass. The repository's assertion that the
check files are identical does not apply to your modified copy.

## 12. Watching it in play

In the release scene, move the target back and forth near the distance boundaries, and watch the status display and
whether the target is kept. In the damage scene, switch the two cards and confirm the four damage results.

If what you see differs from what you expected, write down the steps, the actual state and the expected state, then
use the matching automatic check to narrow the problem down.

## Where this lives in Lanternfall

The solution's `turret_brain.gd` and `turret_deployer.gd` are the game's files, byte for byte (the game's
`godot/tests/test_teach_sync.gd` checks it). In the game, `godot/game/session.gd` calls them once per tick from
`_step_deploy()` and `_step_turrets()`; F5 shows the turret debug view.

## When something goes wrong

See [DEBUGGING.md](DEBUGGING.md).
