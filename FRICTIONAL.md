# FRICTIONAL — how this slice actually got made

`walker-lanternfall-bao-x` · Bao Xing · CSYE 7270 Assignment 2

A daily diary of every attempt: **what I wanted, what came back, what I decided.** The "From the logs" bullets are facts pulled from git, the ledger and ASSET-LOG so dates and numbers are exact. The three sections under each day were drafted by Claude from our working session — my own choices, and my own words in quotation marks where I gave a reason — and then checked by me.

Who did what, in one line: I made the design decisions and the accept/reject calls and did the playtests; Claude drafted the documents, the build plan and the prompts, wrote the Godot code, tests and generation scripts, ran the local models, measured each candidate and suggested a pick, and wrote and built the film — I looked at or listened to every candidate and made the call, except five MUS-02 layers that an automated check rejected (logged as such); FLUX.1-schnell, Stable Audio Open and MusicGen produced the raw art, sound and music, and Kokoro voiced the film. The full table is in SOURCES.md.

---

## 2026-09-28 (Mon) — choosing the game, freezing the design

*Retrospective: written the next day (2026-09-29, commits `6f1796a`, `67a5b3f`) from the session record and the commits below. The other days were written on the day.*

**From the logs**
- Started from a blank Godot 4.7.2 project instead of extending the A1 platformer; the Lamp-Head Courier carried over as the protagonist.
- Genre chosen: a survivors-like (auto-firing weapons, waves, XP gems, level-up cards). Scope chosen for the slice: 2 weapons with branching upgrades + 1 evolution (Sunflare Lighthouse), 3-minute runs.
- Models chosen: all local and open (FLUX.1-schnell, Stable Audio Open 1.0, MusicGen).
- CONCEPT, STORYBOARD (9 panels), CHARACTER-SHEET (12-pose blockout) and CHANGE-BRIEF committed; tag `design-v1` at 2026-09-28 15:21 EDT, before any generation.
- The first blockout script produced silhouettes that could not be told apart at 32 px (idle vs turn_side, levelup vs victory); poses were redrawn before the tag.
- Trace: `9e8a56e` CONCEPT v1 · `d93c6db` STORYBOARD (9 panels) · `f7a26a8` CHARACTER-SHEET (blockout, silhouettes, collision overlay) · `46d2fe2` CHANGE-BRIEF v1 = tag `design-v1` · `5a39e1d`, `6360697`, `b6b6478` the first headless logic (state machine, cards, SfxGate) with its tests.

**What I wanted**

A game I would actually keep building this semester, not just an asset test. Instead of extending the A1 platformer, I wanted something like the Steam survivors games — "类似于一个steam游戏那种吸血鬼幸存者这种": several weapons to choose from, upgrades that branch in more than one direction, and two weapons that fuse into a super weapon once both are maxed ("两个武器升级到满级之后可以合成超级武器"). For the theme I chose option 1: my A1 character, the Lamp-Head Courier, in a fog-bound night market.

**What came back**

The real pushback was scope: every extra weapon means more art, more sounds, more de-duplication rules, more storyboard panels and more tests, with six days left and a 4K film still to make. Claude's first blockout of the character also failed its own silhouette test at 32 px — idle and turn-side, and level-up and victory, were the same black shape — and had to be redrawn before the design could be frozen.

**What I decided, and why**

- Scope for this slice: **2 weapons + 1 evolution** (Beam and Lamp-Moths, three levels each, fusing into the Sunflare Lighthouse); more weapons and recipes are written into CONCEPT as the semester goal.
- **All local, open models** (FLUX.1-schnell, Stable Audio Open, MusicGen): every seed and setting can be logged, and nothing depends on download caps or paid credits.
- For the character art I chose to generate, then reduce to game size and **lock to a fixed palette**, so consistency is enforced by a script rather than hoped for.
- I read the four design documents and approved them unchanged, chose not to add hand-drawn panels, and made the repository **public**. The design was tagged `design-v1` before anything was generated.

---

## 2026-09-29 (Tue) — greybox, the aiming problem, and the first images

