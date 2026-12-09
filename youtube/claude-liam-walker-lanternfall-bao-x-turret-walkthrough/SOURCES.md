# SOURCES — what the film is made of

Everything on screen is one of the following. Nothing was drawn to look like the game.

## Engine captures (real gameplay, scripted input)

Four takes of revision cdcdffb, recorded by Movie Maker at 3840 × 2160 and 30 fps. CAPTURE.md has the method,
`capture/takes.sha256` the hashes. The video files are not committed; their logs are.

| Capture | File used in the film | SHA-256 (first 16) | Beats |
|---|---|---|---|
| turrets (Lamp-Head with turret cards) | `capture/clean/take-turrets.mov` | `d53f8c042a655359` | B05, B07, B09, B12 (one frame) |
| engineer | `capture/take-engineer.avi` | `1e952307a47ba7d9` | B11 |
| starter-release (`teach/starter`) | `capture/take-starter-release.avi` | `ed09eae54bf18487` | B14 |
| solution-release (`teach/solution`) | `capture/take-solution-release.avi` | `0b6e6a1d1cba3c8c` | B16 |

The log panel beside each take is drawn from that take's own per-frame log, row for row.

## Outside sources (B02B, quoted briefly)

| Source | Used for |
|---|---|
| Jamey Pittman, *The Pac-Man Dossier*, https://pacman.holenet.info (read 8 December 2026) | Pac-Man's ghost modes: chase, scatter, frightened |
| Jeff Orkin, "Three States and a Plan: The AI of F.E.A.R.", GDC 2006, session abstract at https://gdcvault.com/play/1013394 (read 8 December 2026) | F.E.A.R.'s three-state machine and planner |

## Repository files shown (at cdcdffb unless noted)

| Beat | File |
|---|---|
| B02–B04 | `teach/TUTORIAL.md`, `teach/REPORT.md`, `CHANGE-BRIEF.md` (excerpts on Remotion design boards) |
| B06, B06B, B08 | `godot/features/turrets/turret_brain.gd` lines 57–68, 69–81 and 27–38, verbatim |
| B10 | `godot/features/turrets/turret_deployer.gd` lines 14–25, verbatim |
| B12 | `evidence/assignment-9/menu-fix/RUN.txt` (at `0400459`; `godot/` unchanged to cdcdffb), `mutations/mutations.json`, `cost-run2/SUMMARY.txt`, `menu-white-square/before|after/menu-engineer.png` |
| B13 | `teach/starter` (the four stubs) |
| B15 | `teach/solution/features/turrets/turret_brain.gd` lines 36–38; `recordings/try-fix.diff` |
| B17 | `teach/TUTORIAL.md` section 11 (Bao's challenge), verbatim |
| B18 | `teach/REPORT.md` §2–3 (the tryout, as Bao reported it); `teach/TUTORIAL.md` |
| B19 | `CHANGE-BRIEF.md`, `teach/REPORT.md`, `FRICTIONAL.md`, `godot/assets/art/ATTRIBUTION.md` |

## Recorded tool output

`recordings/try-starter-check-release-before.txt` and `-after.txt`: `GODOT_PROJECT=teach/starter ./scripts/run-test.sh
check_release.gd 60` on a scratch copy of the starter, before and after the one-line fix in `recordings/try-fix.diff`.
Shown as written, colour only.

## Rendering and voice

| Tool | Use |
|---|---|
| brutalist.art `runtime/scripts/remotion_scenes.py` (Remotion) | B00–B04, B06, B06B, B08, B10, B13, B15, B17, B20–B22: Claude bookends, design boards, the Godot editor reconstructions of the code |
| `tools/compose.py` | the evidence beats: takes, held frames, the log panel, recorded output, repository images, the B02B source cards |
| Kokoro-82M v1.0, voice `am_onyx`, local (`runtime/scripts/generate_audio_kokoro.py`) | Liam's narration; no paid service |
| brutalist.art stock jingle `bear-brown-6.mp3` (slug-seeded) | B22, the regular outro; nothing else plays there |
| `art final` | assembly at 3840 × 2160, 30 fps |

The game art seen in the takes is the project's own (FLUX.1-schnell, local, Apache-2.0; `godot/assets/art/ATTRIBUTION.md`).
No game audio is used: the takes were recorded silent.
