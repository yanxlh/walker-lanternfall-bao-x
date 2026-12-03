@AGENTS.md

# Project context
- Engine: Godot 4.7 (`godot/project.godot:15`), build 4.7.2.stable.official.ed1daf0bf (`README.md:17`).
  Renderer `gl_compatibility` for desktop and mobile (`godot/project.godot:34-35`); nearest canvas filter
  (`godot/project.godot:33`); viewport 640 x 360 shown at 1280 x 720 (`godot/project.godot:19-22`).
- Main scene `res://game/main.tscn` (`godot/project.godot:14`). The session builds the world in code and creates the
  courier with `PlayerScript.new()` (`godot/game/session.gd:66`). The simulation is `tick()` (`godot/game/session.gd:125`),
  called from `_physics_process` (`godot/game/session.gd:115`) while the run is PLAYING, at `TICK_HZ = 60`
  (`godot/features/tuning.gd:4`). Seeded runs: `start_run(seed)` (`godot/game/session.gd:95`); test switches
  `test_mode` (`:28`) and `test_no_spawn` (`:30`); `step_ticks(n)` (`:121`).
- Enemies: `godot/features/enemies/enemy.gd`. Each walks straight at the courier in `step()` (`:40`); contact is
  `touches()` (`:28`). The session keeps them in `enemies` (`godot/game/session.gd:45`), moves them in
  `_step_enemies()` (`:313`) and removes them only through `damage()` (`:228`). At most `MAX_ENEMIES = 220`
  (`godot/features/tuning.gd:66`). Nothing in the game decides for a character the player does not control.
- Weapons fire in `_step_weapons()` (`godot/game/session.gd:264`); `aim_dir()` (`:244`) aims the Beam at the nearest
  enemy.
- Game state: `godot/game/game_state.gd`, the states (`:6`) and the `ALLOWED` table (`:8`); only `go()` (`:19`) and
  `restart()` (`:28`) change it. MENU is drawn by `godot/ui/hud.gd:51,100`; Enter starts a run from MENU
  (`godot/game/session.gd:379`).
- Cards: `godot/features/progression/progression.gd`: `CARD_TEXT` (`:10`), `eligible_cards()` (`:81`), `apply()`
  (`:115`). `offer_cards()` (`:97`) shuffles with the run's rng, so a new card changes the offers for a seed.
- Input actions are made in code in `_ensure_inputs()` (`godot/game/session.gd:408`) and handled in
  `_unhandled_input()` (`:376`). T and F5 are free; F3 and F4 are taken (`:414-415`).
- The player's state machine (Assignment 7) is `godot/features/player/player.gd`: `STATES` (`:22`), the dash table
  `DASH_TRANSITIONS` (`:24`), `current_state()` (`:175`), `_show()` (`:211`), `_step_dash()` (`:133`), `take_hit()`
  (`:226`). Its clips are in `res://features/player/courier_visual.tscn` and `res://animations/courier_clips.tres`.
- The hurt tint puts a ShaderMaterial on the courier (`godot/effects/hurt_tint_presentation.gd:17`).

## Check commands
Every check runs through `scripts/run-test.sh <test-file.gd> <fps|realtime> [timeout-seconds]`. The project comes from
`GODOT_PROJECT`, default `godot` (`scripts/run-test.sh:7`); a number adds `--fixed-fps N`; the log is
`logs/<project>_<test>_<rate>.log`. Exit 1 on a failing suite, a hang (124), `SHADER ERROR`, `SCRIPT ERROR` or a
resource-load failure (`scripts/run-test.sh:42-44`); `scripts/check-run-test.sh` checks the wrapper itself.

