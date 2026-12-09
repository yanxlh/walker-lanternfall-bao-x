# SCRIPT — Lanternfall: Teaching the Turret

Narrator: Liam (in for Bear), Kokoro `am_onyx`. Source revision shown: `cdcdffb`. Timings are the measured narration, in whole frames; the film has no game sound.

## B00 · ASK · 0:00.0 (18.4 s)

*On screen:* composer card on cream; greeting 'Ahoj, Liam'; the reconstructed Walker prompt types in; send arms; running line names the brief and the turret brain; three result lines: the brain, the teaching projects, checks and revision

Ahoj, this is Liam, in for Bear. Bao Xing's ninth assignment for Lanternfall: teach one game-AI technique. Bao chose a state machine for a turret, a character the player doesn't control, built it into the game, then built a starter, a solution and four checks to teach it. Here's the ask, rebuilt from Bao's change brief as an illustration.

## B01 · BLUF · 0:18.4 (11.9 s)

*On screen:* cream page; 'A turret's AI is smart' types; 'smart' typed in terracotta, deleted, 'a list of rules' typed in its place; 'four states, two ranges' and 'taught, then tried' type in

The short version. A turret's AI isn't smart, it's a short list of rules on a clock: four states, two ranges and a cooldown. Whether those rules can be taught is a different question, and only a learner can answer it.

## B02 · EXPLAIN · 0:30.3 (22.3 s)

*On screen:* teach/TUTORIAL.md · Bao's section 3 excerpt beside 4 cards; card 1 highlights; card 2 highlights; card 3 highlights; card 4 highlights

Bao's tutorial starts here. A state machine divides behaviour into a finite number of states, and decides by rules when to switch between them. The turret has four. Idle: no target. Track: following one and turning towards it. Fire: one shot. Cooldown: waiting before the next. It decides once per physics step, sixty times a second, and never moves. Unlike Assignment seven's player state machine, it reads game data, not the player's keys.

## B02B · EXPLAIN · 0:52.6 (17.9 s)

*On screen:* two cited examples and one labelled reading; Pac-Man card: the Dossier, quoted briefly; F.E.A.R. card: the GDC Vault abstract of Orkin's talk, quoted briefly; why games use it: labelled as our reading, not a source

State machines are old in games. Pac-Man's ghosts switch between chase, scatter and frightened, per Jamey Pittman's Pac-Man Dossier. F.E.A.R.'s soldiers use a state machine of only three states, plus a planner, per Jeff Orkin's GDC 2006 talk. Our own reading of why: few states are easy to test and to show.

## B03 · EXPLAIN · 1:10.5 (28.0 s)

*On screen:* CHANGE-BRIEF.md · the rules excerpt beside 4 cards; card 1 highlights; card 2 highlights; card 3 highlights; card 4 highlights

One tile is twenty-four pixels. A turret starts tracking an enemy within six tiles, boundary included, and lets go only beyond eight. Between six and eight, what it does depends on what it was already doing: an idle turret stays idle, a tracking one keeps its target. That band is hysteresis, and it stops the turret flickering at the edge. It turns four degrees a tick, fires within six, then waits forty-five ticks. A shot deals two, plus twenty and thirty percent with the two cards, added together.

## B04 · EXPLAIN · 1:38.5 (22.4 s)

*On screen:* CHANGE-BRIEF.md · Bao's learner and objectives excerpt beside 4 cards; card 1 highlights; card 2 highlights; card 3 highlights; card 4 highlights

Who it's for, in Bao's words: a student who has finished the course's first seven assignments, knows GDScript and pinned tests, and has met a player state machine, but has never written AI for a character the player doesn't control. Five objectives: the Engineer's deploy condition, target selection and the damage, an explanation of why a finished cooldown isn't enough to deploy, and the hysteresis. Four have a check. The explanation needs a person.

## B05 · SHOW · 2:00.9 (27.9 s)

