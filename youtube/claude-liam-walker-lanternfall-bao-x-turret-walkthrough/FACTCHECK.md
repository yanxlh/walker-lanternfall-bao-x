# FACTCHECK — every claim and where it comes from

Source revision: **cdcdffb**. Code was read with `git show cdcdffb:<path>`; take facts come from the cleaned take logs
(`capture/clean/take-*-log.jsonl`, frame n = row n); recorded output from `recordings/`. "Brief" = `CHANGE-BRIEF.md`,
"Report" = `teach/REPORT.md`, "Tuning" = `godot/features/tuning.gd`.

## Explain

| Beat | Claim | Source |
|---|---|---|
| B00 | Bao chose a state machine for a turret, a character the player does not control; a starter, a solution and four checks | Brief (BAO sections); Report §1; `teach/starter`, `teach/solution` |
| B00 | the ask on screen is rebuilt from the brief, as an illustration | PROMPTS.md (a reconstruction, not a session transcript) |
| B01 | four states, two ranges, a cooldown | `turret_brain.gd` L8–9; Tuning L84–89 |
| B02 | definition of a state machine; the four states; once per physics step, 60 a second; never moves; reads game data, not keys | `teach/TUTORIAL.md` (Bao's prose, `31a04da`); `turret_brain.gd` L1–4; `session.gd` `_step_turrets()` |
| B02B | Pac-Man's ghosts switch between chase, scatter and frightened | Jamey Pittman, *The Pac-Man Dossier* (https://pacman.holenet.info), read 8 December 2026: "three mutually-exclusive modes of behavior", chase and scatter alternating "at predetermined intervals", frightened after an energizer |
| B02B | F.E.A.R.'s soldiers use a state machine of only three states, plus a planner | GDC Vault abstract of Jeff Orkin, "Three States and a Plan: The AI of F.E.A.R.", GDC 2006 (https://gdcvault.com/play/1013394), read 8 December 2026: the finite state machine "has only three states", and A* plans actions as well as paths |
| B02B | why games use state machines | labelled on screen and in the narration as our own reading, not a source |
| B03 | 1 tile = 24 px; acquire within 6 (boundary included); release beyond 8; 4°/tick; fire within 6°; 45-tick cooldown; damage 2, +20% and +30% added | Tuning L83–92; `turret_brain.gd` L22–45 |
| B04 | the learner and five objectives, in Bao's words; four have a check, the explanation needs a person | Report §1 table; Brief |

## Show

| Beat | Claim | Source |
|---|---|---|
| B05 | real game at cdcdffb, played by a script, fixtures at the bottom | CAPTURE.md; the take's own label (its end runs off the frame; the caption carries the whole list) |
| B05 | F5 shows the rings; T at the courier's feet | turrets log: F5 frame 20, T frame 25, turret 1 at the courier's position |
| B05 | second turret once the five-second deploy cooldown is over; a third | Tuning L98 (300 ticks); T at frames 280 and 440; HUD "T in …s" counts down |
| B05 | a moth crosses a yellow ring: Track, a shot, Cooldown, inside a second; again, the same turret | turret 2: Track 447 (5.95 tiles), shot 454, Idle 476; Track 575, Fire 577, Idle 600 |
| B06 | decide(), once per tick: drop a dead or released target; select if none; Fire → Cooldown on the next tick; Cooldown counts down first, still turning | `turret_brain.gd` L57–68 (L55 is the signature, in the notes); `session.gd` L355 |
| B06B | with no target, Idle; Track turns, fires within 6°, which starts the 45-tick cooldown; returns the damage; the session deals it | `turret_brain.gd` L69–81; Tuning L87, L89; `session.gd` L360 `damage(target, amount)` |
| B07 | three turrets, each its own tick | `session.gd` `_step_turrets()`: one brain per turret |
| B07 | the left turret keeps its target through Cooldown and fires again | turret 1 (bottom left on screen): Track 1001, Cooldown with target #4 at 1013, Fire again at 1035; fires again at 1103 and 1145 |
| B07 | a wraith with almost ten thousand HP | fixture, 9999 HP, frame 1190 |
| B07 | it walks right through the third turret, two HP a hit | turret 3 HP 6 → 4 (frame 1226, wraith 0.92 tiles away) → 2 (1250, wraith ~0.2 tiles away). The log does not record which enemy landed each hit; the wraith was on the turret both times |
| B07 | the card text now wraps, a fix from Bao's play check | level-up frame 1274–1318; `evidence/assignment-9/play-check/GAME.md`; `0eb739c` |
| B08 | nearest living enemy within 6, boundary included; on a tie the first spawned stays; release only beyond 8 | `turret_brain.gd` L27–38 (the tie rule is the `d < best_d` on L31; the comment on L22–23 says the same) |
| B09 | the courier stops, the wraith follows out of turret 3's range | courier stops frame 1332, about 11 tiles from turret 3 |
| B09 | 6.03 tiles, still held; 7.99, one last shot; 8.03, released; a moth taken on the same tick | turret 3 target = wraith at 6.03 (1426); Fire at 7.99 (1470); target = moth at 1.86 tiles, wraith 8.03 (1471) |
| B09 | neither other turret took the wraith; 6.01 at the closest | turrets 1 and 2 never target the wraith; closest 6.01 (turret 1, frame 1459; turret 2, frame 1245) |
| B09 | later, far from every turret, the moths wear the courier down; the wraith long gone | wraith removed at 1502 (fixture); 10 courier hits after that, 25–28 tiles from turret 1; lost at 2112 |
| B09 | R starts a new run, no turrets, deploying locked | R at 2172; the HUD has no Turrets line; no turret rows |
| B10 | can_deploy(): alive, unlocked, cooldown over, fewer than the cap; step() counts down, answers a press since the last tick; a refused press is dropped | `turret_deployer.gd` L14–25 |
| B11 | the Engineer picked with the right arrow | engineer log: Right at frame 30; the menu shows "< Engineer >", the sprite and "Beam · Deploys turrets from the start (T) · 14 HP" |
| B11 | Enter and T at once: 14 HP, a turret on the first tick, no card | Enter and T at frame 75; turret row from tick 1; HP 14/14 |
| B11 | six HP, two per hit, 48 ticks apart, gone | Tuning L93, L95; HP 4 at 450, 2 at 474, gone at 498 |
| B11 | the cap of one is free again; T deploys a new turret | `CAP_START` 1; T at 820, new turret row |
| B12 | 33 game runs pass, the 23 earlier at their baseline counts | `evidence/assignment-9/menu-fix/RUN.txt` (at `0400459`; `git diff 0400459 cdcdffb -- godot` is empty); TEST-REPORT.md |
| B12 | 38 of 39 mutations caught; the survivor is equivalent in Godot 4.7 | `evidence/assignment-9/mutations/mutations.json` (`freed-target-read`); `teach/DEBUGGING.md` |
| B12 | about 68 µs per turret per tick, budget 100 µs | `evidence/assignment-9/cost-run2/SUMMARY.txt` (68.3 µs idle, pooled); run 1 69.3 µs (Report §2) |
| B12 | card text cut off and a white square on the menu, found by Bao, both fixed | GAME.md; `teach/DEBUGGING.md`; `menu-white-square/before|after` |

## Try

| Beat | Claim | Source |
|---|---|---|
| B13 | the starter is the solution with four functions emptied (false, null, 0, false); each check fails on an assertion | `teach/starter` vs `teach/solution` at cdcdffb; Report §2 |
| B14 | in the starter's release scene the enemy is moved a tenth of a tile per key; at 8.1 the turret still holds it | starter-release log: tenths 81 at frame 210, `held` true and firing at frames 225 and 270 |
| B14 | the check: four passes, one fail, Bao's hint | `recordings/try-starter-check-release-before.txt` (exit 1) |
| B15 | the fix is one line: greater than the release range, not greater or equal | `recordings/try-fix.diff`; `teach/solution` `turret_brain.gd` L36–38 |
| B16 | five of five after the fix | `recordings/try-starter-check-release-after.txt` (exit 0) |
| B16 | 8.0 held; 8.1 released, idle once the cooldown ends; 7.0 and 6.1 idle; 6.0 locked on | solution-release log: tenths 80 held (175), 81 not held (210), Idle 225; 70 and 61 idle; 60 held, Fire (410) |
| B17 | the challenge, from Bao's tutorial | `teach/TUTORIAL.md` section 11, verbatim on screen |

The fix shown in B14–B16 was made on a scratch copy of `teach/starter` to record the passing run. The repository's
starter keeps its stub.

## Close

| Beat | Claim | Source |
|---|---|---|
| B18 | the rules hold through the real loop at three frame rates; each exercise check fails on the starter for the right reason | TEST-REPORT.md (A9); Report §2 |
| B18 | one tryout, 8 December: someone who had not taken the course or used Godot did X1, X2, X3 and X5; every check passed in the end; no stuck point; X4 not completed | as reported by Bao, recorded in Report §3, TEST-REPORT and FRICTIONAL |
| B18 | in response, first-run guidance and the X4 note | Bao's sentence, verbatim; TUTORIAL.md sections 2, 6 and 9 |
| B18 | beyond that tryout, teaching claims are predictions; the tryout neither confirmed nor ruled out a predicted mistake | Report §3 ("not known" in the table) |
| B18 | Bao's four predicted mistakes are caught when written by hand | Report §2–3 (the ten wrong answers were made up, not observed) |
| B19 | who did what; Bao organized and ran the tryout and made the final decisions | Brief (BAO sections), Report ("Who wrote what"), FRICTIONAL.md; the B19 wording is Bao's |
| B19 | the Engineer and turret sprites: FLUX.1-schnell, run locally, Apache-2.0 | `godot/assets/art/ATTRIBUTION.md` |
| B20 | "Tried once": one person outside the target learner, four exercise checks passed, no stuck point | Report §3 |
| B20 | verdict lines | the beats above; "not confirmed by eye" is Bao's play-check note that the hit flash and the dash's brief effects "were not reliably captured" (FRICTIONAL.md, GAME.md) |
| B21 | the Your Turn prompt; check_target has five cases | `teach/solution/tests/check_target.gd`; Report §1. The prompt was not run for this film; it has no answer key |

## Corrections made before the final render

- After the tryout of 8 December, B18, B19 and B20 were rewritten to say what it showed, and B02B (two real examples
  with sources) was added to Explain, which had none.

- The evidence builder seeked each take at frame / 30 s written with four decimals, which for every frame number
  f with f mod 3 = 2 lands just after the frame, so those segments started one frame late (found by comparing the
  export with the takes). It now seeks a quarter frame early; B07, B09, B11, B14 and B16 were rebuilt.

- The code panel shows 13 rows and does not scroll, so B06 (lines 55–81), B08 (22–38) and B10 (13–27) hid the
  lines their narration highlights last. B06 is now two beats, B06 (57–68) and B06B (69–81); B08 shows 27–38 and
  B10 14–25. Every excerpt is still verbatim and contiguous.

- B05: "the middle turret" → "the same turret" (both engagements are turret 2).
- B07: "The third turret fires at once" removed so that the HP drops are described as they happen.
- B09: the first turrets route put every turret off screen at the release, and the wraith fixture dealt the last hits
  of the defeat; re-recorded on a new route (CAPTURE.md). The earlier "a real defeat, no fixture forcing it" would
  have been false for that take.
- B20: "Not shown well" → "Not confirmed by eye in Bao's play check", which is what the record says.
- Two of the first four takes (turrets, solution-release) froze while their logs stayed right; found by hashing the
  frames; all four re-recorded (CAPTURE.md).