The game, tests in `godot/tests/`:
- One suite: `./scripts/run-test.sh test_logic.gd 60` (`godot/tests/test_logic.gd`).
- Every earlier run at its pinned rate: `./scripts/run-all-a7.sh <out-dir>` (`scripts/run-all-a7.sh:5-10`): 23 runs.
  `test_audio.gd` realtime; `test_hurt_tint`, `test_courier_pin_input` and `test_dash_edges` at 30, 60 and 144; the
  rest at 60. Baseline: `evidence/assignment-9/baseline/RUN.txt` (668 checks over 17 suites, all exit 0).

The solution, checks in `teach/solution/tests/`:
- `GODOT_PROJECT=teach/solution ./scripts/run-test.sh check_deploy.gd 60` (`teach/solution/tests/check_deploy.gd`, X1)
- `GODOT_PROJECT=teach/solution ./scripts/run-test.sh check_target.gd 60` (`teach/solution/tests/check_target.gd`, X2)
- `GODOT_PROJECT=teach/solution ./scripts/run-test.sh check_damage.gd 60` (`teach/solution/tests/check_damage.gd`, X3)
- `GODOT_PROJECT=teach/solution ./scripts/run-test.sh check_release.gd 60` (`teach/solution/tests/check_release.gd`, X5)

The starter, the identical check files in `teach/starter/tests/`:
- `GODOT_PROJECT=teach/starter ./scripts/run-test.sh check_deploy.gd 60` (`teach/starter/tests/check_deploy.gd`, X1)
- `GODOT_PROJECT=teach/starter ./scripts/run-test.sh check_target.gd 60` (`teach/starter/tests/check_target.gd`, X2)
- `GODOT_PROJECT=teach/starter ./scripts/run-test.sh check_damage.gd 60` (`teach/starter/tests/check_damage.gd`, X3)
- `GODOT_PROJECT=teach/starter ./scripts/run-test.sh check_release.gd 60` (`teach/starter/tests/check_release.gd`, X5)

Every check passes on the solution and fails on the starter on an assertion, printing the message from the exercise
plan (`CHANGE-BRIEF.md`, "Exercise plan — BAO"). A `SCRIPT ERROR` on the starter is a failure for the wrong reason.
X4 is the tryout, not a check. `teach/` is built in Step 3; until then these six commands have no files to run.

Import each project once after a clone or a new asset:
`/Applications/Godot.app/Contents/MacOS/Godot --headless --path <godot|teach/solution|teach/starter> --import`.
Inject input with `Input.parse_input_event()`; `Input.action_press()` never reaches `_input` or `_unhandled_input`.

# Current change
@CHANGE-BRIEF.md

# Ownership
- Bao's, and agents do not edit them: the learning objectives, the exercise designs and the predicted learner
  challenges (the sections of `CHANGE-BRIEF.md` marked BAO), and the tutorial's prose in `teach/TUTORIAL.md`. An agent
  may review the tutorial and suggest an edit; Bao decides, and an adopted edit is recorded in SOURCES.md.
- Bao makes every design decision, gives every verdict and every human check, and approves each step before it is
  made. An agent never records a human check as done, and never invents a learner, a tryout or a learner's words.
- `teach/starter/` never holds solution code. The parts the learner writes are stubs that parse and run and return
  the default the exercise plan names. A check is never changed to pass on the starter or to fail on the solution.
- `teach/` holds only greybox shapes and code a learner may reuse; no game art, sound or generated asset.
- Bao hand-wrote the shaders. An agent never edits, creates, renames or deletes any file in `godot/shaders/`,
  `.uid` files included.
- Clips live as resources in `godot/animations/` or in the scene that owns them, and are never built in code at
  runtime.

# One authority
Exactly one writer for each piece of state. Never add a second writer to something that already has one.
- Game state: only `game_state.gd` `go()` and `restart()`. A turret never writes game state, enemy positions or the
  courier, and deals damage only through `session.damage()` (CHANGE-BRIEF R9).
- A turret's state, target and barrel angle: only its own decision step, once per simulation tick inside `tick()`,
  only in PLAYING (R8).