*On screen:* the take's first frame, held while the take is introduced; F5 (frame 20), T: turret 1 (frame 25); turret 2 (frame 280); turret 3 (frame 440); turret 2: Track (447), shot and Cooldown (454), Idle (476); turret 2: Track (575), Fire (577), Idle (600)

This is the real game at revision c d c d f f b, played by a script; its fixtures are listed at the bottom. F5 turns on the debug view; T drops a turret at the courier's feet. Yellow ring, six tiles: where it starts tracking. Blue, eight: where it gives up. A second turret, once the five-second deploy cooldown is over. Up a little, and a third. At once, a moth crosses a yellow ring: Track, a shot, Cooldown, inside a second. And again, the same turret: Track, fire, Cooldown, Idle.

## B06 · CODE · 2:28.8 (13.9 s)

*On screen:* Godot editor reconstruction opens on godot/features/turrets/turret_brain.gd, lines 57-68; line 57 highlights — dead or freed: dropped; line 59 highlights — should_release_target(); line 62 highlights — select_target(); line 64 highlights — Fire lasts one tick; line 66 highlights — the 45-tick wait; line 68 highlights — _turn() during Cooldown; source-notes panel (not Inspector values) lists related lines

Here's the machine, in decide, once per tick. First, a target that died, or went beyond eight tiles, is dropped. With none, select target looks for one. Fire becomes Cooldown on the next tick, and Cooldown counts down before anything else, still turning the barrel.

## B06B · CODE · 2:42.7 (14.8 s)

*On screen:* Godot editor reconstruction opens on godot/features/turrets/turret_brain.gd, lines 69-81; line 72 highlights — Idle; line 75 highlights — Track, then _turn(): 4° a tick; line 77 highlights — fire within 6°; line 79 highlights — Cooldown: 45 ticks; line 80 highlights — the shot's damage; source-notes panel (not Inspector values) lists related lines

Then, with no target, Idle. With one, Track turns the barrel, and fires once the aim is within six degrees, which starts the forty-five-tick cooldown. It returns a number, the shot's damage. It never touches the game: the session deals it through damage, like every other weapon.

## B07 · SHOW · 2:57.5 (18.4 s)

*On screen:* three turrets, three labels; turret 1 in Cooldown, its line still on the target; turret 1 fires (frame 1145); the wraith placed (frame 1190), turret 3 fires at 2.48 tiles; turret 3: HP 6 to 4 to 2, then frame 1268 held; labelled cut; the level-up screen (frame 1272), its last frame held

Three turrets, each running its own copy of that tick. Watch the left one: in Cooldown it keeps its target and keeps turning, then fires again. Now the second fixture: a wraith with almost ten thousand HP. It walks right through the third turret, two HP a hit. A level-up: the card text now wraps inside the card, a fix from Bao's play check.

## B08 · CODE · 3:16.0 (15.1 s)

*On screen:* Godot editor reconstruction opens on godot/features/turrets/turret_brain.gd, lines 27-38; line 28 highlights — dead enemies skipped; line 31 highlights — <= 6 tiles; line 31 highlights — d < best_d: ties keep the first; line 38 highlights — > 8 tiles; source-notes panel (not Inspector values) lists related lines

Two rules carry the hysteresis. Select target keeps the nearest living enemy within six tiles, boundary included. On a tie the first spawned stays, because only a strictly nearer one replaces it. And should release target lets go only beyond eight. Two numbers, one band.

## B09 · SHOW · 3:31.1 (29.7 s)

*On screen:* real time: the wraith follows the courier out of turret 3's range; labelled stills of three frames from the same take; frame 1426: 6.03 tiles, held; frame 1470: the last shot; frame 1471: released, a moth taken; labelled cut, later in the same take; the run is lost (frame 2112); R: a new run, no turrets (frame 2172)

