#!/usr/bin/env python3
"""Write beat_sheet.json for the Lanternfall turret film (Assignment 9): godot-waikthrough + walker, Explain -> Show ->
Try. Code excerpts and quoted records are read from git at the film's source revision (tools/src.py), never from the
working tree. Run it again after narration is measured: measured durations are kept and every Remotion beat's
durationSeconds and highlight times are re-derived from them.

    python3 tools/make_reel.py
"""
import json, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from src import SHA as FILM_SHA, excerpt, any_text, any_excerpt  # noqa: E402

REEL = Path(__file__).resolve().parents[1]
SHORT = FILM_SHA[:7]
SLUG = "claude-liam-walker-lanternfall-bao-x-turret-walkthrough"
TITLE = "Lanternfall: Teaching the Turret"
PROJECT = "walker-lanternfall-bao-x"
HANDLE = "@NikBearBrown"
TOPIC = "WALKER · GODOT GAME AI"
GREETING = "Ahoj, Liam"


def at(text: str, phrase: str, dur: float, lead: float = 0.25) -> float:
    i = text.find(phrase)
    if i < 0:
        raise SystemExit(f"cue phrase not in narration: {phrase!r}")
    return round(max(0.0, dur * i / max(1, len(text)) - lead), 2)


def line_of(path: str, needle: str) -> int:
    for i, ln in enumerate(any_text(path).splitlines(), 1):
        if needle in ln:
            return i
    raise SystemExit(f"{path}: not found: {needle!r}")


def code_beat(bid, act, path, a, b, title, narration, cues, notes, output, est, font=None, repo_path=None):
    shown = repo_path or f"godot/{path}"
    code = any_excerpt(shown, a, b)
    return {"beat_id": bid, "act": act, "kind": "code",
            "role_note": f"Code beat: {shown} lines {a}-{b} at {SHORT}, read verbatim; the next beat shows the result.",
            "narration_text": narration, "estimated_duration_s": est, "_cues": cues,
            "shot": {"type": "GRAPHIC", "class": "SHOW", "source": "remotion", "motion": "line-highlight",
                     "show": [{"at": "0.0", "event": f"Godot editor reconstruction opens on {shown}, lines {a}-{b}"}] +
                             [{"at": c[0], "event": f"line {c[1]} highlights — {c[2]}"} for c in cues] +
                             [{"at": "notes", "event": "source-notes panel (not Inspector values) lists related lines"}],
                     "remotion": {"pattern": "GodotDevWorkbench", "props": {
                         "mode": "code", "title": title, "project": PROJECT, "path": "res://" + shown.split("/", 1)[1] if shown.startswith("godot/") else shown,
                         "source": f"{shown} · lines {a}–{b} · source revision {SHORT} · Godot editor reconstruction",
                         "code": code, "startLine": a, "codeFontSize": font or 25,
                         "inspectorLabel": "Source notes — not Inspector values",
                         "notes": [{"label": k, "value": v} for k, v in notes], "output": output if isinstance(output, list) else [output],
                         "cues": [], "durationSeconds": est}}}}


OBSERVED = {
    "B05": "In the turrets take (scripted input; fixtures: seed 7270 after Enter, the Turret Kit and two Turret Mount cards applied at the start), F5 turns on the debug view and T places turret 1 at the courier's feet; turret 2 follows after the 300-tick deploy cooldown and turret 3 after another; the 6-tile and 8-tile rings show; a moth comes within 6 tiles and turret 2's label reads Track, a tracer and Cooldown follow within a second, and again 4 s later.",
    "B07": "In the same take, the three turrets decide independently; turret 1 keeps its target through Cooldown and fires again; after a labelled cut, the 9999-HP wraith (fixture) is placed and turret 3 fires at it at 2.48 tiles; the wraith walks through turret 3, whose HP goes from 6 to 4 to 2; a level-up screen shows wrapped card descriptions, its last frame held.",
    "B09": "In the same take, the courier stops about 11 tiles from turret 3 with all three turrets in view; the wraith follows it; turret 3 holds it past 6 tiles (6.03, frame 1426), fires at 7.99 (frame 1470) and releases it at 8.03 (frame 1471), taking a moth at 1.86 tiles on the same tick; turrets 1 and 2 never acquired it (closest 6.01 tiles each); the wraith is removed 60 ticks later (fixture); after a labelled cut, far from the turrets, moths wear the courier down and the run is lost with no fixture involved, and R restarts with no turrets and deploying locked.",
    "B11": "In the engineer take, Right on the menu shows the Engineer's sprite, name and specialty; Enter starts it with 14 HP and T deploys on the first tick; after a labelled cut, a 9999-HP wraith held still on the turret (fixture) wears its 6 HP to 0 and the turret is destroyed; after another cut, back on the spot, T deploys a new turret.",
    "B12": "Recorded results at the film revision: 33 game runs exit 0 with the 23 earlier at baseline counts; 38 of 39 mutations caught on assertions (one equivalent); cost 68.3 / 69.3 us per turret per tick (budget 100); the two play-check findings and their fixes.",
    "B14": "In the starter's release scene (teach/starter, arrow keys only), the enemy reaches 8.1 tiles and the turret still holds it; the recorded check output shows 4 passes, 1 fail and Bao's hint.",
    "B16": "The recorded check output after the one-line fix shows 5 of 5; in the solution's release scene (same keys), the turret holds at 8.0 tiles, releases at 8.1 and goes idle after its cooldown, stays idle at 7.0 and 6.1, and locks on again at 6.0.",
}


