# Turret AI: a finite state machine for a character the player does not control

<!--
SKELETON (Claude Code, 2 December 2026). The headings, the file table, the commands, the short factual lines about
the tools and the two draft diagrams are Claude Code's; every explanation in this tutorial is Bao's to write. Each
"BAO:" comment marks what goes there.
Replace the comments with your text, and keep, change or delete the diagrams (if you keep one, it is recorded in
SOURCES.md as Claude Code's). The learning objectives below are copied from CHANGE-BRIEF.md, where they are yours.
-->

## Who this is for

<!-- BAO: the learner (CHANGE-BRIEF "The learner"), what they already know, what they will learn here. -->

## What you will be able to do

After this tutorial, you can:

1. implement the Engineer's deploy condition: a turret may be deployed only when the Engineer is alive, the deploy cooldown is over and no turret is active (at the starting cap of one); the check passes for every combination of the conditions. (Exercise X1)
2. implement the turret's target selection: choose the nearest living enemy no more than 6 tiles away; return nothing when no enemy qualifies. (X2)
3. implement the turret's damage: the base damage is 2, the two cards add 20% and 30%, and the bonuses add together; with no card, one card and both cards a shot deals 2, 2.4 or 2.6, and 3. (X3)
4. explain in your own words why "the cooldown is over" does not always mean "a turret can be deployed again", and give an example where the cooldown is over but a turret is still active; the explanation must say why several conditions are checked together. (X4)
5. implement the turret's hysteresis between Idle and Track: the turret starts tracking when an enemy comes within 6 tiles (boundary included); once tracking, it gives up only when the enemy is more than 8 tiles away, so it does not switch back and forth around 6 tiles. (X5)

## Setting up

Run everything from the repository's root folder. Each project needs one import after you clone it:

```bash
/Applications/Godot.app/Contents/MacOS/Godot --headless --path teach/starter --import --quit
```

```bash
/Applications/Godot.app/Contents/MacOS/Godot --headless --path teach/solution --import --quit
```

To play the scenarios, open `teach/starter/project.godot` in the Godot 4.7 editor and press F5. Press 1 to 4 for a
scenario, and Esc to come back to the menu.

<!-- BAO: what the learner should see when the starter opens; the keys in each scenario (deploy: T, K; damage: A, B; release: left and right arrows). -->

## The idea: a state machine that decides for a turret

<!-- BAO: the theoretical foundation at the learner's level: states, transitions, a decision clock, why games use it, and how it differs from the Assignment 7 player state machine. Any claim about a commercial game needs a source (a talk, a postmortem, an interview), or must say it is your own reading of the game. -->

Draft diagram 1, the turret's states (rule numbers from CHANGE-BRIEF.md):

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

Draft diagram 2, why two ranges (hysteresis):

```mermaid
flowchart LR
    A["0 to 6 tiles: an idle turret starts tracking"] --- B["6 to 8 tiles: a tracking turret keeps its target; an idle one stays idle"] --- C["beyond 8 tiles: a tracking turret lets go"]
```

<!-- BAO: what the two diagrams show, in your words. -->

## Your starting point

The files you work in (the same paths in `teach/starter/` and `teach/solution/`):

| File | What it holds |
|---|---|
| `features/turrets/turret_brain.gd` | the turret's state machine; you write `select_target()` (X2), `calculate_damage()` (X3) and `should_release_target()` (X5) |
| `features/turrets/turret_deployer.gd` | deploying; you write `can_deploy()` (X1) |
| `features/tuning.gd` | the numbers, the same as the game's |
| `sandbox/sandbox.gd` | the scenarios' tick: it calls the deployer and each turret's brain, as the game does |
| `tests/check_*.gd` | the checks |

Every check prints one PASS or FAIL line per assertion, and a hint under each FAIL. On the starter, every check fails
until you write its function.

<!-- BAO: what is already given, what the learner writes, and the order to work in. -->

## Exercise X1 — the deploy condition

Objective 1. File: `teach/starter/features/turrets/turret_deployer.gd`, function `can_deploy()`. Scenario: deploy.

```bash
GODOT_PROJECT=teach/starter ./scripts/run-test.sh check_deploy.gd 60
```

<!-- BAO: the explanation and the steps for X1. -->

## Exercise X2 — choosing a target

Objective 2. File: `teach/starter/features/turrets/turret_brain.gd`, function `select_target()`. Scenario: target.

```bash
GODOT_PROJECT=teach/starter ./scripts/run-test.sh check_target.gd 60
```

<!-- BAO: the explanation and the steps for X2. -->

## Exercise X3 — the damage of a shot

Objective 3. File: `teach/starter/features/turrets/turret_brain.gd`, function `calculate_damage()`. Scenario: damage.

```bash
GODOT_PROJECT=teach/starter ./scripts/run-test.sh check_damage.gd 60
```

<!-- BAO: the explanation and the steps for X3. -->

## Exercise X4 — explain the design reason

Objective 4. No check: a person reads your answer.

<!-- BAO: the question ("The cooldown is over but the old turret is still there: what happens?"), what a good answer contains, and the space for the learner's 2-3 sentences and counter-example. The hint from the exercise plan: "The explanation mentions only time. Look again at the turrets already on the field: what else limits deploying?" -->

## Exercise X5 — letting a target go

Objective 5. File: `teach/starter/features/turrets/turret_brain.gd`, function `should_release_target()`. Scenario: release.

```bash
GODOT_PROJECT=teach/starter ./scripts/run-test.sh check_release.gd 60
```

<!-- BAO: the explanation and the steps for X5. -->

## Check your work against the solution

```bash
GODOT_PROJECT=teach/solution ./scripts/run-test.sh check_release.gd 60
```

All four checks at once, on both projects:

```bash
./scripts/run-teach-a9.sh
```

## A challenge beyond the exercises

<!-- BAO: one challenge the learner can attempt from the repository, beyond X1-X5. -->

## Where this lives in Lanternfall

The solution's `turret_brain.gd` and `turret_deployer.gd` are the game's files, byte for byte (the game's
`godot/tests/test_teach_sync.gd` checks it). In the game, `godot/game/session.gd` calls them once per tick from
`_step_deploy()` and `_step_turrets()`; F5 shows the turret debug view.

<!-- BAO: anything you want the learner to try in the game itself. -->

## When something goes wrong

See [DEBUGGING.md](DEBUGGING.md).