Back in play, the courier stops and the wraith follows it, out of the third turret's range. Again, frame by frame. Six point oh three tiles: past six, and still held. Seven point nine nine: one last shot. Eight point oh three: released, and on the same tick it takes a moth beside it. Neither other turret took the wraith: six point oh one tiles at the closest, just outside six. Later, far from every turret, the moths wear the courier down: a real defeat, the wraith long gone. R starts a new run, with no turrets and deploying locked again.

## B10 · CODE · 4:00.8 (14.3 s)

*On screen:* Godot editor reconstruction opens on godot/features/turrets/turret_deployer.gd, lines 14-25; line 15 highlights — four conditions, all at once; line 20 highlights — 300 ticks; line 23 highlights — the request is consumed; line 25 highlights — not kept; source-notes panel (not Inspector values) lists related lines

Deploying is its own small rule. Can deploy: alive, unlocked, the deploy cooldown over, and fewer turrets than the cap. Step counts the cooldown down each tick, then answers a T press that came in since the last one. A refused press is dropped, not kept.

## B11 · SHOW · 4:15.1 (17.9 s)

*On screen:* the take's first frame, held; Right on the menu (frame 30): the Engineer; Enter and T (frame 75): a turret on tick 1; labelled cut; the wraith on the turret (frame 450); the turret destroyed (frame 498); labelled cut; T (frame 820): a new turret

The second way in: the Engineer, picked on the post office screen with the right arrow. Enter, and T at once: fourteen HP, and a turret on the first tick, with no card. A fixture holds a wraith still on the turret. Six HP, two per hit, forty-eight ticks apart: gone. The cap of one is free again, so back on the spot, T deploys a new turret.

## B12 · SHOW · 4:33.0 (28.4 s)

*On screen:* RUN.txt: 33 runs; mutations.json: 38 of 39; cost SUMMARY.txt; the two play-check findings, before and after

What the checks say, as recorded. Thirty-three game runs pass, the twenty-three earlier ones with their baseline counts. Thirty-eight of thirty-nine mutations fail a test on an assertion; the one that survives is equivalent in Godot four point seven. Three turrets scanning two hundred twenty enemies cost about sixty-eight microseconds per turret per tick, inside a hundred-microsecond budget. And Bao's eyes found what the checks missed: card text cut off, and a white square on the menu. Both are fixed.

## B13 · TRY · 5:01.4 (15.3 s)

*On screen:* teach/starter · the four functions you write excerpt beside 4 cards; card 1 highlights; card 2 highlights; card 3 highlights; card 4 highlights

Now the teaching. The starter is the solution with four functions emptied. Can deploy returns false, select target null, calculate damage zero, should release target false. Each one runs, and each check fails on an assertion, never a script error. Let's take exercise five.

## B14 · TRY · 5:16.8 (17.4 s)

*On screen:* teach/starter release scene, arrow keys; 8.1 tiles, still held; recorded check_release output: FAIL and Bao's hint

In the starter's release scene, the arrow keys move the enemy a tenth of a tile at a time. Eight point one tiles, and the turret still holds it. The check says so: four passes and one fail, with Bao's hint. The enemy is past the give-up distance, but the turret is still tracking it. Check whether the release test returns the right result.

## B15 · TRY · 5:34.1 (9.6 s)

*On screen:* Godot editor reconstruction opens on teach/solution/features/turrets/turret_brain.gd, lines 36-38; line 38 highlights — the stub's return false, replaced; line 38 highlights — > 8, not >= 8; source-notes panel (not Inspector values) lists related lines

The fix is one line. Release when the distance is greater than the release range, eight tiles. Greater than, not greater or equal: at exactly eight, the turret still holds.

## B16 · TRY · 5:43.7 (15.1 s)

*On screen:* recorded check_release after the fix: 5 of 5; the solution-release take; 8.0: held (frame 180); 8.1: released (frame 210); 7.0: idle (frame 330); 6.1: idle (frame 375); 6.0: locked on (frame 410)

