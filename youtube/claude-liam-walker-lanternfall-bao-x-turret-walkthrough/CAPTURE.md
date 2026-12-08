# CAPTURE — how the gameplay was recorded

All four takes are real engine runs of the film's source revision **cdcdffb** (`FILM-SOURCE-REVISION.txt`), driven by
scripted input. None is a human playtest. The repository's projects were never edited; every take ran on an isolated
copy.

## Engine, copy and output

- Godot **4.7.2.stable.official.ed1daf0bf**, `gl_compatibility` (OpenGL 4.1 on Metal, Apple M4).
- `capture/capture-film-takes.command` unpacks `git archive cdcdffb godot teach` into `capture/copy/`, changes only
  `window_width_override` / `window_height_override` from 1280 × 720 to **3840 × 2160** in each copy's
  `project.godot`, adds the drivers, imports each project once, then records each take and its dry run.
- The game's logical canvas is 640 × 360 with `stretch/mode="canvas_items"`: the engine draws the canvas at the window
  size, so Movie Maker writes **native 3840 × 2160** frames (pixel art at ×6, HUD text rendered at full size). No
  frame was upscaled afterwards.
- Movie Maker (`--write-movie … --fixed-fps 30`): offline rendering, one frame per engine iteration. It says nothing
  about real-time frame rate. The physics tick stays at 60 per second, two ticks per movie frame.
- The window takes no focus (`WINDOW_FLAG_NO_FOCUS`), so no real key reaches the game; `--always-on-top` makes it
  less likely to be covered (it still was, for 59 frames; see below). The drivers mute the master bus: the takes are silent and the film carries no game sound.

## Input

- `capture/film_driver.gd` (the game) and `capture/teach_driver.gd` (the teaching projects' release scene) send every
  key as an input event (`Input.parse_input_event`), flushed before the session's physics step. Movement uses the
  game's own actions (`move_left`, …). Events after Enter are keyed to game ticks.
- The drivers never move the courier, never set a state and never call a test shortcut. The fixtures they do apply
  are printed in the frame and listed in each beat's caption:
  - **turrets take:** the run's rng seeded with 7270 right after Enter and after R; the Turret Kit and two Turret
    Mount cards applied at the start (as `scripts/play-turrets.command` does); a 9999-HP wraith placed 60 px from the
    courier at tick 2350, and removed 60 ticks after no turret holds it, so it plays no part in the defeat. The take's
    own label is longer than the frame: its end ("removed 1 s after release") runs off the right edge. The beats'
    caption line carries the whole list.
  - **engineer take:** seed 7270 after Enter; a 9999-HP wraith held still on the turret from tick 750 until the turret
    is destroyed, then removed.
  - **release takes:** none. The release scene of `teach/starter` and `teach/solution`, arrow keys only.
- A level-up screen is held for 90 driver steps (1.5 s), then answered with the card key 1. A lost run is held for
  120 steps, then R.

## Dry runs and stale frames

Each take was repeated headless with the same driver (`capture/take-<name>-dryrun.jsonl`). macOS does not let an
occluded window draw, and Movie Maker then repeats the last picture. The first recording froze that way (the turrets
take from frame 520, the solution take from frame 1) while its logs were still right, and was thrown away. The drivers
now ask the window once per iteration whether it can draw; while it cannot, the whole tree is paused and the frame is
logged as `stale`. `tools/clean_take.py` drops those frames:

| Take | Rows | Stale | Used file | Rows = dry run | Frozen frames (`tools/check_take_frames.py`) |
|---|---|---|---|---|---|
| turrets | 2306 | 59 (2215–2273, after the restart) | `capture/clean/take-turrets.mov` (H.264 CRF 10) | 2247 = 2247, identical | 0 |
| engineer | 1215 | 0 | `capture/take-engineer.avi` | identical | 0 runs; 3 single frames with nothing moving (175, 274, 434), the same three as in the first recording of this take |
| starter-release | 480 | 0 | `capture/take-starter-release.avi` | identical | 0 |
| solution-release | 480 | 0 | `capture/take-solution-release.avi` | identical | 0 |

`check_take_frames.py` hashes every frame and fails a take when the log says the game moved and the picture did not
(two frames in a row in the game, any key press in a release scene).

In the cleaned logs, movie frame n is row n, at n / 30 s of the used file. The beat captions and `coverage.json`
use these frame numbers.

## The turrets route

Changed once before the final recording. In the first route the courier walked 24 tiles away, so all three turrets
were off screen when the wraith was released. The wraith was still following the courier when it died and dealt the
last hits. The final route stops the courier about 11 tiles from turret 3 (all three turrets in view, checked on
frames 1426–1471), removes the wraith after its release, and only then walks the courier away. Its defeat comes from
moths: 10 hits after the wraith was removed.

## Build id and hashes

- `coverage.json` `build_id` = SHA-256 of the text output of `git ls-tree -r cdcdffb -- godot teach` (every file's
  path, mode and blob hash at the film revision).
- `capture/takes.sha256`: SHA-256 of every take, raw and cleaned, and every log. The AVI and MOV files are not
  committed (size); their hashes are.

## Rebuild

```bash
bash capture/capture-film-takes.command
```

It prints `Done` only when every cleaned log matches its dry run and every take passes the frozen-frame check.
