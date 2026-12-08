# BUILD-PROMPT — how to rebuild this film

Prompt for an agent with the brutalist.art toolkit (`$ART` = its folder), this repository (`$REPO`) and Godot 4.7.2:

> Use the godot-waikthrough skill with the walker modifier on `$REPO` at source revision cdcdffb. Keep everything inside `$REPO/youtube/claude-liam-walker-lanternfall-bao-x-turret-walkthrough/` and never edit `godot/` or `teach/`. Rebuild the captures from CAPTURE.md, then run the steps below and stop on the first failure.

## Steps (from the reel folder `$REEL`)

1. `bash capture/capture-film-takes.command` — records the four takes and their dry runs, drops stale frames
   (`tools/clean_take.py`), checks every cleaned log against its dry run and every take for frozen frames
   (`tools/check_take_frames.py`). It must print `Done`.
2. `python3 tools/make_reel.py` → `beat_sheet.json`.
3. `python3 $ART/runtime/scripts/generate_audio_kokoro.py $REEL` (Kokoro `am_onyx`), then `python3 tools/make_reel.py`
   again, so durations and highlight times follow the measured narration.
4. `tools/remotion_workers.sh <scratch> B00 B01 B02 B03 B04 B06 B06B B08 B10 B13 B15 B17 B20 B21 B22`, then
   `python3 tools/merge_remotion_stamps.py <scratch>`.
5. `python3 tools/build_media.py` → `media/<BID>.mp4` for B05, B07, B09, B11, B12, B14, B16, B18, B19.
6. `python3 tools/make_coverage.py`, then `$ART/art godot-waikthrough --check $REEL` — must PASS.
7. `python3 tools/level_audio.py`, then `$ART/art final $REEL --height 2160 --fps 30 --out $REEL/exports/landscape`.
8. `python3 tools/make_shotlist.py`, `python3 tools/make_script.py`; QC with `tools/qc_beats.py` and
   `tools/master_qc.py`, then read the sampled frames and log what was seen in `_qc/REPORT.md`.

## Rules this build kept

- Gameplay plays at its own speed. Where the narration needs more time, a real frame is held and labelled "Held" or
  "Still"; where a beat skips part of a take, the cut is labelled. Each beat is exactly its narration in whole frames,
  so `art final` does not retime it.
- Fixtures are disclosed in the frame and in every gameplay beat's caption.
- Code panels: verbatim excerpts at cdcdffb, labelled "Godot editor reconstruction", path and lines on screen. Each
  code beat is followed by the behaviour it produces.
- Recorded tool output is shown as written.
- Outro: the locked `ClaudeTitleOutro`, the exact title, @NikBearBrown, the slug-seeded stock jingle, no narration.