Run it again: five of five. In the solution's scene, the same keys. Eight point zero: held. Eight point one: released, and idle once the cooldown ends. Coming back, seven: still idle. Six point one: idle. Six point zero: it locks on again, because six is where tracking starts.

## B17 · TRY · 5:58.9 (16.2 s)

*On screen:* teach/TUTORIAL.md · Bao's section 11 excerpt beside 4 cards; card 1 highlights; card 2 highlights; card 3 highlights; card 4 highlights

Your challenge, from Bao's tutorial. The X2 check doesn't test the equal-distance rule. Add one case: two valid enemies at the same distance, spawned in order. Run one tick and assert the turret holds the first. Swap the order and verify again. Then break the tie handling, and confirm your new case fails.

## B18 · LIMITS · 6:15.1 (51.3 s)

*On screen:* what the checks prove; what they don't; the tryout of 8 December, as Bao reported it; the tutorial change; Bao's predictions: caught by hand, not shown by the tryout; one next step

What the checks prove, and what they don't. They prove the rules hold through the real loop at three frame rates, and that each exercise check fails on the starter for the right reason. They don't prove anyone can learn from the tutorial. One real tryout so far: on December eighth, someone who had not taken this course or used Godot played the game and did four exercises from the starter; every check passed in the end, with no stuck point reported. X4, the written explanation, was not completed. In response, Bao decided to add first-run guidance and make clear that passing the four code checks does not replace the written explanation. One person, outside the learner the brief names, is not proof, so beyond that, claims about teaching are still predictions. Bao's four predicted mistakes are caught when written by hand; the tryout neither confirmed nor ruled them out. The next step: a tryout with the learner the tutorial was written for, a student past the course's first seven assignments.

## B19 · ROLES · 7:06.4 (26.6 s)

*On screen:* SOURCES.md and the brief: Bao's decisions and words; what Claude Code wrote; godot/assets/art/ATTRIBUTION.md; source revision cdcdffb

Who did what. Bao chose the technique, the learner and every rule and number, wrote the objectives, the exercise plan, the predictions and the tutorial, picked the art, organized and ran the tryout, and made the final decisions. Claude Code wrote the turret, the Engineer, the tests, the teaching projects, the debugging guide and this film. The Engineer and turret sprites are FLUX one schnell, run locally, Apache two point oh. The code you saw is revision c d c d f f b.

## B20 · VERDICT · 7:33.0 (33.8 s)

*On screen:* artifact card 'Verdict', heading with the source revision; working line; checked line; limits and untested lines; human-judgment line

The verdict. Working: a turret state machine with hysteresis, deploying with its own cooldown and cap, the Engineer, and an F5 view of every decision. Checked: rules at three frame rates, thirty-eight of thirty-nine mutations, and four exercise checks that fail on the starter and pass on the solution. Not confirmed by eye in Bao's play check: the turret's hit flash and the dash's trail. Tried once: one person outside the target learner passed four exercise checks with no stuck point; whether it teaches the learner it was written for is still untested. And the judgments, the art, the play checks and the tryout are Bao's own.

## B21 · HANDOFF · 8:06.7 (28.0 s)

*On screen:* composer card; greeting 'Your turn.'; the paste-ready prompt types in; three output lines: prediction first, failing case, pass

Your turn. Paste this: Please use Walker to change one rule in my Lanternfall turret. In select target, prefer the living enemy nearest the courier instead of the one nearest the turret, still within six tiles. Before you touch the brain, add a case to the solution's target check that drives the real loop and fails on today's code, and predict which of the five existing cases changes. Then make it pass. It tests whether the check, not the code, says what the rule is. Write the prediction first. Liam, in for Bear.

## B22 · OUTRO · 8:34.8 (10.4 s)

*On screen:* title 'Lanternfall: Teaching the Turret'; @NikBearBrown; slug-seeded mascot



Total: 8 min 45.1 s.