def media_beat(bid, act, narration, show, est, role, evidence=False):
    b = {"beat_id": bid, "act": act, "kind": "result" if evidence else "evidence",
         "role_note": role, "narration_text": narration, "estimated_duration_s": est,
         "shot": {"type": "VIDEO", "class": "SHOW", "source": "own", "motion": "real-footage",
                  "show": [{"at": s[0], "event": s[1]} for s in show], "treatment": "none"}}
    if evidence:
        b["shot"]["evidence_media"] = f"media/{bid}.mp4"
        b["observation"] = OBSERVED[bid]
    return b


def board(bid, act, title, section, excerpt_text, source, status, label, cards, cue_phrases, narration, est, role):
    return {"beat_id": bid, "act": act, "role_note": role, "narration_text": narration, "estimated_duration_s": est,
            "_cards": [(p, i) for i, p in enumerate(cue_phrases)],
            "shot": {"type": "GRAPHIC", "class": "SHOW", "source": "remotion", "motion": "card-cues",
                     "show": [{"at": "0.0", "event": f"{section} excerpt beside {len(cards)} cards"}] +
                             [{"at": p, "event": f"card {i + 1} highlights"} for i, p in enumerate(cue_phrases)],
                     "remotion": {"pattern": "GodotDesignBoard", "props": {
                         "title": title, "section": section, "excerpt": excerpt_text, "source": source,
                         "status": status, "visualLabel": label, "layout": "cards",
                         "cards": [{"label": k, "text": v} for k, v in cards], "cues": [], "durationSeconds": est}}}}


BRIEF = "CHANGE-BRIEF.md"
TUT = "teach/TUTORIAL.md"
L_TECH = line_of(BRIEF, "A finite state machine with four states")
L_LEARNER = line_of(BRIEF, "A student who has finished this course's first seven assignments:")
L_STATES = line_of(TUT, "A state machine divides behaviour into a finite number of states")
L_CHALLENGE = line_of(TUT, "Add one case to the repository's existing X2 check:")
L_RELEASE_HINT = line_of("teach/starter/tests/check_release.gd", "The enemy is past the give-up distance")

ASK = ("Please use Walker to convert my game design document about Lanternfall, a lamp-headed courier surviving a "
       "fog-bound night market, into a turret that decides for itself in Godot 4: a state machine with Idle, Track, "
       "Fire and Cooldown, a second courier, the Engineer, who deploys it with T, and an F5 debug view. Then build a "
       "starter and a solution project with four exercise checks that fail on the starter and pass on the solution.")

YOUR_TURN = ("Please use Walker to change one rule in my Lanternfall turret: in select_target(), prefer the living enemy "
             "nearest the courier instead of the one nearest the turret, still within 6 tiles. Before you touch the "
             "brain, add a case to teach/solution/tests/check_target.gd that drives the real loop and fails on today's "
             "code, and predict which of the five existing cases changes. Then make it pass.")

