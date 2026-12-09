# TEST-REPORT

`walker-lanternfall-bao-x` · Bao Xing · CSYE 7270 Assignment 2

> **Status: 2026-10-02.** Source revision **`8a6f988`** (the revision the film shows; `godot/` is unchanged after it) for every automated check, capture and comparison below; engine **Godot 4.7.2.stable.official.ed1daf0bf**. My two full playtests (sound on, then muted) are in §4, with the build each was played on. The fresh clone from GitHub is done (§2). Nothing here is claimed before it was observed.

## 1. Environment

| | |
|---|---|
| Machine | MacBook, Apple M4 Pro, 16 GB, macOS 26 |
| Engine | Godot 4.7.2.stable.official.ed1daf0bf, GL Compatibility |
| Input | keyboard and gamepad bindings exist; my notes do not record a gamepad test |
| Generation / checks | Python 3.12 venvs from `gen/requirements-*.txt` |

## 2. Fresh copy

- **Local fresh clone of `1b24721`** (2026-10-01): `git clone` into an empty folder → `godot --headless --path godot --import` → all three suites: **logic 32/32, gameplay 63/63, audio 22/22**, no script errors; `audit_repo.py --stage final`: 0 problems. All 14 sprites, 7 sound effects and 2 music loops were present; nothing is downloaded at run time. (An earlier clone of `89ae6ed`, before the sounds and new props, also passed.)
- **Fresh clone from GitHub** (2026-10-02, commit `a600e65`; `godot/` identical to `8a6f988`): `git clone https://github.com/yanxlh/walker-lanternfall-bao-x.git` into an empty folder — a 63 MB checkout with no Godot cache, no file over 25 MB and no MP3/MP4 → `godot --headless --path godot --import --quit` (46 files imported, 0 errors) → **logic 32/32, gameplay 65/65 (including `generated-assets-load`), audio 25/25**, no script errors → `scripts/audit_repo.py --stage final`: 0 problems → all 23 asset files listed in `godot/assets/manifest.json` present → the game starts and runs (5 s launch, no errors in the log). Commits after `a600e65` change documents only.

## 3. Automated checks (all added for this project)

| Check | Result on `8a6f988` (re-run 2026-10-01/02) | What it proves | Evidence |
|---|---|---|---|
| `godot/tests/test_logic.gd` | 32 / 32 | state machine; branching cards, 5-level passives, damage/haste multipliers, evolution rule; XP needed always rises; SFX gate cooldowns, voice caps, once-per-run | `evidence/logic.json` |
| `godot/tests/test_gameplay.gd` | 65 / 65 | movement, diagonal normalisation, facing dead-zone, poses, nearest-enemy aim, bullets stop on visible contact, gems, level-up queue (incl. while paused), i-frames, win/lose incl. same-tick, evolution, restart, missing-art fallback, HUD text, hurtbox on the torso, HP growth, damage/haste cards, camera moves, map layout, solid props | `evidence/gameplay.json` |
| `godot/tests/test_audio.gd` | 25 / 25 (with the real sounds loaded) | once-per-event SFX, bursts, held/rapid input, music duck/filter/fade, restart during fade, mute, **sound-independence** | `evidence/audio.json` |
| `gen/checks/palette_check.py` | 14 / 14 sprites PASS | exact size, binary alpha, palette-only; enemy-vs-ground contrast | `evidence/palette-check.json` |
| `gen/checks/loop_check.py` | MUS-01, MUS-02 PASS; layer length PASS | loop wrap has no click or gap; layer = base length | `evidence/loop-check.json` |
| `gen/tile_process.py` seam metric | PASS (seam 7.52 vs interior 6.05) | the ground tile tiles without a visible seam | `evidence/tile-seam.json` |
| `scripts/audit_repo.py --stage final` | 0 problems (all 23 asset IDs present); order check PASS | no MP3/MP4/large files/caches/keys; every CHANGE-BRIEF asset exists; **every generation is newer than `design-v1`** (tag 2026-09-28 15:21 EDT; first generation commit `e384933`, 2026-09-29 16:57 EDT, a descendant of the tag) | `evidence/repo-audit.json` |
| balance probe `godot/tests/probe_balance.gd` | informational | scripted bots to compare tuning | `evidence/balance-probe-*.txt` |

The test harness fails a suite that stops early; my runner also fails on any `SCRIPT ERROR` (both added after a script error once aborted a helper silently).

Commands (from the repository root; Python checks use the venvs from `gen/requirements-*.txt`):

```
godot --headless --path godot --import --quit
godot --headless --path godot --script res://tests/test_logic.gd       # -> logic: 32 checks, 0 failures
godot --headless --path godot --script res://tests/test_gameplay.gd    # -> gameplay: 65 checks, 0 failures
godot --headless --path godot --script res://tests/test_audio.gd       # -> audio: 25 checks, 0 failures
gen/.venv-art/bin/python gen/checks/palette_check.py
gen/.venv-audio/bin/python gen/checks/loop_check.py godot/assets/music/mus_01_night_market.ogg godot/assets/music/mus_02_sunflare_layer.ogg
python3 scripts/audit_repo.py --stage final
```

The suites' full output on a fresh `git archive 8a6f988` copy is kept in `youtube/claude-liam-walker-lanternfall-bao-x-gamedev/capture/test-run-film-build-raw.txt` (122 PASS, 0 FAIL, no script errors).

## 4. My playtests

Full notes in my words: [`evidence/playtest/2026-09-29-bao-notes.md`](evidence/playtest/2026-09-29-bao-notes.md). Checklist for the final runs: [`evidence/playtest/sheet.md`](evidence/playtest/sheet.md).

| Session | Build | What I checked | Outcome |
|---|---|---|---|
| 1 — 2026-09-29, music only, no SFX yet | `40102ab` | first play of the greybox with generated art | bullets flew through monsters → loop L1 below; asked for a fuller map, rising XP cost, tougher monsters over time, more cards |
| 2 — 2026-09-29/30, music only | `79c2874` | re-test after the fixes | "子弹对的" (bullets fixed), "撞墙手感还行" (collisions feel fine), "不难" (not hard), "有合成出来" (I reached the Sunflare); asked for a more broken-up map |
| **Run A — sound on** — 2026-10-01 | `1b24721` | the full sound checklist | "只响一次，不会连起来，不会，没有空白" — each sound once, kills never machine-gun, no extra sounds from tapping/holding, no gap at the loop; pause, level-up duck, Sunflare layer, lose/win fade + stinger, R during the fade, M/9/0 all confirmed — [`evidence/playtest/2026-10-01-runs-A-B.md`](evidence/playtest/2026-10-01-runs-A-B.md) |
| **Run B — muted (M on the title screen)** — 2026-10-01 | `1b24721` | can I read every event without sound? | "第二局都能" — hits, level-ups and the evolution all readable from the picture; wraiths and the courier visible |

## 5. Movement and state changes

- Automated: `move-speed` (90 px/s), `diagonal-normalized`, `facing-left`, `facing-deadzone` (no flip for |x| ≤ 0.1), `arena-clamp`, `walk-pose` / `idle-pose` / `cast-pose-on-fire`, `levelup-opens` / `choose-card`, `levelup-queue`, `levelup-while-paused`, `death-lost`, `won-at-3min`, `death-and-timer-same-tick`, `restart-resets`, `props-block-the-courier`, `courier-slides-along-props` — all PASS.
- In play (sessions 1–2), confirmed in my notes: bullets now stop on hit, blocking props feel fine, and I reached the Sunflare evolution. Other states were not called out in the notes; Run A/B use the full checklist.

## 6. Character vs character sheet

![sheet vs game](design/character/sheet-vs-game.png)

Blockout (design-v1) · generated frame · the frame captured in the running game · generated silhouette.

**Both facings and the hurtbox, in the engine (added 2026-10-02):**

![sheet vs game, facing left and with the F3 hurtbox](design/character/sheet-vs-game-facing.png)

Rows: blockout · generated frame · in game facing right · in game facing left · facing left with the F3 hurtbox (r = 10 at sprite origin (16, 23)). Captured on an isolated copy of `8a6f988` by `scripts/capture_facing.gd` (same seed and setup as `godot/tests/capture.gd`; screens `evidence/screens/pose-*-left*.png`). Facing left is the code's mirror of the right-facing frame for every pose, as the sheet specifies. Mismatches with the collision shape, pose by pose: in the standing poses (turn_front, idle, walk, cast, levelup, sunflare, victory) the circle covers the coat and also the lower half of the lamp; in **hurt** the lamp leans back outside the circle (in the courier's favour); in **defeat** the body lies partly outside it, which does not matter because the run has ended. Held: 32 × 32, palette-only, binary alpha, feet on row 31, lamp normalised to 12 px, right-facing master with code flip. Broke and fixed: the generated courier is shorter, so the torso sat 1.7–3.6 px below the hurtbox centre → sprite origin moved to (16, 23) (loop L8). Still open: an r = 10 hurtbox now also covers the lower lamp; silhouettes are less distinct than the blockout (levelup vs victory). Details: CHARACTER-SHEET R2–R3.

## 7. Storyboard vs game

![storyboard vs game](design/storyboard/storyboard-vs-game.png)

All nine panels were captured from the build (`godot/tests/capture.gd`). The first comparison showed none of the camera moves; they were then implemented (title push-in, hit tilt, Sunflare zoom-out, fog lifting at 3:00) and re-captured (STORYBOARD R1–R2). Remaining differences: the courier is far smaller on screen than drawn, and the fog-wraith is nearly invisible on the cobbles in P5.

## 8. Sound: once per event

Automated (the gate and the counts do not depend on the audio files; re-run with the real sounds loaded). Numbers are from the final build `8a6f988` (`evidence/audio.json`); the review fix that keeps spawns off-screen changed how seed 11 plays out, so builds before it reported 88 kills → 88 plays (min gap 117 ms), 73 pickups → 54 plays and an independence end state at tick 3850. The verdicts did not change.

| Check | Observed |
|---|---|
| `once-levelup` | one chime per card screen over a full run (count compared with card screens opened) |
| `once-hurt` | 14 hits → 14 plays (one per i-frame window) |
| `kill-throttled` | 80 kills → 78 plays, never closer than 60 ms (min gap 184 ms) |
| `pickup-merged` | 68 pickups → 50 plays (pickups within one 300 ms voice slot merge — CHANGE-BRIEF R6) |
| `burst-20-kills-one-sfx` | 20 kills in one tick → 1 play |
| `evolve-sfx-once` / `one-stinger` | 1 evolution sound; 1 stinger at the end |

**Run A (me):** each of the seven sounds played once on its event — "只响一次" — and kills in dense waves did not run together — "不会连起来".

## 9. Rapid and held input

Automated: `hold-input-no-sfx` (100 ticks holding a direction → 0 sounds), `rapid-pause-no-sfx` (20 pause toggles → 0 sounds, state correct) — PASS. Key presses ignore key-repeat echo, and no sound is attached to input. **Run A (me):** tapping fast and holding a direction produced no extra sounds — "不会".

## 10. Music loop seam

| Loop | Length | Wrap jump vs p99 step | Head / tail RMS vs mean | Result |
|---|---|---|---|---|
| MUS-01 night market | 20.004 s | 0.00104 vs 0.00917 | 1.28 / 0.50 | PASS |
| MUS-02 Sunflare layer | 20.004 s | 0.00844 vs 0.02508 | 1.74 / 2.29 | PASS |
| layer length = base length | 882176 = 882176 frames | — | — | PASS |

By ear: I listened to each of the four MUS-01 candidates as a loop played three times in a row and picked the one without audible clutter; I listened to three MUS-01 + MUS-02 mixes looped three times and picked s34. **Run A (me):** no click or gap at the loop point in the game — "没有空白".

## 11. Pause and end behaviour