**From the logs**
- Greybox game built with 85 automated checks (logic 26, gameplay 37, audio 22).
- Balance probe with scripted bots: with the Beam firing along the direction of travel, bots died in 22–98 s at level 1–3 with 4–15 kills — running away pointed the Beam away from the enemies. Tuning-only fix (slower moths, more HP): still ≤ 22 kills. Nearest-enemy aim with the original tuning: 64–296 kills, one bot survived 3:00. I chose nearest-enemy aim → CONCEPT R1.
- Hugging Face licence acceptance was needed for FLUX.1-schnell and Stable Audio Open before download.
- MusicGen on CPU produced no 30 s clip in 19 minutes; moved to the Apple GPU (MPS): a 5 s clip in 67 s.
- First ART-PC-01 batch (FLUX, "flat vector" prompt, seeds 11 / 23 / 37): the character identity was consistent, but it came out as a shaded, 3D-looking illustration, FLUX ignored the requested 3 × 4 grid, and most figures were standing. I rejected all three: "不用3d就是2d像素游戏，然后不用太多动作" → CONCEPT R2 / CHARACTER-SHEET R2: 2D pixel art, 10 poses (the rubric minimum).
- Reducing a generated sprite to 32 px first turned the navy coat into black and the floor shadow into cream; the processing now keys out grey shadows and matches colours in Lab space.
- Running FLUX with one model kept loaded for many images looked fast at first (~40 s per image) and then collapsed: 53 s → 345 s → 1505 s → 6620 s. The process held 12 GB on a 16 GB Mac and lived in swap. Fix: a 4-bit copy of the model saved locally (9 GB), MLX's cache capped and cleared after every image, and one process per pose; active memory now stays at 9.6 GB.
- Pixel-art ART-PC-01: 10 poses x 2 seeds (+1 earlier test). At game size the frames were scaled to fill 32 px, so the lamp changed size from pose to pose; the processing now scales every frame so the lamp is 12 px. I took s11 for 8 poses and s23 for hurt and defeat, and had the defeat lamp recoloured brown because FLUX kept it lit.
- The other 8 sprites: 3 seeds each, judged on a mock 640 x 360 scene built from the candidates. Rejects included a stall sign with text-like marks, a beam too thin to survive 16 x 8, and two ground tiles that failed the seam check. By the end of the day: 48 art runs logged, 30 rejected with a reason.
- Contrast check against the ground: moth 0.40, courier 0.11, fog-wraith **0.03** — the wraith nearly disappears on the cobbles (prediction 4). Left for the muted playtest.
- MusicGen in fp32 grew to 14 GB and stalled in swap (first 30 s clip unfinished after 19 minutes); switched to fp16 on the GPU: a 10 s clip in 28 s.
- Music, same evening: four MUS-01 loops (MusicGen medium, 96 BPM prompt), each looped three times for listening. I kept the first one — "剩下的太乱了，后面的杂音太多". Measurements agreed: it had the steadiest beat, no fade-out ending and the least high-frequency energy.
- MUS-02 took two batches. The melody-conditioned model ignored the tempo (≈106 BPM) and one run was mostly hiss; Claude rejected those four on the measurements (I did not listen to them). The second batch used the same model as MUS-01; I listened to three base+layer mixes and chose s34 because "有种远古的感觉".
- Stable Audio Open would not finish a single sound: RecursionError inside the sampler. A first guess (MPS float32 precision) was wrong; reproducing the sampler alone showed it fails on CPU too, always on the last step, where it asks for noise between sigma 0.3 and 0 — outside the range its noise tree was built for. That noise is multiplied by zero in that step, so `gen/sfx_sampler_fix.py` returns zeros there. Each sound still costs ~4.6 minutes, because the model always renders a ~47 s window and crops it.
- First hands-on play (muted greybox with generated art, before the sound effects existed): I saw bullets fly on through monsters — "子弹打到怪物之后要求消失". Cause, measured: bullets only hit a circle much smaller than the sprites (moth wings reach 11 px from the centre, its hit radius was 6; the wraith's hood reaches 19 px, its radius was 14; the bolt itself is 14 px long but was treated as a point). Change: bullets and orbiting moths now hit the visible sprite box, and the bolt is tested as the line it is drawn as; the body that hurts the courier on contact is unchanged. Two new checks reproduce the pass-through and now pass; waiting for my re-test in play.
- More requests from the same play session: "每升一次等级后续所需要的经验会增加" (the XP table already rose but flattened at 40 after level 12 — now every level costs more, and the HUD shows XP have/need); "整体地图再丰富一点材料" (market-street layout with stalls, noodle carts, lantern posts, crates, puddles and leaves; five new props to generate); "随着时间增加怪兽的血量也随时间按比例增加" and new cards for damage, weapon attack speed, pickup range and move speed.
- The HP growth first used a smooth curve. Bots then died in 36–84 s: a moth needs two Beam hits as soon as its HP passes 2, so the kill rate halved from the first second. Growth now steps once per minute (×1.5 from 1:00, ×2 from 2:00). A bot that picks weapons first and walks to gems evolved at ~1:30 and survived 3:00 in 2 of 3 runs. The earlier bots had also been leaving the gems on the floor, which is why they never levelled up.
- Next: "路灯这些有阻挡效果". Props now block the courier (sliding along their edges) but not the enemies — moths fly, wraiths are fog — so the market can trap you, not hide you.
- Played again: "子弹对的，撞墙手感还行，不难，有合成出来" — the bullet fix confirmed in play, collisions fine, not hard, and I reached the Sunflare. One more request: "整体地图应该破碎一点" — the two neat streets became scattered clusters with gaps and alleys. Making the layout random also exposed that the old one had crates sitting inside stalls.
- The course email on audio (generate something every day, record rejections, trim/loop and listen ≥ 3 times, log every edit) arrived today; this diary starts using that structure.
- Trace: `e384933` first generation commit (R2: pixel art, 10 poses) · ASSET-LOG ART-PC-01 run `ART-PC-01-20260929T202956Z-s11` (rejected first batch) and `…T210117Z-s11-walk_contact` (accepted, traced in the film) · `5d1cc9b` courier sheet · `40811de` the eight other sprites · `baf75c7` MUS-01 / MUS-02 · `05b3bdc` Stable Audio Open sampler fix · `40102ab` camera moves · `a51af69` bullet fix, tests `beam-stops-on-moth-wing`, `beam-stops-on-wraith-hood` · `6520bb2` XP (R3, `prog-xp-need-always-increases`) · `2b5bb4e` HP growth and cards (R4, `enemy-hp-grows-with-time`) · `evidence/balance-probe-*.txt`.

**What I wanted**

A greybox that plays like the design says — you only move, and the light does the fighting — and then real generated art and music in it by the end of the day. After Nick's email arrived that afternoon, also to follow it: generate something every day, listen, reject, and log it.

**What came back**

- The design itself had a hole. With the Beam firing where I walk, running away aimed it away from the enemies; the test bots died within 22–98 seconds. Tuning alone did not fix it. Aiming at the nearest enemy did.
- The first character images looked like a shaded 3D illustration, not a 2D pixel game, and FLUX ignored the pose grid. When the style was switched to pixel art, each pose came out well but the lamp changed size from frame to frame at 32 px until the processing normalised it.
- Some candidates had problems I would not have noticed at full size: a market stall with text-like marks on its sign, a beam so thin it vanished at 16 × 8, ground tiles whose seams showed when tiled, and a fog-wraith that almost disappears on the cobbles.
- Music: of four night-market loops, three sounded messy to me. The first attempt at the Sunflare layer came out at the wrong tempo or as hiss; the second batch worked.
- A lot of the day went into the machine rather than the art: FLUX and MusicGen both filled my 16 GB of memory and stalled in swap until they were reconfigured, and Stable Audio Open would not finish a single sound until a sampler bug was found and worked around.

**What I decided, and why**

- **Beam aims at the nearest enemy** — I chose this after seeing the bot results; it keeps "feet, not fingers" true (CONCEPT R1).
- **2D pixel art, and only as many poses as needed**: "不用3d就是2d像素游戏，然后不用太多动作". The first batch was rejected; the sheet keeps the rubric minimum of 10 poses (CONCEPT R2, CHARACTER-SHEET R2).
- For the 10 courier frames and the 8 other sprites I looked at the candidate sheets and a mock game screen built from them and picked one for each; the rejected ones and the reasons are in ASSET-LOG.
- **Music stays local:** I chose MusicGen over Suno — reproducible seeds, no download limit.
- **MUS-01:** I listened to all four loops three times and kept the first — "第一个，剩下的太乱了，后面的杂音太多". After that, the Sunflare layer's prompt was rewritten to avoid shakers and noise.
- **MUS-02:** I listened to three base + layer mixes and chose the first — "因为有种远古的感觉".
- The wraith's low contrast and the courier's small size are left for my muted playtest rather than changed blind (Claude also left the hurtbox size for that playtest).
- The storyboard's camera moves (push-in, tilt on a hit, zoom-out on Sunflare, the fog lifting at 3:00) were missing from the build; I asked for them to be added.

---

## 2026-09-30 (Wed) — sounds, the fuller market, and a report

**From the logs**
- Trace for this day: `79c2874` solid props (R5, `props-block-the-courier`, `courier-slides-along-props`) · `89ae6ed` broken-up market (R6, `map-is-broken-up`) · `ce9b679` my playtest notes (`evidence/playtest/2026-09-29-bao-notes.md`) · `a90aa4c` the five map props (ART-ENV-03 … 07) · `87f3d94` the seven sounds (ASSET-LOG SFX-01 … SFX-06b, 21 runs) · `37e1b13` my SFX choices and reasons · `b670405` interim TEST-REPORT.
- The overnight sound batch stalled: the Mac slept, and one Stable Audio Open run took 9.5 hours of wall time for about a minute of CPU. It resumed in the morning; all 21 candidates (7 sounds × 3 seeds) finished.
- Each sound was trimmed and normalised, measured (brightness, energy above 6 kHz, attack), and the three candidates played back to back in one file per sound. I listened to all seven files and chose one candidate for each, e.g. SFX-01 "3 不刺耳", SFX-02 "1 干净", SFX-03 "3 听着像受伤".
- The five map props (lantern post, crates, noodle cart, puddle, leaves): 3 candidates each, previewed in a copy of the game. The puddle's first batch was unusable — the prompt said "on dark cobblestones" and FLUX painted the stones, so the background could not be removed — and was regenerated with a new prompt. In the in-game preview the leaves were brighter than the courier's body, so puddles and leaves are now drawn at 55 % opacity.
- The map became 14 scattered clusters instead of two streets; making it random exposed that the old layout had crates sitting inside stalls. Collision boxes are now measured from each sprite.
- With every asset in, the final repository audit reports 0 problems; all 117 automated checks pass with the real sounds loaded, including the run that proves the game plays identically with sound removed.
- TEST-REPORT written as an interim report; the sound-on and muted playtests are still to do.

**What I wanted**

To finish the assets: the seven sounds, and the fuller, broken-up market I asked for the day before.

**What came back**

Most of the sound candidates were far brighter than the concept's "warm, soft" direction — several had most of their energy above 6 kHz, which is exactly the hiss I disliked in the music. The puddle prompt drew the ground along with the puddle. Decorations that looked fine on their own competed with the courier once they were in the scene.

**What I decided, and why**

- For every sound I listened to the three candidates and chose the one that was not harsh and fit its event: "3 不刺耳", "1 干净", "3 听着像受伤".
- I picked one prop from each set of three (the puddle from the rewritten second batch) and chose to draw puddles and leaves half-transparent, so the ground stays darker than the courier and the gems.

---

## 2026-10-01 (Thu) — the two full playtests

**From the logs**
- Build `1b24721`, all 23 assets in. Fresh local clone: 117/117 automated checks, repository audit 0 problems. The engine log for my session has no errors.
- Run A, sound on: "只响一次，不会连起来，不会，没有空白" — each sound once, kills never machine-gun, no extra sound from tapping or holding a key, no gap at the 20 s loop. Ticked afterwards: pause muffles the music, level-up dips it, the Sunflare layer comes in, lose/win fade with the stinger, R during the fade restarts cleanly, M/9/0 work.
- Run B, muted from the title screen: "第二局都能" — every event readable without sound, wraiths and the courier visible.
- Storyboard and character-sheet comparisons re-captured with the final map.
- A whole-branch code review (a fresh Claude context, read-only) found that a fresh clone or the ZIP, run by double-clicking, showed only placeholder shapes and no sound — my own checkout had Godot's import cache, so I never saw it. Also: two level-ups from one pickup stacked their chimes, enemies could spawn on screen near walls, and a lose stinger rang on after a restart. All four fixed test-first; the launcher now imports the assets on first run.
- The film (godot-gamedev + walker) was built from source revision `8a6f988`. All gameplay is real 4K Movie Maker capture from an isolated copy, played through the game's input map by a disclosed script. The first full take froze for 50 s because macOS stops drawing a covered window; the capture script now pauses the game while the window can't draw and those frames are cut. Card screens are held 2 s on screen so they can be read.
- A fact-check of the film's narration corrected seven lines before the final render (`youtube/…/FACTCHECK.md`), for example "every accept and reject was Bao's" → "every asset that shipped was Bao's pick", because five MUS-02 rejects came from an automated check I did not listen to.
- Trace: `ced1323` Runs A and B (`evidence/playtest/2026-10-01-runs-A-B.md`) · review fixes `491892a` (`generated-assets-load`), `7669fd0` launcher import, `8aaad72` (`levelup-sfx-on-card-screen`), `73f6956` (`restart-silences-stingers`), `8a6f988` (`spawns-arrive-off-screen`, `missing-art-same-run-and-draws`) — the film's source revision · `75babe0` the film package (beat sheet, evidence ledger, FACTCHECK) · film SHA-256 `585a89d4…c779`.

**What I wanted**

To check, with my own ears and eyes, that the finished slice does what the CHANGE-BRIEF promised: one sound per event, a seamless loop, sensible pause and end behaviour, and a game I can follow with the sound off.

**What came back**

It did. Nothing repeated, the loop had no gap, and the muted run was fully readable — including the fog-wraith, whose measured contrast against the ground is the lowest of all the sprites.

**What I decided, and why**

- The wraith's colours stay as generated: its measured contrast is low, but I could see the wraiths in the muted run.
- Make the film from this build, with no more game changes first: "不用，直接开始做视频".

---

## 2026-10-02 (Fri) — filling the last gaps before submitting

**From the logs**
- Added today:
  - Every pose captured in the engine facing left as well, plain and with the F3 hurtbox drawn (`scripts/capture_facing.gd`, kept outside `godot/` and run on an isolated copy of `8a6f988`) → `design/character/sheet-vs-game-facing.png`, CHARACTER-SHEET R4 (each pose marked as looping or played once), TEST-REPORT §6.
  - TEST-REPORT's status line now names the source revision `8a6f988` and the engine; §3 lists the exact commands. The palette, loop and repository checks were re-run with the same results.
  - SUBMISSION.md in the template's form: the start point, and each model with its version, where it ran and its licence.
  - CONCEPT R7: three art references in words, and one picture or sound choice for each pillar. STORYBOARD R3: which panels are gameplay views, and which pillar each panel serves.
  - This diary: the 9/28 entry is marked as written the next day, every day has a trace line, and the role line no longer says every call was mine.
  - The film package: SCRIPT.md, the narration beat by beat.
- `godot/` did not change; the game is still the film's source revision `8a6f988`.
- I pushed everything to GitHub (`89ae6ed..a600e65`). A fresh clone from GitHub at `a600e65`: 46 files imported with no errors, 122/122 checks, repository audit 0 problems, all 23 asset files present, and the game starts and runs.
- Trace: `ff93644` facing screenshots, CHARACTER-SHEET R4, TEST-REPORT, SUBMISSION, diary trace lines, SCRIPT.md · `a600e65` CONCEPT R7 and STORYBOARD R3 · `df55c1c` the fresh clone from GitHub in TEST-REPORT §2.

**What I wanted**

Before submitting, to fill the gaps that were still open in the evidence and the documents.

**What came back**

- The game itself needed no change; the gaps were all in the evidence and the documents.
- The new screenshots with the hurtbox show the same thing as before: the hurtbox is a circle of radius 10 px on the courier's coat, and because the generated courier is shorter than the blockout, that circle also covers the lower half of his lamp in every standing pose. In hurt the lamp leans back outside it; in defeat the body lies partly outside it, after the run has already ended.
- The fresh clone from GitHub worked the first time.

**What I decided, and why**

- Add CONCEPT R7 and STORYBOARD R3: "写入".
- Still open: the hurtbox over the lower half of the lamp. Making the circle small enough to leave the whole lamp outside it (about 7 px) would make the courier harder to hit and the game easier, so it stays a playtest decision; it did not come up in my two runs. There is also no gamepad test, and I still have to watch and listen to the final film myself and upload it to the course media space.

---

## 2026-10-06 (Tue) — the film checked and linked

**From the logs**
- I watched and listened to the whole final film (`claude-liam-walker-lanternfall-bao-x-gamedev.mp4`, SHA-256 `585a89d4…c779`).
- I uploaded it to Google Drive. The link opens without signing in, and Drive lists the file at 322,567,779 bytes, the same as the export; the link is in README and SUBMISSION.
- Added on 10/04: SOURCES now says who did what (code, prompts, assets, film script, narration), lists every model including Kokoro for the narration, and explains how to reproduce an asset. Four logged generations re-run from their log entries came out identical to the originals: the walking pose, the rejected first puddle, MUS-01 and SFX-01 (`evidence/reproduce-2026-10-04.txt`).
- Fresh clone from GitHub at `2ddf701`: 122/122 checks, repository audit 0 problems, all 23 asset files present, the game starts; `godot/` is still the film's source revision `8a6f988`.
- Trace: `51e711c` SOURCES and `gen/reproduce.py` · `2ddf701` film link.

**What I wanted**

To see and hear the film myself before submitting it, and to make sure a reviewer can open it.

**What came back**

"看过了 没问题" — I found no problems in the film.

**What I decided, and why**

- Submit this version: "我确定是这个了".

---

## 2026-10-13 (Tue) — Assignment 3 setup and first Lantern Gate build

**What was tried**

- Blender 5.2.2 LTS and the local MCP add-on were installed/configured; setup
  command output is retained under `evidence/a3/setup/`. A small script opened
  the sidebar and statistics for learning Blender's window, but no owner
  screenshot or visual verdict is claimed from that step.
- Before the first background build, the A3 addendum in CHANGE-BRIEF froze the
  gate at 1.20 × 0.80 × 2.85 m, 240 triangles, three named materials, two box
  colliders and physics layer 3.
- Claude wrote and ran the headless Blender build, Godot wrapper/room, and test.

**What came back**

- The first real build contradicted the brief: the roofs made it 1.36 m wide,
  and the 12-sided post raised the result to 248 triangles.
- After moving the lanterns inward, narrowing both roofs and changing only the
  post from 12 to 10 sides, the build measured exactly 1.20 m wide and 240
  triangles. Rebuilding produced the same GLB SHA-256.
- Godot imported two collision-only static bodies. The stand-in stopped at
  x = −0.6501 m; 13/13 A3 checks and all 122 earlier checks passed. The collider
  test initially reported FAIL even while printing the exact expected sizes;
  the cause was exact floating-point `Vector3` equality. The assertion was
  corrected to the brief's 1 cm tolerance; no collider or expected size changed.

**Decision and open human question**

- Keep the corrected 10-sided post: it meets the prewritten silhouette and
  performance limits without weakening them.
- Do not claim the HUMAN CHECK. Bao still needs to drive the stand-in into and
  beside the gate with Visible Collision Shapes and say whether the object reads
  correctly and the invisible margin feels fair. That observation, not an
  automated substitute, decides whether another revision is needed.
- Claude captured both the normal room and the engine's collision overlay. Its
  labelled visual inspection: the paired lights read as lanterns, the materials
  separate under the room light, and collision stays on the base/post. This is
  retained as AI evidence, not written as Bao's experience.
- The first real Esc → F4 round trip exposed missing InputMap actions. The room
  had already installed movement, which triggered an old early return in the 2D
  session's setup and skipped every other action. A3-R2 removes only that early
  return; the action-by-action guard stays. This was found from the running
  integration, not the isolated headless suites.

**Owner playtest result**

- Bao played the running A3 room with the normal controls and F3 collision
  display. Asked whether any visual or collision problem remained, Bao answered
  exactly: "目前没有，都正常". Therefore the submitted collider and placement
  stay unchanged; this is a successful inspect-and-keep decision, not an
  invented revision.

**Canvas audit corrected the scope**

- Reading the assignment page directly exposed a larger miss: it requires
  three assets and no more than six visible basic shapes per asset. The first
  gate had 18 visible mesh objects. I kept the old brief and evidence as
  history, wrote A3-R0 before building the two missing assets, then simplified
  the gate rather than pretending the first interpretation was sufficient.
- Script-route rebuild results: gate 6 primitives / 88 triangles; Supply Stack
  3 / 68; Lamp-oil Shrine 3 / 60. `test_a3_assets.gd` passed 17/17 and the
  updated gate suite passed 14/14. The running room shows all three separately.
- The MCP setup logs remain honest evidence of the attempt; MCP tools were not
  available in this coding session, so the allowed script fallback was used for
  all three assets. I do not claim the full MCP-route points.
- The earlier human verdict covered the old one-gate room. Because the gate was
  simplified and two new assets were added, the final-room human look and Bao's
  required mouse edit in Blender remain open; neither is being back-filled by
  Claude.

---

## 2026-10-14 (Wed) — OilGem hand edit completed and verified

**What was done in Blender**

- Opened `blender/a3/oil_shrine.blend` and selected only `OilGem`.
- Rotated it 20° around the Z axis. The Item transform showed Z = 20°.
- Applied Rotation with `Ctrl+A`, which returned the object-level Z rotation to
  0° while keeping the visible turn, then saved the `.blend`.

**What came back**

- A separate read-only vertex comparison found the best applied Z angle was
  exactly 20°, with maximum vertex delta `1.49e-8`; scale remained `(1,1,1)`.
- The edited source was re-exported as `godot/a3/oil_shrine.glb`. Godot imported
  it without errors. The three-asset suite stayed 17/17 PASS and the gate suite
  stayed 14/14 PASS.

**Decision**

- Keep this small visual change as the required Blender hand edit. It taught me
  that applying Rotation moves the orientation into the mesh data, so the Item
  panel returning to zero is evidence of the apply step, not evidence that the
  visible rotation was undone.
- The final three-asset human look and the A3 film are still open. Nothing was
  pushed, tagged or submitted.

---

## 2026-10-14 (Wed) — all three assets rebuilt through the Blender MCP

**From the logs**
- 11:53–12:04 EDT, before the hand edit in the entry above. The MCP connected on the first `get_addon_status` call: add-on 1.8, protocol 13, telemetry consent off, every asset library and generator off (`evidence/a3/setup/04-mcp-connect.log`).
- Rebuilt the Lantern Gate, Supply Stack and Lamp-oil Shrine in my running Blender: one `execute_blender_code` call per object with `get_scene_info` after it, one call applying rotation and scale, then save, `look` from front, back, three-quarter and below, and GLB export. 27 calls in all; one gate export call failed (`AssertionError: []`) and was sent again without that check (`evidence/a3/mcp/`).
- Added `tools/blender/build_<asset>.py` with every call verbatim and in order; the 10/13 scripts moved to `tools/blender/script_route/`. Run headless, each saved script wrote a byte-identical GLB.
- Same sizes, budgets, material names and gate colliders as the script route: gate 6 primitives / 88 triangles, stack 3 / 68, shrine 3 / 60.
- After the hand edit: Godot import exit 0, `test_a3_assets` 17/17, `test_lantern_gate` 14/14, Assignment 2 suites 122/122, repository audit 0 problems.
- Corrected README, SOURCES, SUBMISSION and TEST-REPORT, which said the MCP never became available. Moved the TEST-REPORT hand-edit section out of the middle of the 10/13 human check, wording unchanged. BLENDER-NOTES now in English. README and AGENTS say the shrine's `.blend` is its source.
- Trace: `0c11398` gate · `7f6293d` stack · `f7da21f` shrine · this entry's commit for the documents.

**What I wanted**

The real MCP route for the assets instead of the fallback, and documents that say what actually happened.

**What came back**

- The 10/13 entry was true for that session, which had no MCP tools. Today's session had them, and the setup needed no change.
- From below, the Supply Stack's barrel cap and the crate's underside lie in one plane and flicker (seen in the `look` images, not yet in my own check of the room).
- After my edit the shrine's build script no longer reproduces its GLB; the `.blend` is the source.

**What I decided, and why**

- Decided 2026-10-13, written down today: keep the current three assets, "用现在这组" (this replaces my earlier lantern post / crate / lamp-oil gem pick); use the MCP, "试 MCP"; the interface screenshot is mine, "截图是我截的".
- The unsaved `*` in `supply_stack.blend`: "只是选择/视角，可以丢".
- Old scripts: chose "旧脚本移到 script_route/".
- Each build plan approved before it ran: "批准，开始建 Gate", "批准，开始建 Stack", "批准，开始建 Shrine".
- The barrel stays floor-to-top as in the script route: "和旧版一样".
- Hand edit: chose "Shrine：转油晶"; re-exported with "File > Export".
- Duplicates in the documents: none word for word. The hand edit stays in the entry above and is not repeated here.
- Still open: my look at the final room from the front, behind and below; the film; the tag, push and Canvas submission.

---

## 2026-10-14 (Wed) to 2026-10-15 (Thu) — orbit camera, my look at the room, and the Assignment 3 film

**From the logs**
- Checking the room against A3-R0 before my look: the brief promised a camera that "can move behind and below" the props, but the room had one fixed camera. A3-R3 was written and committed first (`2505638`), then Claude added the orbit camera (`c0dba4c`): Q/E orbit, R/F tilt down below the floor (the floor mesh is hidden there, its collider stays), Z/X zoom. New suite `test_a3_camera.gd` 9/9; its drag check first failed because the input was pushed in window coordinates and picked up the 2D stretch factor, and the test, not the code, was corrected. All earlier suites stayed green.
- I wrote my six interface notes in Chinese; BLENDER-NOTES has them in English (Claude's translation of my notes) (`423974d`, sections kept at my request `12062e3`).
- The film, made with the godot-gamedev skill and the walker modifier, 21 beats, about 6 minutes, source revision `c0dba4c`. Claude captured my Blender window with Blender's own screenshot through the MCP, because the Claude app has no screen-recording permission on this Mac; the Supply Stack calls were sent again into a scratch file for those stills, labelled as a film re-run. The Godot shots are 4K Movie Maker takes of an isolated copy, driven through the room's real input actions. My hand edit was not recorded live; the film says so and shows before/after captures.
- `art godot-gamedev --check`: PASS (17 A3 files hashed, 73 Assignment 2 files excluded with a reason, 3 code/result pairs). The final compile's frame check first refused the master: the summary beat filled too little of the frame, so its lines were shortened and enlarged.
- Who did what: I approved each plan, made the hand edit, wrote the interface notes and looked at the room myself; Claude wrote and sent the MCP calls, the orbit camera and its tests, captured the stills and takes, and built the film and its narration (Kokoro `am_onyx`).
- Trace: `2505638` A3-R3 · `c0dba4c` orbit camera · `423974d`/`12062e3` BLENDER-NOTES · this entry's commit for the film package and the documents.

**What I wanted**

To finish everything the assignment still needed: "做 把作业没完成的都做完", "根据作业要求 做到100分".

**What came back**

- My look at the final room, from the front, behind and below: "正面和背面看起来都正常，灯和 OilGem 虽然偏黄、Stack 被照得偏红，但整体颜色统一，我觉得可以接受。从下方能看到 Stack 底部那块重叠的圆面，有一点 z-fighting，不过只在很低的角度明显，正常游戏视角基本看不到。替身撞 Gate 时会停在底座和立柱前面，位置感觉合理，灯臂下面可以通过，没有发现影响游玩的问题。"
- So the flicker noted on 10/14 from the `look` images is real, but only at very low angles.

**What I decided, and why**

- Recording: "你帮我录".
- Keep the two Claude sections in BLENDER-NOTES next to my notes: "不要删除".
- No revision from my look: the colour shift is acceptable, and the z-fighting stays a known limitation with its fix written down (barrel 0.60 m tall at z = 0.80).
- Still open: watching and listening to the whole film myself, uploading it, then the tag, push, fresh-clone check and Canvas submission.

---

# Assignment 6 — particle effects

## 2026-10-29 (Thu) — hit sparks, movement trail, level-up celebration

*Drafted from the working session and the records linked below, then checked by me.*

**From the logs**
- Design recorded before implementation: Effect A fires on every weapon hit (changed from enemy death), Effect B is the movement trail, and a level-up celebration is an extra (`8eb16a2`, `a46c055`, `ec024c5`).
- Implemented with CPUParticles2D and a read-only presentation node (`godot/effects/`). The only session changes are one new `weapon_hit` signal and attaching that node; damage, collision, input and timing are unchanged.
- First look at the integrated game: “升级火花不明显 移动也不明显”. The celebration moved above the upgrade screen (CanvasLayer 11), and the trail's alpha ramp went from 0.55/0.30 to 0.95/0.70. I then asked for the celebration on the small character in the upgrade screen instead of mid-screen: “可以的”. I kept the brighter trail. A 16-frame before/after fixture comparison followed.
- Hit sparks in the real game: “完成 没什么问题”. The r0 strip, read against the brief, showed a first frame of 0.35 courier height against "about one". One change, `scale_amount_max` 1.2 → 1.8, was approved (“同意”), captured as r1, compared and kept: “保留 更清晰了”.
- A Godot 3 property name (`initial_velocity`) loaded with no warning. The burst still appeared, about 10–15% tighter, and only the read-back test failed.
- Windowed play checks (56 shots in 12 scenes) and a new edge suite (18 checks: pushing into a stall, a position jump, death, victory). All suites now pass 292 checks. After a normal run: “没有挡住都正常”.
- Cost: every CPU delta is under 0.03 ms per frame (A's spawn spike about 0.10 ms). GPU time reads 0 under Compatibility on this Mac; on a Mobile/Vulkan proxy, the deltas sit within ±0.1 ms of noise.
- The study scene's process material was converted to a ShaderMaterial in the editor and saved as `godot/shaders/particles_generated.gdshader` (379 lines). Line numbers are mapped in TEST-REPORT.
- The particle film "Lanternfall, Sparked" (4K, 8:08) was built with the godot-gamedev + walker workflow from real captures of c3e1273. A sampled review by Codex found one wording error: a 3 px radius narrated as 3 px wide. It was fixed and re-exported. In the editor's Visual Profiler, with the game window minimized, every GPU entry read 0.0 ms. The film is on Google Drive with link sharing (README).
- Trace (this repository; replayed onto tag `a3` from the course repository, whose SHAs are in TEST-REPORT): `b03a307` effects · `a1c9a84` tests and tools · `611e0d8` captures, results and cost data · `960c77c` shader study · `7637dbf` documents and diary · `a2ac880` film build · `c187ff6` film wording fix · `da90131`, `0805925` Visual Profiler record · `a343598` Codex credited · `a705c16` contributions · `903bfcc` film link.

**What I wanted**

Effects that make a hit and the courier's movement easier to read in a crowded market without changing how the game plays. Each change needed a reason I could see, and the evidence for it.

**What came back**

- The celebration was drawn under the upgrade screen's dark veil, and the first trail was too faint.
- The hit sparks looked fine in play, but the strip did not match the brief: the first frame was smaller than one character height, and white rather than pale yellow, because 16 additive sparks overlap. The size change predicted a footprint 3–4 px wider; it came out about 1 px wider, with more lit area instead.
- An old property name fails silently: the effect looks almost right, and only the test notices.
- Two fixtures failed first. The state test's first beam fired before the fixture set its piercing. In the edge suite the courier was still against the stall, so not moving was the correct result. Both fixtures were fixed; gameplay was not changed.
- This Mac reports no GPU time for the game's renderer, so the GPU figures come from a different renderer and are labelled that way.
- The editor's conversion left the colour ramp and scale curve textures off the new ShaderMaterial, although the code still samples them.

**What I decided, and why**

- Hits rather than kills trigger the sparks.
- Celebration on the upgrade-screen character: “可以的”. Brighter trail: kept.
- Bigger hit sparks: “保留 更清晰了”.
- Trail and state behaviour after a normal run: “没有挡住都正常”.
- Captures and tests are run from the terminal: “帮我运行 这类的操作”, “自动继续不用问我”.
- My explanation of the two stages is in TEST-REPORT: the process stage decides how a particle changes, and the draw stage decides what it looks like on screen.
- The film: I watched and listened to the whole final export and found no problem, then opened link sharing on Drive.

# Assignment 5 — shaders, materials, and the Godot shading language

## 2026-10-30 (Fri) — choosing the state and the specification

- Baseline before any A5 work: all ten existing suites through `scripts/run-test.sh` on `70c77e9`, 332 checks, 0 failures, no `SHADER ERROR` or `SCRIPT ERROR` line (`evidence/assignment-5/baseline/`). The A6 brief moved to `design/CHANGE-BRIEF-assignment-6.md`.
- State for the shader from code: “the player's hurt invulnerability frames”, the courier's 48-tick invulnerability after an accepted hit.
- The brief was written in a second working copy, `~/Documents/ChatGPT/csye 7280/assignment-5`, and moved into this repository. In that copy Codex wrote a first `hurt_tint.gdshader` on 29 October at my request, and its notes record that file as AI-authored. Asked who wrote the brief and its calculations: “I then wrote it again by hand myself; the yellow one is the one I wrote”. The yellow version was saved there on 30 October at 11:46, before the brief was committed here.
- Choices for the gaps found in the brief: the `idle` frame's lamp texel (20,16) and coat texel (16,24) as the named pixels; the tint holds while the tree is paused; the normal map stays, checked with the numeric `curl_ratio` and calibrated on `nor_gl`/`nor_dx`.
- Claude Code re-pointed the brief's line references to this repository and added the tolerance, time-scale and evidence-split rows from the design; those parts are marked † in the brief.
- Trace: `116ad07` baseline · `1043436` A6 brief archived · `bd5eb37` A5 brief.

**What I wanted**

A tint that tells the player the courier is protected after a hit and shows how much of that protection is left, without changing the existing red blink or any game rule.

**What came back**

- The brief's line references pointed at the other working copy, which branches from `a3` and lacks the A6 lines in `session.gd`.
- In play the courier is drawn from `pc_sheet.png`, not the fallback shapes the first draft used for pixel positions. The sheet uses the same four colours.
- Measured against the assignment, the brief lacked the one-frame tolerance, the time-scale rule, the tree-pause rule and a per-rule evidence split, and it described the curl check as a lighting comparison rather than the numeric test.

**What I decided, and why**

- Named pixels: “the idle frame”, the pose seen in normal play, with white modulation and no forced pose.
- Tree pause: “hold the current value”, the same as the PAUSED state.
- Normal map: “keep the normal map, with the numeric check”.

## 2026-10-30 (Fri) — context, the shader from code, and the materials

- CLAUDE.md: the first `claude -p` run stopped after one turn on an expired CLI login and wrote nothing; after `claude auth login` the scoped run wrote the draft in 28 turns. Review: every reference pointed where it said; the draft called the A6 editor-generated shader hand-written; a probe measured the headless facts (defaults read null, a missing semicolon empties the uniform list, 2 physics ticks per frame at 30 fps and 0 or 1 at 144).
- `hurt_tint.gdshader` committed by me (`e0b47b4`). The driver and test came from a plan session with read-only tools, then an implementation session after I approved all three steps and accepted that the F3 collision arc is tinted too (“approve all three steps”, “accept it and record it as a limitation”).
- Inspect and revise: at 144 fps the test's one-frame tolerance was the largest delta in the window (0.00806 s), wider than 1/144, and its time-scale row reported 0.926 s. I approved tightening it (“tighten and fix”). Rerun: 0.7958 / 0.8000 / 0.7992 s against 1/30, 1/60 and 1/144; under `time_scale` 0.5 the tint follows unscaled time.
- Three mutations, each made by me in the terminal and restored with git: semicolon (4 of 28 fail, `SHADER ERROR`), rename (3 of 28 fail, the 25 behavioural checks still pass), `source_color` (1 of 127 fails). All exit 1.
- Textures: I approved the download (“OK to download”). The import enums were checked against Godot's source, and two extra keys were set so the editor cannot switch them in 3D. Curl calibration: GL 0.2236, DX 1.7764.
- Shaders: `cobblestone_surface.gdshader` and `hint_experiment.gdshader`. Asked who wrote them: “I wrote them by hand myself”.
- Materials and scenes from a committed builder. The audit found the floor's BoxMesh stretches the stones and the A3 ambient source is Sky with no sky. My choices: “use a PlaneMesh in the A5 scene” and “leave it unchanged, measure it and record it”. The ambient captures showed the Sky source without a sky lights the room like Color, so the audit's guess was wrong.
- Trace: `8d5b348` CLAUDE.md draft · `8cd444a` review · `e0b47b4` hurt tint · `872aac6` driver and test · `c0de4bd` tolerance fix · `d284c05`, `d01df00` mutations · `dc5c53a` textures · `a7f1336` curl check · `a8c804b`, `5a7903a` shaders · `10a94ef` materials · `52ee2db` audit · `a3eaf2f` audit review · `d7d03b8` fresh cache · `a66c625`, `92f4186` PlaneMesh floor · `481c703` ambient · `81e4235` TEST-REPORT.

**What I wanted**

The two shaders written by me, every visual rule checked by a test or by my eyes, and every agent change reviewed before I relied on it.

**What came back**

- The agents' own reports were confident in three places where the numbers were wrong or unmeasured: the 144 fps tolerance, the VRAM figure and the ambient guess.
- A renamed uniform passes every behavioural check; only the uniform-list check catches it. A lost `source_color` is caught only by reading the source.
- Under Compatibility the hint experiment shows 64/128/192 on both quads.

**What I decided, and why**

- Approve the driver plan as written and accept the tinted debug arc rather than edit `player.gd`.
- Tighten the test rather than accept a tolerance wider than one frame.
- Fix the stretched floor in the A5 scene only, and leave the A3 room as it was.

## 2026-10-30 (Fri) evening — the language notes, the editor conversion and line 22

- Codex left uncommitted work in this repository: a LANGUAGE-NOTES draft, observation text in TEST-REPORT, and a one-line shader experiment in which it edited and restored `cobblestone_surface.gdshader`. The draft was not used. I wrote the eight answers myself, and I wrote the capture observations after looking at the images. The agent's shader edit is recorded in TEST-REPORT as a break of the no-agent-edits rule.
- Step 4: in the editor I converted the StandardMaterial3D in `godot/a5/scratch/standard_conversion.tscn` (the scene and material were set up earlier by Codex) to a ShaderMaterial and saved `godot/shaders/standard_generated.gdshader` (`43dfe20`). Closing the editor rewrote no `.import` file.
- My own one-line edit: prediction first (`e5c0272`), then `ALBEDO` × 0.5 on line 19, a capture, and a restore (`99bb6f6`). What I saw: “The diffuse colour of the floor and the StandIn both darken; the stone texture and the relief detail stay the same.”
- Line 22: I changed `NORMAL_MAP_DEPTH` to `normal_strength * mix(0.5, 1.0, abs(normalize(NORMAL).z))`, so the shader also reads `NORMAL` (`0b91838`). Then a brief revision, the tests again (127 / 0, and 28 / 0 at 30, 60 and 144), and new sweep, pair and one-material captures (`eea7798`). My look at `normal_strength` 0 / 1 / 2: “0: the surface is flatter, the texture is still there, and the normal relief is off. 1: the stone edges and joints look more three-dimensional; a moderate effect. 2: stronger light and dark relief, deeper joints, an exaggerated bump.”
- LANGUAGE-NOTES: my answers, the generated-shader table, and the Q3, Q4 and Q6 additions (`17c84f4`, `4246f94`).
- Trace: `43dfe20` conversion · `e5c0272`, `99bb6f6`, `f28eb3f` my shader edit · `0b91838` line 22 · `7d38e92` brief revision · `eea7798` recaptures · `f9f0fd8` sweep look · `8490cfe` reports in English.

**What I wanted**

The language notes in my own words, with every line reference pointing at a real line.

**What came back**

- The editor conversion turned the scratch scene's textures into built-in textures that load from the import cache.
- The generated shader marks its normal sampler `hint_roughness_normal`, not `hint_normal`.
- After line 22 the floor is slightly brighter at `normal_strength` 1 and 2 than before; at 0 it is identical.

**What I decided, and why**

- Keep line 22 and redo the checks, captures and film source at the new revision, so the film, GitHub and Canvas show the same code.
- All reports in English.

## 2026-11-01 (Sun) — the film, and the checks before the tag

- The film “Lanternfall, Shaded” was built with the godot-gamedev + walker workflow from source revision `4246f94` (`7aeb20f`): 10:57, 3840 × 2160, SHA-256 `c6f001c1…0a1b7`. Its first export called my `normal_strength` look pending and showed two of my quotes in Chinese; both were corrected before the final export.
- I watched and listened to the whole final export, then put it on Google Drive with link sharing; the link opens without signing in.
- The mutation JSON first saved as `semicolon_60fps.json` held the rename run, because the second run overwrote the first; it is now `rename_60fps.json`, and the semicolon result is its log (`a3b2b93`).
- A fresh clone of `8d92511`: import from an empty cache with no errors, 332 earlier checks, `test_hurt_tint` 28/28 at 30, 60 and 144 fps, `test_materials` 127/127. The repository audit found 0 problems.
- Trace: `7aeb20f` film package · `8d92511` film link · `a3b2b93` mutation JSON.


## 2026-11-13 (Fri) — Assignment 7: the dash

- The committing action is a dash. My rules: "Add a dash. The dash is not invincible, but there is a time gap between every two dashes, and the dash has to be obtained through an in-game level-up card."
- Trace: `72237fd` brief · `164d336` pin · `7decc27` clips · `77d193e` wiring · `9a2c230` tests first · `6b5edab` the dash · `09f2add` mutations.

- Dash timing changed from 6 / 10 / 12 to 4 / 10 / 6 frames: startup and recovery are shorter, distance and cooldown are unchanged (the proposal came from a Codex review). I kept it: "Keep 4/10/6."
- Trace: `25603f8` brief r1 · `39bbf18` change · `b72ffdd` captures · `eef8ce8` re-pin.

- 18 November: I rewrote CHANGE-BRIEF.md and answered the seven questions. Claude Code checked it against the code and measured the rig's brightness. Two of my statements were wrong: the startup does not compress the body, and the dash rig is not brighter (same colours, within 2.5 % luminance). Claude Code corrected both at my request.
- 20 November: I checked every reference in CLAUDE.md (the agent's draft r2, `7d97707`); nothing needs changing.

## 2026-11-20 (Fri) — Assignment 7: what I tried, checked and learned

For A7 I first set the dash's basic rules: it is unlocked by a level-up card, it gives no invincibility, and there is a cooldown between two dashes. I wanted the player to see the three phases (preparation, the push and the recovery) without the move slowing the controls down. I had the tools check the implementation, run the tests and record strips, and I compared the original 6/10/12 with the adjusted 4/10/6. In the original the recovery was longer than the actual push, so I accepted and kept 4/10/6, with the dash distance and the cooldown unchanged. That change came from code and strip analysis, though, and does not count as a change made after I found a problem in play myself.

While checking, I found that some descriptions could not be accepted as they were, for example "a brighter rig". The comparison afterwards showed that the rig uses the sprite sheet's own colours, so it cannot be called brighter on feel alone, and I changed that wording. A temporary brightening trial made the body's outline clearer, but it also caused an obvious brightness change when the dash ended and switched back to walking, so I did not make brightening the final version. Another issue: the auto-attack inserts the cast pose, so other frames in the walking preview are not necessarily loop skips; the pose log has to be used to judge them.

I accepted the AI's analysis of the phase lengths, the tracks and the tests, but I corrected picture descriptions that lacked evidence, and I did not treat passing tests as the feel being right. I learned that read-back tests prove the animation configuration and the behaviour rules, strips help locate picture problems, and only continuous play can judge whether a move looks natural. These kinds of evidence need to be recorded separately, and human checks that are not finished cannot be written down as passed in advance.

- In play on the dark slate ground, the coat and leg edges blend into the background and the lean and the return to upright are not clear enough; this starts revision r2 (TUNING.md).
- Trace: `25603f8`, `39bbf18`, `eef8ce8` 4/10/6 · `66133e2` my brief · `evidence/assignment-7/rig-brightness/` the colour comparison · `fd5f1c7` my observation and prediction for r2.
- r2: I recorded the r1 strips (dash, walk) and the r2 strip myself. The outline on the coat and legs made the body clearer in play, and I kept it: "Keep. It is clearer." Claude read the back-of-coat outline as a detached line; I judged it in the running game.
- Trace: `fd5f1c7` observation and prediction · `b112e52`, `b613348` r1 strips · `936b13f` approval and Claude's prediction · `5f09b7f` outline · `a783c74` r2 strip and verdict.

**Still to do:** the film.

## 2026-11-22 (Sun) — Assignment 7: closing

This work made me realise that passing tests does not mean an animation is clear in the game. The AI helped me check the animation tracks, the state transitions and the dash boundaries. I accepted and kept the 4/10/6 phase layout, and kept the dash distance and cooldown unchanged. But I changed the description "a brighter rig": the original rig uses the same sprite sheet, so a change of pose cannot be explained as an increase in brightness. A temporary brightening trial made the body's outline clearer, but it also caused a brightness jump on the switch back to walking, so it did not become the final solution. I also learned that the auto-attack inserts a cast pose, so judging whether the walk skips frames needs the state log. In the end I recorded the resource read-back, the behaviour tests, the strip observations and the actual feel separately: I accepted suggestions backed by evidence, corrected inaccurate descriptions, and left human checks that were not yet done open instead of writing them up as passed in advance.

- Trace: `32bcec6`, `9e2e958` film take kit · `42f0fc1` film · `0a73944`, `10736ea` my viewing of the film · `f866256` my reading of the r2 strip at each phase boundary.

**Still to do:** the tag, push and Canvas submission.

# Assignment 9 — teach one game-AI technique

## 2026-11-30 (Mon) to 2026-12-01 (Tue) — the brief, the baseline and the context

- Technique: the turret state machine planned in the A8 pitch. Learner: a student who has finished this course's first seven assignments. Both ways a turret enters the game: the Engineer, and the current courier after a level-up card, deploying with a key. On the turret rules drafted from the game's numbers: "Go with the draft."
- Numbers I set: one tile is 24 px; the acquire range is 6 tiles; on the cap, "At most 3, and it needs upgrades." (one at the start); a deploy cooldown of 5 seconds; on how long a turret lasts, "It stays, and monsters can hit the turret." (6 HP); two turret damage cards, +20% and +30%, added together; the Engineer slower with more HP, at the game's scale (14 HP, 3 tiles per second).
- I wrote the learning objectives O1–O5, the exercise plan X1–X5 and four predicted learner challenges. My first numbers (100 HP for the Engineer, a base damage of 10) were outside the game's scale, so I scaled them down: the base damage is 2, and X3 checks 2, 2.4, 2.6 and 3.
- I first wrote O5 and X5 for a guard switching between Patrol and Chase with line of sight. The game has no guard and nothing blocks sight, so I moved the exercise to the turret's Idle and Track, without the sight condition. Its 8-tile give-up distance became the release range.
- Baseline before any change: 23 runs, all exit 0, every count the same as A7's r2 run. The A9 wrapper, which takes the project path from `GODOT_PROJECT`, gave the same counts.
- I reviewed the agent's CLAUDE.md draft (`344501c`): "Reviewed it, no problems."
- Trace: `8b43477` brief · `c82e09b` baseline · `4f00293` wrapper · `344501c` CLAUDE.md draft.

## 2026-12-01 (Tue) to 2026-12-04 (Fri) — building, the art, the tutorial and the checks

- Before the first build step I settled three points (brief Revision 1): a shot hits on the tick it is fired; the two damage cards appear only once deploying is unlocked; the Engineer gets no dash card.
- I approved each build step before it was made: the turret and its debug view, the cards and deploying, the post office screen and the Engineer, the cost measurement, the art.
- Art: I allowed the download of Python 3.12 to bring the local FLUX environment back. Of the candidates I chose turret seed 7 and, for the Engineer, "All s23."; on the sunflare pose: "Use the one from the chosen seed."
- I chose the MIT licence for `teach/`.
- I wrote the tutorial. The first draft described a guard with patrol and line of sight; I rewrote it for the turret project, then added what the walkthrough showed was missing (importing, `can_deploy()`'s parameters, the constants, R6, the card names, the challenge, the new keys).
- On R6 (brief Revision 2): a target lost during Cooldown leaves the cooldown to run out; losing a target never resets or skips it. I named the damage cards Reinforced Ammo and Overload Core.
- Play checks: the four solution scenes ("Tried it, no problems."), the starter in the editor, and the game. I found that long card descriptions were cut off and that the Engineer's menu preview was a white square; both were fixed and I looked again.
- Trace: `9df3769` Revision 1 · `b7d4b56`, `2de5156`, `3a00955`, `96c8bc4`, `98a762f` build steps · `d791567` teach · `126e02c` skeleton · `31a04da` my tutorial · `a103e85` walkthrough, Revision 2 · `52562a1`, `4db9603`, `0eb739c`, `0400459` play checks and fixes.

## 2026-12-04 (Fri) — Assignment 9: closing

The main difficulty in A9 was keeping the tutorial aligned with the game. The early draft described a guard with patrol and line-of-sight rules, but my project uses a stationary turret. The final exercises follow the actual deploy, target, damage and release functions. I also made the cooldown rule explicit: losing a target does not let the turret skip its remaining cooldown.

The visual walkthrough caught problems that passing logic checks did not reveal. Long upgrade descriptions were cut off, and the Engineer's menu preview appeared as a white square. After the fixes, the descriptions I checked wrapped inside their cards, and the Engineer preview displayed its sprite. The turret's small health bar was visible, but became harder to read among enemies and effects. Dash movement worked, while the brief dash effects and turret hit flashing were not reliably captured, so I am leaving those visual checks incomplete.

The automated checks and agent walkthrough show that the implementation can run and that the tested rules behave as expected. They do not show whether another student can learn from the tutorial without help. I have not completed an independent learner tryout, so the predicted mistakes and claims about teaching effectiveness remain predictions.

## 2026-12-07 (Mon) to 2026-12-09 (Wed) — the Assignment 9 film

- I asked for the film: Explain → Show → Try, at most 15 minutes, 4K landscape, the godot-waikthrough skill with the walker modifier.
- The film shows source revision `cdcdffb` (the release scene keeps the enemy's distance in tenths of a tile). It is 7 min 55 s; its scripted takes, fixtures and checks are in `youtube/claude-liam-walker-lanternfall-bao-x-turret-walkthrough/`.
- I watched the film on 8 December. My notes:

  “The overall structure is clear. I could follow the turret's four states and the difference between ‘acquire within 6 tiles, release only beyond 8’. The easiest part to understand was X5: first the starter's mistake, then the failure hint, the changed condition, and finally the passing result beside it. It connects the rule, the code and what happens in the game.

  “The part that is easier to lose is the first half, where the numbers come all at once: distances, the turn angle, the cooldown ticks and the damage bonuses are crowded together, and I needed to pause to take them in. When the three turrets appear at the same time, the range rings cross a lot, and I had to use the log on the right to tell which one was being talked about. The limits in the second half are clear: they keep ‘the checks pass’ apart from ‘someone has learned it’, and that should stay.

  “My assessment: it suits classmates who have done A7 and know a little GDScript; someone meeting a state machine for the first time may need to pause to read the code. As a walkthrough of the project it is well finished; as a follow-along tutorial, the X5 part is the most effective.”
- Tryout, 8 December: someone who has not taken this course and has not learned Godot played the game, then did X1, X2, X3 and X5 in `teach/starter`. Every check passed in the end. No stuck point, question or comment. X4 was not done. “He could understand it and completed the game normally.”
- After the tryout I added three passages to the tutorial for someone using Godot for the first time: which project to open, that F5 runs the whole project, clicking the game window before the scene keys, and where to run the checks (section 2); saving before a check, that FAIL is expected on the unfinished starter and a SCRIPT ERROR is not (before X1's steps); and that X4's explanation is a separate requirement from passing the code (section 9).
- On 8 December I followed the tutorial myself from a fresh clone of tag a9 (`2c2a702`): all five exercises, including X4's answer, and the challenge's two equal-distance cases. “I went through the tutorial myself.” After the exercises, `run-teach-a9.sh` marked my passing starter checks WRONG, because it expects the unfinished starter to fail; the tutorial and README now say so.
- After the tryout the film was re-rendered: its Explain gained two cited examples (Pac-Man, F.E.A.R.) and an explicitly labelled reading of why games use state machines, and its closing now says what the tryout showed, with my wording for the response and the roles. The tutorial also notes that `scripts/run-teach-a9.sh` checks the unmodified package, so after the exercises each exercise's own check command is the one to use.
- I watched the new version (8:45) on 9 December: “B02B: the two game examples, their sources and ‘our own reading’ are clearly kept apart. B18–B20: the tryout result, X4 not being completed and the follow-up plan are in; no text is cut off. B21–B22: the challenge and the outro display normally.”
- Trace: `cdcdffb` the film's source revision · `6e37668` the film's reel.
