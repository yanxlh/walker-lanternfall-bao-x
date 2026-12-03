# Lanternfall — Game-AI Change Brief (Assignment 9)

Date: 1 December 2026. This brief is the contract for the Assignment 9 change. It replaces the Assignment 7 brief, which stays in git history at its tag (`a7:CHANGE-BRIEF.md`). This text is kept as the original; later changes go below it as dated revisions.

Provenance: Bao chose the technique, the learner, both ways a turret enters the game, the Engineer's design and every number in the rules on 30 November and 1 December 2026 (quoted under "Design decisions"). The sections marked **BAO** are Bao's: the learning objectives, the exercise plan and the predicted learner challenges. Claude Code drafted the rest from Bao's decisions and the project files.

Engine: Godot 4.7.2.stable.official.ed1daf0bf, renderer `gl_compatibility` (`godot/project.godot`), macOS desktop. Use Godot 4 names only. If unsure that a method or property exists in 4.7, say so instead of guessing.

## Design decisions (Bao, 30 November and 1 December 2026)

- Technique: a state machine for a turret, a character the player does not control. It was the planned Assignment 9 technique in the Assignment 8 pitch (`a8:pitch/PROJECT-BRIEF.md`).
- Learner: a student who has finished this course's first seven assignments.
- Both ways a turret enters the game: a second courier, the Engineer, and the current courier after a level-up card.
- On the turret rules drafted from the game's numbers: "Go with the draft."
- The main menu becomes the GDD's post office (S-04), as a courier-choice screen only: left and right choose, Enter starts, the current courier is the default. Contracts, difficulty and permanent improvements stay in the final project.
- The Engineer can place turrets from the start and keeps the Beam. It is slower, with more HP, at the game's current scale: 14 HP and 3 tiles per second.
- One tile is 24 px.
- On the turret cap: "At most 3, and it needs upgrades." A run starts with a cap of one turret; upgrades raise it to three.
- A deploy cooldown of 5 seconds.
- On how long a turret lasts: "It stays, and monsters can hit the turret." Enemies hit a turret by touching it and keep their path. A turret has 6 HP.
- Two new turret damage cards: +20% and +30%, added together.
- The Engineer's look: an orange-yellow work suit, a dark grey armoured vest, a safety helmet with goggles, a tool bag on the back and a wrench in hand. The turret uses the same orange and grey, with a blue indicator light that comes on when it is deployed. New art, generated under Assignment 2's rules.
- A real person is available for the tryout.
- Bao first wrote O5 and X5 for a guard switching between Patrol and Chase. The game has no guard and nothing blocks sight, so Bao placed them on the turret's Idle and Track instead, without the line-of-sight condition. Their numbers set the release range: a turret gives up a target only beyond 8 tiles.

## The technique

A finite state machine with four states, **Idle**, **Track**, **Fire** and **Cooldown**, decides for each turret what to aim at and when to shoot. It is worth teaching because it is the smallest AI that still has to solve the problems every game AI has:
- choosing one target among many;
- not flickering at a threshold (hysteresis);
- acting over time rather than instantly (a turn rate and a cooldown);
- staying correct when its target disappears.

Where it does real work: turrets placed by the player shoot enemies in every run where they are placed, and enemies wear them down. Their kills drop oil and feed levelling like any other kill. Nothing in the game is replaced: today only the courier's own weapons (Beam, Lamp-Moths, Sunflare) attack, and enemies only walk straight at the courier (`godot/features/enemies/enemy.gd`, `step()`).

## The learner

A student who has finished this course's first seven assignments:
- **Already knows:** Godot 4 and GDScript, `scripts/run-test.sh`, headless tests at a pinned frame rate, and the player state machine from Assignment 7.
- **Does not know yet:** writing AI for a character the player does not control: target selection, hysteresis, a turn rate, or a decision clock shared by many agents.

## Learning objectives — BAO

| # | After the tutorial, the learner can… | Exercise | Check |
|---|---|---|---|
| O1 | implement the Engineer's deploy condition: a turret may be deployed only when the Engineer is alive, the deploy cooldown is over and no turret is active (at the starting cap of one); the check passes for every combination of the conditions. | X1 | `check_deploy.gd` |
| O2 | implement the turret's target selection: choose the nearest living enemy no more than 6 tiles away; return nothing when no enemy qualifies. | X2 | `check_target.gd` |
| O3 | implement the turret's damage: the base damage is 2, the two cards add 20% and 30%, and the bonuses add together; with no card, one card and both cards a shot deals 2, 2.4 or 2.6, and 3. | X3 | `check_damage.gd` |
| O4 | explain in their own words why "the cooldown is over" does not always mean "a turret can be deployed again", and give an example where the cooldown is over but a turret is still active; the explanation must say why several conditions are checked together. Shown only by a real learner. | X4 | the tryout (human) |
| O5 | implement the turret's hysteresis between Idle and Track: the turret starts tracking when an enemy comes within 6 tiles (boundary included); once tracking, it gives up only when the enemy is more than 8 tiles away, so it does not switch back and forth around 6 tiles. | X5 | `check_release.gd` |