Automated: `pause-lowpass-and-duck` (low-pass on, −10 dB), `resume-restores`, `levelup-duck` / `levelup-unduck` (−6 dB), `lost-fades` → `lost-stops`, `restart-during-fade` (new run's music at full volume, filter off), `restart-from-pause`, `mute-flags`, `mute-no-state-change` — PASS. `independence`: a seeded run with every stream removed and the master bus muted ends in exactly the same state as the run with sound (same tick 3817, kills 80, level 7, position −220.11, 202.53 — build `8a6f988`). **Run A (me):** confirmed in play — pause muffles and quietens the music and resume restores it; level-up dips it; the Sunflare layer comes in; lose/win fade with the stinger; R during the fade restarts the music cleanly; M/9/0 work.

## 12. Understandable without sound

Design: every sound event has a visual — hit: red flash, screen tint, knockback, HP bar; pickup: the gem flies to the courier and the XP bar/number rises; level-up: the field freezes and cards appear; evolution: banner, zoom-out, brighter courier; end: result panel; the HUD shows `MUSIC on/off SFX on/off`. **Run B (me), muted from the title screen:** "第二局都能" — I could tell being hit, levelling up and evolving without sound, and I could see the fog-wraiths and the courier. Measured contrast for the wraith is still the lowest (0.03), but in play it read well enough, so its colours stay as generated.

## 13. Observe → change → re-verify

| # | Observed (by) | Change | Re-verified (how) |
|---|---|---|---|
| L1 | Bullets flew on through monsters — **me, in play** | Weapons hit the visible sprite box (moth wing 11 px, wraith hood 19 px, was 6 / 14) and the bolt is a segment | `beam-stops-on-moth-wing`, `beam-stops-on-wraith-hood` RED → GREEN, control `beam-misses-when-clear-of-sprite`; **me, in play: "子弹对的"** |
| L2 | First character images looked like a shaded 3D illustration — **me** | **Prompt** rewritten for 16-bit pixel art; 10 poses | new batch reviewed at game size; I accepted 10 frames |
| L3 | Reduced to 32 px, the navy coat turned black and the floor shadow cream — preview | **Palette** matching moved to Lab, ink reserved for outlines, grey shadows keyed out | preview re-checked; `palette_check.py` PASS |
| L4 | The lamp changed size from pose to pose at 32 px — review sheet | Frames scaled so the lamp is 12 px (sheet rule 11–13) | measured 12.0 px on all 10 frames |
| L5 | Two ground tiles failed the seam check; all were noisy at 64 px — seam metric | Centre 40 % crop before tiling; took the passing candidate | seam 7.52 vs interior 6.05 PASS |
| L6 | Three MUS-01 loops were "太乱了，杂音太多" — **me, listening** | MUS-02 **prompt** rewritten without shakers/tambourine | I listened to the new mixes and chose one |
| L7 | First MUS-02 layers were ~106 BPM or hiss — loop check | Model changed (melody → medium); **loop point** cut on the same 8 bars and stretched ≤ 10 % | `layer-length-match` PASS; stretch 0.9897 |
| L8 | Coat centre 1.7–3.6 px below the hurtbox centre — measurement | Sprite origin (16, 20) → (16, 23) | `hurtbox-centred-on-torso` RED → GREEN |
| L9 | Smooth HP growth made moths need two hits from the first second; bots died in 36–84 s — probe | Growth stepped per whole minute | gem-collecting bot evolved at ~1:30 and won 2 of 3; **me, in play: "不难", "有合成出来"** |
| L10 | First puddle batch: the prompt's "on dark cobblestones" made FLUX paint the stones, keying failed, the puddle became a blob — review sheet | Puddle **prompt** rewritten: isolated on white, no ground | second batch keyed cleanly; I accepted s37 (gold reflection survives at 32×16) |
| L11 | In the in-game preview the leaves were brighter than the courier's body and the puddles lighter than the ground — street capture | Decals drawn at 55 % opacity (`DECAL_ALPHA`) | `decals-are-subtle`; map overview re-captured; I approved |
| L12 | A fresh clone run by double-clicking the launcher showed placeholder art and no sound (no import cache) — **whole-branch code review** | Launcher imports on first run; new check `generated-assets-load` | ran the launcher in a brand-new clone: 46 files imported, 0 load errors; the check fails in an unimported clone and passes after |
| L13 | Two levels from one pickup played two stacked level-up chimes and a silent second card screen — code review | SFX-04 moved to the card screen opening | `levelup-sfx-on-card-screen` RED ([0,0] vs screens at [1,2]) → GREEN |
| L14 | Near walls and corners enemies could spawn on screen, even on the courier — code review | Spawn outside the view rectangle (seeded re-roll, then the widest off-screen strip) | `spawns-arrive-off-screen` RED (83/200 visible) → GREEN (0/200) |

## 14. CHANGE-BRIEF predictions, scored

| # | Prediction | What happened |
|---|---|---|
| 1 | Kill SFX machine-guns in dense waves | Did not happen: min gap 184 ms and 20 kills → 1 sound in the automated runs (8a6f988); by ear in Run A, "不会连起来". |
| 2 | Generated poses drift after downscaling | Happened, differently than predicted: identity held, but FLUX ignored the pose grid and the lamp size varied; fixed by per-pose prompts and lamp normalisation (L2–L4). |
| 3 | MusicGen loops click or drift | Did not happen after processing: all loops PASS; confirmed by ear on the candidates. |
| 4 | Enemies unreadable against the ground | Measured low for the wraith (contrast 0.03 vs 0.40 for the moth), but in my muted run it was readable ("第二局都能"); kept. The props added later were made subtle (decals at 55 %) so the ground stays darkest. |
| 5 | MUS-02 drifts against MUS-01 | Happened with the melody-conditioned model; fixed with a second batch (L7). |

## 15. Code review

A fresh-context reviewer read the whole branch (Godot code, tests, pipeline, checks), ran every suite in an imported and an unimported clone, and probed the five Review Focus cases plus the engine's mixed audio across the loop point (sample-identical to the file). Verdict: ready with fixes. Fixed: L12–L14 above, plus restart silencing the lose/win stinger (`restart-silences-stingers`) and the missing-art check now rendering frames and comparing runs (`missing-art-same-run-and-draws`). Deferred (minor): the left stick can skip several cards on the card screen (gamepad untested); placeholder shapes do not match the hit/solid boxes; two checks are weaker than their names (`enemies-pass-through-props`, and the full-run audio comparison ends before an evolution).

## 16. Open questions and not yet verified

- Hurtbox kept at r = 10 (it reaches the lower lamp); it was not raised as a problem in play.
- The courier is small on screen (~20 px tall); readable in both runs, but worth revisiting if the camera ever zooms out further.
- No gamepad test is recorded.
- Balance is tuned against my own play and scripted bots only.

---

## Assignment 3 — three Blender assets (2026-10-13)

Environment: Godot 4.7.2.stable.official.ed1daf0bf, Blender 5.2.2 LTS,
macOS 26 on Apple M4. The brief was written before the first Blender build.

### Rebuild and import

- All three required background Blender commands exited 0 and produced a
  separate `.blend`, `.glb` and JSON measurement record for each asset.
- The first build failed two frozen targets: 1.36 m wide and 248 triangles.
  A3-R1 records the response; the second build measured 1.20 × 0.80 × 2.85 m
  and exactly 240 triangles.
- Godot generated all three `.glb.import` records; `lantern_gate.glb.import` records
  `nodes/use_node_type_suffixes=true`. The import output contained no `ERROR:`
  lines. No `.import` file was copied or hand-written.

### Automated result — all three assets

`test_a3_assets.gd`: **17 checks, 0 failures**.

| Asset | Blender/Godot observed size W × D × H | Meshes / triangles | Materials |
|---|---|---:|---|
| Lantern Gate | 1.20 × 0.80 × 2.85 m | 6 / 88 | AgedBrass, DarkWood, EmberGlass |
| Supply Stack | 1.20 × 0.80 × 1.10 m | 3 / 68 | CrateBrass, MarketTimber |
| Lamp-oil Shrine | 0.80 × 0.80 × 1.45 m | 3 / 60 | OilGlow, ShrineBrass, ShrineStone |

Every imported mesh had scale `(1, 1, 1)`, each merged AABB began at y = 0,
the assets were separated at x = −2, 0 and 2 m in a room containing a floor,
light and camera, and mutating one imported mesh to scale `(2, 1, 1)` made the
unit-scale predicate fail before restoration. This establishes dimensions,
orientation, scale, material names and placement; it does not establish that a
human reads the shapes correctly or likes the lighting.

### Automated result — gate collision

`test_lantern_gate.gd`: **14 checks, 0 failures**.

| Check | Observed |
|---|---|
| Size / axes / origin | AABB position (−0.6, 0, −0.4), size (1.2, 2.85, 0.8); height on +Y |
| Scale | all 6 imported visual mesh nodes unit scale |
| Budget / materials | 6 primitives, 88 triangles; exactly AgedBrass, DarkWood, EmberGlass |
| Collider | base 0.80×0.32×0.80 m; post 0.42×2.55×0.42 m; no cross-arm collider |
| Layers | both imported static bodies layer 3 / bit 4, mask 0 |
| Behaviour | 0.25 m-radius stand-in driven for 120 ticks stopped at x = −0.6501 m |
| Placement | floor ray excluding prop RIDs hit `Floor` at y ≈ 0 |
| Mutations | non-unit mesh scale and wrong layer bit both failed their predicate, then passed after restoration |

Regression: logic **32/32**, gameplay **65/65**, audio **25/25** — total
earlier checks **122/122**, unchanged.

### HUMAN CHECK — earlier one-gate room only, Bao, 2026-10-13

The scene is `res://a3/lantern_gate_room.tscn` (F4 from the 2D game). Bao used
the normal controls and the F3 collision display, approached the base/post and
moved around the prop. Asked whether there was any visual or collision problem,
Bao reported: **"目前没有，都正常"** (none at present; everything is normal).
No visual or collider revision was requested from this playtest.

The gate was subsequently simplified to meet the six-primitive course limit,
and two assets were added. Therefore that earlier verdict is retained as true
history but **does not cover the final three-asset room**. Bao must still orbit
or walk the final room from the front, rear and below and record any missing
faces, wrong colours, floating origin or readability problem.

Claude's separate visual inspection found the final simplified paired-lantern
silhouette and the other two assets readable, with emissive elements distinct
from the dark wood/brass. Evidence: `evidence/a3/a3-assets-room.png` and
`evidence/a3/blender-interface-session.png`. This is labelled as an AI
inspection, not substituted for Bao's final required human playtest.

The first Esc → F4 round trip failed with missing InputMap actions after the A3
room had created only movement actions. A3-R2 removed the old partial-setup
early return. A fresh run then returned to the 2D game and re-entered the room
without missing-action errors; gameplay remained 65/65 PASS.

---

## Assignment 3 — rebuild through the Blender MCP (2026-10-14)

Environment as above, plus `mcp-for-blender` 2.1.9 (add-on 1.8, protocol 13)
driving Bao's running Blender 5.2.2 LTS. On 2026-10-13 the coding session had
no MCP tools, so the builds above came from background scripts. On 2026-10-14
`get_addon_status` succeeded on the first call and all three assets were
rebuilt through `execute_blender_code`. Telemetry consent was `false`; every
asset library and generator was `off`; no generator, library or trajectory
tool was called. Logs: `evidence/a3/setup/04-mcp-connect.log` and
`evidence/a3/mcp/<asset>-session.md`.

### MCP build results

| Asset | MCP calls | After apply: rotation / scale | Blender bounds W × D × H | Primitives / triangles | Saved script reproduces GLB |
|---|---:|---|---|---:|---|
| Lantern Gate | 13 (1 failed) | 0 / (1, 1, 1) on all 8 meshes | 1.20 × 0.80 × 2.85 m | 6 / 88 | byte-identical |
| Supply Stack | 7 | 0 / (1, 1, 1) on all 3 | 1.20 × 0.80 × 1.10 m | 3 / 68 | byte-identical |
| Lamp-oil Shrine | 7 | 0 / (1, 1, 1) on all 3 | 0.80 × 0.80 × 1.45 m | 3 / 60 | byte-identical (pre-edit) |

Each object was made by its own call and checked with `get_scene_info`
(location, size, rotation, scale) before a separate call applied rotation and
scale; `look` then showed every asset from the front, back, three-quarter and
below (`evidence/a3/mcp/<asset>-look.png`). The gate's 12th call failed with
`AssertionError: []`: it read the exporter's format list, which is generated
at run time and came back empty. Nothing was exported by that call; the 13th
call exported without the check. "Byte-identical" means the saved
`tools/blender/build_<asset>.py`, run headless in a scratch copy of the
repository, wrote a GLB with the same SHA-256 as the MCP export.

Seen by Claude in the `look` images, not a human check: from below, the Supply
Stack's barrel cap is coplanar with the lower crate's underside and a faint
circle shows (z-fighting). Bao kept the barrel as in the script route ("和旧版一样").

### Blender hand edit — OilGem, 2026-10-14

In Blender's 3D Viewport, `OilGem` was selected by name, rotated 20° around Z,
and then **Ctrl+A → Rotation** was applied before saving `oil_shrine.blend`.
The Item transform visibly changed from Z = 20° to Z = 0° when the rotation was
applied. An independent read-only mesh comparison recovered a 20° applied
rotation with maximum vertex delta `1.49e-8`; object scale remained `(1,1,1)`.
The saved source was re-exported to `godot/a3/oil_shrine.glb`. Godot reimported
it without errors; `test_a3_assets.gd` remained **17/17 PASS** and
`test_lantern_gate.gd` remained **14/14 PASS**.

Re-export method, from Bao: File > Export. Claude's separate check of the two
GLBs: rotating the MCP export's gem vertices by 20.0° about Blender Z matches
the re-exported gem within 1.84e-8 m; the gem's node has no rotation or scale.

### Re-run after the hand edit (2026-10-14, 12:23–12:24 EDT)

| Command | Result |
|---|---|
| `Godot --headless --path godot --import` | exit 0, no `ERROR` lines |
| `test_a3_assets.gd --fixed-fps 60` | **17 / 17** |
| `test_lantern_gate.gd --fixed-fps 60` | **14 / 14** |
| `test_logic.gd`, `test_gameplay.gd`, `test_audio.gd` | **32 / 32**, **65 / 65**, **25 / 25** (122 / 122) |
| `python3 scripts/audit_repo.py --stage final` | 0 problems, 662 files |

No assertion, tolerance or earlier test was changed.

### Inspect and revise — A3-R3 orbit camera (2026-10-14, 12:52–12:55 EDT)

Observation: A3-R0 says the room camera "can move behind and below" the
assets, but the room had one fixed `Camera3D` at (5.8, 3.8, 7.6); the running
scene could not show the back or the underside. CHANGE-BRIEF A3-R3 was
committed (`2505638`) before the change. The room now orbits around
(0, 1.15, 0) from the same start view; below the floor's top only the floor's
mesh is hidden.

`test_a3_camera.gd --fixed-fps 60`: **9 checks, 0 failures**.

| Check | Observed |
|---|---|
| Start view unchanged | camera (5.8, 3.8, 7.6), aimed at (0, 1.15, 0), floor drawn |
| Half orbit (E held 118 frames) | camera (−5.63, 3.8, −7.72): behind the props |
| Tilt to minimum (F held) | pitch −50.0°, camera y −6.45, floor mesh hidden |
| Floor collider while hidden | enabled; a downward ray still hits `Floor` |
| Mutation | drawing the floor while below fails the predicate, then passes after `orbit()` restores it |
| Tilt to maximum (R held) | pitch 80.0°, floor mesh drawn again |
| Zoom (X / Z held) | clamps at 14.0 m and 3.0 m |
| Right-drag 100 px | orbit turns −0.8 rad; drag state released |

The drag check first failed (−1.72 rad): `push_input` in window coordinates
applies the 2D stretch factor (640 × 360 base, 1280 × 720 window). The test now
pushes the events in local (viewport) coordinates; the code did not change.
After the change: `test_a3_assets` 17/17, `test_lantern_gate` 14/14, logic
32/32, gameplay 65/65, audio 25/25, audit 0 problems.

Rendered with a window (`capture_a3_orbit.gd`, 1280 × 720):
`evidence/a3/orbit/a3-room-front.png`, `a3-room-behind.png`,
`a3-room-below.png`. Seen by Claude, not a human check: from behind both
lanterns and all three labels read; from below the floor is hidden and the
undersides show. In Godot the EmberGlass and OilGlow emission draws as a pale
yellow rather than Blender's orange, and the orange lantern light tints the
Supply Stack red.

### HUMAN CHECK — final three-asset room, Bao, 2026-10-15

Bao ran the game (`Godot --path godot`), pressed F4, and used the orbit camera
(Q/E, R/F down below the floor, Z/X) and the stand-in (WASD) around all three
props. His words, verbatim:

> 正面和背面看起来都正常，灯和 OilGem 虽然偏黄、Stack 被照得偏红，但整体颜色统一，我觉得可以接受。从下方能看到 Stack 底部那块重叠的圆面，有一点 z-fighting，不过只在很低的角度明显，正常游戏视角基本看不到。替身撞 Gate 时会停在底座和立柱前面，位置感觉合理，灯臂下面可以通过，没有发现影响游玩的问题。

Claude's translation: the front and back both look normal. The lanterns and
the OilGem are yellowish and the Stack is lit reddish, but the overall colour
is consistent, and Bao finds it acceptable. From below he can see the
overlapping round face under the Stack, a little z-fighting, but it is obvious
only at very low angles and basically invisible from a normal game view. The
stand-in stops in front of the base and the post, the position feels
reasonable, it passes under the lantern arm, and he found no problem that
affects play.

Decision: no revision from this look. The z-fighting stays recorded as a known
limitation with a stated fix (barrel 0.60 m tall at z = 0.80); the colour shift
is accepted. Only one person has looked at the room.

### What Claude got wrong (Assignment 3)

| What | How it was found | Response |
|---|---|---|
| Read the assignment as one hero prop; the first gate had 18 visible meshes | reading the Canvas page directly | A3-R0 before building assets two and three |
| First gate build 1.36 m wide and 248 triangles | the build's own measurement | A3-R1: lanterns moved in, post 10-sided |
| Collider test compared `Vector3`s exactly and failed on matching sizes | the test printed the expected values | 1 cm tolerance from the brief |
| MCP export call 12 of 13 asserted on a run-time enum list (`AssertionError: []`) | the call's error | call 13 without the check; both kept in the build script |
| The room shipped with a fixed camera, against A3-R0 | checking the room against the brief for the human look | A3-R3 orbit camera, `test_a3_camera.gd` |
| Documents said the MCP never became available | the 2026-10-14 connection | README, SOURCES, SUBMISSION, TEST-REPORT corrected |
| The earlier suggested hand edit (UpperCrate Y 0.05 → 0.12 m) would have made the stack 0.86 m deep | checking it against the frozen 0.80 m depth | not used; Bao chose the OilGem rotation |

## Particle effects — 29 October 2026

This section records the new automated runs separately from the earlier Assignment 2 report. The starting local course-repository snapshot was `9fa5d88`; design and wrapper were recorded at `8eb16a2`, and initial project context at `a46c055`. No local `a5` tag or earlier shader directory was found. This is not a claim that the missing assignment has been completed.

Engine: Godot 4.7.2.stable.official.ed1daf0bf. Project renderer: GL Compatibility. Checks below ran headlessly with a dummy renderer and establish no visual quality or GPU cost.

### Existing-suite baseline

| Suite | Mode | Checks | Failures | Result |
|---|---|---:|---:|---|
| logic | 60 fps | 32 | 0 | `evidence/assignment-6/baseline/logic.json` |
| gameplay | 60 fps | 65 | 0 | `evidence/assignment-6/baseline/gameplay.json` |
| audio | realtime | 25 | 0 | `evidence/assignment-6/baseline/audio.json` |

Earlier `evidence/logic.json`, `gameplay.json`, and `audio.json` were preserved byte-for-byte. Baseline logs are alongside the JSON files above. Existing gameplay tests report resource/ObjectDB cleanup warnings; they still reach the suite end with all 65 assertions passing. The environment also reports a macOS certificate-store warning; this is not a shader or script error.

### Effect A configuration

`./scripts/run-test.sh test_defeat_sparks_config.gd 60`: 39 checks, 0 failures. Result: `evidence/defeat_sparks_config.json`; output: `logs/test_defeat_sparks_config_60fps.log`. The test checks the real instantiated scene, all brief parameters, scale and colour resources, the generated texture, and additive draw material.

| Mutation | Actual outcome | Evidence |
|---|---|---|
| Rename `initial_velocity_min` to `initial_velocity` | Exit 1; loaded minimum became 0 instead of 25 | `evidence/assignment-6/mutations/godot3-name.log` |
| Change spread 180 to 90 without updating the brief | Exit 1; spread read-back failed | `evidence/assignment-6/mutations/wrong-value.log` |

The scene was restored after each mutation. Its final configuration run passes again.

Windowed check of the old-name mutation, repeated on 29 October 2026 against the kept r1 scene: Godot loaded the renamed property without a warning and used 0 for `initial_velocity_min`. The burst still appeared with the same colours and fade timing, but spread about 10–15% tighter, with a few sparks lingering near the centre (e.g. 45 × 43 → 40 × 42 px at 0.20 s). The configuration test failed only on that setting. The scene was restored byte-identical and the test passed again (39/0). Frames, sheet and log: `captures/defeat_sparks/mutation-godot3-name/`.

### Preview smoke check

A headless run of `res://previews/defeat_sparks_preview.tscn` at 30 fps with `--retrigger` completed 60 frames and printed trigger events at frames 10 and 13. This checks that the fixture loads and schedules both events. It does not prove visible particles, independent burst appearance, or correct gameplay integration.

### Checks recorded later

The dated sections below record, in order: gameplay integration and the real-input state test; the visibility trial and the portrait anchor; the trail comparison; Effect A's r1 revision; the windowed play checks and edge suite; CPU and GPU cost; and the generated process shader. The brief coverage table is in the play-check section. Still open: the film, the final regression at the submission tag, and fresh-clone verification.


### Approved hit and upgrade integration — 29 October 2026

The design revision was recorded before implementation at `ec024c5`. Effect A now responds to `Session.weapon_hit`, emitted for each living enemy passed to the existing `damage()` method. It includes lethal and nonlethal hits. The historical `defeat_sparks` scene filename is retained; the new listener does not subscribe to `enemy_killed`, avoiding a double burst on lethal hits. A separate celebration follows `leveled_up`; B is the movement trail.

The session changes only add a signal publication and attach a presentation child. Damage arithmetic, collision queries, weapons, state transitions, input, and timing are unchanged.

Configuration runs at 60 fps: A 39/39; trail and celebration 78/78. Real-input state suite at 60 fps: 31/31 (`evidence/particles_state.json`, `logs/test_particles_state_60fps.log`). The suite starts with Enter, moves with D, pauses with P, chooses a card with 1, and restarts with R through parsed keyboard events and the actual physics loop. Enemies and pickups are seeded as fixtures; it never calls the damage or particle trigger functions.

Observed state evidence includes three beam hits within one particle lifetime, separate instances for lethal and nonlethal hits, positions matching the real hit signal, bursts surviving enemy removal, movement/idle/hidden/pause policies, celebration playback during LEVELUP, and restart cleanup. A stress fixture produced 40 hit events and 32 accepted instances (512 allocated particles). A real pickup awarded six levels, creating the specified maximum of four celebration instances.

An initial state-test run failed four assertions because its first projectile had already been created before the fixture set the beam's piercing value. The fixture now seeds the world on `run_started`, before the first physics tick; gameplay was not changed to accommodate it. The failing output is retained at `evidence/assignment-6/integration/initial-state-test-failure.log`.

The new state test reports resource/ObjectDB cleanup warnings at shutdown, as the earlier gameplay suite does. These remain a test-cleanup limitation, not a claimed clean shutdown. Logs must be reviewed alongside pass counts.

These checks do not prove screen appearance, trail readability, or whether the upgrade overlay obscures the celebration. No new human verdict, frame comparison, performance measurement, or completed tuning revision is recorded.

Post-integration regression: logic 32/32 at 60 fps, gameplay 65/65 at 60 fps, audio 25/25 in realtime. Results and complete logs are under `evidence/assignment-6/integration/`; earlier result files were restored after recording the new runs. Together with A configuration (39), extra configuration (78), and state checks (31), the current recorded suites pass 270 assertions. Cleanup warnings remain as described above.

### Visibility trial r1 — 29 October 2026

The student reported that level-up sparks and the movement trail were not obvious, then approved moving celebration particles above the upgrade HUD and increasing the trail's alpha ramp. The former now uses CanvasLayer 11 with the world camera transform; the latter uses alpha 0.95/0.70/0 at normalized t=0/0.5/1. No other particle settings were changed in this trial.

Recorded post-change suites under `evidence/assignment-6/tuning/r1-tests/`: logic 32, gameplay 65, audio 25 (realtime), A configuration 39, extra configuration 79, state 33; all zero failures (273 assertions total). Added assertions verify exact overlay layer 11, ordering above HUD, and screen-space alignment with the courier. Earlier shutdown cleanup warnings persist.

Headless checks establish configuration and state only. Before/after frame strips, post-change human judgment, and a kept/reverted decision are pending; this trial is not yet counted as a completed tuning evidence cycle.

### Upgrade portrait anchor — 29 October 2026

At the student's request, celebration particles now originate at the upgrade UI portrait's torso (HUD-local 56,325), rather than the gameplay courier at screen centre. The portrait's existing rectangle was factored into a shared constant without changing its layout. Overlay layer 11 now uses the HUD transform, independently of camera movement. Particle parameters are unchanged.

Targeted verification: 34 state assertions and 65 existing gameplay assertions passed. The added camera-independence assertion confirms the burst's screen position stays with the UI when the game camera moves. Evidence is under `evidence/assignment-6/tuning/portrait-anchor/`. Shutdown cleanup warnings persist; visual judgment is pending.


Human check update: the student accepted the upgraded celebration's placement on the UI portrait after running the updated game (“可以的”). This is a placement verdict only. Before/after fixture strips, a separate movement-trail verdict, and performance measurements are not yet recorded.


### 29 October 2026 — movement trail accepted

The student explicitly confirmed that the revised movement trail is sufficiently visible. Keep the colour/alpha ramp at alpha 0.95/0.70/0 for t=0/0.5/1, with other values unchanged. This is a running-game verdict. Before/after fixture strips still need to be captured and compared; no such image evidence is claimed by this entry.


## 29 October 2026 — trail frame comparison recorded

Capture: `captures/lantern_trail/comparison-20261029-135607/`; the student ran the windowed capture and confirmed completion. Original-setting and revised-setting strips each contain frames 10,12,20,39,40,45,51,60, at 30 fps with fixed seed 7280. The baseline was re-rendered from its preserved original resource after the revision; it is not a historical pre-edit gameplay recording.

Comparison: r1 has stronger amber flecks at startup (10/12) and a clearer short trail during steady movement (20/39), with the same footprint. At stop (40) its residual sparks are brighter; by 45 both are almost gone, and at 51/60 neither leaves a trail. This supports the brightness prediction without supporting any claim of more particles or a longer lifetime. Differences are subtle at full frame and clearer in labelled magnified crops. Detailed frame reading and SHA-256 hashes are in `COMPARISON.md` and `manifest.json` alongside the captures.

The student's separate running-game verdict was to keep the visibility revision. No further setting change was made from this comparison. This supplies the missing B fixture comparison; it does not complete A's required observation-driven revision, upgrade screenshot evidence, performance measurements, shader study or film.


## 29 October 2026 — Effect A scale revision r1

The student reported no problem with the hit sparks in the integrated game. The r0 fixture strip, read against the brief, showed an initial cluster of 0.35 courier height on its first frame, below "about one character height". The approved change was `scale_amount_max` 1.2 → 1.8. The configuration expectation was edited first and failed on that setting alone (`evidence/assignment-6/tuning/a-r1-tests/defeat_sparks_config-expected-failure.log`). After the scene edit, every suite passed: logic 32, gameplay 65, audio 25, A configuration 39, extra configuration 79, state 34 (274). The r1 capture matched the prediction for first-frame size, unchanged spread and fade timing. It did not match the predicted 3–4 px wider footprint: the footprint grew about 1 px while lit area grew 1.4–1.85×. Comparison: `captures/defeat_sparks/comparison-r0-r1/COMPARISON.md`. The student kept the change after playing (“保留 更清晰了”).

## 29 October 2026 — windowed play checks and edge suite

`godot/tests/capture_play_checks.gd` ran 12 scripted scenes in a real 1280 × 720 window and saved 56 shots with per-shot effect state. It covered the celebration, hits on plain floor and the brightest props, the trail on the floor and through a light pool, pushing into a stall, restart while moving, pause, the hidden toggle, the card screen, death and victory. Readings, measurements and the items still needing human play are in `captures/play-checks/20261029-142138/PLAY-CHECKS.md`.

The new headless suite `./scripts/run-test.sh test_particles_edges.gd 60` passes 18/18 (`evidence/particles_edges.json`). It covers blocked input with zero displacement and zero emitting frames, sliding along the blocker, a one-frame position discontinuity, restart history, LOST and WON cleanup, and a clean restart from LOST. Its first run failed one fixture assertion: after sliding up, the courier was still against the stall, so moving right correctly produced no trail. The fixture was changed to walk away from the stall; presentation code was not changed.

Mutation: removing `distance > 0.01 and distance <= teleport_limit` from the trail condition in `particle_presentation.gd` made `blocked-push-never-emits` (30 emitting frames) and `jump-frame-no-emission` fail. The file was then restored byte-identical (`evidence/assignment-6/mutations/edges-no-displacement-guard.log`).

Regression after restore: edges 18, state 34, extra configuration 79, A configuration 39, logic 32, gameplay 65, audio 25 (realtime). All have zero failures, 292 assertions in total (`evidence/assignment-6/play-checks/`). Existing shutdown cleanup warnings persist.

### Brief coverage

| Brief rule | Evidence | Kind |
|---|---|---|
| A fires on every weapon hit, lethal and nonlethal, at the hit position | state: `real-beam-hits`, `nonlethal-hit-also-bursts`, `hit-event-position`, `one-instance-per-accepted-hit` | test |
| A survives enemy removal; repeats are independent; cap 32 / 512 particles | state: `lethal-hit-survives-enemy-free`, `rapid-hits-overlap`, `hit-cap-*` | test |
| A settings equal the brief (with the kept r1 value); no fixed seed in play | A configuration 39 checks; mutations `godot3-name`, `wrong-value` | test |
| A timing: compact, then spread by 0.20 s, gone by 0.45 s | r0/r1 strips: last trace 0.40 s, none from 0.43 s | frames |
| A size: about one height initially, at most two at widest | r1: 0.41 → 0.71 height in the first 0.07 s (below the initial target, recorded); widest ≤ 64 px of a 68 px limit | frames |
| A pale-yellow centre, orange dissipation; readable on dark floor and bright props | first 2 frames white from additive overlap; play checks `hit-dark`, `hit-bright-cart`, `hit-bright-post` | frames; human pending |
| A frozen outside PLAYING, cleared on terminal states and restart | state: `pause-freezes-hit`, `restart-clears-bursts`; edges: `lost-clears-hit-bursts`, `won-clears-hit-bursts`; play checks pause and card; student: pause/card/death/win/restart normal | test + frames + human |
| B emits only while PLAYING, visible and actually moving | state: `idle-no-trail`, `real-movement-starts-trail`, `hidden-stops-emission-keeps-simulation`, `upgrade-stops-freezes-trail`; edges: `blocked-*`, `slide-along-blocker-emits` | test + frames |
| B: no emission on teleport; restart leaves no line | edges: `jump-frame-no-emission`, `restart-history-at-new-origin`; play checks `restart-*`; mutation | test + frames |
| B world-space trail; gone within 0.35 s of stopping | state: `trail-world-coordinates`, `idle-stops-trail`; play checks: none at 0.20 s; B fixture comparison | test + frames |
| B dimmer and smaller than A; about 1–2 heights long | play checks: 2–4 px dim flecks vs 6–11 px sparks; visible length 26–35 px (0.8–1.0 height, low end) | frames |
| B does not hide enemies, pickups or the courier | play checks: no overlap in fixtures; student after a normal run: “没有挡住都正常” | frames + human |
| B sphere emission radius 3 and other settings | extra configuration checks | test |
| Celebration: real level-up, UI portrait, above HUD, independent of camera | state: `real-pickup-causes-levelup`, `upgrade-*`; play checks `upgrade-*`; student verdict “可以的” | test + frames + human |
| Celebration continues in LEVELUP, cap 4, cleared on restart/WON | state: `upgrade-celebration-continues-on-card-screen`, `level-cap-*`, `restart-clears-bursts`; edges: `won-clears-hit-bursts` | test |
| Effects never write gameplay state | unchanged logic/gameplay/audio counts; presentation code reads only (`particle_presentation.gd`) | test + review |
| CPU and GPU budgets | `evidence/assignment-6/cost/COST-REPORT.md`: headless CPU deltas A +0.025 ms (cycle) / +0.009 ms (32 live), B +0.004 ms, celebration +0.009 ms. GPU is unreadable on Compatibility: 0 on every frame via RenderingServer, and 0.0 ms with an empty GPU graph in the editor's Visual Profiler (game window minimized). On the Mobile/Vulkan proxy, GPU deltas are within ±0.1 ms noise. All are under budget. | measured; GPU via proxy renderer |

## 29 October 2026 — CPU and GPU cost

`godot/tests/cost_effects.gd` measured off/on pairs on identical fixtures (empty control, idle, A at its 32-burst cap, B continuous movement, celebration at its cap of 4), interleaved over 5 trials of 300 frames. Headless CPU deltas: A +0.025 ms per frame over a volley cycle, +0.009 ms with 32 live bursts, and about +0.10 ms at the p95 spawn spike; B +0.004 ms; celebration +0.009 ms. All are far under the predictions (0.8 / 0.15 / 0.25 ms) and budgets (1.0 / 0.25 / 0.4 ms).

GPU time could not be read under the project's GL Compatibility renderer on this Mac: `viewport_get_measured_render_time_gpu` returned 0 on every frame, as did Movie Maker's GPU line, and the Mobile/Metal override behaved the same. In the editor's Visual Profiler, recorded for about 17 s with the game window minimized, every GPU entry read 0.0 ms at frame 3743 and the GPU graph was empty, while the CPU entries had values (Render Viewports 3.11 ms). Those are selected-frame readings, and they show that no usable GPU timings were provided, not that GPU cost is zero (`evidence/assignment-6/cost/VISUAL-PROFILER-COMPATIBILITY.md`). The same scenes under the Mobile renderer with Vulkan/MoltenVK, a command-line override with project settings unchanged, gave readable GPU times. Every off/on median delta (A +0.01, B −0.05, celebration +0.09 ms) was within about ±0.1 ms of run-to-run noise. This is a proxy for, not a measurement of, the shipped renderer. FPS and CPU time are not reported as GPU time. Full method, tables and limits: `evidence/assignment-6/cost/COST-REPORT.md`.

## 29 October 2026 — editor-generated particle process shader

`godot/previews/shader_study/hit_sparks_gpu.tscn` was built from the kept hit sparks with `GPUParticles2D.convert_from_particles()` (`godot/tests/build_shader_study.gd`). Codex, operating the Godot 4.7.2 editor for the student, converted its ParticleProcessMaterial to a ShaderMaterial in the Inspector and saved the shader as `godot/shaders/particles_generated.gdshader` (379 lines, SHA-256 `2e64ebae4b965173f775951abe52f1f8f6d0eac98713cbb72c486231b83723c4`); the student relayed the result (`CONTRIBUTIONS-assignment-6.md`). Line 1 is the editor converter's header: “Shader automatically converted from Godot Engine 4.7.2.stable's ParticleProcessMaterial.” Only the study scene references the shader. The hashes of every file under `godot/effects/` match those recorded in `evidence/assignment-6/cost/COST-REPORT.md`, so the game's effects are unchanged.

The converted material's parameters match the CPU effect: direction (1,0,0), spread 180, initial linear velocity 25–55, gravity (0,12,0), damping 20–30, scale 0.7–1.8. It carries no `color_ramp` or `scale_curve` texture, and the study scene no longer contains the Gradient or Curve resources that `convert_from_particles()` had created. The code still samples both (lines 160–161). With them unassigned, the converted GPU copy would not reproduce the CPU effect's colour fade and shrink. This was not checked visually. The game does not use this scene.

| Item | Lines | What the code does |
|---|---|---|
| `shader_type` | 3 (`render_mode disable_velocity` on 4) | Declares a particles (process) shader, not a canvas_item draw shader |
| Uniforms from the material | 6–45 | Inspector values arrive as uniforms, e.g. `initial_linear_velocity_min/max` 10–11, `damping_min/max` 26–27, `scale_min/max` 30–31, `color_value` 42, `gravity` 43, `color_ramp` 44, `scale_curve` 45 |
| Per-particle randomness | 75–99, 227, 282 | `hash(NUMBER + 1 + RANDOM_SEED)` seeds `rand_from_seed`, so each particle draws the same random values in `start()` and every `process()` call |
| `start()` | 225–275 | Runs when a particle (re)spawns: initial colour, position and velocity |
| Emission position | 165–172, 257–260 | Point emission: position 0, then `EMISSION_TRANSFORM` |
| Initial velocity | 139, 193–201, 264, 271 | Random speed between min and max (139) times a direction within ±spread of `direction` (197–199), stored in `USERDATA1` (264), then rotated into world space (271) |
| `process()` | 277–379 | Runs every frame per live particle: age, forces, motion, colour, scale |
| Age and expiry | 293–299, 376–378 | `CUSTOM.y` advances by `DELTA / LIFETIME`; the particle deactivates past its lifetime |
| Gravity | 43, 311, 324 | `force = gravity`, added to velocity as `force * DELTA` |
| Damping | 131, 328–336 | Reduces speed by `damping * DELTA` and clamps at zero |
| Position update | 340–345 | `TRANSFORM[3].xyz += final_velocity * DELTA` |
| Colour | 42, 44, 155, 161, 248, 347, 352 | Base `color_value` multiplied by `color_ramp` sampled at normalized age (161); written to `COLOR` at spawn (248) and every frame (352) |
| Scale | 30–31, 45, 149, 160, 359–372 | Random scale between min and max (149) times `scale_curve` at normalized age (160), applied to the transform basis (364–371) |

Student explanation of the process stage and the draw stage (29 October 2026):

> The process stage decides how a particle changes. It computes each particle's speed and direction at birth, and afterwards its position, gravity, damping, colour, transparency and size. For example, the hit sparks first spread outward, then slow down, shrink and fade out; all of that belongs to the process stage.
>
> The draw stage decides what the particle looks like. It uses the texture and the draw material to show the particles computed by the process stage on screen. For example, my sparks use a small cross texture and additive blending so they look like bright points; the colour, transparency and size given by the process stage appear when they are drawn.
>
> So even if the particle motion is computed correctly, the result can still be hard to see if the texture, blend mode or draw layer is wrong.

In this project, the process side is the generated shader's `start()` and `process()` (lines 225–379), which write `TRANSFORM`, `VELOCITY` and `COLOR`. The draw side is the GPUParticles2D's `texture` (`spark.png`), its additive `CanvasItemMaterial` and its canvas layer. The level-up celebration's earlier visibility fix worked on the draw side. The particles had been on the world canvas below the upgrade HUD (layer 10); they were moved to an overlay on layer 11, and their process settings did not change.

## 29 October 2026 — Assignment 6 moved onto this repository after `a3`

The Assignment 6 work was done in the course repository's copy of this game (branch `xinghe-b/assignment-2`, folder `fall-2026/xinghe-b/assignment-2/walker-lanternfall-bao-x`). That copy's starting snapshot is byte-identical to this repository's `86d1441`. At Bao's choice, the 16 A6 commits were replayed here onto tag `a3` (`git format-patch --relative` and `git am -3`), keeping their messages and author dates:

| Course repository | This repository | Commit |
|---|---|---|
| 8eb16a2 · a46c055 · ec024c5 | be39f4a · 1e07e7f · f7a79c9 | design and project context, before implementation |
| 3a5be66 · 8535049 · f85990b · c930886 | b03a307 · a1c9a84 · 611e0d8 · 960c77c | effects, tests and tools, captures and cost data, shader study |
| **c3e1273** | **7637dbf** | documents and diary; the film's game-source revision |
| 4eedf34 · b7b4e48 · 4bec76e · 0bb97f6 · 15aaf06 · 5d518b2 · 3c18a0d · 26ab741 | a2ac880 · c187ff6 · da90131 · 0805925 · a343598 · a705c16 · 903bfcc · f9731ca | film, its fix, Visual Profiler record, attribution, contributions, film link, Bao's review |

Conflict resolution:
- `CHANGE-BRIEF.md` takes the A6 brief. The A2 brief stays in `design/CHANGE-BRIEF-assignment-2.md`, and the brief as it stood at `a3` (A2 brief plus the A3 addendum) is kept unchanged as `design/CHANGE-BRIEF-assignment-3.md`.
- `FRICTIONAL.md`, `SOURCES.md` and `TEST-REPORT.md`: both appended sections were kept, A3 first, then A6. `README.md`, `.gitignore` and `godot/game/session.gd` merged automatically.

`godot/` here equals the film's revision `c3e1273` except for A3's additions (`godot/a3/`, `tests/test_a3_assets.gd`, `test_lantern_gate.gd`, `test_a3_camera.gd`, `capture_a3_orbit.gd`, `capture_lantern_gate.gd`) and two A3 edits. One edit is the F4 `a3_room` action in `session.gd`, after line 360 (`weapon_hit.emit` stays on line 227). The other is the 3D physics layer names in `project.godot`. None of these touches the particle code or the gameplay the film shows.

Regression on the merged tree (`evidence/assignment-6/port-a3/`): logic 32, gameplay 65, audio 25 (realtime), A configuration 39, trail/upgrade configuration 79, state 34, edges 18, A3 assets 17, Lantern Gate 14, A3 camera 9. That is 332 checks, 0 failures, with no script or shader errors. `scripts/audit_repo.py --stage final`: 0 problems.

## Assignment 5 — shaders, materials, and the Godot shading language (30 October 2026)

Godot 4.7.2.stable.official.ed1daf0bf, renderer GL Compatibility (driver `opengl3`, adapter Apple M4), macOS 26. Every headless run goes through `scripts/run-test.sh`. Source revision for the final numbers: filled in at the `a5` tag. Rows marked HUMAN CHECK are Bao's to judge; the measured values beside them come from in-engine captures.

### Baseline, before and after

| Suite | Mode | Before A5 (`70c77e9`, `evidence/assignment-5/baseline/`) | After the driver (`0d7cb66`, `regression-after-driver/`) |
|---|---|---:|---:|
| logic | 60 | 32 / 0 | 32 / 0 |
| gameplay | 60 | 65 / 0 | 65 / 0 |
| audio | realtime | 25 / 0 | 25 / 0 |
| defeat_sparks_config | 60 | 39 / 0 | 39 / 0 |
| extra_particles_config | 60 | 79 / 0 | 79 / 0 |
| particles_state | 60 | 34 / 0 | 34 / 0 |
| particles_edges | 60 | 18 / 0 | 18 / 0 |
| a3-assets | 60 | 17 / 0 | 17 / 0 |
| a3-lantern-gate | 60 | 14 / 0 | 14 / 0 |
| a3-camera | 60 | 9 / 0 | 9 / 0 |
| **total** | | **332 / 0** | **332 / 0** |

(checks / failures). No log contains `SHADER ERROR` or `SCRIPT ERROR`.

### Shaders parse

- `hurt_tint.gdshader` (Bao, `e0b47b4`): `test_hurt_tint.gd` asserts the uniform list (`hurt_amount` type 3, range hint 0–1; `hurt_color` type 20) and reads the defaults from the source. `cobblestone_surface.gdshader` (`a8c804b`) and `hint_experiment.gdshader` (`5a7903a`): `test_materials.gd` asserts each uniform list and every hint from the source. Every import after each shader: exit 0, no `SHADER ERROR`.
- Mutations, each made by Bao in the terminal and restored with `git checkout` (`evidence/assignment-5/mutations/`, `d284c05`, `d01df00`). The two hurt-tint runs were back to back, and the rename run overwrote the semicolon run's JSON before it was copied; the file first saved as `semicolon_60fps.json` holds the rename run (3 failures) and is now `rename_60fps.json`. The semicolon run's result is its log, `semicolon_60fps.log` (`SHADER ERROR`, 4 failures).

| Mutation | Test | Exit | Failing checks |
|---|---|---:|---|
| semicolon removed from the colour line | `test_hurt_tint.gd 60` | 1 | 4 of 28; `SHADER ERROR: Expected a ';'`, empty uniform list |
| `hurt_amount` renamed in the shader only | `test_hurt_tint.gd 60` | 1 | 3 of 28 (uniform list, defaults, driver names); the 25 behavioural checks still pass |
| `source_color` removed from `color_tex` | `test_materials.gd 60` | 1 | 1 of 127 (the source-text hint check); the shader still parses |

### Driver: sampled every frame through a real hit

`test_hurt_tint.gd` (agent `872aac6`, review fix `c0de4bd`): real Enter/W/P/R/1 keys and real wraith contact; a sampler at `process_priority` 100000 records the uniform every frame. Run `evidence/assignment-5/driver-r2/`:

| fps | checks | first value after the hit | first zero | game time hit to zero | allowed (one frame) | contact frames ignored in the window |
|---:|---:|---:|---|---:|---:|---:|
| 30 | 28 / 0 | 0.979 (47/48: two ticks per frame) | tick 50 | 0.7958 s | 0.0333 s | 11 |
| 60 | 28 / 0 | 1.0 | tick 49 | 0.8000 s | 0.0167 s | 20 |
| 144 | 28 / 0 | 1.0 | tick 49 | 0.7992 s | 0.0069 s | 48 |

- Retrigger: hits during protection are ignored (one accepted hit per window; the next lands exactly 48 ticks later and starts a new window).
- PAUSED and LEVELUP hold the value, the counter and the blink; resume continues the curve. A tree pause holds the value the driver last wrote (lag 1 tick at 60/144, 2 at 30).
- LOST after a real lethal contact shows 0 with `iframes == 48`; WON mid-window shows 0; MENU shows exactly 0.0; restart writes 0 inside `run_started`.
- Under `Engine.time_scale = 0.5` the 48 ticks took 0.4 s of scaled and 0.80 / 0.80 / 0.799 s of unscaled time: in Godot 4.7 the tint, like the i-frames, follows unscaled frame time.
- Two sessions get distinct materials sharing one Shader; writing one leaves the other unchanged.

### Controlled values (HUMAN CHECK)

In-engine captures, not OS screenshots: `godot/tests/capture_hurt_tint.gd`, driver stopped, `frame_post_draw`, idle frame texels (20,16) lamp and (16,24) coat, scripted F9. Predicted values are the brief's hand table (`CHANGE-BRIEF.md`, Hand calculations).

| Phase | `hurt_amount` | Lamp predicted | Lamp measured | Coat predicted | Coat measured |
|---|---:|---|---|---|---|
| white (`20261030-125036`) | 0 | 242, 184, 75 | 242, 184, 75 | 46, 58, 89 | 46, 58, 89 |
| white | 0.5 | 248.5, 219.5, 37.5 | 249, 220, 37 | 150.5, 156.5, 44.5 | 151, 157, 44 |
| white | 1 | 255, 255, 0 | 255, 255, 0 | 255, 255, 0 | 255, 255, 0 |
| red (`20261030-125259-red`, iframes 27) | 0 | 242, 82.8, 33.75 | 242, 83, 33 | 46, 26.1, 40.05 | 46, 26, 40 |
| red | 0.5 | 248.5, 168.9, 16.875 | 249, 169, 17 | 150.5, 140.55, 20.025 | 151, 141, 20 |
| red | 1 | 255, 255, 0 | 255, 255, 0 | 255, 255, 0 | 255, 255, 0 |

- `hurt_amount = 2.0` set from code read back as 2.0, so `hint_range` did not clamp the stored value; both texels rendered (255, 255, 0), the same as 1.0.
- Capture review, 30 October 2026: opened the white/red PNGs at 0/0.5/1 and the white 2.0 control; independently decoded the named pixels and confirmed the table. At 0.5, 248.5 → 249 and 37.5 → 37 differ by +0.5 and −0.5 byte. At red-phase zero, ideal 33.75 → 33 differs by −0.75 byte. These sub-one-byte differences are consistent with finite GPU precision/modulation and 8-bit quantization, rather than a universal half-up rounding rule. The exact intermediate cause is not isolated by these images. The controlled crops visibly retain more red in the red phase at intermediate tint, while amount 1 flattens both phases to yellow.
- The 2.0 result agrees with the no-clamping prediction: the stored value remains 2.0, while ideal extrapolated RGB (lamp 268,326,−75; coat 464,452,−89 in byte units) saturates to yellow in bounded output. Equality with the 1.0 screenshot is not evidence that `hint_range` clamps. Full reasoning and source lines: `LANGUAGE-NOTES.md`.
- In-engine capture against an OS screenshot of the same held frame (`captures/hurt-tint/20261030-131806-os-compare/`, `tools/a5/os_compare.sh`, `hurt_amount` 0.5, white phase): lamp in-engine (249, 220, 37), OS (244, 221, 82); coat in-engine (151, 157, 44), OS (152, 157, 65). `sips` reports the OS screenshot as Display P3 and the in-engine PNG as sRGB; scale 2.0, one OS pixel per Godot pixel. For the arithmetic table, trust the in-engine sRGB PNG: it samples the rendered viewport directly. The OS Display P3 bytes are in a different colour space; compare them only after a profile-aware conversion, not as raw byte triples.

### In play (HUMAN CHECK)

Bao reported the following in chat on 30 October 2026 after the playtest request: “The yellow after a hit is clear and fades; the red blink is visible; no yellow is left over; restarting works.”. This answers the requested hit/fade, blink, LOST/WON residue and R-restart checklist. These are the player’s reported observations; no new normal-play recording or exact hit count was supplied. Gameplay boundaries remain supported separately by the unchanged-suite results above.

### Hint experiment (HUMAN CHECK)

`captures/a5-materials/20261030-131056-hint/`, band centres sampled 80 px from the edges, Compatibility, Linear tonemap, exposure 1.

| Quad | 64 band | 128 band | 192 band |
|---|---:|---:|---:|
| with `source_color` | 64 | 128 | 192 |
| without the hint | 64 | 128 | 192 |

The brief's Compatibility prediction was 64/128/192 with either sampler; its Forward+/Mobile prediction was 64/128/192 with the hint and 137/188/225 without. Capture review, 30 October: both visible rows have matching dark/middle/light bands. Independently decoded band centres agree with 64/128/192. Compatibility uses the sRGB output path for this control, so the raw sampler does not acquire the extra linear-to-sRGB encoding assumed by the Forward+/Mobile exercise. Under that exercise the correct hinted path is encode(decode(s)), while the unhinted path is encode(s). Equal Compatibility results do not justify treating a roughness or normal texture as colour.

### Interface sweep (HUMAN CHECK)

`captures/a5-materials/20261030-131124-sweep/`: each non-texture uniform of the Floor material at minimum, material value and maximum (tint at the material value, white and black), set in memory. Only the floor rectangle's mean moved; the stand-in stayed (31.63, 40.98, 74.74). Capture review, 30 October: all 15 PNGs were opened together in a labelled five-row comparison. Observations:

| Parameter | Observed difference | Setting that harms the intended look |
|---|---|---|
| `uv_scale` 0.25 / 2 / 4 | A few huge stone features become readable paving at 2 and smaller, denser stones at 4; all maps tile together | 0.25 makes paving implausibly large and loses the repeated-stone read |
| `roughness_min` 0 / 0.55 / 1 | The low value strengthens warm reflected highlights; the high value is more matte. Changes are subtle at this camera | 1 exceeds the fixed max 0.95 and reverses the remap; invalid endpoint order even if the image still renders |
| `roughness_max` 0 / 0.95 / 1 | Zero gives stronger/sharper warm response; 0.95 and 1 are close | 0 is below min 0.55, reverses the intended roughness order and loses the matte-paving response |
| `normal_strength` 0 / 1 / 2 | Zero looks flatter; one restores stone-joint relief; two exaggerates dark/light relief, especially foreground joints | 2 is an exaggerated option; no geometry break is observed. Zero removes the intended normal relief |
| `tint` warm / white / black | White looks cooler/brighter, particularly blue; warm reduces that cast; black suppresses diffuse stone colour but leaves some specular lighting | Black substantially loses surface readability and the warm-paving identity |

These are capture observations, not an additional player signoff or proof that a headless test establishes appearance. StandIn stays visually consistent across the Floor-only material sweep.

Re-captured after Bao's line-22 change (`0b91838`) at `4246f94`: `captures/a5-materials/20261030-170453-sweep/`. Floor mean RGB at `normal_strength` 0 / 1 / 2: (101.26, 92.19, 116.86) / (100.50, 91.25, 115.70) / (98.91, 89.48, 113.57), against (101.26, 92.19, 116.86) / (99.76, 90.44, 114.73) / (96.90, 87.26, 110.90) before the change. Bao's look at the new `normal_strength` row: “0: the surface is flatter, the texture is still there, and the normal relief is off. 1: the stone edges and joints look more three-dimensional; a moderate effect. 2: stronger light and dark relief, deeper joints, an exaggerated bump.”.

### One shader, two materials (HUMAN CHECK)

- Material edit (`20261030-131126-one-material`): Floor `uv_scale` 2 → 4 in memory changed the floor rectangle (largest channel difference 73) and left the stand-in at difference 0. Capture review: the floor stones become visibly smaller/more repeated, while the StandIn remains unchanged.
- Repeated at `4246f94` after line 22 (`20261030-170456-one-material`, pair `20261030-170452-pair`): the same edit changed the floor (largest channel difference 72) and left the stand-in at difference 0.
- Shader edit (Bao, 30 October, 16:37). Prediction recorded first (`evidence/assignment-5/bao-shader-edit/PREDICTION.md`, `e5c0272`): multiplying the end of the ALBEDO line by 0.5 darkens the diffuse colour of both Floor and StandIn because they share the shader; stone size and normal detail stay the same; highlights need not darken in proportion; other props are unaffected. Bao edited `cobblestone_surface.gdshader:19` by hand, ran `capture_a5_materials.gd -- --compare-shader bao-edit`, and restored the file with git (`captures/a5-materials/20261030-163723-compare-shader-bao-edit/`, `99bb6f6`). Floor mean (99.76, 90.44, 114.73) → (52.83, 46.55, 63.29); stand-in (31.63, 40.98, 74.74) → (12.36, 16.99, 35.66); every pixel in both rectangles changed. Bao's observation: “The diffuse colour of the floor and the StandIn both darken; the stone texture and the relief detail stay the same.”.
- An earlier run by an agent session (Codex) multiplied ALBEDO by `vec3(0, 1, 0)` and turned both objects green (`captures/a5-materials/20261030-single-line-study/`). It edited and restored `godot/shaders/cobblestone_surface.gdshader` byte for byte (SHA-256 match), which breaks the rule that no agent edits `godot/shaders/`; the committed shader is unchanged.

### Material wiring

`test_materials.gd` (agent audit `52ee2db`, review `a3eaf2f`, expectation update `92f4186`): 126 / 0 after a fresh import from an empty `godot/.godot` (`d7d03b8`, no tracked file rewritten); 127 / 0 after the PlaneMesh floor; the `source_color` mutation exits 1. After restoring the one-line shader experiment, `scripts/run-test.sh test_materials.gd 60 120` again passed 127 checks, 0 failures, with no SHADER ERROR or SCRIPT ERROR; log: `evidence/assignment-5/20261030-capture-review/materials-restored-60.log`. After Bao's line-22 change, at `4246f94`: import with no `SHADER ERROR`, `test_materials.gd` 127 / 0, `test_hurt_tint.gd` 28 / 0 at 30, 60 and 144 fps (`evidence/assignment-5/after-line22/`).

### Texture data

`curl_ratio` on the source PNGs, stride 4, threshold 0.5 (`a7f1336`, `a3eaf2f`):

| Map | `directx = false` | `directx = true` | Bound |
|---|---:|---:|---|
| `cobblestone_floor_08_nor_gl_1k.png` | 0.2236 | 1.7764 | both cobblestone materials |
| `cobblestone_floor_08_nor_dx_1k.png` (calibration) | 1.7764 | 0.2236 | none |

The GL file reads low in the GL convention, so the sign was not flipped.

### Ambient source in the A5 room

`captures/a5-materials/20261030-131416-ambient/`: as loaded (Sky, no sky) and Color give identical means; Disabled and energy 0 darken both; energy 2 brightens both. Under Compatibility the Sky source without a sky still applies the ambient colour and energy.

### Import settings

Set by `tools/a5/set_texture_imports.py` on the `.import` files Godot generated (`dc5c53a`, `2df4c4b`); a fresh import rewrote none of them. Step 4 editor conversion: completed by Bao in the editor (`43dfe20`). `godot/a5/scratch/standard_conversion.tscn` (its PlaneMesh and the StandardMaterial3D with the three maps were set up earlier by Codex) now holds a ShaderMaterial, and the generated code is `godot/shaders/standard_generated.gdshader` (48 lines). After the conversion the scene's three textures are built-in CompressedTexture2D resources whose `load_path` points into `res://.godot/imported/` rather than references to the source PNGs; the game never loads this study scene. Import dock: not inspected; the four cobblestone `.import` files read after the conversion still hold the planned values. Before the conversion session, all 32 `.import` files matched their pre-session SHA-256 hashes (`evidence/assignment-5/20261030-capture-review/import-comparison.json`). With the editor still open after the conversion, `git status` showed no `.import`, `project.godot`, scene or shader change; after it closed, `git status` again showed no `.import` or `project.godot` change. `git status` after Bao's Step 4 editor session records any rewrite; the open editor has already re-saved `godot/project.godot` (a standard header comment and one key moved, no value changed).

### What the agent got wrong (Assignment 5)

| Mistake | Caught by |
|---|---|
| The CLAUDE.md draft called the editor-generated `particles_generated.gdshader` hand-written | Checking ownership against the A6 records (`8cd444a`) |
| The driver test's one-frame tolerance was the largest delta in the window (0.00806 s at 144, wider than 1/144), and its time-scale row multiplied frames by that maximum (0.926 s) | Reading the 144 fps JSON (`c0de4bd`) |
| The audit's VRAM figure was an unmeasured estimate, and its curl threshold of 1.0 would pass a map with no surface behind it | Review (`a3eaf2f`) |
| The audit judged that the Sky ambient source "probably does not light" the room | Positive-control captures (`481c703`) |
| The main session's first material room packed a full copy of the A3 room instead of inheriting it, and the build script claimed Godot wrote UIDs | Reading the saved file before committing; the audit (`10a94ef`, `a3eaf2f`) |
| The main session's evidence-split row put the hint experiment under the A3 lights | The audit (brief revision 10/30) |

### What a headless run cannot show

Any colour, brightness or readability on screen; whether the stones read as raised; the look of the sweep; what the GPU allocates. Rendered PNG inspection and the reported playtest above provide separate visual evidence; neither is inferred from a headless pass.

## Assignment 7 — animation with Claude and Godot (13 November 2026)

Godot 4.7.2.stable.official.ed1daf0bf, renderer GL Compatibility (driver `opengl3`, Apple M4), macOS 26. Branch `assignment-7`, started from `9ccf078` (the `a5` commit). Every headless run goes through `scripts/run-test.sh`. The contract is [CHANGE-BRIEF.md](CHANGE-BRIEF.md). Rows marked HUMAN CHECK are Bao's; none has been done yet.

### Routes (named per clip)

| Clip | Kind | Route | Driven by |
|---|---|---|---|
| `walk` | looping sprite cycle | Sprite2D with an AnimationPlayer frame track (`Body:frame`, discrete, nearest) | the courier's state machine (`player.gd`) |
| `dash` | committing action, startup / active / recovery | cutout rig baked from code (`build_courier_visual.gd`, saved with `ResourceSaver.save()` to `courier_visual.tscn` and `courier_clips.tres`) | the courier's state machine (`player.gd`) |

Both clips sit in one AnimationPlayer with `callback_mode_process = ANIMATION_CALLBACK_MODE_PROCESS_MANUAL`; `player.gd` is the only code that calls `play()` or `seek()` on it, once per simulation tick and on every override. Nothing advances on the idle or physics clock by itself; no AnimatedSprite2D, AnimationTree or method track; no gameplay fact is keyed in a clip. The dash press arrives in `session._unhandled_input` and is consumed by the next `player.step()`.

### Order of work

| Step | Commit | What |
|---|---|---|
| Brief | `72237fd` | CHANGE-BRIEF (A7) and CLAUDE.md committed before any code; baseline |
| Pin | `164d336` | `test_courier_pin.gd` and a Movie Maker replay of its timeline, on unchanged code |
| Make the clips | `7decc27` | builder, saved scene and library, read-back test; not wired |
| Wire, no behaviour change | `77d193e` | `player.gd` hosts the visual; pin unchanged; replay identical |
| Dash tests first | `9a2c230` | structure and edge suites, failing on `77d193e` |
| The dash | `6b5edab` | tuning, card, input, phases, interrupts; all suites pass |
| Mutations | `09f2add` | eight mutations in `git worktree`s; Godot 3 names probe |
| Records, fresh clone | `5783447`, `159a006` | README, TEST-REPORT, SUBMISSION, CONTRIBUTIONS; all 20 runs from a fresh clone |
| Wrapper and session rules | `a0b149c` | `run-test.sh` fails on resource-load errors, with a self-check; resume and git rules in CLAUDE.md; the four objectives; the session check |
| Phase table r1 | `25603f8`, `39bbf18`, `b72ffdd` | brief revision (Bao's request, Codex's proposal); tuning, keys and read-back together; behaviour pins left failing; r1 captures |
| Re-pin after Bao kept r1 | `eef8ce8`, `9f28e77`, `eddbf66` | dash edges and structure re-pinned in their own commit; mutations and all runs on r1; records |
| Gaps against the full assignment text | `beb56af` … `3b7f56b` | clips in `godot/animations/`; CLAUDE.md agent draft r2; pin through real input; `Animation.step` pinned; hits before/on/after every boundary; two clocks measured; the four required mutations; sprite credits; frame-strip kit; facts sheet; SUBMISSION and TUNING; structure test through real input |

### Results (r0, 6 / 10 / 12, at `6a340da`)

This table and the edge and mutation paragraphs below are the r0 results, kept as they were. The r1 results and the checks the full assignment text asks for are in "Use It, against the full assignment text" below.

| Check | Evidence | Result |
|---|---|---|
| Baseline, before any change | `evidence/assignment-7/baseline/RUN.txt` (import from an empty cache) | 14 runs, all exit 0: 459 checks over 12 suites, 543 assertions counting `test_hurt_tint` at 30, 60 and 144 |
| Pin on unchanged code | `evidence/assignment-7/pin/test_courier_pin_60fps.log` | 23 / 0: the cell, mirroring and pose tick by tick for walking, stopping, walking left, the facing dead zone, a hit, a level-up, the evolution, defeat, victory, restart and the missing-art placeholder; the tint path |
| Pin after the refactor and after the dash | `evidence/assignment-7/after-refactor/`, `evidence/assignment-7/after-dash/` | 23 / 0 both times, test file unchanged |
| Pixel pin, refactor | `captures/assignment-7/pin-after/compare.json` | the 216 Movie Maker frames of the pin timeline are identical to `pin-before`, whole frame and courier crop; the 216 log lines match |
| Pixel pin, dash added (still locked) | `captures/assignment-7/pin-after-dash/compare.json` | identical through frame 185. From frame 186 the level-up shows different cards: the seeded offer changed because the pool now holds the dash card, and the card picked with "1" raised max HP (HP 8 → 12). Expected from the brief; no existing test pins the offers |
| Read-back | `evidence/courier_clips.json` | 73 / 0: every track resolves (the assignment's `track_problems`); frame keys, times and values for all nine sprite clips; discrete updates; every key below `hframes * vframes` (10); loop modes; walk seam (last key 3 ≠ first key 2; gap to the end 8 frames = key interval); dash keys, values and transitions per phase; a key at 0, 6, 16 and 28 on every continuous track; region rectangles cover the cell's opaque pixels once; rest pose and pivots on the cell; manual clock; no autoplay; no Godot 3 names |
| State machine structure | `evidence/courier_states.json` | 9 / 0: priority `override > dash > hurt > cast > walk > idle`; a clip for every state and override; the dash transition table; Tuning's phase ticks equal the clip's boundary keys; one animation driver; no other script plays, seeks or sets the frame; clip and cell follow the pose for 82 ticks of walking, cast, a hit and a level-up |
| Dash edges | `evidence/dash_edges_30fps.json`, `_60fps`, `_144fps` | 41 / 0 at each rate (below) |
| Tests first | `evidence/assignment-7/test-first/` | on `77d193e`: structure 3 failures of 9, edges 19 failures of 20 (the run stops when the missing card is applied) |
| Regression after the dash | `evidence/assignment-7/after-dash/RUN.txt` | the 14 baseline runs, same counts, all exit 0 |
| Mutations | `evidence/assignment-7/mutations/mutations.json` | 8 of 8 caught (below) |

Dash edges, through `Input.parse_input_event` and real contact with a wraith placed on the courier: a press while locked does nothing; the card is offered while locked and unlocks the dash; the press is a request until the next tick; phases 6 / 10 / 12 ticks; startup and recovery hold still with input held; 5.5 px per active tick, 55 px; walking resumes after; the rig shows for all 28 ticks and the sprite returns after; the cooldown starts at 60 when the dash ends; a press after 59 cooldown ticks is dropped and a press after 60 starts a dash; a press during a dash is dropped and not queued (checked past the cooldown); no input dashes along the facing, input during the dash does not steer it, and a diagonal is normalised; a hit on the last startup tick cancels with no cooldown, shows hurt, and allows a new dash; a hit on the first or last active tick lands (damage, i-frames) and the dash continues, keeping the dash pose; a hit on the first recovery tick cancels with the cooldown started; a level-up at startup frame 2, active frame 9 and recovery frame 20 freezes the dash with the run, shows the level-up cell, and resumes with the phase lengths unchanged; death during the dash shows defeat; R restarts with the dash locked and cleared; the arena edge and a market stall stop the dash; the beam keeps firing and the dash pose outranks the cast pose; `Input.action_press("dash")` never reaches `_unhandled_input`; every phase change seen is in the table; and in the real physics loop, with `move_right` held and Shift parsed, a recorder after the session logs 60 consecutive ticks with 6 / 10 / 12 ticks and 55 px at 30, 60 and 144 fps.

Mutations, each in its own detached `git worktree` of `6a340da` with an import from an empty cache:

| Mutation | Caught by |
|---|---|
| walk frame track set to continuous | `walk-discrete` only: with nearest interpolation and adjacent cells 2 and 3 the cells played back are unchanged |
| `Rig/Hips:rotation` renamed `Rig/Hip:rotation` | `every-track-resolves`, dash keys, boundaries, spacing, playback |
| walk `loop_mode` removed | `walk-length-and-loop` |
| walk `loop_mode = 1` replaced by Godot 3 `loop = true` | `no-godot3-names` only (the clip still loops, see the probe) |
| walk key 3 changed to 10, past the last cell | frame keys, frames inside the sheet, playback |
| dash Hips key at frame 6 moved to frame 7 | dash keys, boundaries, playback; `clip-boundaries-match-tuning` |
| `DASH_ACTIVE_TICKS` 10 → 11 | 13 dash edges; `tuning-phase-table` |
| hits ignored during the active phase | the two active-hit edges, `not-invincible-during-active`, death during the dash |

Godot 3 names in 4.7.2 (`godot/tests/probe_godot3_names.gd`, `evidence/assignment-7/godot3-names/probe.json`): setting `loop = true` on an Animation, from script or in a `.tres`, gives `loop_mode = 1` (linear), so in this version it does loop; `playback_speed = 2` on an AnimationPlayer leaves `speed_scale` at 1; on an AnimatedSprite2D `frames` is accepted as `sprite_frames`, and `playing = true` does not play. A continuous frame track with linear interpolation shows cells 2,2,2,2,3,3,3,3,3 between keys 2 and 3 at 0 and 8 frames (it switches four ticks early) and sweeps 2,3,3,4,4,5,5,5,6 between 2 and 6.

Registration (measured from the PNG): the walk cells share the foot line y = 31; coat centroids (16.2, 22.3) and (16.3, 22.5); lamp centroids (20.0, 14.8) and (20.2, 14.7). Drift under one pixel; no offset track.

### Frame strips (Movie Maker, 60 fps, `--debug-collisions`; movie frame N is log line N)

| Capture | Files |
|---|---|
| Pin timeline, before and after | `captures/assignment-7/pin-before/`, `pin-after/`, `pin-after-dash/` (`frames.log`, `compare.json`, strips) |
| Walk cycle, two cycles | `captures/assignment-7/walk/strip-walk-2cycles.png`, `frames.log` |
| Dash, the first dash, a press dropped in the cooldown, the second dash | `captures/assignment-7/dash/strip-dash-1.png`, `strip-dash-2.png`, `frames.log` |
| Each clip frame alone, 8x on grey | `captures/assignment-7/clip-strips/strip-walk.png`, `strip-dash.png` |

Claude's reading of the strips (a claim, not a human check): the walk alternates cells 2 and 3 every 8 ticks with no visible jump between them. In the dash, startup shows a small dip and backward lean. Active shows the body lifted a pixel and leaning about 20° forward with the lamp trailing. Recovery settles back with a slight overshoot to the rest pose, which is cell 2. At the strongest lean the coat separates from the legs. In play the courier is small and dark on a dark ground, so the lean is subtle at 1280 x 720.

### The four objectives, in this project

| Objective | Where it is here | What shows it |
|---|---|---|
| **Tracks of keys.** A clip is tracks, each a node path and a property, holding keys at times. | `courier_clips.tres`: `Body:frame` (discrete, nearest) in every sprite clip; `Rig:position`, `Rig/Hips:rotation`, `Rig/Hips/Chest/Neck:rotation` (continuous) in `dash`; `Body:visible` / `Rig:visible` in every clip | `every-track-resolves` and the key checks in the read-back; the renamed-path and key-past-the-last-cell mutations fail it; the probe shows what a continuous frame track does |
| **One authority.** Exactly one thing decides what the courier shows. | `player.gd` alone plays and seeks the AnimationPlayer, once per tick and on every override; every clip keys both visibility tracks, so no clip leaves the previous one's state behind | `one-authority-in-source` and `one-animation-driver` (structure test); `clip-and-cell-follow-the-state`; the level-up and death edges, where an override takes over mid-dash and hands back |
| **Two clocks.** The simulation ticks at 60 Hz; frames render at whatever rate the window runs. | AnimationPlayer in manual mode, seeked from integer tick counters; the dash press arrives on the process side and is consumed on the next physics tick; no gameplay fact is keyed in a clip | `real-loop-phase-ticks` gives the same 4 / 10 / 6 ticks (r1) and 55 px at 30, 60 and 144 fps; `two-clocks-at-<rate>` measures 0 s between the clip and the gameplay tick; the level-up edges freeze the dash with the run; `press-is-a-request-until-the-tick` |
| **Feel designed in frames.** Timing is written as frames per phase before it is keyed. | The phase table in CHANGE-BRIEF (r1: startup 4, active 10, recovery 6 ticks, from r0's 6 / 10 / 12; cooldown 60), keyed at 0, 4, 14 and 20 with ease-in through startup and ease-out through recovery; interrupts defined per phase | `clip-boundaries-match-tuning`; the hit edges on both sides of every phase boundary; the one-frame-late key and one-tick-longer mutations. Whether the timing *feels* right is the HUMAN CHECK below |

### After the agent session

`python3 -I scripts/session_check_a7.py <session.jsonl> 9ccf078 evidence/assignment-7/session-check/session-check.json`, run on this session's transcript with `HEAD` at `159a006`, read-only git:

- The transcript has no final `result` event. The session ran in the Claude desktop app, whose transcripts do not write one; only a headless `claude -p --output-format stream-json` run does. The check therefore reads the transcript directly: 168 recorded tool calls at the last run of the check, 3 tool errors (a browser call made before the pane was open, and two shell commands that exited 1, both retried), and 0 Stop-hook errors.
- `9ccf078..159a006` changes 176 files. In `godot/` outside `godot/tests/`, only the eight files the brief names change: the player folder, `progression.gd`, `tuning.gd` and `session.gd`. No out-of-scope path changes: shaders, effects, A3/A5 scenes, audio, assets, UI, enemies, weapons, pickups, world, `game_state.gd` and `project.godot` are all untouched.
- The wrapper gap from the assignment's list is closed: `scripts/run-test.sh` now also fails on resource-load errors. `scripts/check-run-test.sh` shows that the old wrapper exits 0 on `fixture_resource_load_error.gd` and the new one exits 1, while a passing suite still exits 0.

### HUMAN CHECKS — Bao

| Check | How | Result |
|---|---|---|
| The walk cycle reads at normal speed and at 0.25 | `scripts/play-dash.command`, then `scripts/play-dash.command slow` | Bao, 20 November: "The human checks all showed no problem." |
| The dash reads: anticipation, commitment, settle | same | no problem reported (20 November); on the dark slate the lean and the return to upright are not clear enough (Bao's r2 observation, TUNING.md) |
| The 60-tick gap between dashes is felt | same | no problem reported (20 November) |
| Registration drift or the coat–legs gap visible in play | same | no problem reported (20 November) |
| The phase table | Bao asked for 4 / 10 / 6 and kept it | "Keep 4/10/6." (13 November); no reference measured |
| The committing action's strip read at each phase boundary against the phase table | `captures/dash/r2/` frames 5, 7, 12 and 15 (dash frames 0, 4, 14 and the walk sprite after 20; `frames.log`) | Bao, 22 November 2026: "All four frames match." |
| One revision driven by what Bao saw in play, with a prediction, two strips and the verdict | TUNING.md, r1 → r2 | done: Bao's observation and prediction (`fd5f1c7`), strips r1 and r2 recorded by Bao (`captures/dash/`), the outline (`5f09b7f`), Bao's verdict "Keep. It is clearer." |
| The cycle seam: at least five wraps at normal speed, no stutter, duplicate or jump | `scripts/play-dash.command` | no problem reported (20 November) |
| The action in play many times, with an interrupt in each phase; startup, active and recovery read as distinct | same | no problem reported (20 November) |
| Registration: the cycle's strip shows no drift within the cells | `captures/walk/r1/` (recorded by Bao, 20 November, 30 fps) | Bao's verdict on the strip (20 November): "Looked at it; no drift." Claude's reading (a claim): frames 1–3 are the cast pose after the first beam (`pose=cast` in `frames.log`), not a loop skip; frames 4–15 run 3, 2, 3, four frames each (8 ticks at 30 fps); no duplicate at the 3 → 2 seam on frame 8; no visible drift between cells 2 and 3, consistent with the measured sub-pixel registration |
| Both clips over the darkest and the lightest stretch of the level | in play | on the dark slate the coat and leg edges blend into the ground (Bao, 20 November); revision r2 |
| Claude's strip readings beside Bao's verdicts, at least one disagreement or "none" | TUNING.md | one: on r2 Claude reads the back-of-coat outline as a detached line (dark ink between it and the coat); Bao finds the body clearer in play and keeps it. Also earlier: Bao's brief called the rig brighter, and Claude's measurement found the same colours |
| The film watched and listened to in full | the final export, `claude-liam-walker-lanternfall-bao-x-animation-gamedev.mp4` (8:51, SHA-256 `3ce7f3f2…b131b`) | Bao, 20 November 2026: "Watched it. Good." Asked whether that was the whole film with the sound on: "Yes, I watched all of it." |

The tuning prompt, filled in for this project, for one change after play:

```text
Read CLAUDE.md first. The current capture is in captures/dash/r<N>/ and its per-frame log is
captures/dash/r<N>/frames.log. What I saw playing at normal speed and at --time-scale 0.25:
<what you saw, in visual terms>.

Read the frames at each phase boundary in CHANGE-BRIEF.md (0, 4, 14, 20), with the log lines for the
same frames, and say where the motion and the table disagree. Then propose one change, to the phase
table or to one key's transition. Before editing, say what the capture should show afterward. After I
approve, make only that change, update the read-back test's expected values, and stop so I can
recapture and play. Do not commit.
```

The tuning prompt changes a clip and its read-back expectations together. That is allowed because the read-back pins the clip's structure, not the game's behaviour. A phase-length change also changes the dash rules, so `test_dash_edges.gd` would be re-pinned in its own commit, after play.

### Fresh clone before the tag (22 November 2026)

`assignment-7` at `b744a09` was cloned into an empty folder, imported once with `/Applications/Godot.app/Contents/MacOS/Godot --headless --path godot --import` (exit 0), and then run through `scripts/run-all-a7.sh`. All 23 runs passed, and their counts are identical to `evidence/assignment-7/r2/RUN.txt`. No line reading SCRIPT ERROR, SHADER ERROR or Failed loading resource appeared in the import or in any test log, and no tracked file under `godot/` changed. Output: `evidence/assignment-7/fresh-clone-b744a09/RUN.txt`.

The commits after `b744a09` change only records: the human checks, FRICTIONAL, the film link and SUBMISSION. `godot/` is identical from the film's source revision `5f09b7f` to the submitted commit (`git diff 5f09b7f a7 -- godot` is empty). A first attempt that day called `godot` without the app path, so it never imported, and its results were discarded.

### Use It, against the full assignment text (13 November 2026, phase table r1)

Canvas replaced the assignment page with the full text on 13 November 2026 (18:08 UTC; due Sun 22 November 23:59). The checks it lists, at `3b7f56b`, every headless run through `scripts/run-test.sh` (`evidence/assignment-7/full-text-gaps/RUN.txt`):

| Check | Evidence | Result |
|---|---|---|
| Baseline | `evidence/assignment-7/baseline/RUN.txt` (before), `evidence/assignment-7/full-text-gaps/RUN.txt` (after) | the 14 earlier runs, same counts before and after: 459 checks over 12 suites (543 assertions with `test_hurt_tint` at three rates), all exit 0 |
| Pins | `test_courier_pin.gd` (committed before the change, `164d336`); `test_courier_pin_input.gd` (real input, added after the change) | `courier_pin` 23 / 0 before and after. `courier_pin_input` 11 / 0 at 30, 60 and 144 fps, both on `9ccf078` (a worktree, before any A7 change) and now: run states in order, the cell, mirroring and pose each step, walk speed (60 px after 40 steps), the hit (hp 10 → 8, i-frames 48, knockback). Nothing changed that the brief did not predict; the seeded card offer changes with the new card (pixel pin, frame 186) |
| Read-back | `evidence/courier_clips.json` | 83 / 0: `every-track-resolves` (the assignment's `track_problems`), `<clip>-frame-keys`, `<clip>-step` (1/60 s on all ten clips), `<clip>-length-and-loop` (`LOOP_LINEAR` walk, `LOOP_NONE` others), `<clip>-discrete`, `<clip>-frames-inside-sheet` (below `hframes * vframes` = 10), `walk-seam`, `dash-keys` / `dash-phase-boundaries` / `dash-spacing` at 0 / 4 / 14 / 20 |
| Mutations | `evidence/assignment-7/mutations/mutations-required.json`, each in a fresh `git worktree` with no `godot/.godot` | the four required: track subname `rotation` → `rotaton` fails 5 checks including `every-track-resolves`; walk `loop_mode = 0` fails `walk-length-and-loop`; a key on cell 10 fails 3; reimport from an empty cache passes read-back and structure (a cutout rig has no importer settings to lose). Nine extra, all fail as expected, including `Animation.step` left at its default (`walk-step`) |
| Fresh cache | the same run, and `evidence/assignment-7/fresh-clone/` | every mutation worktree imports from an empty cache before its run; the rig read-back passes there |
| State machine | `evidence/courier_states.json` | 10 / 0: the table against the resource (priority, a clip for every state and override, the transition table, Tuning against the clip's boundary keys, one driver, one authority in source) and `real-input-clip-and-cell-follow-the-state`: 160 real-loop steps with parsed movement, dash and card keys; the current clip is read through `current_animation` (AnimationPlayer route); all six states seen |
| Edges | `evidence/dash_edges_30fps.json`, `_60fps`, `_144fps` | 51 / 0 at each rate: a hit one frame before, on and after each boundary (frames 3/4/5, 13/14/15, 19/20/21) with the brief's outcome, plus the r0-era edges re-pinned for r1 |
| Frame strips (fixture) | 30 fps preview strips recorded by Bao: `captures/dash/r1/`, `captures/dash/r2/`, `captures/walk/r1/`; earlier 60 fps game captures run by Claude Code in `captures/assignment-7/` | trigger and phase-boundary frames 4/5/7/12/15 kept for each dash revision, read against `frames.log` |
| Two clocks | `two-clocks-at-<rate>` in `test_dash_edges.gd` | the clip advances only when the physics tick seeks it; gameplay reads the dash on the same tick: 0 s apart at 30, 60 and 144 fps. Rendered frames trail the physics step by a span of 0, 0 and 15.3 ms |
| The cycle seam, the action in play, registration, against the background (HUMAN CHECKS) | the HUMAN CHECKS table above | reported by Bao on 20 November; the dark-slate finding led to revision r2 |
| Claude against you | TUNING.md | one disagreement recorded: the r2 outline on the coat's back (TUNING.md, r1 → r2) |

What the headless runs cannot show: whether the walk wraps without a visible seam, whether the three dash phases read in play, whether the courier is readable over the darkest and lightest ground, and whether the timing feels right. Claude's readings of the strips are claims.

Departures from the assignment's order, recorded rather than rewritten:
- The resource-load rule in `scripts/run-test.sh` was committed after the first setup (`a0b149c`), not before Step 1.
- The real-input pin was written after the change and shown to pass on `9ccf078` in a worktree.
- The first CHANGE-BRIEF.md and the phase tables were drafted by agents (Claude Code for r0, a Codex proposal for r1). Bao's own rewrite, with the seven short answers, became the contract on 18 November.
- The work ran in one desktop session from the brief, not from the chapter's prompt files.
- The 60 fps captures were run by Claude Code from the terminal.

Agent mistakes caught while building (each by reading output, not a pass count):
- The first pin record failed with a `SCRIPT ERROR` (an int compared with a String). The pin also first read the i-frames 60 ticks after the hit, and the input pin read the step before the hit. Both were fixed after reading the recorded values.
- The edge test first read the phase after the hit tick and reported the hit as landing on no dash. It now records the phase changes inside the tick.
- The structure test first compared the clip with the state after the whole tick. The clip follows the pose chosen inside `step()`, and that one-tick lag is pinned behaviour.
- The r1 re-pin missed a literal `before.size() == 5`; it failed at all three rates until fixed.
- Parse errors caught by the wrapper's `SCRIPT ERROR` rule: a typed array assigned an untyped one, an `Array.repeat` that does not exist, and a static call on a preloaded script.
- A header edit failed inside a chained command and the commit went through without it; it was caught in the output and fixed in `6a340da`.
- The session-check count in this report did not match its JSON; fixed in `ce8d1c6`.
- Movie Maker printed "156 frames" for a capture that wrote 211 PNGs. Counting the files confirmed 211, one per log line.

## Assignment 9 — teach one game-AI technique (1 December 2026)

Godot 4.7.2.stable.official.ed1daf0bf, `gl_compatibility`, macOS (Apple M4 Pro). Brief committed first, at `8b43477`; `godot/` unchanged from `a8` (`57d19ec`).

### Baseline, before any change

| Check | Evidence | Result |
|---|---|---|
| Import from an empty cache | `evidence/assignment-9/baseline/import.log` | `--headless --path godot --import --quit`, exit 0, no `ERROR` lines |
| Every earlier test at its pinned rate, A7 wrapper | `evidence/assignment-9/baseline/RUN.txt` (`scripts/run-all-a7.sh`) | 23 runs, all exit 0: 17 suites, 668 checks, 848 assertions counting `test_hurt_tint`, `test_courier_pin_input` and `test_dash_edges` at 30, 60 and 144 fps. Every count equals A7's r2 run |
| Wrapper self-check | `scripts/check-run-test.sh` | the resource-load fixture exits 1, `test_courier_states.gd` exits 0 |

The suites rewrite the tracked `evidence/*.json` files on every run. The rewritten copies are in `evidence/assignment-9/baseline/json/`. Against the committed files they differ only in the `utc` stamp, object IDs (`ShaderMaterial#…`, `m1`, `m2`) and `real_seconds`, so the committed files were restored.

### The A9 wrapper

`scripts/run-test.sh` takes the project path from `GODOT_PROJECT` (default `godot`), as the assignment's version does, so the same script runs the game, `teach/starter/` and `teach/solution/`. Everything the earlier wrapper did is kept: the macOS watchdog in place of `timeout`, the Godot.app fallback, and failing on `SCRIPT ERROR`, `SHADER ERROR` and resource-load errors. Logs are now named `logs/<project>_<test>_<rate>.log`, and `scripts/run-all-a7.sh` reads them under that name.

| Check | Evidence | Result |
|---|---|---|
| A folder without `project.godot` | `GODOT_PROJECT=teach/nowhere ./scripts/run-test.sh test_logic.gd 60` | exit 2, "No project.godot in teach/nowhere" |
| Every earlier test, A9 wrapper | `evidence/assignment-9/after-wrapper/RUN.txt` | 23 runs, all exit 0, every count equal to the baseline |
| Wrapper self-check | `scripts/check-run-test.sh` | the resource-load fixture exits 1, `test_courier_states.gd` exits 0 |

### Build step 1 — the turret, its debug view and the rule tests (agent, approved by Bao 1 December)

Added: `godot/features/turrets/turret_brain.gd` (the state machine, pure logic, no session reference),
`turret.gd` (HP, hit gap, greybox drawing), `turret_debug.gd` (F5); `session.gd` steps turrets once per tick between
the courier's weapons and enemy movement, applies their shots through `damage()`, and applies enemy contact to them;
`test_no_weapons` (tests only); turret numbers in `tuning.gd`; the two damage-card flags in `progression.gd` (the
cards arrive with deploying). Turrets are placed with `session.place_turret()` in this step; the T press is not
wired yet, so nothing changes in play.

Tests drive the real main scene and its own physics loop (seeded run 7270, no spawns, the courier's weapons off,
enemies placed and held still unless a case lets them walk); input through `Input.parse_input_event`; no test calls
`decide()`.

| Run | Evidence | Result |
|---|---|---|
| `test_turret_rules.gd 60` | `evidence/assignment-9/turret-step1/godot_test_turret_rules_60fps.log` | 27 checks, 0 failures: R1 (exactly 6 tiles acquired, 144.5 px not, the first tick in range), R2 (kept at 7 and exactly 8 tiles, released at 8.1 within one tick, no flicker over 120 ticks between 5.9 and 6.1, never acquired between 6.1 and 7.9), R3 (nearest, tie to the first spawned both ways), R6 (retarget the tick after a kill, Idle when none is left), R8 (no decision, turn or cooldown progress over 60 paused and 61 level-up steps), R9 (3 shots = 3 `weapon_hit`, HP lost = shot damage, nothing moved, no run-state change), R10 (moth 1, wraith 2, hits at ticks 1, 49 and 97, removal at 0 HP, path unchanged over the turret) |
| `test_turret_timing.gd` 30, 60, 144 | `…/godot_test_turret_timing_{30,60,144}fps.log` | 12 checks, 0 failures at each rate: 4° per tick, the short way, fires within 6° (tick 21 for 90°), across the ±180° seam, a half turn by tick 44; shots at ticks 1, 46, 91 and 136 at every rate (22 or 23 rendered frames apart at 30 fps, 45 at 60, 108 at 144); damage 2, 2.4, 2.6 and 3, read when firing; a target lost in Cooldown leaves the turret cooling down, then Idle |
| `test_turret_debug.gd 60` | `…/godot_test_turret_debug_60fps.log` | 5 checks, 0 failures: off at the start, F5 on and off, each tick's label equals the state and HP, the line ends on the held target and disappears after the kill, a new run starts off |
| All game runs, `scripts/run-all-a9.sh` | `evidence/assignment-9/turret-step1/RUN.txt` | 28 runs, all exit 0; the 23 earlier runs give the baseline counts; wrapper self-check passes |
| Mutations, `scripts/mutation-a9.py` | `evidence/assignment-9/mutations/mutations.json` | 14 of 15 caught, all on failed assertions, none on a script error (below) |

Mutations, each in a copy of the working tree with an import from an empty cache: the acquire boundary as `<`
(Bao's prediction 2), release at 6 tiles (no hysteresis, F1), release on the 8-tile boundary, ties to the last
spawned, a dead target kept until freed (F2), the aim error not wrapped (F3), 5° per tick, the card bonuses multiplied
(Bao's prediction 4: 3.12), a 44-tick cooldown, turrets deciding outside PLAYING (F6), enemies walking at the turret,
no hit gap, a destroyed turret kept (F7), and the debug view left on across runs: all caught. Not caught:
removing `is_instance_valid()` from the lost-target test. In Godot 4.7 a freed reference compares equal to null
(`evidence/assignment-9/headless-facts/probe_freed.log`), so `target != null` already drops a freed target; the
mutation changes nothing, and F2's real risk is the dead target still in memory, which is caught.

Found while making the checks fail: the first seam case passed with the aim error unwrapped, because the barrel turned
across the seam within the same tick. A case with the barrel at 175° and the target at -179° (fire before crossing)
was added, and the mutation is now caught. The first hit-gap mutation was caught only by a script error (an empty
row read by index); the lookups now fail on the assertion.

Interpretation to confirm: R6 says a turret that loses its target picks a new one or goes Idle. A target lost during
Cooldown leaves the turret in Cooldown until it ends, then Idle; otherwise switching targets would skip the cooldown.

Human checks for this step need a turret in play, which comes with the T press (build step 2).

### Build step 2 — the cards and deploying with T (agent; started on Bao's approval 1 December, committed 2 December)

Added: `godot/features/turrets/turret_deployer.gd` (`can_deploy(alive, unlocked, active, cap)`, the 300-tick deploy
cooldown, the T press as a request the next tick answers); the cards Turret Kit, Turret Mount, Turret damage A and B
in `progression.gd` (working names), with `turret_cap()`; `session.gd` answers a pending press before the courier moves
and deploys at the courier's position; T is bound to `place_turret`. Two additions the brief does not name: the HUD's
Beam line ends with `Turrets n/cap · T ready` (or the seconds left, or `full`) once deploying is unlocked, and a turret
draws an HP bar under its base. A playtest launcher, `scripts/play-turrets.command [mounts]`
(`godot/tests/play_turrets.gd`), starts every run with the Turret Kit taken.

| Run | Evidence | Result |
|---|---|---|
| `test_turret_deploy.gd` 30, 60, 144 | `evidence/assignment-9/deploy-step2/godot_test_turret_deploy_{30,60,144}fps.log` | 16 checks, 0 failures at each rate: T before the kit does nothing; only the kit is offered before unlocking (12 level-ups, the kit in 2 offers); the kit is offered until taken and never after; deploying at the courier's position on the next tick; cap 1, raised by Turret Mount, at most 3, Mount never a third time; a refused press is not kept; 300 ticks between deploys with a 90-step pause and a level-up in between (deploys at ticks 31, 341 and 641 at every rate; 145, 290 and 696 rendered frames in that span at 30, 60 and 144); a destroyed turret frees its place; damage 2.0, then 2.4 after A, 3.0 after B, each card once; T in PAUSED or LEVELUP does nothing; no deploy once the courier is down |
| All game runs, `scripts/run-all-a9.sh` | `evidence/assignment-9/deploy-step2/RUN.txt` | 31 runs, all exit 0; the 23 earlier runs give the baseline counts; wrapper self-check passes. Run again after the HP bar was added: the same counts |
| Mutations, `scripts/mutation-a9.py` | `evidence/assignment-9/mutations/mutations.json` | 25 of 26 caught, all on failed assertions; not caught: the equivalent `is_instance_valid()` mutation from build step 1 |

Deploy mutations, all caught: the condition with `or` (Bao's prediction 1), the deploy cooldown ignored, the cap
ignored, a refused press kept, T taken outside PLAYING, the deploy cooldown running outside PLAYING (F6), the kit
offered after it is taken, the turret cards offered before unlocking, Turret Mount offered a third time, a damage card
offered again, and a destroyed turret still counting towards the cap (F7). In build step 1's mutation run, one
mutation's import from an empty cache exited -6 and the suite still ran and failed on its assertions; in this run every
import exited 0.

F5, as the brief predicted: the new cards change the level-up offers for a seed. The earlier suites still pass with
their counts, but the observed values they record changed: `evidence/logic.json`, `gameplay.json` and
`dash_edges_*.json` list offers that now include `turret_kit`, and `test_audio`'s seeded run kills 66 enemies instead of
68 (plays 66, `min_gap` 416 instead of 400). The committed copies of those files were restored; this run's copies are in
`evidence/assignment-9/deploy-step2/json/`.

Not yet checked by a person: deploying, turning and firing in play, the debug view over a dense wave, the HP bar, the
HUD line, and that movement, the dash, pause, level-up and restart are unchanged. Bao runs `scripts/play-turrets.command`.

### Build step 3 — the post office's courier choice and the Engineer (agent; started on Bao's approval and committed 2 December)

Added: `Tuning.COURIERS` and `COURIER_ORDER` (Lamp-Head 10 HP, 90 px/s; Engineer 14 HP, 72 px/s; names and
specialties from the GDD's roster); `player.reset(courier)` takes HP and speed from that table and keeps the courier's
`base_speed`; the session keeps the chosen courier (`courier_kind`) across restarts, and on MENU left and right
(`move_left`, `move_right`: arrows and A/D) step through the couriers; the Engineer starts with deploying unlocked and a
card pool without the dash card (Revision 1), so the Turret Kit is never offered to it; Light Boots now adds to the
courier's own speed instead of setting the Lamp-Head's. The menu shows the chosen courier's name, weapon, specialty and
HP. The Engineer has no art yet: in play and on the menu it draws a greybox figure in its colours (orange-yellow suit,
dark grey vest, safety helmet); the A7 sprite and clips are used only by the Lamp-Head.

| Run | Evidence | Result |
|---|---|---|
| `test_engineer.gd 60` | `evidence/assignment-9/engineer-step3/godot_test_engineer_60fps.log` | 10 checks, 0 failures: Enter alone starts the Lamp-Head (10 HP, 60 px in 40 ticks, deploying locked, T does nothing); left and right switch and show the weapon and specialty, A/D too, and wrap; Enter starts the courier shown; the Engineer deploys on tick 1, has 14 HP and walks 48 px in 40 ticks; R keeps the Engineer; 20 Engineer level-ups offer no Turret Kit and no dash card, and offer turret cards in 12; the Engineer's Beam damages an enemy; Light Boots gives 102 px/s to the Lamp-Head and 84 to the Engineer |
| All game runs, `scripts/run-all-a9.sh` | `evidence/assignment-9/engineer-step3/RUN.txt` | 32 runs, all exit 0; the 23 earlier runs give the baseline counts; wrapper self-check passes |
| Mutations, `scripts/mutation-a9.py` | `evidence/assignment-9/mutations/mutations.json` | 33 of 34 caught, all on failed assertions; every import exited 0; not caught: the equivalent `is_instance_valid()` mutation |

Engineer mutations, all caught: the Engineer as the default, the menu ignoring left and right, a restart going back
to the Lamp-Head, the Engineer at 10 HP, at the Lamp-Head's speed, locked at the start, offered the dash card, and
Light Boots built on the Lamp-Head's speed.

Fixture disclosed in `test_engineer.gd`: the menu's Enter starts an unseeded run, so the suite sets the run's rng to
7270 right after Enter, before the first tick draws from it.

Not yet checked by a person: the menu's courier choice and text at 1280 x 720, the Engineer's greybox in play and on
the menu, deploying from tick 1 in play, and the Engineer's speed and HP in play.

### Build step 4 — the turrets' CPU cost (agent; measured and committed 2 December)

Method: Assignment 6's, in `godot/tests/cost_turrets.gd`, run by `scripts/cost-turrets.sh` and summarised by
`scripts/cost_summary.py`. Each condition in its own fresh process, 60 warm-up frames, then 300 timed frames,
headless at `--fixed-fps 60` (one tick per frame), the debug view off; four conditions, three processes each, run
interleaved. Two clocks per frame: `frame_us`, the wall time between consecutive frames (headless runs unthrottled, so
this is the CPU cost of the whole frame), and `tick_us`, the wall time from a node that runs before the session's
physics step to one that runs after it. Code measured: `3a00955` (this step changes no game code). Machine: `sysctl`
reports Apple M4; macOS 26.6.2; Godot 4.7.2.stable.official.ed1daf0bf.

Conditions: `empty` (an empty scene tree); `enemies` (the main scene, a seeded run, 220 enemies, the cap, held still in
a grid, no turret); `turrets-idle` (the same plus 3 turrets with every enemy beyond 6 tiles, so each turret scans all
220 every tick and every enemy is checked against every turret: the most decision work the design allows);
`turrets-engaged` (3 turrets with the 220 enemies between 2 and 5 tiles of them, so they hold targets, turn and fire;
shots go through `damage()`, so hit effects and sounds are included). Disclosed fixtures: no spawns, the courier's
weapons off, enemies at speed 0 with HP 1e9.

Cost per turret per tick = (median `tick_us` with turrets − median `tick_us` of `enemies`) / 3. Budget (CHANGE-BRIEF):
100 µs.

| Run | Evidence | `turrets-idle`, per process; pooled | `turrets-engaged`, per process; pooled |
|---|---|---|---|
| 1 | `evidence/assignment-9/cost/SUMMARY.txt`, `summary.json` | 71.0, 65.5, 69.7 µs; 69.3 µs | 138.8, 32.0, 31.7 µs; 34.3 µs |
| 2 | `evidence/assignment-9/cost-run2/SUMMARY.txt`, `summary.json` | 70.0, 67.3, 67.3 µs; 68.3 µs | 32.0, 34.3, 31.0 µs; 32.0 µs |

The worst case, idle scanning, stays within the budget in every process of both runs: about 68–69 µs per turret per
tick, about 0.2 ms for 3 turrets, about 1.2% of a 16.7 ms frame (the brief allowed 0.3 ms, about 2%). The engaged
turrets cost about half as much, because a turret holding a target does not scan.

In run 1, the first engaged process measured 138.8 µs per turret, over the budget; the first process of every
condition in that run was noisy (the `enemies` p95 was 723 µs, against 226 µs in run 2). The cause was not found. The
whole measurement was run again unchanged, and every process of run 2 was within the budget; both runs are kept.
Frame medians agree with the tick clock: `enemies` 221–264 µs, `turrets-idle` 431–461 µs. The empty scene's frame is
2–3 µs.

### Build step 5 — the Engineer's and the turret's art (agent; Bao's picks; committed 2 December)

Generated locally (FLUX.1-schnell, the Assignment 2 pipeline): turret seeds 3, 7 and 9; Engineer seeds 11 and 23 for
each of the ten poses. Review sheets at game size: `gen/rejected/ART-TU-01-review.png` (24 × 24, turned to 0, 45, 135
and 270°) and `gen/rejected/ART-PC-02-pose-review.png` (32 × 32). Bao's picks (2 December, on question cards): turret
s7; Engineer "All s23"; for sunflare, "Use the one from the chosen seed." No reasons were given, and the log says so.
Processing: `cast` and `hurt` mirrored to face right; every Engineer frame scaled by one factor so the idle figure is
20 px tall, the Lamp-Head's standing height (a first pass at 30 px was redone; the run records say so); palettes
`engineer` and `turret`. The Engineer's sheet uses the courier's cell layout, so its clips play unchanged; the turret's
sprite turns whole to the barrel's angle. The new files are listed in `godot/assets/manifest-a9.json`, because
`test_gameplay` asserts that the Assignment 2 manifest holds exactly 23 assets.

| Run | Evidence | Result |
|---|---|---|
| `test_engineer.gd 60` | `evidence/assignment-9/art-step5/godot_test_engineer_60fps.log` | 12 checks, 0 failures; new: the two A9 assets load; the Engineer plays `engineer_sheet.png` in the courier's cells (Body texture, 320 px wide, visible) |
| All game runs, `scripts/run-all-a9.sh` | `evidence/assignment-9/art-step5/RUN.txt` | 32 runs, all exit 0; the 23 earlier runs give the baseline counts (the A7 sprite and clip suites and the courier pins included); wrapper self-check passes |
| Mutations | `evidence/assignment-9/mutations/mutations.json` | 33 of 34 caught on the final code; not caught: the equivalent `is_instance_valid()` mutation |
| Import | `engineer_sheet.png.import`, `turret.png.import` | Godot-generated, the same settings as `pc_sheet.png.import` |

Not yet checked by a person: whether the Engineer reads at 1280 × 720 in play and on the menu, and how the turret
looks as it turns.

### Assignment Step 3 — the starter, the solution and the exercise checks (agent; committed 2 December)

`teach/solution/` and `teach/starter/` are two standalone Godot 4.7 projects (greybox shapes only, no game art; MIT
licence in `teach/LICENSE`, Bao's choice). Each has a menu scene and four scenario scenes (`deploy`, `target`, `damage`,
`release`) run by `sandbox/sandbox.gd` on one decision tick per physics step. The solution's
`features/turrets/turret_brain.gd` and `turret_deployer.gd` are the game's files, byte for byte, and its `tuning.gd`
carries the game's turret lines. The starter is the solution with the four functions the exercise plan names replaced
by stubs: `can_deploy()` returns `false`, `select_target()` returns `null`, `calculate_damage()` returns `0.0`,
`should_release_target()` returns `false`. The `damage` and `release` scenarios start with the turret locked on, so
X3 and X5 do not depend on X2.

Each check opens its scenario, lets it run on its own physics loop at the pinned rate, sends keys with
`Input.parse_input_event`, and asserts what happens in the scene (a turret appears, which enemy a turret holds, how much
HP is lost); none calls the learner's function. Setups the scene cannot make by itself are set directly and named in
each check's header. The checks print Bao's failure message from the exercise plan where it applies, and a short
description of what happened for the other assertions.

| Run (`scripts/run-teach-a9.sh`, `evidence/assignment-9/teach/run/`) | solution | starter |
|---|---|---|
| `check_deploy.gd 60` (X1) | exit 0, 8 checks, 0 failures | exit 1, 8 checks, 1 failure, no script error |
| `check_target.gd 60` (X2) | exit 0, 5 checks, 0 failures | exit 1, 5 checks, 3 failures, no script error |
| `check_damage.gd 60` (X3) | exit 0, 5 checks, 0 failures | exit 1, 5 checks, 5 failures, no script error |
| `check_release.gd 60` (X5) | exit 0, 5 checks, 0 failures | exit 1, 5 checks, 1 failure, no script error |

The starter's failures and their hints: X1 "No turret appeared although the Engineer is alive, the deploy cooldown is
over and no turret is active."; X2 includes Bao's "An enemy exactly on the range boundary was not chosen. Check the
boundary comparison and the distance unit."; X3 includes Bao's "With both cards on, the damage is not what was
expected. …"; X5 is Bao's "The enemy is past the give-up distance, but the turret is still tracking it. Check whether the
release test returns the right result."

Wrong answers (`scripts/exercise-mutations-a9.py`, `evidence/assignment-9/teach/wrong-answers.json`): ten typical
wrong answers, each written into a copy of the solution, are all caught on the expected assertion with the expected
hint and no script error. They are Bao's four predictions (`or` in the deploy condition; `< 6`; nearest first, then
alive; the bonuses multiplied, 3.12) and six more: the active turret forgotten, pixels for tiles, the base damage
changed, a bonus kept between shots, giving up at the acquire range, the release including the 8-tile boundary. These
were made up to test the checks; they are not observations of a learner.

| Run | Evidence | Result |
|---|---|---|
| `test_teach_sync.gd 60` (game) | `evidence/assignment-9/teach-step/godot_test_teach_sync_60fps.log` | 7 checks, 0 failures: the solution's brain and deployer are the game's; its tuning carries the game's turret lines; the starter differs only in its project name and the four learner functions, each a stub; scenes, sandbox and checks identical in both projects |
| All game runs, `scripts/run-all-a9.sh` | `evidence/assignment-9/teach-step/RUN.txt` | 33 runs, all exit 0; the 23 earlier runs give the baseline counts |
| Mutations, `scripts/mutation-a9.py` | `evidence/assignment-9/mutations/mutations.json` | 37 of 38 caught on assertions; new: solution code put in the starter, a given starter function changed, the game's brain changed without the solution, a check that differs between the projects; not caught: the equivalent `is_instance_valid()` mutation |
| Every teach scene, headless, 90 frames | — | no script errors in either project; the scenes have not yet been looked at in a window |

### Fresh-clone walkthrough of the tutorial (commands), Revision 2, and keys for the play check (agent; 2–3 December)

**Walkthrough** (`evidence/assignment-9/fresh-clone-teach/WALKTHROUGH.md`): a `git clone --no-local` of
`assignment-9` at `31a04da` into an empty folder, every tutorial command run in order exactly as written. Both
imports exited 0; the four starter checks failed on assertions with their hints and no script error; the solution's
check and `run-teach-a9.sh` exited 0. The four functions written from the tutorial's steps alone (not the solution;
`learner-edits.diff`) pass all four checks; the extension challenge works (two equal-distance cases pass, and fail
with the tie broken). Places it broke or could mislead: the target scene had no two enemies at equal distance for
section 7's check by eye; the import commands are macOS paths; `can_deploy()` has four parameters while section 6
names three conditions; the tutorial never names the constants in `tuning.gd`; the challenge makes the starter's and
the solution's checks differ. The editor steps were not part of this run; they are Bao's.

**Revision 2 of the brief (Bao, 2 December):** R6, a target lost during Cooldown leaves the cooldown to run out and
never resets or skips it; the damage cards are named Reinforced Ammo (A) and Overload Core (B). The game's card titles
changed accordingly (`progression.gd`); Turret Kit and Turret Mount stay working names. The R6 rule is now pinned by
`R6-new-target-in-cooldown-fires-no-earlier` in `test_turret_timing.gd`: the first target dies to the shot at tick 1,
the turret holds the second from tick 2, and fires at it at tick 46, not before. It passes at 30, 60 and 144 fps, and
the mutation that zeroes the cooldown on a new target is caught.

**Keys for Bao's play check of the teaching scenes:** the target scene had no two enemies at equal distance, and in
the deploy scene a turret, once placed, could not be removed. So the shared sandbox got E (two enemies 4 tiles away;
again to swap their spawn order) and R (the default enemies) in "target", and X (remove the turret) in "deploy",
identical in both projects. A one-off probe confirmed them; it was not kept. The sheet for Bao's play check is
`evidence/assignment-9/play-check/TEACH-SCENES.md`, unfilled.

| Run | Evidence | Result |
|---|---|---|
| All game runs | `evidence/assignment-9/revision2/RUN.txt` | 33 runs, all exit 0; the 23 earlier runs give the baseline counts; `test_turret_timing` 13 checks at each rate |
| Teach runs | `evidence/assignment-9/revision2/teach/RUN.txt` | 8 runs as required (solution pass, starter fail on assertions, no script error) |
| Mutations | `evidence/assignment-9/mutations/mutations.json` | 38 of 39 caught on assertions; not caught: the equivalent `is_instance_valid()` mutation |

### HUMAN CHECK — the teaching scenes, and the tutorial changed after the walkthrough (4 December)

**Play check (Bao), `teach/solution` at `a103e85`:** the four scenes (deploy, target with the equal-distance pair,
damage, release), following Bao's procedure in `evidence/assignment-9/play-check/TEACH-SCENES.md`. Bao: "Tried it, no
problems." Asked which checks this covered, Bao chose only the four solution scenes, then described each one (quoted in
that file): deploy refused T unless all three conditions held, and K and X worked; target held "near", then the enemy
spawned first in both orders of the equal-distance pair; damage showed 2, 2.4, 2.6 and 3 at the next shot; release
kept the target at 8.0 tiles, released it beyond 8, locked on again within 6 tiles (6 included), and did not keep
losing a held lock near the 6-tile edge. All as expected.

**The starter in the editor (Bao, 4 December):** the menu, the four scenes and Esc worked, every scene's keys
responded, with no script errors; the four unwritten functions behave as expected for unfinished work (no deploy, no
target, damage 0, no release). Quoted in `TEACH-SCENES.md`.

**Play in the game (Bao, 4 December; `evidence/assignment-9/play-check/GAME.md`):** with the launcher, T placed the
turret at the Lamp-Head's feet, and it stayed there when the character moved; it turned towards enemies and fired; F5
showed the rings, the line and the state (Idle and Cooldown seen); with many enemies the text and lines were still
readable; movement, pause, a level-up choice and R after dying worked. Not yet reliably confirmed: the dash's effect,
the turret's hit flash and HP bar. The Engineer: chosen with right on the menu, 14/14 HP, T deployed without a card,
the turret seen in Track and Cooldown and its HP going from 6 to 5, moves normally; its art is visible, but its details
are hard to make out at the small size. Found by Bao: long level-up card descriptions are cut off (Turret Mount's stops
at "up to"); once, a white square in the menu's Engineer preview, not yet reproduced. On the starter: menu, scenes, Esc
and K, E, A, B worked, no script errors; F5 in the editor, the arrow keys and the other keys not yet fully confirmed
(the tool had intermittent input failures).

**Inspect and revise, card descriptions:** measured with the fallback font at the cards' 10 px size, 7 of the 17
descriptions are wider than the card's 159 px: Turret Kit (167 px) and Turret Mount (164 px), and, from Assignments 2 and
7, Long Wick (189), Lamp-Moths (230), Hotter Flame (174), Sunflare Lighthouse (238) and Courier's Dash (321). They have
been cut off since Assignment 2; Bao's play check is the first record of it. Bao chose to wrap the descriptions on the
card (below).

**Tutorial changes in response to the walkthrough (Bao's text, 4 December):**
- importing through the Project Manager, with the terminal commands marked as macOS;
- what `can_deploy()`'s four parameters mean, and why the exercise checks three conditions;
- where the constants are (`features/tuning.gd`);
- the R6 rule in the state-machine section;
- the damage cards' names;
- the challenge done in the learner's own starter copy, where the check files are expected to differ;
- the keys X, E and R in the key table.

This answers four of the walkthrough's five points. The fifth, the target scene's missing equal-distance pair, was
fixed in the sandbox (`a103e85`).

The fix: `hud.gd` draws a card's description with `draw_multiline_string()` at the card's text width (159 px) instead
of one clipped line; the card texts are unchanged. New check `hud-card-descriptions-fit-when-wrapped` in
`test_engineer.gd`: every description, wrapped at 159 px and size 10, fits in the 90 px below the title (the widest one
on a single line measures 321 px). The check measures the text, not the drawing; a headless run draws nothing, so the
wrapped cards on screen are still for Bao to see. All 33 game runs exit 0 with the earlier 23 at baseline counts
(`evidence/assignment-9/card-wrap/RUN.txt`); `test_engineer` 13 checks.

**Second look (Bao, 4 December; `GAME.md`):** the wrapped cards (Hotter Flame, Long Wick, Lamp-Moths) show in full on
two lines; the dash's fast move is clear, its short motion and trail not yet judged; the turret's HP bar is visible
with the debug view off but small and easily hidden in a crowded fight; the hit flash was not reliably seen; the white
square in the menu's Engineer preview came back, even after switching couriers.

**Inspect and revise, the menu preview:** a windowed capture of the post office screen
(`godot/tests/capture_menu_couriers.gd`) reproduced it: the preview box was 100% white pixels with the Engineer
selected (`evidence/assignment-9/menu-white-square/before/menu-engineer.png`). The cause: `hud.gd` loaded the
Engineer's sheet inside `_draw_view()` and kept no reference to it, so the texture was freed before the frame was
rendered. The courier's sheet was always held by `portrait`, and in play `player.sheet` holds the Engineer's. The fix:
the HUD holds `engineer_portrait` from `setup()`. After it, 0% of the box is white
(`…/after/menu-engineer.png`). New check `hud-holds-the-engineer-preview-it-draws` (`test_engineer`, now 14): no HUD
drawing function loads a texture, and the preview is held. Against the old `hud.gd` it fails on that assertion and
names the line.

**After the fixes (Bao, FRICTIONAL, 4 December):** "the descriptions I checked wrapped inside their cards, and the
Engineer preview displayed its sprite." Left incomplete by Bao: the dash's brief effects and the turret's hit flash.

**Tryout:** none on 4 December (Bao: "I have not completed an independent learner tryout, so the predicted mistakes
and claims about teaching effectiveness remain predictions."). On 8 December, reported by Bao: someone who has not
taken this course and has not learned Godot played the game and did X1, X2, X3 and X5 in `teach/starter`; every check
passed in the end; no stuck point, question or comment reported; X4 not done. Bao: “He could understand it and completed the game normally.” After it Bao added three passages to
`teach/TUTORIAL.md` for someone using Godot for the first time (sections 2, 6 and 9). Details and what it does not
show: `teach/REPORT.md` section 3.

**Fresh-clone walkthrough (HUMAN CHECK, Bao, 8 December):** a fresh clone of tag a9 from GitHub at `2c2a702`, before
the tutorial changes that followed the tryout. Bao: “I went through the tutorial myself.” In that clone both teaching projects were imported in the
editor, and Bao wrote X1, X2, X3 and X5 in the starter, wrote X4's answer, and added the challenge's two
equal-distance cases to `check_target.gd`. Run on a copy of that clone: all four checks pass on the finished starter
(`check_target`: 7 checks, the two challenge cases included), with no script error. Where the tutorial broke: after
the exercises, `./scripts/run-teach-a9.sh` marks the four passing starter runs WRONG, because it expects an unmodified
starter to fail (reported by Bao, reproduced on the copy). Change: the tutorial and README now say the script checks
the unmodified package and that each exercise's own check command is the one to use afterwards (`a0d7a61`;
`teach/DEBUGGING.md`).
