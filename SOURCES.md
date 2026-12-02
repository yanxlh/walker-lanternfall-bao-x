# SOURCES

`walker-lanternfall-bao-x` · Bao Xing · CSYE 7270 Assignment 2

Everything in this repository is original to this project or was generated for it by the local models below. The per-run record — prompt, settings, seed, decision, reason, every edit, file path, storyboard panel — is [ASSET-LOG.md](ASSET-LOG.md) (rendered from the JSON sidecars in `gen/log/`). Rejected results are kept as thumbnails and contact sheets in `gen/thumbs/` and `gen/rejected/`.

## Starting point

- A **blank Godot 4.7.2 project**; no code or assets were copied from a starter.
- The protagonist concept (the Lamp-Head Courier) comes from my Assignment 1, [yanxlh/walker-jumpman-bao-x](https://github.com/yanxlh/walker-jumpman-bao-x), which extended [nikbearbrown/walker-jumpman](https://github.com/nikbearbrown/walker-jumpman). No file from either repository is included here.

## Generative models (all run locally on a MacBook, Apple M4 Pro, 16 GB, macOS 26)

| Model | Exact revision | Runtime | Licence / terms | Used for |
|---|---|---|---|---|
| [black-forest-labs/FLUX.1-schnell](https://huggingface.co/black-forest-labs/FLUX.1-schnell) | `741f7c3` | mflux 0.20.0 (MLX 0.32.2) Python API; 4-bit copy saved locally with `mflux-save` | Apache-2.0 | ART-PC-01, ART-EN-01, ART-EN-02, ART-ENV-01 … ART-ENV-07, ART-FX-01, ART-FX-02, ART-FX-03, ART-PK-01 (all 14 art assets) |
| [stabilityai/stable-audio-open-1.0](https://huggingface.co/stabilityai/stable-audio-open-1.0) | `f21265c` | diffusers 0.40.0, torch 2.14.0 (MPS), fp32; sampler fix in `gen/sfx_sampler_fix.py` | Stability AI Community License (free for non-commercial use and for organisations under USD 1 M revenue; outputs owned by the user) — accepted on Hugging Face by Bao | SFX-01 … SFX-06b |
| [facebook/musicgen-medium](https://huggingface.co/facebook/musicgen-medium) | `d3bd7b0` | transformers 5.17.0, torch 2.14.0 (MPS), fp16 | weights CC-BY-NC-4.0 (non-commercial; this is non-commercial coursework); AudioCraft code MIT | MUS-01, MUS-02 |
| [facebook/musicgen-melody](https://huggingface.co/facebook/musicgen-melody) | `68d653a` | same as above | weights CC-BY-NC-4.0 | first MUS-02 batch only — all four rejected, none shipped |
| [hexgrad/Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M) | v1.0, as the ONNX files `kokoro-v1.0.onnx` and `voices-v1.0.bin` (kokoro-onnx release `model-files-v1.0`) | kokoro-onnx 0.4.7 (ONNX Runtime), called by the course's Brutalist toolkit | Apache-2.0 (weights); kokoro-onnx code MIT | the film's narration only, in the preset voice `am_onyx` ("Liam, in for Bear") — a stock synthetic voice, not a copy of a real person's voice. The game has no voice. |

No paid service, API key or school-hosted generator was used. FLUX.1-schnell is guidance-distilled and takes no negative prompt; exclusions are written into its positive prompts, as each log entry notes.

## What the prompts never contain

No living artist's name or style, no copyrighted character, no brand, no existing song or recording (no stem splitting, no audio-to-audio from a real track), no real person's voice. MUS-02 was generated from text only; the melody-conditioned attempt used this project's own MUS-01 as its condition.

## Processing tools (all local, all edits logged)

| Tool | Version | Role |
|---|---|---|
| Godot | 4.7.2.stable.official.ed1daf0bf | the game; also rasterises the storyboard SVGs for comparison |
| Python (via uv 0.12.19) | 3.12 | pipeline scripts in `gen/`, `design/`, `scripts/` |
| Pillow · numpy · scipy | 12.3.0 · 2.5.3 · 1.18.1 | figure detection, background keying, Lab palette lock, seamless tiling |
| librosa · soundfile | 1.0.0 · 0.14.0 | beat tracking, bar-aligned loops, crossfades, SFX trimming, OGG Vorbis encoding (libsndfile) |
| matplotlib | 3.11.2 | waveform/spectrogram thumbnails for audio log entries |
| torchsde | 0.2.6 | Brownian noise for Stable Audio Open's sampler |

## Collaborators and assistants

- **Claude Code** (Anthropic), running Claude Opus 5.5 in the Claude desktop app: my coding assistant for the whole project; what it did is in the table below. The read-only whole-branch code review on 2026-10-01 was a second, fresh Claude context. Claude generated no art or audio: every image and sound file in the game comes from the models above (the design images in `design/` are drawn by its scripts from simple shapes, see below).
- **The course's Brutalist toolkit** (a local clone of brutalist.art): the godot-gamedev skill with the walker modifier, its Remotion scenes, checks and outro jingle — used for the film only. The film's own [SOURCES.md](youtube/claude-liam-walker-lanternfall-bao-x-gamedev/SOURCES.md) lists its parts.
- **Walker's asset helpers** (`rembg_matting.py`, `grid_slice.py`) were not used: `gen/art_process.py` keys out the background and `gen/figures.py` finds the figures to cut.
- **People:** nobody else worked on this. Every playtest and every listening session was mine; no one else played the slice or listened to the candidates.

## Who contributed what

| | Claude (Claude Code) | Generative models | Me |
|---|---|---|---|
| **Design documents and plan** | drafted CONCEPT, STORYBOARD, CHARACTER-SHEET and CHANGE-BRIEF from my choices; drew the storyboard panels, character blockout and palettes with scripts; wrote the build plan | — | chose the game, theme, scope and the local models; read the four documents and approved them before tag `design-v1`, without hand-drawn panels; chose or asked for every later revision (nearest-enemy aim after the bot results; 2D pixel art and 10 poses; after my first play, rising XP cost, tougher monsters, new cards, solid props, a broken-up map) |
| **Prompts** | wrote every prompt and setting in `gen/prompts/` from the character sheet and storyboard, and rewrote them after rejected batches (the courier, the puddle, the Sunflare layer) | — | set the direction they follow — "不用3d就是2d像素游戏，然后不用太多动作" — and my reasons for rejecting candidates (MUS-01: "后面的杂音太多") fed the rewrites |
| **Code** | wrote all the Godot code, the automated checks, the generation and processing scripts and the repository audit, test-first; fixed what the code review found | — | asked for each gameplay change after playing it, e.g. "子弹打到怪物之后要求消失" (bullets vanish on a hit) and "路灯这些有阻挡效果" (solid props) |
| **Art, sound and music** | ran the models; measured every candidate (contrast, tile seams, tempo, energy above 6 kHz); built contact sheets, mock game screens and listening files and suggested a pick; applied the logged edits (background keying, cutting, palette lock, trimming, loop cuts) | produced every raw image (FLUX.1-schnell), sound effect (Stable Audio Open) and music loop (MusicGen-medium) — table above | looked at or listened to every candidate and chose every asset that shipped, with my reason in ASSET-LOG (e.g. SFX-01 "3 不刺耳", MUS-02 "有种远古的感觉"); chose to draw puddles and leaves half-transparent. Exception: five MUS-02 candidates were rejected by Claude's automated check without my listening, and the log says so |
| **Testing** | wrote and ran the automated checks; captured the in-engine screenshots for the comparisons | — | played the slice twice, with sound on and then muted ([TEST-REPORT §4](TEST-REPORT.md)) |
| **Film script** | wrote the narration and built the film with the course's godot-gamedev workflow (walker modifier): scripted gameplay capture, code panels, edit; checked every claim against the repository and corrected seven lines before the final render ([FACTCHECK.md](youtube/claude-liam-walker-lanternfall-bao-x-gamedev/FACTCHECK.md)) | — | chose to make it from build `8a6f988` with no further game changes ("不用，直接开始做视频"); watched and listened to the whole final export before submitting ("看过了 没问题") |
| **Narration** | — | Kokoro-82M read the script in the stock voice `am_onyx` | — |

## Reproduce an asset from the log

Every run in [ASSET-LOG.md](ASSET-LOG.md) keeps its exact prompt, seed and settings in `gen/log/<ID>/<run>.json`. One-time setup (Python 3.12 via uv; the downloads need the Hugging Face licences for FLUX.1-schnell and Stable Audio Open accepted first):

```bash
uv venv --python 3.12 gen/.venv-art && uv pip install --python gen/.venv-art -r gen/requirements-art.txt
uv venv --python 3.12 gen/.venv-audio && uv pip install --python gen/.venv-audio -r gen/requirements-audio.txt
gen/.venv-art/bin/mflux-save --model schnell --quantize 4 --path gen/cache/flux-schnell-4bit
gen/.venv-audio/bin/python -c "from huggingface_hub import snapshot_download as d; [d(r) for r in ['stabilityai/stable-audio-open-1.0', 'facebook/musicgen-medium', 'facebook/musicgen-melody']]"
```

Then re-run any logged generation by its run id (the `###` headings in ASSET-LOG):

```bash
gen/.venv-audio/bin/python gen/reproduce.py ART-PC-01-20260929T210117Z-s11-walk_contact
```

`gen/reproduce.py` writes the logged prompt, seed and settings into a one-run spec, runs it through the same generator script that made the original, inside a temporary copy of `gen/` (the repository and its log are not touched), and compares the new file with the logged one: the full-size raw if it is on disk (`gen/raw/`, kept locally, not committed), else the accepted copy (`gen/accepted/`), else the thumbnail. The hand edits are re-run from the steps listed under each run; the film's asset trace did this for the walking pose and landed on the shipped frame pixel for pixel.

Checked on 2026-10-04 on the machine that made the assets ([evidence/reproduce-2026-10-04.txt](evidence/reproduce-2026-10-04.txt)):

| Run | What it is | Result |
|---|---|---|
| `ART-PC-01-20260929T210117Z-s11-walk_contact` | the walking pose traced in the film (accepted) | identical — 0 of 262,144 pixels differ |
| `ART-ENV-06-20260930T161937Z-s3` | the first puddle batch (rejected) | identical — 0 of 393,216 pixels differ |
| `MUS-01-20260930T013739Z-s5` | the night-market loop (accepted) | identical — all 958,080 samples |
| `SFX-01-20260930T030318Z-s3` | the kill sound (accepted) | identical — all 22,050 samples |

The walking pose was first made with FLUX quantized to 4-bit at load; the re-run used the saved 4-bit copy that every later run used and still matched exactly. On other hardware the arithmetic of MLX and the Apple GPU may differ, so a re-run elsewhere can come out close rather than identical.

## Other material

- **Font:** Godot's built-in default font (bundled with the engine), used by the HUD.
- **Storyboard, character blockout and palettes:** drawn by scripts in `design/` from simple shapes; no generated or external art.
- **Code and documents:** written for this project with Claude Code as described above; Claude is not an asset generator here. The day-by-day record of who decided what is [FRICTIONAL.md](FRICTIONAL.md).

## Assignment 3 geometry and tools

- **Geometry:** authored for this project from Blender's built-in `bpy`
  primitives (cubes, cylinders, one icosphere). No downloaded or generated
  mesh, texture or external model is used. Each `.blend` source, `.glb` export
  and JSON build record is committed. `tools/blender/build_lantern_gate.py`,
  `build_supply_stack.py` and `build_oil_shrine.py` hold the Blender MCP calls
  that built them; the earlier background scripts are in
  `tools/blender/script_route/`. The shrine's source is its `.blend`, because
  Bao's hand edit is not in the script.
- **Blender:** 5.2.2 LTS, local `/Applications/Blender.app`; binary glTF export
  through Blender's bundled glTF 2.0 exporter. `AgedBrass`, `DarkWood` and
  `EmberGlass` are numeric Principled BSDF materials defined in the script.
- **Godot:** 4.7.2 imports the GLB. Its generated import record keeps
  `nodes/use_node_type_suffixes=true`, converting the two Blender objects whose
  names end in `-convcolonly` into collision-only static bodies.
- **Blender MCP:** community `mcp-for-blender` 2.1.9 (add-on 1.8, by Siddharth
  Ahuja; PyPI hashes in `evidence/a3/setup/00-pypi.log`), registered for this
  folder only with `DISABLE_TELEMETRY=true`; safe mode off by Bao's choice.
  On 2026-10-13 the coding session had no MCP tools, so the first builds used
  background scripts. On 2026-10-14 the MCP connected on the first call and
  all three assets were rebuilt through `execute_blender_code` in Bao's
  running Blender (`evidence/a3/setup/04-mcp-connect.log`,
  `evidence/a3/mcp/`). Telemetry consent was off and every asset library and
  generator (Poly Haven, Sketchfab, Poly Pizza, Hyper3D, Hunyuan3D, Tripo) was
  off; no generator, library, import or trajectory tool was called.
- **Assignment 3 film:** the course's Brutalist toolkit (godot-gamedev skill + walker modifier, its Remotion
  scenes and checks, stock outro jingle `bear-brown-1.mp3`); narration Kokoro-82M v1.0 `am_onyx`, local; Blender
  stills are Blender's own window screenshots through the MCP; Godot shots are Movie Maker captures of an isolated
  copy of c0dba4c. Details and hashes: `youtube/claude-liam-walker-lanternfall-bao-x-a3-gamedev/SOURCES.md`.
- **Work split:** Bao chose the three assets and the MCP route, approved each build
  plan before it ran, made the required hand edit with the mouse (`OilGem`
  rotated 20° around Z, Rotation applied, saved, re-exported with File > Export)
  and took the Blender interface screenshot. The final three-asset visual
  judgment is still open. Claude specified the measurable proposal, wrote the
  Blender/Godot/test code, sent the MCP calls, ran local builds and recorded
  observed output. The first one-asset scope error and over-budget build are
  retained in CHANGE-BRIEF rather than hidden.

## Assignment 6 particle effects (29 October 2026)

- **Spark texture** `godot/assets/particles/spark.png` (3 × 3 px white cross, binary alpha; SHA-256 `89a5796b…0873130`): written byte by byte by `scripts/generate_spark_texture.py`. No model, image or external asset was used. All three effects use it (hit sparks, movement trail, level-up celebration); their colours come from the colour ramps in `godot/effects/*.tscn`. The original source textures are unchanged.
- **Particle settings and controller:** `godot/effects/*.tscn` and `godot/effects/particle_presentation.gd`, written for this project; values and revisions are in `CHANGE-BRIEF.md` and `TUNING.md`.
- **Generated process shader** `godot/shaders/particles_generated.gdshader`: produced by Godot 4.7.2's own "Convert to ShaderMaterial" from a ParticleProcessMaterial in the study scene `godot/previews/shader_study/`. It is engine-generated code kept for study and not used by the game. Its header line says so.
- No generative model was used for the particle work.

## Assignment 5 shaders and materials (30 October 2026)

- **Shaders, hand-written by me:** `godot/shaders/hurt_tint.gdshader` (`e0b47b4`), `cobblestone_surface.gdshader` (`a8c804b`) and `hint_experiment.gdshader` (`5a7903a`). Earlier, in a separate working copy (`~/Documents/ChatGPT/csye 7280/assignment-5`), Codex wrote a first `hurt_tint.gdshader` at my request on 29 October; that copy's notes record it as AI-authored. I then wrote the yellow version myself (“I then wrote it again by hand myself; the yellow one is the one I wrote”) and asked about the two later shaders, I said “I wrote them by hand myself”. Agents never edited `godot/shaders/`.
- **Editor-generated shader:** `godot/shaders/standard_generated.gdshader`, from Godot 4.7.2's "Convert to ShaderMaterial", which I ran in the editor (`43dfe20`) on the StandardMaterial3D in `godot/a5/scratch/standard_conversion.tscn`; Codex had set up that scene and material. Study only, not used by the game.
- **Line 22 of `cobblestone_surface.gdshader`:** my later hand edit (`0b91838`), which scales the normal depth by `NORMAL`.
- **Codex (OpenAI), in this repository on 30 October:** the scratch scene, an import-hash comparison and a material-test rerun (`evidence/assignment-5/20261030-capture-review/`), and a one-line shader experiment that edited and restored `cobblestone_surface.gdshader` (recorded in TEST-REPORT). Its LANGUAGE-NOTES draft was not used.
- **Texture:** [Cobblestone Floor 08](https://polyhaven.com/a/cobblestone_floor_08) by Rob Tuytel, Poly Haven, CC0 (licence checked 30 October 2026). Four 1K PNGs, OpenGL normal map used, DirectX map for calibration only; files, bytes and SHA-256 in `godot/assets/textures/cobblestone_floor_08/ATTRIBUTION.md`.
- **Texture written by code:** `godot/a5/hint_experiment/hint_greys_3x1.png`, three grey texels written by `godot/a5/hint_experiment/make_hint_png.gd`.
- **Curl check:** `godot/tests/normal_map_check.gd` is the Assignment 5 page's `curl_ratio` code, copied verbatim.
- **Claude Code (Claude Opus 5.5):** CLAUDE.md draft (scoped `claude -p`, `8d5b348`) and review (`8cd444a`); the hurt-tint driver and `test_hurt_tint.gd` (scoped `claude -p` plan and implementation sessions after my approval, `872aac6`); the material audit `godot/MATERIALS.md` and `test_materials.gd` (scoped `claude -p`, `52ee2db`) and its review; the import-settings script, the material and scene builder, the probes, both capture tools (two of them written by Claude subagents and reviewed in the main session), and the record files. Prompts and transcripts are in `evidence/assignment-5/agent/`.
- **My decisions and checks:** the hurt state, every line of the brief's design, predictions and short answers, the three shader mutations (run by me in the terminal), the approval of each agent plan, the inherited A5 scene, the PlaneMesh floor, keeping the A3 ambient source, the editor conversion, LANGUAGE-NOTES and every HUMAN CHECK in TEST-REPORT.
- No generative model was used for Assignment 5.

## Assignment 7 — animation (13 November 2026)

No new asset. Both clips use `godot/assets/art/pc_sheet.png` (ART-PC-01 above, FLUX.1-schnell, Apache-2.0), unedited. The walk clip shows cells 2 and 3. The dash rig draws four region rectangles of cell 2. The scene, the clip library and the builder that writes them are code and text in this repository (`godot/features/player/`).

- **Starting point:** this repository at tag `a5` (`9ccf078`), branch `assignment-7`.
- **Sprite sheet:** `godot/assets/art/pc_sheet.png`, my own Assignment 2 sheet (ART-PC-01), generated with FLUX.1-schnell revision `741f7c3`, run locally, Apache-2.0, licence checked 13 November 2026. Credits next to the asset: [godot/assets/art/ATTRIBUTION.md](godot/assets/art/ATTRIBUTION.md).
- **Tools:** Godot 4.7.2 (GL Compatibility) and its Movie Maker; Claude Code (Claude Opus 5.5) in the Claude desktop app; Codex, for one review; for the film, the course's Brutalist toolkit (the godot-gamedev skill with the walker modifier, its Remotion scenes and checks, the stock outro jingle `bear-brown-3.mp3`), Kokoro-82M v1.0 (`am_onyx`, local, Apache-2.0), ffmpeg, Pillow and numpy. No paid service.
- **People:** nobody else worked on this.

| | Claude (Claude Code) | Other AI | Me |
|---|---|---|---|
| **Brief and CLAUDE.md** | drafted CHANGE-BRIEF.md on 13 November (kept as the original) and the A7 CLAUDE.md; corrected two statements in my rewrite at my request | — | chose the dash and its rules; rewrote the brief on 18 November with my predictions and the seven answers; checked every reference in CLAUDE.md (no change needed) |
| **Clips** | wrote the builder `build_courier_visual.gd`, which saves `courier_visual.tscn` and `godot/animations/courier_clips.tres` from the phase table; added the r2 outline after I approved it | Codex proposed the 4 / 10 / 6 phase table | asked for 4 / 10 / 6 and kept it ("Keep 4/10/6."); predicted and approved the r2 outline; kept it ("Keep. It is clearer.") |
| **Slicing** | set `hframes = 10` and the offset `(-16, -23)` on the Sprite2D and keyed cells 2 and 3; checked by the read-back | — | read the walk strip: "Looked at it; no drift." |
| **State machine and dash** | wrote the state machine and `_show()` in `player.gd`, the dash phases, the interrupt rules as code, the card and the input | — | specified the dash: a card unlocks it, it is not invincible, and there is a gap between dashes; set the rule for a hit in each phase in my brief |
| **Tests** | wrote and ran the pins, the read-back, the structure and edge tests, the probes and the four mutations | — | played the dash and reported the human checks (TEST-REPORT, HUMAN CHECKS) |
| **Strip readings** | read every strip; its readings are claims in TUNING.md and TEST-REPORT.md | Codex reviewed the 13 November strips | recorded the 30 fps strips (dash r1, walk r1, dash r2); overruled Claude's reading of the r2 outline after play |
| **Film and narration** | wrote the take driver, the beat sheet and the narration text; built the evidence beats; edited and checked the film ([youtube/…/SOURCES.md](youtube/claude-liam-walker-lanternfall-bao-x-animation-gamedev/SOURCES.md)) | Kokoro-82M read the narration in the stock voice `am_onyx` | recorded the film's take; watched the whole final film ("Watched it. Good.") |

## Assignment 9 — the Engineer and the turret (2 December 2026)

- **New generated art:** ART-PC-02 (`godot/assets/art/engineer_sheet.png`, the Engineer, 10 cells in the courier's layout) and ART-TU-01 (`godot/assets/art/turret.png`). Both come from the same local FLUX.1-schnell copy (`741f7c3`, 4-bit, mflux 0.20.0, MLX 0.32.2) and fall under Apache-2.0. The look is Bao's (CHANGE-BRIEF design decisions). Claude Code wrote the prompts from that description (`gen/prompts/ART-PC-02.json`, `ART-TU-01.json`), generated 20 Engineer and 3 turret candidates, and built the review sheets. Bao chose: turret seed 7; Engineer "All s23". Claude Code chose the processing: the `engineer` and `turret` palettes in `palettes.json`, mirroring of `cast` and `hurt`, and one scale for every Engineer frame with the idle figure 20 px tall. It is all logged per run in `gen/log/` and `ASSET-LOG.md`, and credited in `godot/assets/art/ATTRIBUTION.md`.
- **Runtime:** the art environment's Python (uv CPython 3.12) was missing from this machine. With Bao's permission, `uv python install 3.12` downloaded CPython 3.12.14 (23.9 MiB, from astral-sh/python-build-standalone), and the existing environment ran again with no other download. `system_profiler` reports this machine as a MacBook Air with an Apple M4 and 16 GB. The "Apple M4 Pro" in the heading above and in the Assignment 2 run records came from a fixed string in `gen/common.py`; Assignment 9's runs record the chip the system reports.
- **Tools changed:** `gen/art_process.py` gained `scale_reference` / `scale_reference_px`, one scale for every frame. `gen/pose_review.py` takes a palette name. `gen/turret_review.py` is new: the turret's review sheet, turned to four angles.
- **Teaching projects:** Claude Code built `teach/solution/` and `teach/starter/`: the greybox sandbox, the scenes, the stubs and the exercise checks. These follow Bao's exercise plan and use Bao's failure messages (CHANGE-BRIEF, "Exercise plan — BAO"). The shared turret code is the game's. `teach/` carries the MIT licence, Bao's choice. The tutorial's prose (`teach/TUTORIAL.md`) is Bao's.
- **Tutorial:** the explanations in `teach/TUTORIAL.md` are Bao's: sections 1–12, with the learning objectives from CHANGE-BRIEF. Claude Code wrote the skeleton (`126e02c`): the setup and check commands, the file table, the lines about how the checks report, the "Where this lives in Lanternfall" section, and the two Mermaid diagrams, which Bao chose to keep. At Bao's choice, two of Bao's sentences were corrected to match the project: the check commands are in each exercise's section (no README lists them), and the extension challenge runs one tick and reads the turret's target instead of calling `select_target()`. `teach/DEBUGGING.md` is Claude Code's, written from failures that happened during the build.