## Implementation specification

### Observable rules — turret

All distances are from the turret's centre to the enemy's position. One tile is 24 px. All times are simulation ticks at 60 ticks per second (`Tuning.TICK_HZ`).

| # | Rule |
|---|---|
| R1 | In Idle, a turret switches to Track on the first decision tick on which a living enemy is within the **acquire range, 6 tiles (144 px), boundary included**. |
| R2 | Hysteresis: a turret in Track, Fire or Cooldown keeps its target until the target is beyond the **release range, 8 tiles (192 px)**, or dies. An enemy moving between 144 and 192 px never changes the turret's state. |
| R3 | Target choice: the nearest living enemy within 144 px; on equal distance, the one spawned first. |
| R4 | The barrel turns towards the target at most **4° per tick** (240° per second), the short way round. |
| R5 | When the aim error is **6° or less**, the turret fires one shot and enters Cooldown for **45 ticks** (0.75 s). A shot deals 2 × (1 + 0.2 with card A + 0.3 with card B): 2, 2.4, 2.6 or 3, read from the cards at the moment of firing. |
| R6 | At the end of Cooldown, the turret returns to Track if it still holds a target, otherwise to Idle. When a target is lost, the turret picks a new one by R3 on the same tick, or goes to Idle. |
| R7 | Turret cap: **1** at the start of a run; each Turret Mount card raises it by one, to at most **3**. |
| R8 | Turrets decide once per simulation tick, inside the game's tick, only in PLAYING: never in LEVELUP, PAUSED, WON or LOST. |
| R9 | A turret reads enemy positions and never writes game state. Its shots deal damage only through `session.damage()`, like every other weapon. |
| R10 | A turret has **6 HP**. An enemy touching it deals its contact damage (moth 1, wraith 2) and keeps its path. After a hit the turret cannot be hit for 48 ticks, like the courier. At 0 HP the turret is removed and its place under the cap is free again. |

### Observable rules — deploying and the Engineer

| # | Rule |
|---|---|
| P1 | The **Turret Kit** card unlocks deploying for the current courier. It is offered until taken, like the dash card. |
| P2 | Pressing **T** in PLAYING deploys a turret at the courier's position on the tick the press is processed, only when the courier is alive, deploying is unlocked, the **deploy cooldown of 300 ticks** (5 s) since the last deploy is over, and fewer turrets are active than the cap. Otherwise the press does nothing. Turrets never move. All turrets are removed when a run restarts. |
| P3 | New cards: **Turret Mount** (cap +1, offered twice at most, only once deploying is unlocked), **Turret damage A** (+20%, once) and **Turret damage B** (+30%, once). |
| E1 | The main menu is the post office screen. Left and right switch between the current courier and the Engineer; each shows its starting weapon and specialty. Enter starts the run with the one selected. The current courier is selected by default, so Enter alone starts the same run as today. |
| E2 | The Engineer can deploy from tick 1 of a run with the same key, T: one key for both couriers, which answers the GDD's Q-02 for this change. The Turret Kit card is never offered to the Engineer. The Engineer keeps the Beam. |
| E3 | The Engineer has **14 HP** and moves at **3 tiles per second (72 px/s)**. The current courier keeps 10 HP and 90 px/s. |
| D1 | **F5** toggles the turret debug view. It shows each turret's acquire ring (144 px), release ring (192 px), a line to the held target, the state's name and the turret's HP. It is off at the start of every run. |

The deploy cooldown (P2, between deploys) and the fire cooldown (R5, between shots) are two different timers.

### Boundaries

These stay unchanged:
- the courier's movement, collision and input;
- enemy movement: enemies still walk straight at the courier;
- the game-state authority (`godot/game/game_state.gd`: states and allowed transitions);
- earlier effects and animations;
- the hand-written shaders in `godot/shaders/`;
- every earlier test and its counts.

New input actions (`place_turret` on T, `debug_ai` on F5) are added; no existing binding changes. The Engineer reuses the courier's movement code with its own numbers. The post office's courier choice adds no game state: it happens inside MENU.

### Evidence split