BEATS = [
    {"beat_id": "B00", "act": "ASK",
     "role_note": "COLD OPEN LAW — Claude composer; a reconstructed Walker prompt from Bao's CHANGE-BRIEF.md (an illustration, not a recorded session). Liam introduces himself.",
     "narration_text": ("Ahoj, this is Liam, in for Bear. Bao Xing's ninth assignment for Lanternfall: teach one "
                        "game-AI technique. Bao chose a state machine for a turret, a character the player doesn't "
                        "control, built it into the game, then built a starter, a solution and four checks to teach it. "
                        "Here's the ask, rebuilt from Bao's change brief as an illustration."),
     "estimated_duration_s": 20,
     "shot": {"type": "GRAPHIC", "class": "SHOW", "source": "remotion", "motion": "type-on",
              "show": [{"at": "0.02", "event": f"composer card on cream; greeting '{GREETING}'"},
                       {"at": "0.25", "event": "the reconstructed Walker prompt types in"},
                       {"at": "0.62", "event": "send arms; running line names the brief and the turret brain"},
                       {"at": "0.75", "event": "three result lines: the brain, the teaching projects, checks and revision"}],
              "remotion": {"pattern": "ClaudeComposerAsk", "props": {
                  "greeting": GREETING, "topic": TOPIC, "segment": "Lanternfall",
                  "command": ASK,
                  "runningText": "reading CHANGE-BRIEF.md · CLAUDE.md · godot/features/turrets/turret_brain.gd…",
                  "folderLabel": HANDLE, "modelLabel": "Claude", "effortLabel": "High",
                  "output": ["turret_brain.gd: Idle · Track · Fire · Cooldown; acquire 6 tiles, release beyond 8",
                             "teach/starter + teach/solution: 4 checks fail on the starter, pass on the solution",
                             f"33 game runs · 38 of 39 mutations caught · source revision {SHORT}"]}}}},
    {"beat_id": "B01", "act": "BLUF",
     "role_note": "EXECUTIVE-SUMMARY LAW — hesitant writer. The framing a viewer arrives with ('game AI is smart') is corrected to what the film shows ('a short list of rules').",
     "narration_text": ("The short version. A turret's AI isn't smart, it's a short list of rules on a clock: four "
                        "states, two ranges and a cooldown. Whether those rules can be taught is a different question, "
                        "and only a learner can answer it."),
     "estimated_duration_s": 14, "lead_silence_s": 0.8,
     "shot": {"type": "GRAPHIC", "class": "SHOW", "source": "remotion", "motion": "type-on-correct",
              "show": [{"at": "0.0", "event": "cream page; 'A turret's AI is smart' types"},
                       {"at": "0.3", "event": "'smart' typed in terracotta, deleted, 'a list of rules' typed in its place"},
                       {"at": "0.6", "event": "'four states, two ranges' and 'taught, then tried' type in"}],
              "remotion": {"pattern": "BrutalistHesitantWriter", "props": {
                  "text": "A turret's AI is smart\nfour states, two ranges\ntaught, then tried",
                  "triggerWords": "smart", "replacementWords": "a list of rules", "fontSize": 150, "lineSpacing": 1.9, "charMs": 30,
                  "align": "center", "seed": str(sum(map(ord, SLUG))), "mistakeRate": 2, "hesitateWithin": 0,
                  "hesitateBetween": 1, "ink": "#3D3929", "accent": "#D97757", "bg": "#FAF9F5"}}}},
    board("B02", "EXPLAIN", "A state machine that decides for a turret", "teach/TUTORIAL.md · Bao's section 3",
          any_excerpt(TUT, L_STATES, L_STATES),
          f"{TUT} line {L_STATES}, Bao's words, verbatim, at {SHORT}",
          "Four states, switched by rules, once per physics step", "The turret's four states",
          [("Idle", "no target, waiting to acquire one"),
           ("Track", "following the target and turning towards it"),
           ("Fire", "one shot, for one tick"),
           ("Cooldown", "45 ticks before the next shot")],
          ["Idle", "Track", "Fire", "Cooldown"],
          ("Bao's tutorial starts here. A state machine divides behaviour into a finite number of states, and decides by "
           "rules when to switch between them. The turret has four. Idle: no target. Track: following one and turning "
           "towards it. Fire: one shot. Cooldown: waiting before the next. It decides once per physics step, sixty times "
           "a second, and never moves. Unlike Assignment seven's player state machine, it reads game data, not the "
           "player's keys."),
          32, "The excerpt is the first sentence of Bao's tutorial section 3, verbatim; the card texts restate the same section."),
    media_beat("B02B", "EXPLAIN",
               ("State machines are old in games. Pac-Man's ghosts switch between chase, scatter and frightened, per "
                "Jamey Pittman's Pac-Man Dossier. F.E.A.R.'s soldiers use a state machine of only three states, plus a "
                "planner, per Jeff Orkin's GDC 2006 talk. Our own reading of why: few states are easy to test and to show."),
               [("0.0", "two cited examples and one labelled reading"), ("Pac-Man's ghosts", "Pac-Man card: the Dossier, quoted briefly"),
                ("F.E.A.R.", "F.E.A.R. card: the GDC Vault abstract of Orkin's talk, quoted briefly"),
                ("Our own reading", "why games use it: labelled as our reading, not a source")], 17,
               "Real examples with sources: The Pac-Man Dossier (pacman.holenet.info) and the GDC Vault page of Orkin's GDC 2006 talk, each checked on 8 December 2026."),
    board("B03", "EXPLAIN", "Two ranges, not one", "CHANGE-BRIEF.md · the rules",
          any_excerpt(BRIEF, L_TECH, L_TECH).split(". ")[0] + ".",
          f"{BRIEF} line {L_TECH}, first sentence, at {SHORT}",
          "Rules R1–R5 and R10, in tiles of 24 px and ticks of 1/60 s", "The rules, in numbers",
          [("Acquire", "within 6 tiles, boundary included (R1, R3: nearest, ties to the first spawned)"),
           ("Release", "only beyond 8 tiles (R2): between 6 and 8, the state decides"),
           ("Aim and fire", "4° per tick, fire within 6°, then 45 ticks (R4, R5)"),
           ("Damage and HP", "2 × (1 + 0.2 + 0.3), added: 2, 2.4, 2.6, 3 · 6 HP (R10)")],
          ["starts tracking", "lets go only beyond eight", "four degrees a tick", "A shot deals two"],
          ("One tile is twenty-four pixels. A turret starts tracking an enemy within six tiles, boundary included, and "
           "lets go only beyond eight. Between six and eight, what it does depends on what it was already doing: an "
           "idle turret stays idle, a tracking one keeps its target. That band is hysteresis, and it stops the turret "
           "flickering at the edge. It turns four degrees a tick, fires within six, then waits forty-five ticks. A shot "
           "deals two, plus twenty and thirty percent with the two cards, added together."),
          34, "The excerpt is the first sentence of the brief's technique section; the cards restate rules R1–R5 and R10 of the same brief."),
    board("B04", "EXPLAIN", "Who it is for, and what they will do", "CHANGE-BRIEF.md · Bao's learner and objectives",
          any_excerpt(BRIEF, L_LEARNER, L_LEARNER),
          f"{BRIEF} line {L_LEARNER}, Bao's words, verbatim, at {SHORT}",
          "Five objectives, four with a check, one for a person", "Bao's learner and objectives",
          [("X1 · O1", "the Engineer's deploy condition: alive, cooldown over, no turret on the field"),
           ("X2 · O2 and X3 · O3", "target selection; the damage with the two cards"),
           ("X4 · O4", "explain why a finished cooldown is not enough to deploy (a person reads it)"),
           ("X5 · O5", "the hysteresis: start within 6 tiles, give up only beyond 8")],
          ["the Engineer's deploy condition", "target selection", "an explanation", "the hysteresis"],
          ("Who it's for, in Bao's words: a student who has finished the course's first seven assignments, knows "
           "GDScript and pinned tests, and has met a player state machine, but has never written AI for a character "
           "the player doesn't control. Five objectives: the Engineer's deploy condition, target selection and the "
           "damage, an explanation of why a finished cooldown isn't enough to deploy, and the hysteresis. Four have a "
           "check. The explanation needs a person."),
          30, "The excerpt is the brief's learner line, Bao's; the cards restate Bao's objectives O1–O5 and the exercises they map to."),
    media_beat("B05", "SHOW",
               ("This is the real game at revision c d c d f f b, played by a script; its fixtures are listed at the "
                "bottom. F5 turns on the debug view; T drops a turret at the courier's feet. Yellow ring, six tiles: "
                "where it starts tracking. Blue, eight: where it gives up. A second turret, once the five-second deploy "
                "cooldown is over. Up a little, and a third. At once, a moth crosses a yellow ring: Track, a shot, "
                "Cooldown, inside a second. And again, the same turret: Track, fire, Cooldown, Idle."),
               [("0.0", "the take's first frame, held while the take is introduced"), ("F5 turns", "F5 (frame 20), T: turret 1 (frame 25)"),
                ("A second turret", "turret 2 (frame 280)"), ("and a third", "turret 3 (frame 440)"),
                ("At once", "turret 2: Track (447), shot and Cooldown (454), Idle (476)"),
                ("And again", "turret 2: Track (575), Fire (577), Idle (600)")], 26,
               "The first gameplay beat: the turrets take, with its per-frame log beside it.", evidence=True),
    code_beat("B06", "CODE", "features/turrets/turret_brain.gd", 57, 68, "The machine, in decide(): first the target",
              ("Here's the machine, in decide, once per tick. First, a target that died, or went beyond eight tiles, is "
               "dropped. With none, select target looks for one. Fire becomes Cooldown on the next tick, and Cooldown "
               "counts down before anything else, still turning the barrel."),
              [("a target that died", 57, "dead or freed: dropped"), ("beyond eight tiles", 59, "should_release_target()"),
               ("select target looks", 62, "select_target()"), ("Fire becomes Cooldown", 64, "Fire lasts one tick"),
               ("counts down", 66, "the 45-tick wait"), ("still turning", 68, "_turn() during Cooldown")],
              [("Function", "turret_brain.gd:55, decide(enemies, has_card_a, has_card_b) -> float"),
               ("Called from", "session.gd:355, once per tick, only in PLAYING")],
              "decide() writes only the turret's own state", 18),
    code_beat("B06B", "CODE", "features/turrets/turret_brain.gd", 69, 81, "The machine, in decide(): then the shot",
              ("Then, with no target, Idle. With one, Track turns the barrel, and fires once the aim is within six "
               "degrees, which starts the forty-five-tick cooldown. It returns a number, the shot's damage. It never "
               "touches the game: the session deals it through damage, like every other weapon."),
              [("no target, Idle", 72, "Idle"), ("Track turns", 75, "Track, then _turn(): 4° a tick"),
               ("within six", 77, "fire within 6°"), ("forty-five-tick", 79, "Cooldown: 45 ticks"),
               ("returns a number", 80, "the shot's damage")],
              [("Damage", "session.gd:360, damage(target, amount), like every weapon"),
               ("Numbers", "tuning.gd: TURRET_FIRE_ERROR_DEG = 6.0, TURRET_FIRE_COOLDOWN_TICKS = 45")],
              "decide() returns 0.0 or a shot's damage", 18),
    media_beat("B07", "SHOW",
               ("Three turrets, each running its own copy of that tick. Watch the left one: in Cooldown it keeps its "
                "target and keeps turning, then fires again. Now the second fixture: a wraith with almost ten thousand "
                "HP. It walks right through the third turret, two HP a hit. A level-up: "
                "the card text now wraps inside the card, a fix from Bao's play check."),
               [("0.0", "three turrets, three labels"), ("Watch the left one", "turret 1 in Cooldown, its line still on the target"),
                ("fires again", "turret 1 fires (frame 1145)"), ("a wraith", "the wraith placed (frame 1190), turret 3 fires at 2.48 tiles"),
                ("walks right through", "turret 3: HP 6 to 4 to 2, then frame 1268 held"), ("A level-up", "labelled cut; the level-up screen (frame 1272), its last frame held")], 22,
               "The same take, later: real time, a labelled hold, a labelled cut; with the log readout.", evidence=True),
    code_beat("B08", "CODE", "features/turrets/turret_brain.gd", 27, 38, "Two rules carry the hysteresis",
              ("Two rules carry the hysteresis. Select target keeps the nearest living enemy within six tiles, boundary "
               "included. On a tie the first spawned stays, because only a strictly nearer one replaces it. And should "
               "release target lets go only beyond eight. Two numbers, one band."),
              [("nearest living enemy", 28, "dead enemies skipped"), ("boundary included", 31, "<= 6 tiles"),
               ("strictly nearer", 31, "d < best_d: ties keep the first"), ("only beyond eight", 38, "> 8 tiles")],
              [("Acquire", "tuning.gd: TURRET_ACQUIRE_TILES = 6.0, in tiles of 24 px"), ("Release", "tuning.gd: TURRET_RELEASE_TILES = 8.0")],
              "select_target() runs only when no target is held", 21),
    media_beat("B09", "SHOW",
               ("Back in play, the courier stops and the wraith follows it, out of the third turret's range. Again, "
                "frame by frame. Six point oh three tiles: past six, and still held. Seven point nine nine: one last "
                "shot. Eight point oh three: released, and on the same tick it takes a moth beside it. Neither other "
                "turret took the wraith: six point oh one tiles at the closest, just outside six. Later, far from every "
                "turret, the moths wear the courier down: a real defeat, the wraith long gone. R starts a new run, with "
                "no turrets and deploying locked again."),
               [("0.0", "real time: the wraith follows the courier out of turret 3's range"),
                ("Again", "labelled stills of three frames from the same take"),
                ("Six point oh three", "frame 1426: 6.03 tiles, held"), ("Seven point nine nine", "frame 1470: the last shot"),
                ("Eight point oh three", "frame 1471: released, a moth taken"), ("Later", "labelled cut, later in the same take"),
                ("a real defeat", "the run is lost (frame 2112)"), ("R starts", "R: a new run, no turrets (frame 2172)")], 30,
               "Result for B08. The same take: real time, three labelled stills, then a labelled cut; distances from the log.", evidence=True),
    code_beat("B10", "CODE", "features/turrets/turret_deployer.gd", 14, 25, "Deploying is its own small rule",
              ("Deploying is its own small rule. Can deploy: alive, unlocked, the deploy cooldown over, and fewer turrets "
               "than the cap. Step counts the cooldown down each tick, then answers a T press that came in since the "
               "last one. A refused press is dropped, not kept."),
              [("Can deploy", 15, "four conditions, all at once"), ("counts the cooldown", 20, "300 ticks"),
               ("answers a T press", 23, "the request is consumed"), ("refused press is dropped", 25, "not kept")],
              [("Cap", "progression.gd: turret_cap(), 1 rising to 3"), ("Called", "session.gd:154, _step_deploy(), before the courier moves")],
              "can_deploy() is exercise X1's function", 20),
    media_beat("B11", "SHOW",
               ("The second way in: the Engineer, picked on the post office screen with the right arrow. Enter, and T "
                "at once: fourteen HP, and a turret on the first tick, with no card. A fixture holds a wraith still on "
                "the turret. Six HP, two per hit, forty-eight ticks apart: gone. The cap of one is free again, so back "
                "on the spot, T deploys a new turret."),
               [("0.0", "the take's first frame, held"), ("the Engineer", "Right on the menu (frame 30): the Engineer"),
                ("Enter, and T", "Enter and T (frame 75): a turret on tick 1"), ("A fixture holds", "labelled cut; the wraith on the turret (frame 450)"),
                ("gone", "the turret destroyed (frame 498)"), ("back on the spot", "labelled cut; T (frame 820): a new turret")], 20,
               "The engineer take in three parts with labelled cuts, with its log.", evidence=True),
    media_beat("B12", "SHOW",
               ("What the checks say, as recorded. Thirty-three game runs pass, the twenty-three earlier ones with their "
                "baseline counts. Thirty-eight of thirty-nine mutations fail a test on an assertion; the one that "
                "survives is equivalent in Godot four point seven. Three turrets scanning two hundred twenty enemies cost "
                "about sixty-eight microseconds per turret per tick, inside a hundred-microsecond budget. And Bao's eyes "
                "found what the checks missed: card text cut off, and a white square on the menu. Both are fixed."),
               [("0.0", "RUN.txt: 33 runs"), ("mutations", "mutations.json: 38 of 39"), ("microseconds", "cost SUMMARY.txt"),
                ("Bao's eyes", "the two play-check findings, before and after")], 32,
               "Recorded tool output and committed evidence at the film revision.", evidence=True),
    board("B13", "TRY", "Now the teaching: four stubs", "teach/starter · the four functions you write",
          "func should_release_target(distance: float) -> bool:\n\treturn false",
          f"teach/starter/features/turrets/turret_brain.gd at {SHORT}",
          "Each stub runs; each check fails on an assertion", "The starter",
          [("X1 · can_deploy()", "returns false"), ("X2 · select_target()", "returns null"),
           ("X3 · calculate_damage()", "returns 0.0"), ("X5 · should_release_target()", "returns false")],
          ["Can deploy", "select target null", "calculate damage", "should release target"],
          ("Now the teaching. The starter is the solution with four functions emptied. Can deploy returns false, select "
           "target null, calculate damage zero, should release target false. Each one runs, and each check fails on an "
           "assertion, never a script error. Let's take exercise five."),
          18, "The excerpt is the starter's X5 stub, verbatim; the cards are the four stubs (test_teach_sync.gd checks them)."),
    media_beat("B14", "TRY",
               ("In the starter's release scene, the arrow keys move the enemy a tenth of a tile at a time. Eight point "
                "one tiles, and the turret still holds it. The check says so: four passes and one fail, with Bao's "
                "hint. The enemy is past the give-up distance, but the turret is still tracking it. Check whether the "
                "release test returns the right result."),
               [("0.0", "teach/starter release scene, arrow keys"), ("Eight point one", "8.1 tiles, still held"),
                ("The check says so", "recorded check_release output: FAIL and Bao's hint")], 26,
               "The starter-release take and the recorded check output.", evidence=True),
    code_beat("B15", "TRY", "", 36, 38, "The fix: one line",
              ("The fix is one line. Release when the distance is greater than the release range, eight tiles. Greater "
               "than, not greater or equal: at exactly eight, the turret still holds."),
              [("one line", 38, "the stub's return false, replaced"), ("Greater than", 38, "> 8, not >= 8")],
              [("Constant", "features/tuning.gd: TURRET_RELEASE_TILES = 8.0"), ("Check", "teach/starter/tests/check_release.gd"),
               ("Hint", f"check_release.gd:{L_RELEASE_HINT}, Bao's words")],
              "the learner's edit, recorded as recordings/try-fix.diff", 14,
              repo_path="teach/solution/features/turrets/turret_brain.gd"),
    media_beat("B16", "TRY",
               ("Run it again: five of five. In the solution's scene, the same keys. Eight point zero: held. Eight point "
                "one: released, and idle once the cooldown ends. Coming back, seven: still idle. Six point one: idle. "
                "Six point zero: it locks on again, because six is where tracking starts."),
               [("0.0", "recorded check_release after the fix: 5 of 5"), ("In the solution's scene", "the solution-release take"),
                ("Eight point zero", "8.0: held (frame 180)"), ("Eight point one", "8.1: released (frame 210)"),
                ("seven", "7.0: idle (frame 330)"), ("Six point one", "6.1: idle (frame 375)"), ("Six point zero", "6.0: locked on (frame 410)")], 18,
               "The recorded passing check, then the solution-release take.", evidence=True),
    board("B17", "TRY", "Your challenge, from the repository", "teach/TUTORIAL.md · Bao's section 11",
          any_excerpt(TUT, L_CHALLENGE, L_CHALLENGE + 5),
          f"{TUT} lines {L_CHALLENGE}–{L_CHALLENGE + 5}, Bao's words, verbatim, at {SHORT}",
          "The X2 check does not test the equal-distance rule", "The extension challenge",
          [("1", "two valid enemies at the same distance, spawned in order"), ("2", "run one tick: the turret holds the first"),
           ("3", "swap the spawn order and verify again"), ("4", "break the tie handling: the new case must fail")],
          ["two valid enemies", "Run one tick", "Swap the order", "break the tie handling"],
          ("Your challenge, from Bao's tutorial. The X2 check doesn't test the equal-distance rule. Add one case: two "
           "valid enemies at the same distance, spawned in order. Run one tick and assert the turret holds the first. "
           "Swap the order and verify again. Then break the tie handling, and confirm your new case fails."),
          22, "Bao's tutorial section 11, verbatim excerpt; the cards restate its four steps."),
    media_beat("B18", "LIMITS",
               ("What the checks prove, and what they don't. They prove the rules hold through the real loop at three "
                "frame rates, and that each exercise check fails on the starter for the right reason. They don't prove "
                "anyone can learn from the tutorial. One real tryout so far: on December eighth, someone who had not taken "
                "this course or used Godot played the game and did four exercises from the starter; every check passed in "
                "the end, with no stuck point reported. X4, the written explanation, was not completed. In response, Bao "
                "decided to add first-run guidance and make clear that passing the four code checks does not replace the "
                "written explanation. One person, outside the learner the brief names, is not proof, so beyond that, "
                "claims about teaching are still predictions. Bao's four predicted mistakes are caught when written by "
                "hand; the tryout neither confirmed nor ruled them out. The next step: a tryout with the learner the "
                "tutorial was written for, a student past the course's first seven assignments."),
               [("0.0", "what the checks prove"), ("They don't prove", "what they don't"),
                ("One real tryout", "the tryout of 8 December, as Bao reported it"), ("In response", "the tutorial change"),
                ("four predicted mistakes", "Bao's predictions: caught by hand, not shown by the tryout"),
                ("next step", "one next step")], 52,
               "teach/REPORT.md section 3 (the tryout, as Bao reported it) and TUTORIAL.md."),
    media_beat("B19", "ROLES",
               ("Who did what. Bao chose the technique, the learner and every rule and number, wrote the objectives, the "
                "exercise plan, the predictions and the tutorial, picked the art, organized and ran the tryout, and made "
                "the final decisions. Claude Code "
                "wrote the turret, the Engineer, the tests, the teaching projects, the debugging guide and this film. "
                "The Engineer and turret sprites are FLUX one schnell, run locally, Apache two point oh. The code you "
                "saw is revision c d c d f f b."),
               [("0.0", "SOURCES.md and the brief: Bao's decisions and words"), ("Claude Code", "what Claude Code wrote"),
                ("sprites", "godot/assets/art/ATTRIBUTION.md"), ("revision", f"source revision {SHORT}")], 28,
               "Roles from SOURCES.md, CHANGE-BRIEF.md and FRICTIONAL.md; art credits from ATTRIBUTION.md."),
    {"beat_id": "B20", "act": "VERDICT",
     "role_note": "ClaudeVerdictArtifact — observed working features, defects, untested claims, human judgment; shows the source revision.",
     "narration_text": ("The verdict. Working: a turret state machine with hysteresis, deploying with its own cooldown and "
                        "cap, the Engineer, and an F5 view of every decision. Checked: rules at three frame rates, thirty-"
                        "eight of thirty-nine mutations, and four exercise checks that fail on the starter and pass on the "
                        "solution. Not confirmed by eye in Bao's play check: the turret's hit flash and the dash's trail. Tried once: one "
                        "person outside the target learner passed four exercise checks with no stuck point; whether it teaches "
                        "the learner it was written for is still untested. And the judgments, the art, the play checks and the "
                        "tryout are Bao's own."),
     "estimated_duration_s": 26,
     "shot": {"type": "GRAPHIC", "class": "SHOW", "source": "remotion", "motion": "artifact-reveal",
              "show": [{"at": "0.0", "event": "artifact card 'Verdict', heading with the source revision"},
                       {"at": "0.2", "event": "working line"}, {"at": "0.45", "event": "checked line"},
                       {"at": "0.65", "event": "limits and untested lines"}, {"at": "0.85", "event": "human-judgment line"}],
              "remotion": {"pattern": "ClaudeVerdictArtifact", "props": {
                  "artifactTitle": "Verdict", "artifactHeading": f"Lanternfall turrets · source revision {SHORT}",
                  "brandLabel": HANDLE,
                  "artifactLines": ["Working: 4-state turret, 6/8-tile hysteresis, deploying with cooldown and cap, the Engineer, F5 view.",
                                    "Checked: rules at 30/60/144 fps, 38/39 mutations, 4 exercise checks (starter fail, solution pass).",
                                    "Not confirmed by eye (Bao's play check): turret hit flash, dash trail. Tried once: 1 person outside the target learner, 4 exercise checks passed, no stuck point; the intended learner is untested.",
                                    "Human judgment: Bao's rules, objectives, tutorial, art picks, play checks and the tryout."]}}}},
    {"beat_id": "B21", "act": "HANDOFF",
     "role_note": "HANDOFF LAW — Your Turn: one bounded rule change with a failing check first and a prediction. Liam reads the prompt, discusses it and signs off.",
     "narration_text": ("Your turn. Paste this: Please use Walker to change one rule in my Lanternfall turret. In select "
                        "target, prefer the living enemy nearest the courier instead of the one nearest the turret, still "
                        "within six tiles. Before you touch the brain, add a case to the solution's target check that drives "
                        "the real loop and fails on today's code, and predict which of the five existing cases changes. "
                        "Then make it pass. It tests whether the check, not the code, says what the rule is. Write the "
                        "prediction first. Liam, in for Bear."),
     "estimated_duration_s": 32,
     "shot": {"type": "GRAPHIC", "class": "SHOW", "source": "remotion", "motion": "type-on",
              "show": [{"at": "0.02", "event": "composer card; greeting 'Your turn.'"},
                       {"at": "0.1", "event": "the paste-ready prompt types in"},
                       {"at": "0.7", "event": "three output lines: prediction first, failing case, pass"}],
              "remotion": {"pattern": "ClaudeComposerAsk", "props": {
                  "greeting": "Your turn.", "topic": TOPIC, "segment": "Lanternfall",
                  "command": YOUR_TURN,
                  "runningText": "paste this into Claude…",
                  "folderLabel": HANDLE, "modelLabel": "Claude", "effortLabel": "High",
                  "output": ["Prediction written before any code.", "New check_target case fails on today's code.",
                             "select_target() changed; all cases pass."], "animateTyping": True}}}},
    {"beat_id": "B22", "act": "OUTRO",
     "role_note": "OUTRO LAW — ClaudeTitleOutro: exact title, @NikBearBrown, slug-seeded mascot, stock jingle only, no narration.",
     "narration_text": "", "estimated_duration_s": 10.36, "actual_duration_s": 10.36,
     "audio_file": "mp3/beat-B22.wav",
     "audio_note": "stock @NikBearBrown jingle logos/bear-brown/bear-brown-6.mp3, picked by the slug seed (char-sum mod 6 pool files = 5), never cut: padded with 1.0 s of silence (9.36 s + 1.0 s); no narration (Liam signs off in B21)",
     "shot": {"type": "GRAPHIC", "class": "SHOW", "source": "remotion", "motion": "mascot-title",
              "show": [{"at": "0.0", "event": f"title '{TITLE}'"}, {"at": "0.25", "event": "@NikBearBrown"},
                       {"at": "0.45", "event": "slug-seeded mascot"}],
              "remotion": {"pattern": "ClaudeTitleOutro", "props": {"title": TITLE, "slug": SLUG, "durationSeconds": 10.36}}}},
]


