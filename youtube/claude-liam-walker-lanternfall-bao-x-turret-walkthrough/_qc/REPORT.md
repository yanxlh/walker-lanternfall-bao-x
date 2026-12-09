# Gate V — visual QC report

Frames sampled: 50  ·  BLOCKER: 0  ·  MAJOR: 0

Clean — no BLOCKER/MAJOR defects. ✓

---

# Manual and measured QC of the final export

Export: `exports/landscape/claude-liam-walker-lanternfall-bao-x-turret-walkthrough.mp4`, SHA-256
`2e4db4a08a6b4258e20b903e04572f6590207df79baa8f91806826519862e627`, H.264 3840 × 2160, 30 fps, 15,753 frames
(525.13 s, 8 min 45 s), AAC 48 kHz stereo. Not in git. It replaces the first export (SHA-256 `7b8c0f1e…2cbccf7`,
7:55), which Bao watched on 8 December: this one adds B02B and rewrites B18, B19 and B20 after the tryout.

The section above is written by `art final`'s frame gate and is rewritten on every assembly. This section was added
after the last assembly.

## Bao's viewing of this export (9 December 2026)

> “B02B: the two game examples, their sources and ‘our own reading’ are clearly kept apart. B18–B20: the tryout result, X4 not being completed and the follow-up plan are in; no text is cut off. B21–B22: the challenge and the outro display normally.”

## Bao's viewing of the first export (8 December 2026)

Bao watched the first export (7:55):

> “The overall structure is clear. I could follow the turret's four states and the difference between ‘acquire within 6 tiles, release only beyond 8’. The easiest part to understand was X5: first the starter's mistake, then the failure hint, the changed condition, and finally the passing result beside it. It connects the rule, the code and what happens in the game.
>
> “The part that is easier to lose is the first half, where the numbers come all at once: distances, the turn angle, the cooldown ticks and the damage bonuses are crowded together, and I needed to pause to take them in. When the three turrets appear at the same time, the range rings cross a lot, and I had to use the log on the right to tell which one was being talked about. The limits in the second half are clear: they keep ‘the checks pass’ apart from ‘someone has learned it’, and that should stay.
>
> “My assessment: it suits classmates who have done A7 and know a little GDScript; someone meeting a state machine for the first time may need to pause to read the code. As a walkthrough of the project it is well finished; as a follow-along tutorial, the X5 part is the most effective.”

## Machine checks

| Check | Result |
|---|---|
| `art godot-waikthrough --check` | PASS: 15 implemented features, 15 evidence intervals, 4 captures at 3840 × 2160 |
| Frame gate (`art final`) | 50 frames sampled, 0 BLOCKER, 0 MAJOR |
| Takes: cleaned log = dry run | identical for all four (CAPTURE.md) |
| Takes: frozen frames (`tools/check_take_frames.py`) | none |
| Beat media = slot length | all 25 beats exactly `ceil(narration × 30)` frames; `art final` logged no retime, slow-down or centre cut. The export has one frame fewer than the slots (15,753 against 15,754): `art final` trims to `-t 525.133` s, which drops the outro's last frame; no beat is shifted |
| Beat media vs takes | every video segment and every labelled hold shows the take frame it names (pixel difference smallest at offset 0 for each) |
| Export vs beat media | offset 0 for B02B, B05, B07, B09, B11, B14, B16, B18, B22 |
| Loudness (`tools/master_qc.py`) | narration beats −17.2 to −18.3 LUFS, true peak ≤ −4.1 dBTP; outro jingle −18.5 LUFS, −3.5 dBTP; no silence over 1.2 s inside a narration beat |

## What was looked at

- Each evidence beat at 15, 50 and 85 % (`_qc/beats/`), the code beats at the same points, the master sheet (one frame
  from the middle of every beat) and the frames around the outro.
- Code panels: every highlighted line is on screen (B06, B06B, B08, B10, B15).
- Gameplay: the debug rings, labels and HP bars are readable at 72 % size; the log panel matches the frame shown; held
  frames carry a HELD FRAME tag above the video and a caption naming the frame; cuts are named in the caption.
- Outro: `ClaudeTitleOutro` with the exact title, @NikBearBrown, one mascot, no subline, the stock jingle, no
  narration.

## Narration against action

Phrase times are estimated from character position in the measured narration (no word timestamps), so they carry
roughly ±0.5 s of error. Measured gaps (phrase minus action): within ±0.6 s for 20 of 24 cues. The other four:
- B11 "Enter, and T": about 0.6 s before the key press.
- B05 "and a third": about 1.0 s before turret 3 appears.
- B11 "gone": about 0.8 s after the turret is destroyed.
- B07 "two HP a hit": about 2.2 s after the HP drops. It is said over the labelled held frame 1268, which shows turret 3
  at HP 2.

## Defects found and fixed before this export

- After the tryout: B02B added (Explain had no real game example with a source); B18, B19 and B20 rewritten to say
  what the tryout showed, with Bao's wording for the response and the roles.
- Evidence cards measured their wrapped lines by estimate and left blank lines; they now wrap as the compositor does.

- Two of the first four takes froze while their logs stayed right (macOS occlusion); re-recorded with a window hold
  and a frozen-frame check.
- The first turrets route left every turret off screen at the release and let the wraith fixture land the last hits;
  re-recorded on a new route.
- Code panels hid the last lines of B06, B08 and B10; B06 split into B06 and B06B, B08 and B10 re-cut.
- Five gameplay beats started one frame late (seek rounding); fixed and verified.
- B01 failed the frame gate (36 % fill); typing speed and size raised.
- B05 "the middle turret" and B20 "not shown well" corrected against the records (FACTCHECK.md).

## Known, not fixed

- The in-game fixture label in the turrets take is longer than the frame; its end ("removed 1 s after release") is cut
  off. Every gameplay beat's caption line carries the full list.
- B22 opens on one black frame (the locked outro fades in from opacity 0) and shows faint blocks in the dark
  background for about 0.1 s (the outro render's own encoding). Left as is: the outro is locked.
- Some evidence cards (B18, B19) have uneven line spacing where a line was expected to wrap and did not.
- The teach scenes' event list in the log panel is small (about 15 px at 1080p).
