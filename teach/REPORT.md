# Pedagogical report: teaching a turret's state machine

Assignment 9, Lanternfall. Revision: the game code at `0eb739c`, plus the fix of the menu's Engineer preview. This report gives the learner and the objectives, an
analysis of the implementation, and the predicted learner challenges set beside what has been observed. **One tryout
with a real person has happened (8 December 2026, reported by Bao; section 3). One person, outside the learner this
report names, does not measure how well the teaching works: beyond what that tryout showed, every statement here about
it is a prediction.**

Who wrote what: the learner, the objectives, the exercise designs, the predictions and the tutorial's explanations are
Bao's (CHANGE-BRIEF.md, the sections marked BAO; `teach/TUTORIAL.md`). Claude Code wrote this report from those
documents and from the evidence it cites. Bao reviews it.

## 1. The learner, the objectives and the progression

**The learner** (Bao): a student who has finished this course's first seven assignments. They know Godot 4 and GDScript,
`scripts/run-test.sh`, headless tests at a pinned frame rate, and the player state machine from Assignment 7. They have
not yet written AI for a character the player does not control.

**The objectives** (Bao's), each with its exercise and check:

| # | After the tutorial, the learner can… | Exercise | Check |
|---|---|---|---|
| O1 | implement the Engineer's deploy condition (alive, deploy cooldown over, no turret active) | X1, `can_deploy()` | `check_deploy.gd`, 8 combinations |
| O2 | implement target selection (nearest living enemy within 6 tiles, or none) | X2, `select_target()` | `check_target.gd`, 5 cases |
| O3 | implement shot damage (base 2, +20% and +30% added: 2, 2.4, 2.6, 3) | X3, `calculate_damage()` | `check_damage.gd`, 5 cases |
| O4 | explain why "the cooldown is over" does not always mean "a turret can be deployed" | X4, 2–3 sentences | a person reads it (the tryout) |
| O5 | implement the Idle–Track hysteresis (start within 6 tiles, give up only beyond 8) | X5, `should_release_target()` | `check_release.gd`, 5 cases |

**The progression.** The order is Bao's: X1, X2, X3, X4, X5. What each step asks of the learner:
- **X1** is one boolean condition over values the scene already holds.
- **X2** adds a loop over the enemy list, a filter, a running minimum and an equal-distance rule.
- **X3** is arithmetic over two flags, with one trap: multiplying the bonuses instead of adding them.
- **X4** asks the learner to explain X1's design in words. No check can grade it.
- **X5** is the state machine's own rule: two thresholds instead of one.

The starter is set up so the exercises can be done in any order. The damage and release scenes start with the turret
already locked on, so X3 and X5 do not wait on X2's `select_target()`.

**Why a turret, and why these objectives.** The technique is the one the Assignment 8 pitch planned. The turret is the
smallest NPC that still meets every problem a game AI meets: choosing one target among many, not flickering at a
threshold, acting over time (a turn rate and a cooldown), and staying correct when its target disappears. The
objectives cover the decisions the learner can write and check in a short function. Turning, the cooldown and the tick
are given, and the learner reads them.

## 2. The implementation

**Architecture** (in the game; the solution carries the same two files byte for byte, checked by
`godot/tests/test_teach_sync.gd`):

| Part | File | Lines | Role |
|---|---|---|---|
| Brain | `godot/features/turrets/turret_brain.gd` | 90 | the state machine: `decide()` once per tick returns the damage of a shot, or 0; `select_target()`, `should_release_target()`, `calculate_damage()`, the turn |
| Deployer | `turret_deployer.gd` | 27 | `can_deploy()`, the 300-tick deploy cooldown, the T press as a request answered on the next tick |
| Turret | `turret.gd` | 63 | HP, the 48-tick hit gap, drawing (sprite, tracer, HP bar) |
| Debug view | `turret_debug.gd` | 42 | F5: rings, the target line, state and HP; reads, never writes |
| Session | `godot/game/session.gd` | (changes) | per tick: the deploy, the courier, the weapons, then `_step_turrets()` (shots through `damage()`), then the enemies (contact with turrets) |

The brain has no reference to the session or to the game state. It reads enemies (`position`, `dead`) and returns a
number; the session deals the damage through `damage()`, like every other weapon (CHANGE-BRIEF R9). This keeps the
technique teachable on its own: the teaching projects run the same file in a greybox sandbox.

**Verification** (TEST-REPORT.md, A9 section):
- **Rule suites, through the real main scene, input sent with `Input.parse_input_event`, seeded:**
  - rules, 27 checks;
  - timing, 13 checks at each of 30, 60 and 144 fps;
  - deploying, 16 checks at each of the three rates;
  - the Engineer, 14 checks;
  - the debug view, 5 checks;
  - teach sync, 7 checks.

  No test calls `decide()`.
- **The earlier tests:** all 23 earlier runs keep their baseline counts.
- **Mutations:** 38 of 39 are caught on assertions. The 39th removes `is_instance_valid()`, and in Godot 4.7 that is
  equivalent: a freed reference compares equal to `null`.
- **Exercise checks:** all four fail on the starter, on assertions, and pass on the solution. They catch all ten typical
  wrong answers with the expected hint. Those wrong answers were made up; they are not observed ones.

**Measured cost** (`scripts/cost-turrets.sh`, Assignment 6's method: 60 warm-up and 300 timed frames, three fresh
processes per condition, `--fixed-fps 60`, the debug view off, Apple M4):

| Condition (3 turrets, 220 enemies) | Per turret per tick, run 1 | Run 2 | Budget |
|---|---|---|---|
| Idle, scanning every enemy every tick (the most work) | 69.3 µs (71.0, 65.5, 69.7) | 68.3 µs (70.0, 67.3, 67.3) | 100 µs |
| Engaged, holding targets and firing | 34.3 µs (138.8, 32.0, 31.7) | 32.0 µs (32.0, 34.3, 31.0) | 100 µs |

Three turrets in the worst case take about 0.2 ms of a 16.7 ms frame, about 1.2%. One process in run 1 measured
138.8 µs; it did not reproduce, and both runs are kept.

**Limits:**
- An idle turret scans every enemy every tick, with no spatial partitioning; the cost grows with turrets × enemies.
- Shots hit on the tick they are fired (Bao's choice), so the turret never leads a moving target and never misses.
- Ties go by spawn order. That is right in the game, but the X2 check does not test it (the tutorial's challenge
  adds it).
- Fire lasts a single tick. A target lost during Cooldown leaves the cooldown to run out (R6, Revision 2).
- The release ring (192 px) is wider than half the view, so in the debug view it can run off the screen.
- The new cards change seeded level-up offers. The earlier suites keep their counts, but some of the values they
  record changed.

## 3. Predicted learner challenges, and what has been observed

Bao's four predictions (CHANGE-BRIEF), set beside what the checks do with each mistake and what has been seen so far.
On 4 December no tryout had happened: "I have not completed an independent learner tryout, so the predicted mistakes
and claims about teaching effectiveness remain predictions." (Bao, FRICTIONAL)

**The tryout, 8 December 2026 (reported by Bao):**
- Who: someone who has not taken this course and has not learned Godot, so outside the learner of section 1.
- What: played the game, then did X1, X2, X3 and X5 in `teach/starter`. X4, the written explanation, was not done.
- Result: every check passed in the end.
- Where they got stuck, questions, their words: none reported.
- Bao: “He could understand it and completed the game normally.”
- Change made to the tutorial after the tryout (Bao's text, 8 December): three passages for someone using Godot for the first time: in section 2, which project to open, that F5 runs the whole project, to click the game window before using the scene keys, and where to run the check commands; before X1's steps, to save before running a check, that FAIL is the expected result on the unfinished starter and that a SCRIPT ERROR is not; and at the start of X4, that its explanation is a separate requirement from passing the code.
- Not recorded: the order of the exercises, how long each took, and whether a predicted mistake was made and corrected
  on the way.

| # | Prediction (Bao) | What the check does with it | Fresh-clone walkthrough (agent, no learner) | Tryout (a real person) | Matches? | Change made |
|---|---|---|---|---|---|---|
| 1 | The deploy condition written with `or` | `x1-condition-with-or` fails six of eight cases; the hint for the active-turret case is Bao's ("…misses the existing turret") | not seen: following the tutorial, the condition was written with `and` | no stuck point reported; the X1 check passed in the end | not known | none |
| 2 | `< 6` for "within 6 tiles" | `x2-boundary-left-out` fails only the exactly-6-tiles case, with Bao's boundary hint | not seen | no stuck point reported; the X2 check passed in the end | not known | none |
| 3 | The nearest enemy picked first, its life checked after | `x2-nearest-first-then-alive` fails the dead-enemy case | not seen | no stuck point reported; the X2 check passed in the end | not known | none |
| 4 | The two bonuses multiplied (3.12) | `x3-bonuses-multiplied` fails the both-cards case, with Bao's hint | not seen | no stuck point reported; the X3 check passed in the end | not known | none |

What the walkthrough did turn up, and the tutorial changes made for it (Bao's text, 4 December; `52562a1`):
- `can_deploy()` takes four parameters while X1 names three conditions; the tutorial now explains all four.
- The tutorial did not name the constants; it now says where they are.
- The import commands were macOS-only; the tutorial now gives the Project Manager route first.
- The target scene had no equal-distance pair; the sandbox now has one (key E).
- The challenge makes the learner's check files differ from the solution's; the tutorial now says that is expected.

Bao's own fresh-clone walkthrough (8 December, tag a9 at `2c2a702`): all five exercises and the challenge done, every
check passing at the end. It found that `run-teach-a9.sh` marks a finished starter WRONG; the tutorial now says the
script checks the unmodified package (`a0d7a61`).

"Not known" in the table: the tryout reported no stuck point and a passing check, but not whether the predicted
mistake was made and then corrected, so it neither confirms nor rules out a prediction.

**Still not known:** whether X4's answer shows that a learner understands why the conditions are checked together (X4
was not done); how a hint reads to a learner who gets one (no stuck point was reported, so no hint is known to have
been read); and whether the result holds for the learner this report names, or for more than one person.