def main() -> None:
    path = REEL / "beat_sheet.json"
    old = {b["beat_id"]: b for b in json.loads(path.read_text())["beats"]} if path.exists() else {}
    beats = []
    for b in BEATS:
        b = json.loads(json.dumps(b))
        prev = old.get(b["beat_id"], {})
        for k in ("actual_duration_s", "audio_file", "render_duration_s", "audio_levelled", "audio_note"):
            if k in prev and k not in b and prev.get("narration_text") == b.get("narration_text"):
                b[k] = prev[k]
        if prev.get("shot", {}).get("remotion", {}).get("rendered") and "remotion" in b["shot"]:
            b["shot"]["remotion"]["rendered"] = prev["shot"]["remotion"]["rendered"]
        dur = b.get("actual_duration_s") or b.get("estimated_duration_s")
        cues = b.pop("_cues", None)
        cards = b.pop("_cards", None)
        rem = b["shot"].get("remotion")
        if rem and "durationSeconds" in rem["props"]:
            rem["props"]["durationSeconds"] = round(float(dur), 2)
        if cues:
            rem["props"]["cues"] = [{"at": at(b["narration_text"], p, dur), "line": ln, "label": lab} for p, ln, lab in cues]
        if cards:
            rem["props"]["cues"] = [{"at": at(b["narration_text"], p, dur), "card": i} for p, i in cards]
        b.setdefault("voice", "am_onyx")
        b.setdefault("engine", "kokoro")
        beats.append(b)
    sheet = {"metadata": {
        "title": TITLE, "slug": SLUG, "topic": TOPIC, "kind": "godot-waikthrough", "modifier": "walker",
        "playlist": "CSYE 7270", "brand": "claude-liam", "audience": "CSYE 7270 classmates and instructors",
        "register": "Teardown", "engine": "kokoro", "voice": "am_onyx", "voice_kokoro": "am_onyx",
        "palette": "claude", "style_preset": "claude", "ground": "#FAF9F5", "aspect_ratio": "16:9", "fit": "contain",
        "captions": False, "channel_title": "", "channel": HANDLE, "folderLabel": HANDLE,
        "channel_title_note": "empty on purpose: B00's composer already shows @NikBearBrown (OUTRO-LOCK: one handle per beat)",
        "greeting": GREETING,
        "greeting_note": "hello lexicon: Ahoj (Czech); earlier Lanternfall films used Merhaba (A2), Hej (A3), Ciao (A5), Bonjour (A6), Hola (A7). Liam never takes Wagwan (IN-FOR-BEAR LAW).",
        "persona": "Liam (in for Bear)", "presenter": "Liam (in for Bear)", "in_for_bear": True,
        "segments": {"Explain": ["B00", "B01", "B02", "B02B", "B03", "B04"],
                     "Show": ["B05", "B06", "B06B", "B07", "B08", "B09", "B10", "B11", "B12"],
                     "Try": ["B13", "B14", "B15", "B16", "B17"],
                     "Close": ["B18", "B19", "B20", "B21", "B22"]},
        "game": {"repo": "https://github.com/yanxlh/walker-lanternfall-bao-x", "project_dir": "godot",
                 "source_revision": FILM_SHA, "godot": "4.7.2.stable.official.ed1daf0bf"},
        "note": ("godot-waikthrough + walker film of Bao Xing's CSYE 7270 Assignment 9 (Explain -> Show -> Try). Every "
                 f"code panel is a verbatim excerpt at {FILM_SHA} (read with git show, never the working tree); the "
                 "gameplay and teaching-scene takes are real Movie Maker captures of an isolated copy of that revision, "
                 "recorded from the terminal with the disclosed film drivers (scripted input, fixtures named on screen); "
                 "tool output is recorded. No paid call, no upload."),
        "links": {"repo": "https://github.com/yanxlh/walker-lanternfall-bao-x"},
        "tags": ["Godot 4", "godot-waikthrough", "Walker", "game AI", "finite state machine", "hysteresis",
                 "teaching", "CSYE 7270", "Teardown register", "Kokoro"]},
        "beats": beats}
    path.write_text(json.dumps(sheet, indent=1, ensure_ascii=False) + "\n")
    words = sum(len(b["narration_text"].split()) for b in beats)
    est = sum(float(b.get("actual_duration_s") or b.get("estimated_duration_s") or 0) for b in beats)
    print(f"{path}: {len(beats)} beats, {words} words, ~{est:.0f}s")


if __name__ == "__main__":
    main()