| Rule | Headless (a test through the real loop, seeded, at a pinned rate) | Human at a screen |
|---|---|---|
| R1, R2, R3, R6 | Turret state and target each tick, with enemies placed at fixed positions, crossing 144 and 192 px from both sides, and killed while held | The debug view shows the state and target the tests assert |
| R4, R5 | Ticks from acquisition to the first shot and between shots at 30, 60 and 144 fps; damage per shot with no card, each card and both | The barrel visibly follows a moving enemy |
| R7, P1–P3 | Presses sent with `Input.parse_input_event`: before unlocking, after, during the deploy cooldown, at the cap, and after a Turret Mount card | — |
| R8 | No turret decision during LEVELUP and PAUSED | — |
| R9 | Game state and the enemy list change only through `damage()` | Boundaries hold in play: movement, menu, pause, level-up |
| R10 | Contact damage from a moth and a wraith, the 48-tick gap, removal at 0 HP and the freed place | A worn-down turret reads as damaged |
| E1–E3 | Menu presses through `Input.parse_input_event`; the Engineer's HP, speed and deploying from tick 1; Enter alone matches today's run | The Engineer's art reads at 1280×720 |
| D1 | F5 flips the view's visibility; it is off at the start of a run | It is readable over a dense wave |

### Budget

At 60 fps a frame is 16.7 ms. With 3 turrets and 220 enemies, the most the design allows (R7, `Tuning.MAX_ENEMIES`), the turrets' decisions and contact checks cost **at most 0.1 ms per turret per tick**: 0.3 ms in total, about 2% of the frame. Measured with Assignment 6's cost method (empty-scene baseline, 60 warm-up frames, 300 timed frames, three fresh processes, `--fixed-fps 60`), with the debug view off.

## Exercise plan — BAO

| Exercise | Objective | The starter provides | The learner writes | The check asserts | Failure message for a typical wrong answer |
|---|---|---|---|---|---|
| X1 | O1 | The Engineer scene, the cooldown timer and the record of active turrets, all working; `can_deploy()` returns `false` by default. | Only the condition in `can_deploy()`. | Deploying is allowed when the Engineer is alive, the cooldown is over and no turret is active, and refused when any condition fails: all 8 combinations. | "A second turret appeared after the cooldown ended. Check whether the deploy condition misses the existing turret." |
| X2 | O2 | The turret scene, the enemy list and a tile-distance function, all working; `select_target()` returns `null` by default. | Only `select_target()`. | The nearest qualifying enemy is chosen; an enemy exactly 6 tiles away can be chosen and one further away cannot; a dead enemy cannot; with no qualifying enemy the result is empty. | "An enemy exactly on the range boundary was not chosen. Check the boundary comparison and the distance unit." |
| X3 | O3 | Firing, HP loss and reading the card state, all working; `calculate_damage()` returns `0` by default. | Only `calculate_damage()`. | No card: 2; card A only: 2.4; card B only: 2.6; both cards: 3; repeated shots do not accumulate. | "With both cards on, the damage is not what was expected. Check how the bonuses combine, and whether the base damage was changed." |
| X4 | O4 | A run that passes the X1–X3 checks, and an empty explanation box. | 2–3 sentences of explanation and one counter-example. | A real person asks, "The cooldown is over but the old turret is still there: what happens?", and the learner can say why deploying again is not allowed. | "The explanation mentions only time. Look again at the turrets already on the field: what else limits deploying?" |
| X5 | O5 | The turret's Idle → Track entry condition, distance measurement, aiming, firing and the state-switching framework, all working; `should_release_target(distance)` returns `false` by default. | Only the distance test in `should_release_target(distance)`: when to give up tracking. | An enemy 5 tiles away puts the turret in Track. Moved to 7 tiles and to exactly 8 tiles, the turret keeps tracking it; moved to 8.1 tiles, the turret releases it within one decision tick. An enemy moved back and forth between 5.9 and 6.1 tiles never makes the turret switch state. | Giving up too early: "The turret stopped tracking when the enemy moved to 7 tiles. Check whether starting and giving up use different thresholds." The boundary: "The turret stopped tracking when the enemy was exactly 8 tiles away. Check whether the rule includes the boundary." Never giving up: "The enemy is past the give-up distance, but the turret is still tracking it. Check whether the release test returns the right result." |

X1, X2, X3 and X5 each leave one function empty, and the default implementation runs. The starter's checks must fail on an assertion because the behaviour is wrong, never on a syntax error or a missing node. The exercises go in this order: the deploy condition, target selection, damage, explaining the design reason, then the release rule. In X5, "tracking" means holding a target, in Track, Fire or Cooldown, and `distance` is in tiles.

Each check drives its scenario through the real loop (presses sent with `Input.parse_input_event`, enemies placed at fixed positions, ticks run at a pinned rate) and asserts what happens in the game: whether a turret appears, which enemy it locks on to, how much HP the target loses. It never calls the learner's function directly.

## Predicted learner challenges — BAO