- `Body`, `Rig` and every rig part (`courier_visual.tscn`): only the AnimationPlayer, through its clips; only
  `player.gd` `_show()` calls `play()` and `seek()` (`player.gd:217-218`) and sets the facing (`player.gd:215`).
- The courier's `modulate` (blink): only `player.gd:112`. Its `material`: only the hurt-tint presentation.
- The debug view reads turret state and draws it; it never writes anything the tests assert.

# Godot 4 names
Use Godot 4 names for 4.7 only. Confirmed here (`evidence/assignment-9/headless-facts/probe.log`):
- `angle_difference(from, to)` returns the short-way difference in (-PI, PI]: 179° to -179° is +2°. `rotate_toward()`,
  `wrapf()`, `deg_to_rad()` and `rad_to_deg()` exist. `deg2rad()` is Godot 3 and fails to parse.
- Godot 4.7 has no decision state machine and no behaviour tree class: `AnimationNodeStateMachine` exists and blends
  animations; `BehaviorTree` and `StateMachine` do not.
- Animation: `Animation.loop_mode`, not a boolean `loop`; `AnimationMixer.speed_scale`, not `playback_speed`.
If unsure a method or property exists in 4.7, say so instead of guessing.

# Sessions and git
- Git: read-only commands (`status`, `diff`, `log`, `show`) at any time. Commit only on `assignment-9`, one completed
  step per commit. Never push, tag, reset, rebase, force or rewrite history; Bao pushes.
- After every agent session: read the final `result` event in the session's `.jsonl` (it records a `--max-turns`
  stop and any permission denials; stop if `is_error` or not `success`); a desktop session has none, so run
  `python3 -I scripts/session_check_a7.py <session.jsonl> <base> <out.json>`. Then read `git status` and `git diff`.
  `git diff --stat godot/shaders/` must print nothing; read `git diff teach/starter/` for solution code.
- A session that ended early: rerun every check before committing its work.
- Resuming an interrupted session: do not continue it. Re-run the tests to establish what is true, read
  `git status --short`, `git diff` and `git log --oneline -10`, and start a new session that states what is done and
  what is not. Bao records the interruption in FRICTIONAL.md.

# Headless facts
- `godot` is not on the PATH on this Mac; the wrapper falls back to `/Applications/Godot.app/Contents/MacOS/Godot`.
- The suites rewrite the tracked `evidence/*.json` on every run. When only `utc`, object IDs and `real_seconds`
  change, restore them with `git checkout -- evidence/*.json`; keep the run's copies with its evidence.
- `--fixed-fps N` keeps 60 physics ticks per game second: 2 per frame at 30, 1 at 60, 0 or 1 at 144
  (`evidence/assignment-5/headless-facts/`).
- A headless run draws nothing (`frame_post_draw` 0 times in 30 frames,
  `evidence/assignment-7/headless-facts/probe.log`): whether the debug view reads is a human check.
- Rendered captures need a window, which Bao starts.

# Out of scope
- The courier's movement, collision and input; enemy movement (straight at the courier); the game-state authority;
  earlier effects and animations; earlier tests and their counts. The turrets, the Engineer, the new cards and the
  courier choice add rules; they change none of these.
- `godot/shaders/`, the Assignment 6 effects (`godot/effects/`), audio, the A3 and A5 scenes.
- Every committed or generated asset as it is. No hand-written `.import` file, no invented UID.
- Existing tests and pins. New checks go in new files; a pin changes only in its own commit, with the reason.
- Presentation code may read game state; it never writes it.
- Paid tools and credentials.

# Unconfirmed
- The card names "Turret Kit" and "Turret Mount" are working names; the damage cards are Reinforced Ammo and Overload Core
  (CHANGE-BRIEF Revision 2).
- The A9 due date (Canvas).
- The release ring (192 px) is wider than half the view's height (180 px, `godot/features/tuning.gd:65`); whether the
  debug view stays readable is a human check.
