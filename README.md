# walker-lanternfall-bao-x — Lanternfall

**CSYE 7270 · Assignments 2, 3, 5, 6, 7, 8 and 9 · Bao Xing**

A lamp-headed courier is trapped in a fog-bound midnight market, and the light on his shoulders is his only weapon. Keep moving, grow the light, and survive three minutes until the fog lifts.

This is an **asset slice**, not a finished game: a playable Godot scene that proves generated art, sound effects and music work together. It is a small survivors-like — you only move; the Beam and the Lamp-Moths fire on their own; enemies drop lamp-oil gems; level-ups offer branching cards; maxing both weapons unlocks the **Sunflare Lighthouse** evolution.

![the running game with generated assets](evidence/screens/sb-P6.png)

## Started from

A **blank Godot 4.7.2 project**. The protagonist concept is carried over from my Assignment 1, [yanxlh/walker-jumpman-bao-x](https://github.com/yanxlh/walker-jumpman-bao-x), itself an extension of [nikbearbrown/walker-jumpman](https://github.com/nikbearbrown/walker-jumpman). No files from either are included.

## Run it

- Engine: **Godot 4.7.2.stable.official.ed1daf0bf** (GL Compatibility). Tested on macOS 26, Apple M4 Pro.
- macOS: double-click [`walker-lanternfall.command`](walker-lanternfall.command) (expects Godot in `/Applications`). On the first run it imports the assets, then starts the game.
- Anywhere else: import once, then run — `godot --headless --path godot --import --quit` then `godot --path godot` — or open `godot/project.godot` in the Godot editor (which imports automatically). **Without the import step a fresh clone runs with placeholder shapes and no sound.** All assets are committed; nothing is downloaded at run time.

## Controls

| Action | Keyboard | Gamepad |
|---|---|---|
| Start | Enter / Space | A |
| Move | WASD / arrow keys | left stick |
| Dash (after the Courier's Dash card) | Shift / Space | B |
| Pick a level-up card | 1 / 2 / 3, or ← → + Enter | d-pad + A |
| Pause / resume | Esc / P | Start |
| Restart | R | Y |
| **Mute everything / music only / effects only** | **M / 9 / 0** | — |
| Show the hurtbox | F3 | — |
| Enter the Assignment 3 three-asset room | F4 | — |

The HUD always shows `MUSIC on/off  SFX on/off`. The game is fully playable muted: every sound has a visual (hit flash + knockback + HP bar, gem flight, paused card screen, evolution banner, result panel).

## What this slice proves

- **Design before generation.** CONCEPT, STORYBOARD, CHARACTER-SHEET and CHANGE-BRIEF were committed and tagged [`design-v1`](https://github.com/yanxlh/walker-lanternfall-bao-x/releases/tag/design-v1) (2026-09-28 15:21 EDT) before the first generation; `scripts/audit_repo.py --stage final` checks that every generation sidecar is newer than the tag. Later changes are appended as dated **Revisions**.
- **Generated art in the scene:** a 10-pose courier sheet, two 2-frame enemies, a seamless ground tile, a broken-up market of stalls, noodle carts, lantern posts, crates, puddles and leaves, three weapon effects and a pickup — 14 sprites from FLUX.1-schnell, run locally, reduced to game size and locked to two fixed palettes.
- **Sound tied to events, once per event:** 7 effects (Stable Audio Open) triggered only by game signals and throttled by a pure `SfxGate` (cooldowns, voice caps, once-per-run).
- **Seamless music:** a 20 s night-market loop plus a Sunflare layer of exactly the same length (MusicGen), cut on beats with a crossfaded seam; pause muffles and ducks it, level-up ducks it, lose/win fade it out while the stinger plays.
- **Sound never drives the game:** a full seeded run with every stream removed and the master bus muted ends in exactly the same state as a run with sound (`test_audio.gd::independence`).

## Checks

```bash
cd godot && godot --headless --path . --import --quit && for s in logic gameplay audio; do godot --headless --path . --script res://tests/test_$s.gd || break; done
```

| Check | What it proves | Evidence |
|---|---|---|
| `godot/tests/test_logic.gd` | state machine, upgrade cards and evolution, SFX gate rules | `evidence/logic.json` |
| `godot/tests/test_gameplay.gd` | movement, facing, poses, weapons, level-up queue, hurt i-frames, win/lose, restart, missing-art fallback, HUD text, hurtbox on the generated torso | `evidence/gameplay.json` |
| `godot/tests/test_audio.gd` | once-per-event SFX, bursts, held/rapid input, music duck/filter/fade, restart during fade, sound-independence | `evidence/audio.json` |
| `gen/checks/palette_check.py` | every sprite: exact size, binary alpha, palette only; enemy/ground contrast | `evidence/palette-check.json` |
| `gen/checks/loop_check.py` | music wrap point has no click or gap; layer length = base length | `evidence/loop-check.json` |
| `scripts/audit_repo.py --stage final` | no MP3/MP4/big files/caches/keys; every CHANGE-BRIEF asset exists; generation after `design-v1` | `evidence/repo-audit.json` |

Python checks run with the generation environment: `gen/.venv-audio/bin/python gen/checks/palette_check.py`, etc. (setup in `gen/requirements-*.txt`, Python 3.12 via uv).

## Assignment 3 — three Blender assets

Assignment 3 adds three simple, metre-scale assets for Lanternfall's midnight
market. All three were built through the Blender MCP (`mcp-for-blender` 2.1.9)
in a running Blender 5.2.2, one `execute_blender_code` call per object. Each
has its own `.blend` source, the saved MCP calls as a build script, and a
binary glTF export:

| Asset | Purpose | Size W × D × H | Visible primitives / triangles |
|---|---|---:|---:|
| Lantern Gate | entrance landmark and static blocker | 1.20 × 0.80 × 2.85 m | 6 / 88 |
| Supply Stack | market-stall obstacle | 1.20 × 0.80 × 1.10 m | 3 / 68 |
| Lamp-oil Shrine | upgrade-area collectible landmark | 0.80 × 0.80 × 1.45 m | 3 / 60 |

Press **F4** from the 2D game to enter their shared 3D room (floor, moon light,
two practical lights and one camera). Use WASD/arrows to drive the orange
courier stand-in around the assets, **Q / E** (or right-drag) to orbit the
camera, **R / F** to tilt it (down to 50° below the floor, which then hides its
mesh so the undersides show), **Z / X** or the wheel to zoom, **F3** to request
the collision overlay and Esc to return. Only the gate is a blocker; its two `-convcolonly` meshes import
on named physics layer 3 (`market_prop`).

![the three Assignment 3 assets running together](evidence/a3/a3-assets-room.png)

*Captured 2026-10-13 from the script-route build. The MCP rebuild has the same
parts and sizes; only the shrine's gem has since been turned 20°.*

`tools/blender/build_<asset>.py` holds every MCP call for that asset, verbatim
and in order. Run headless, the gate and stack scripts reproduce the committed
GLBs byte for byte:

```bash
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 1 --python tools/blender/build_lantern_gate.py
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 1 --python tools/blender/build_supply_stack.py
/Applications/Godot.app/Contents/MacOS/Godot --headless --path godot --import
gtimeout 120 /Applications/Godot.app/Contents/MacOS/Godot --headless --path godot --script res://tests/test_a3_assets.gd --fixed-fps 60
gtimeout 120 /Applications/Godot.app/Contents/MacOS/Godot --headless --path godot --script res://tests/test_lantern_gate.gd --fixed-fps 60
gtimeout 120 /Applications/Godot.app/Contents/MacOS/Godot --headless --path godot --script res://tests/test_a3_camera.gd --fixed-fps 60
```

**The Lamp-oil Shrine's source is `blender/a3/oil_shrine.blend`, not its
script.** Its `OilGem` was rotated 20° around Z by hand in Blender (Rotation
applied) after the MCP build, and the GLB was re-exported with File > Export.
`build_oil_shrine.py` rebuilds only the pre-edit version and would overwrite
that edit. To change the shrine, edit the `.blend` and export again (glTF
Binary, +Y Up, Apply Modifiers, materials exported).

The scripts from before the MCP connected are kept in
`tools/blender/script_route/`; they write the same output paths.

The three-asset suite reports **17/17 PASS**: imported size and floor origin,
+Y height, unit scale, primitive and triangle budgets, exact material names,
shared-room placement and a caught/restored non-unit-scale mutation. The gate's
separate collision suite reports **14/14 PASS**, and the orbit-camera suite
(A3-R3) **9/9 PASS**. The earlier Assignment 2
suites remain **122/122 PASS** (all re-run 2026-10-14 after the hand edit).
Build logs: [`evidence/a3/mcp/`](evidence/a3/mcp/).

## Read in this order

1. [CONCEPT.md](CONCEPT.md) — the game, pillars, art/audio/music direction, and revisions R1–R7 (aiming, pixel art, XP, map, HP growth and cards, solid props, broken-up map, art references in words)
2. [STORYBOARD.md](STORYBOARD.md) — nine panels, and the storyboard-vs-game comparison
3. [CHARACTER-SHEET.md](CHARACTER-SHEET.md) — silhouettes, facing, poses, hurtbox, palette, and the sheet-vs-game comparison
4. [CHANGE-BRIEF.md](CHANGE-BRIEF.md) — asset list, event→sound map, music behaviour, predictions and how they turned out
5. [ASSET-LOG.md](ASSET-LOG.md) — every generation, accepted or rejected, with prompts, seeds and edits
6. [SOURCES.md](SOURCES.md) — models, exact revisions, licences, tools, who contributed what, and how to re-run any logged generation
7. [TEST-REPORT.md](TEST-REPORT.md) — automated checks and my two playtests
8. [FRICTIONAL.md](FRICTIONAL.md) — the daily diary of what I wanted, what came back, what I decided

## Known limitations

- The fog-wraith has the lowest measured contrast against the ground (0.03) and the courier is small (≈20 px on a 360 px screen); both were readable in my muted playtest, but they are the first things to revisit.
- Music loops are 20 s (MusicGen's 30 s limit), so a 3-minute run hears the loop 9 times.
- One map, two weapons, one evolution, no saving; balance is only roughly tuned (my playtests and scripted bots).
- Gamepad support exists but is untested; on the card screen the left stick can skip several cards.
- The A3 room uses a labelled orange stand-in instead of the 2D courier because
  the cumulative game is otherwise 2D. Bao's first owner playtest covered the
  earlier one-gate room and found no visual/collision problem. The final
  three-asset room was checked by Bao on 2026-10-15 from the front, behind and
  below with the orbit camera (TEST-REPORT). The required Blender hand edit is complete:
  `OilGem` was rotated 20° around Z, Rotation was applied, and the file was saved.
- From below, the Supply Stack's barrel cap shares a plane with the lower
  crate's underside (z-fighting). Bao's look: visible only at very low angles,
  basically invisible from a normal game view. Fix, not yet made: barrel 0.60 m
  tall at z = 0.80.
- In Godot the lanterns and the gem draw pale yellow and the orange lamp light
  tints the Supply Stack red; Bao accepted this as consistent.

## Film

### Assignment 3 — Lanternfall in 3D, Taken Apart

A 4K landscape teardown of the three Blender props, made with the godot-gamedev skill + walker modifier (6 min 02 s).
It shows the brief, the MCP route, one plan Bao approved, Blender's own window during the build calls (a labelled
film re-run), Bao's hand edit (not recorded live; before/after and the measured check), the headless numbers beside
the brief, the gate blocking in the running room, the orbit camera from behind and below, Bao's look, what Claude got
wrong, and who did what.

| | |
|---|---|
| File | `claude-liam-walker-lanternfall-bao-x-a3-gamedev.mp4` (3840 × 2160, 30 fps, H.264 + AAC, 35,380,091 bytes) |
| Link | https://drive.google.com/file/d/18uATsiaC6W5U8WSwVLngP1uRZnvHrw56/view?usp=drivesdk |
| SHA-256 | `0517f3e0c65f977b1324467eacb84054b7e3f7e477d817c258fd27aaeb92a87b` |
| Source revision shown | `c0dba4c000330c4b770c4244ad85cde2d55d3440` (`godot/` is unchanged since) |

Beat sheet, script, prompts, evidence ledger, capture method and checks:
[`youtube/claude-liam-walker-lanternfall-bao-x-a3-gamedev/`](youtube/claude-liam-walker-lanternfall-bao-x-a3-gamedev/README.md).

### Assignment 2 — Lanternfall, Taken Apart

**Lanternfall, Taken Apart** — a 4K landscape teardown made with the godot-gamedev skill + walker modifier (9 min 44 s).

| | |
|---|---|
| File | `claude-liam-walker-lanternfall-bao-x-gamedev.mp4` (3840 × 2160, 30 fps, H.264 + AAC, 322.6 MB) |
| Link | https://drive.google.com/file/d/1gTWvQ8B_j_6DBn81V0L9I-onbXgtg0nU/view?usp=sharing |
| SHA-256 | `585a89d4a1818588e659e20b69f835176d490790bf03f49efec30b5538ddc779` |
| Source revision shown | `8a6f9881e0e2858e523d22bb09f1a423695f04e1` (`godot/` is unchanged since) |

Beat sheet, script, prompts, evidence ledger, capture method and checks: [`youtube/claude-liam-walker-lanternfall-bao-x-gamedev/`](youtube/claude-liam-walker-lanternfall-bao-x-gamedev/README.md). The video file itself is not in git. The link was opened without signing in on 2026-10-06; Google Drive lists the file at 322,567,779 bytes, the same size as the export.


## Particle-effects working revision — 29 October 2026

The current working game adds small sparks on weapon hits, a larger gold celebration on level-up, and a short trail when the courier actually moves. The historical `defeat_sparks.tscn` filename now serves hit feedback, including nonlethal hits. Damage, movement, progression and controls retain their original rules.

Run `scripts/play-particles.command` from Finder, or launch `godot --path godot`. Enter starts, WASD/arrows move, 1/2/3 choose upgrade cards, P pauses, and R restarts. The independent fixtures are `godot/previews/defeat_sparks_preview.tscn` and `godot/previews/lantern_trail_preview.tscn`; they are not gameplay captures.

The old film linked above describes Assignment 2 and does not demonstrate this working revision. Playtest verdicts, tuning captures, windowed play checks, CPU/GPU measurement and the process-shader study are recorded in `TUNING.md` and the 29 October sections of `TEST-REPORT.md`. GPU time is unreadable under this renderer on the test Mac; see `evidence/assignment-6/cost/COST-REPORT.md`.

Particle film (godot-gamedev + walker, source revision c3e1273): `youtube/claude-liam-walker-lanternfall-bao-x-particles-gamedev/`. The rendered file `claude-liam-walker-lanternfall-bao-x-particles-gamedev.mp4` (3840 × 2160, 8:08, SHA-256 `4d4d590039ff8a6dfd26571018120ecec9be324a7a8b1df16cb923020eeb6417`) is not in git. Film link: https://drive.google.com/file/d/1aPkXNgsLPQ3GEAFGbAmCPiJ9GEIpiywS/view (uploaded 2026-10-29; sharing verified as Anyone with the link — Viewer; opened without signing in on 2026-10-29, where Drive's player lists 8:08, the corrected master). Bao watched and listened to the whole final export (8:08) on 2026-10-29 and found no problem.

## Assignment 5 — shaders, materials and the Godot shading language (30 October 2026)

Engine and renderer as above: Godot 4.7.2, GL Compatibility. Built on this repository after `a6`.

**What it adds**

- **In the game:** after an accepted hit the courier turns yellow and fades back as the 48-tick protection runs out. The hand-written `canvas_item` shader is `godot/shaders/hurt_tint.gdshader`; the read-only driver `godot/effects/hurt_tint_presentation.gd` sets `hurt_amount` from `player.iframes` and the run state. Damage, movement, timing and the existing red blink are unchanged.
- **In 3D:** `godot/a5/material_room.tscn` inherits the A3 room and puts two ShaderMaterials of one hand-written spatial shader, `godot/shaders/cobblestone_surface.gdshader`, on the floor (an 8 × 8 PlaneMesh in this scene only) and the stand-in. Texture: Poly Haven Cobblestone Floor 08, CC0 (`godot/assets/textures/cobblestone_floor_08/ATTRIBUTION.md`).
- **The `source_color` experiment:** `godot/a5/hint_experiment/hint_experiment.tscn`, two unshaded quads sampling one 3 × 1 grey PNG with and without the hint.
- **The language study:** `godot/shaders/standard_generated.gdshader`, generated by the editor from a StandardMaterial3D in `godot/a5/scratch/`; nothing in the game uses it.

**Run it**

- The hurt tint: run the game as above and let an enemy touch the courier.
- The material room: `godot --path godot res://a5/material_room.tscn`, or open it in the editor and press F6. Q/E orbit, R/F tilt, Z/X zoom, right-drag orbits, the wheel zooms.
- The hint experiment: `godot --path godot res://a5/hint_experiment/hint_experiment.tscn`.

**Checks** (all through `scripts/run-test.sh`; results in the A5 section of [TEST-REPORT.md](TEST-REPORT.md))

```bash
./scripts/run-test.sh test_hurt_tint.gd 30
./scripts/run-test.sh test_hurt_tint.gd 60
./scripts/run-test.sh test_hurt_tint.gd 144
./scripts/run-test.sh test_materials.gd 60
```

The ten earlier suites run as listed in `CLAUDE.md`. Windowed captures: `godot/tests/capture_hurt_tint.gd` and `godot/tests/capture_a5_materials.gd` (modes in their headers).

**Read**

[CHANGE-BRIEF.md](CHANGE-BRIEF.md) (specification and dated revisions), [CLAUDE.md](CLAUDE.md), [godot/MATERIALS.md](godot/MATERIALS.md) (material audit), [LANGUAGE-NOTES.md](LANGUAGE-NOTES.md), [TEST-REPORT.md](TEST-REPORT.md), [FRICTIONAL.md](FRICTIONAL.md), [SOURCES.md](SOURCES.md).

**Known limitations**

- The F3 debug collision arc is drawn by the courier, so it is tinted yellow during protection too (accepted; `player.gd` is out of scope).
- Under Compatibility the hint experiment shows the same 64/128/192 on both quads; the difference `source_color` makes in Forward+ or Mobile is predicted, not measured here.
- The tint follows the game's tick count, so under `Engine.time_scale` it lasts 0.8 s of unscaled time, like the i-frames.
- The A3 room's ambient source is Sky with no sky resource; measured, it lights the room like the Colour source. It was left as A3 had it.
- Import settings were set by a script on Godot-generated `.import` files, not in the Import dock; the DirectX normal map is imported only for calibration and is unused at runtime; lossless imports keep the textures uncompressed in VRAM.
- After the editor conversion, the scratch scene's textures load from `.godot/imported/` rather than the source PNGs; it is a study scene only.

**Film:** “Lanternfall, Shaded” (godot-gamedev + walker, source revision `4246f94`): `youtube/claude-liam-walker-lanternfall-bao-x-shaders-gamedev/`. The rendered file `claude-liam-walker-lanternfall-bao-x-shaders-gamedev.mp4` (3840 × 2160, 10:57, SHA-256 `c6f001c100758306c45d279ee52ed207d43900db72e001b7328d1fa99e50a1b7`) is not in git. Film link: https://drive.google.com/file/d/1OrMAd0rjbFPE_YxJnqdJIA_WRuu7EQIF/view (opened without signing in on 2026-11-01; Drive's player lists 10:57). Bao watched and listened to the whole final export on 2026-11-01.

## Assignment 7 — animation with Claude and Godot (13 November 2026)

Engine and renderer as above: Godot 4.7.2, GL Compatibility. Built on this repository after `a5` (branch `assignment-7`).

**What it adds**

- **Two clips on one AnimationPlayer**, both driven by the courier's state machine in `godot/features/player/player.gd`:
  - `walk`, a looping **sprite** cycle: a Sprite2D slicing `pc_sheet.png` (10 x 1 cells of 32 px) with a discrete frame track, cells 2 and 3, 8 ticks each.
  - `dash`, a one-shot **cutout rig**: head, arm, coat and legs cut as region rectangles of cell 2, under Hips, Chest and Neck pivots, keyed on position and rotation at every phase boundary (startup 4, active 10, recovery 6 ticks; revision r1, changed from 6 / 10 / 12 and kept by Bao).
- `godot/features/player/build_courier_visual.gd` builds both from the brief and saves `godot/features/player/courier_visual.tscn` and `godot/animations/courier_clips.tres` with ResourceSaver; the game loads the saved files.
- **The dash**, as Bao specified it: unlocked by a new level-up card, Courier's Dash; Shift / Space / B; 55 px at 330 px/s; not invincible; a 60-tick gap after every dash.
- The courier used to draw itself in `_draw()`; it now shows the same cells through the Sprite2D. The pin and a Movie Maker replay show the switch changed nothing on screen.

**Run it**

- Play normally: the card appears among the level-up offers.
- Try the dash straight away: `scripts/play-dash.command` (the dash is unlocked at the start of every run), or `scripts/play-dash.command slow` for `--time-scale 0.25`.

**Checks** (all through `scripts/run-test.sh`; results in the A7 section of [TEST-REPORT.md](TEST-REPORT.md))

```bash
./scripts/run-test.sh test_courier_pin.gd 60      # pin of what the courier showed before the change
./scripts/run-test.sh test_courier_pin_input.gd 60   # the same through real input and the real loop; also at 30 and 144
./scripts/run-test.sh test_courier_clips.gd 60    # read-back of every clip against the brief
./scripts/run-test.sh test_courier_states.gd 60   # state machine structure
./scripts/run-test.sh test_dash_edges.gd 30       # dash rules at every phase boundary; also at 60 and 144
python3 -I scripts/mutation-a7.py evidence/assignment-7/mutations/mutations.json
```

Frame strips (Bao runs them): `scripts/capture-strip.command watch dash`, `scripts/capture-strip.command dash r2`, `scripts/capture-strip.command walk r1` (preview `godot/previews/courier_preview.tscn`, 30 fps). Movie Maker replays: `godot/tests/capture_courier.gd` (`--scenario pin|walk|dash`, command in its header), clip strips: `godot/tests/capture_courier_clip_strip.gd`, strips and pixel comparison: `scripts/courier_frames.py`.

**Read**

[CHANGE-BRIEF.md](CHANGE-BRIEF.md) (the A7 contract and its revisions), [CLAUDE.md](CLAUDE.md), [TUNING.md](TUNING.md) (A7 section), [TEST-REPORT.md](TEST-REPORT.md), [prompts/assignment-7.md](prompts/assignment-7.md), [godot/assets/art/ATTRIBUTION.md](godot/assets/art/ATTRIBUTION.md), [CONTRIBUTIONS-assignment-7.md](CONTRIBUTIONS-assignment-7.md), [SUBMISSION-assignment-7.md](SUBMISSION-assignment-7.md).

**Film:** “Lanternfall in Frames” (godot-gamedev + walker, source revision `5f09b7f`): [`youtube/claude-liam-walker-lanternfall-bao-x-animation-gamedev/`](youtube/claude-liam-walker-lanternfall-bao-x-animation-gamedev/README.md). The take it shows was recorded by Bao. The rendered file `claude-liam-walker-lanternfall-bao-x-animation-gamedev.mp4` (3840 × 2160, 8:51, SHA-256 `3ce7f3f2579b8acad07f1a9155b1bbcc5cca062049ca56b2f7663595aa2b131b`) is not in git. Bao watched the whole final export on 20 November 2026: "Watched it. Good." Film link: https://drive.google.com/file/d/18xYxRfM-5jnPmh7SeFib45umr0IbmMC_/view (Google Drive; opened without signing in on 22 November 2026, where Drive lists the file at 100,385,291 bytes, the same size as the export).

**Known limitations**

- The rig is cut from one 32 px cell, so at the strongest lean (active frames) a gap opens between the coat and the legs in the clip strip.
- The phase table is r1 (4 / 10 / 6), asked for and kept by Bao; no reference dash was measured.
- Adding the card changes which cards a seeded run is offered; no existing test pinned the offers.
- No dash sound and no cooldown display on the HUD.
- Revision r2 outlines the rig's coat and legs (`#4A5A80`). The sheet draws the back of the coat in dark ink, the colour of the slate's cracks, so on dark ground the outline there can read as a line a few pixels off the coat. The walk sprite has no outline.

## Assignment 8 — final project pitch film (23 November 2026)

The pitch for the final project, **Lanternfall: First Delivery**, is in [`pitch/`](pitch/): the film's README with the link and checksum, [PROJECT-BRIEF.md](pitch/PROJECT-BRIEF.md) (the seven answers, what exists today and what will exist), the beat sheet, the build prompt, sources, gate reports and FRICTIONAL. `godot/` is unchanged from tag `a7`.

## Assignment 9 — teach one game-AI technique (30 November – 4 December 2026)

Engine and renderer as above: Godot 4.7.2, GL Compatibility; built on this repository after `a8` (branch
`assignment-9`). The machine these runs were made on reports itself as a MacBook Air, Apple M4, 16 GB (`system_profiler`).

**What it adds**

- **Turrets with a finite state machine**, a character the player does not control: Idle, Track, Fire and Cooldown.
  - A turret picks the nearest living enemy within 6 tiles (1 tile = 24 px) and keeps it until it dies or goes beyond
    8 tiles (hysteresis).
  - It turns at most 4° per tick, fires when within 6°, and waits 45 ticks between shots.
  - Its shots deal 2, plus 20% and 30% with the cards Reinforced Ammo and Overload Core (added together).
  - It has 6 HP and loses them to touching enemies.
  - It decides once per simulation tick, only while the run is PLAYING.
  - The logic is `godot/features/turrets/turret_brain.gd`; deploying is `turret_deployer.gd`.
- **Deploying with T:**
  - The Lamp-Head unlocks it with the Turret Kit card.
  - It needs the courier alive, 300 ticks since the last deploy, and fewer turrets than the cap.
  - The cap starts at 1 and rises to 3 with Turret Mount cards.
- **The Engineer**, a second courier chosen on the post office screen (left / right on the menu, Enter starts; the
  Lamp-Head is the default). 14 HP, 72 px/s, deploys from the first tick, keeps the Beam, and never sees the Turret Kit
  or the dash card. Its sprite sheet and the turret's sprite are new FLUX.1-schnell art (`ASSET-LOG.md`, ART-PC-02 and
  ART-TU-01, Bao's picks).
- **F5, the turret debug view:** each turret's 6-tile and 8-tile rings, a line to its target, its state and HP. It is
  off at the start of every run.
- **The teaching package in [`teach/`](teach/):**
  - two standalone Godot projects, `teach/starter/` and `teach/solution/` (greybox, MIT licence);
  - four exercise checks;
  - [the tutorial](teach/TUTORIAL.md) (Bao's), [the debugging guide](teach/DEBUGGING.md) and
    [the report](teach/REPORT.md).

**Run it**

- Play: start the game as above; on the menu, right then Enter plays the Engineer.
- Try turrets as the Lamp-Head straight away: `scripts/play-turrets.command` (the Turret Kit is taken at the start of
  every run), or `scripts/play-turrets.command 2` to start with two Turret Mount cards.
- The tutorial: open `teach/starter/project.godot` in Godot 4.7 and follow [teach/TUTORIAL.md](teach/TUTORIAL.md).

**Controls added**

| Action | Keyboard |
|---|---|
| Choose the courier on the menu | ← → (or A / D) |
| Deploy a turret | T |
| Show the turret debug view | F5 |

**Checks** (all through `scripts/run-test.sh`, which takes the project from `GODOT_PROJECT`; results in the A9 section
of [TEST-REPORT.md](TEST-REPORT.md))

```bash
./scripts/run-all-a9.sh      # all 33 game runs: the 23 earlier ones and the turret, deploy, Engineer and sync suites
./scripts/run-teach-a9.sh    # the four exercise checks on the unmodified package: pass on teach/solution, fail on teach/starter on assertions
./scripts/cost-turrets.sh    # the turrets' CPU cost, Assignment 6's method
python3 -I scripts/mutation-a9.py evidence/assignment-9/mutations/mutations.json
python3 -I scripts/exercise-mutations-a9.py evidence/assignment-9/teach/wrong-answers.json
```

**Read**

[CHANGE-BRIEF.md](CHANGE-BRIEF.md) (the A9 contract and its revisions), [CLAUDE.md](CLAUDE.md),
[teach/TUTORIAL.md](teach/TUTORIAL.md), [teach/DEBUGGING.md](teach/DEBUGGING.md), [teach/REPORT.md](teach/REPORT.md),
[TEST-REPORT.md](TEST-REPORT.md), [SOURCES.md](SOURCES.md), [ASSET-LOG.md](ASSET-LOG.md), [FRICTIONAL.md](FRICTIONAL.md).

**Film:** “Lanternfall: Teaching the Turret” (godot-waikthrough + walker, source revision `cdcdffb`): [`youtube/claude-liam-walker-lanternfall-bao-x-turret-walkthrough/`](youtube/claude-liam-walker-lanternfall-bao-x-turret-walkthrough/README.md). Explain → Show → Try; the gameplay is scripted input on the real game and the teaching projects, with its fixtures disclosed. The rendered file `claude-liam-walker-lanternfall-bao-x-turret-walkthrough.mp4` (3840 × 2160, 8:45, SHA-256 `2e4db4a08a6b4258e20b903e04572f6590207df79baa8f91806826519862e627`) is not in git. It replaces the first export (7:55, SHA-256 `7b8c0f1e45331380648a323bc42c81cc5a52b0f7f6da8ee95892d237e2cbccf7`), which Bao watched on 8 December 2026; this version adds two cited game examples to Explain and says what the tryout showed. Bao watched it on 9 December 2026
(notes in FRICTIONAL.md).
Film link: https://drive.google.com/file/d/1v9uokzXUVIw_KAPB_6xaAXxljrrNPFyG/view (Google Drive).

**Known limitations**

- A turret with no target scans every enemy every tick; that is its most expensive state, about 68 µs per turret per
  tick with 220 enemies on this machine. That is within the 100 µs budget, but twice the cost of a turret that holds a
  target. There is no spatial partitioning.
- Shots hit on the tick they are fired (Bao's choice, brief Revision 1): there is no projectile, and a shot cannot miss.
- The 8-tile release ring (192 px) is wider than half the view's height (180 px), so in the debug view it can run off
  the screen.
- At game size, the Engineer's details are hard to make out (Bao's play check).
- The turret's HP bar is visible but small, and easily hidden in a crowded fight; its hit flash, and the dash's short
  motion and trail, were not reliably seen in Bao's play check.
- The new cards change which cards a seeded run is offered. The earlier suites still pass with their counts, but some
  of the values they record have changed.
- "Turret Kit" and "Turret Mount" are working names. There is no turret sound.
- The X2 exercise check does not test the equal-distance rule; the tutorial's challenge adds that check.
- One tryout (8 December 2026, reported by Bao): someone who has not taken this course and has not learned Godot did
  X1, X2, X3 and X5 and passed every check, with no stuck point reported; X4 was not done. Bao then added three
  passages to the tutorial for someone using Godot for the first time. One person, outside the learner the brief
  names: beyond that, every claim about how well the teaching works is a prediction.