1. I predict learners will write the deploy condition with `or`, because they may read the three conditions as "any one is enough". In the tryout, if the Engineer can still deploy while the cooldown is running or a turret is active, the prediction holds.
2. I predict learners will filter targets with `< 6`, because "within 6 tiles" is easy to read as leaving out the boundary. In the tryout, if the other distance cases pass and the exactly-6-tiles case fails, the prediction holds.
3. I predict learners will pick the nearest enemy first and only then check whether it is alive, because that looks like fewer steps. In the tryout, place a nearer dead enemy and a farther living one, and see whether the turret wrongly returns no target.
4. I predict learners will multiply the two card bonuses, because they may carry over how repeated upgrades are calculated. In the tryout, if the two-card damage comes out as 3.12 instead of 3, the prediction holds.

After the tryout, REPORT.md records each one as prediction, observation, whether they match, and the change made. Until then these are predictions, not results.

## Predicted failure cases in the implementation

| # | Failure | The check that catches it |
|---|---|---|
| F1 | No hysteresis: an enemy at the 144 px edge makes the turret flip between Idle and Track every tick. | R2 test: an enemy held between 144 and 192 px for 120 ticks; the state never changes. |
| F2 | The held target is freed when it dies, and the turret reads a freed instance on the next tick. | R6 test: the target is killed while held; the turret retargets or goes Idle on the next tick; `run-test.sh` fails the run on any `SCRIPT ERROR`. |
| F3 | The aim error is not wrapped at ±180°, so a turret turns the long way or never fires across the seam. | R4/R5 test: a target 2° across the seam is fired at within 1 tick; one at 180° within 45 ticks. |
| F4 | A cooldown counted in rendered frames, so the shot interval or the deploy gap changes with the frame rate. | R5 and P2 tests at 30, 60 and 144 fps: 45 ticks between shots and 300 ticks between deploys in all three. |
| F5 | The new cards change the shuffled card offers for a seed, so an earlier seeded test changes. | The baseline counts before and after the change. |
| F6 | Turrets keep firing, or the deploy cooldown keeps running, during LEVELUP or PAUSED. | R8 test: no shot, no state change and no cooldown progress across a level-up screen. |
| F7 | A destroyed turret still counts towards the cap, so its place never frees. | R10 test: a turret worn to 0 HP; after the deploy cooldown, a press deploys a new one. |

## Questions

**Is the technique built into Godot?** No. Godot 4.7 has no decision state machine. `AnimationNodeStateMachine` in an AnimationTree blends animations; it does not decide what a character does. The turret's machine is written in GDScript in this game.

**On which clock does the AI decide, and what does that cost?** On the simulation tick: 60 per simulated second, whatever the rendered frame rate, the clock Assignment 7 measured for the courier. Each tick, each turret checks distances to every enemy, and every enemy is checked for contact with every turret: at most 2 × 3 × 220 checks. The budget above is the limit; the measurement goes in TEST-REPORT.md.

**What makes it deterministic enough to test?**
- The run's `RandomNumberGenerator` is seeded (`session.start_run(seed)`).
- The turret uses no randomness; ties go by spawn order.
- Tests run at `--fixed-fps`, place enemies at fixed positions, and turn off spawning while they set up a scenario.

**Which objectives can a headless check verify, and which only a learner?** O1, O2, O3 and O5 have headless checks (X1–X3, X5). O4 can only be shown by a real learner, in the tryout: a check can confirm the code refuses a deploy, not that the learner can say why.

## Open items (Bao)

- The card names. "Turret Kit", "Turret Mount" and "Turret damage A/B" are working names.
- The A9 due date from Canvas.

## Revision 1 — 1 December 2026 (Bao)

Three points the rules above left open, decided by Bao before the first build step:
- **R5, how a shot lands:** a shot hits on the tick it is fired, through `session.damage()`; a tracer line is drawn for a few frames. A shot cannot miss.
- **P3, when the damage cards appear:** Turret damage A and B are offered only once deploying is unlocked, like Turret Mount. The Engineer has deploying from the start, so they can appear from its first level-up.
- **E2, the Engineer and the dash:** the Engineer's card pool has no dash card. The dash rig is built from the courier's sheet, and A7's clips stay unchanged.

## Revision 2 — 2 December 2026 (Bao)

- **R6, a target lost during Cooldown:** the cooldown runs out first, then the turret returns to Idle. Losing a target never resets or skips the attack cooldown, so a turret that acquires a new target cannot fire early.
- **The damage cards' names (P3):** card A is **Reinforced Ammo**, "Turrets deal 20% more damage"; card B is **Overload Core**, "Turrets deal 30% more damage". With both, the bonuses add together and the base damage of 2 becomes 3. "Turret Kit" and "Turret Mount" are still working names.
