# PROMPTS

## B00 — the ask (reconstructed, shown in the Claude composer)

> Please use Walker to convert my game design document about Lanternfall, a lamp-headed courier surviving a fog-bound night market, into a turret that decides for itself in Godot 4: a state machine with Idle, Track, Fire and Cooldown, a second courier, the Engineer, who deploys it with T, and an F5 debug view. Then build a starter and a solution project with four exercise checks that fail on the starter and pass on the solution.

This is a **reconstruction** written from Bao's change brief (`CHANGE-BRIEF.md`, the sections marked BAO), as the
walker modifier asks, and the narration says so ("rebuilt from Bao's change brief as an illustration"). It is not a
recording of a session. The work happened over many sessions, step by step, with Bao's decisions and words recorded
in `FRICTIONAL.md`. The output lines under the prompt are results from the repository (B12), not a live build.

## B21 — Your Turn (on screen, read aloud)

> Please use Walker to change one rule in my Lanternfall turret: in select_target(), prefer the living enemy nearest the courier instead of the one nearest the turret, still within 6 tiles. Before you touch the brain, add a case to teach/solution/tests/check_target.gd that drives the real loop and fails on today's code, and predict which of the five existing cases changes. Then make it pass.

One rule changed, a failing check written first, a prediction before any code. `check_target.gd` has five cases at
cdcdffb. The prompt was not run for the film, so there is no answer key.

## The request that produced this film

Bao, 7 December 2026: "Start making the film." The film's scope was set with the request: Assignment 9's film,
Explain → Show → Try, at most 15 minutes, 4K landscape, made with the godot-waikthrough skill and the walker modifier.
Show: the turret state machine in the real game (the Lamp-Head with turrets, the Engineer from the post office menu)
with the F5 debug view on, in more than one scenario, then key lines of `turret_brain.gd`, each followed by the
behaviour it produces. Try: one exercise from `teach/starter`, its check failing with its hint, the fix, the check
passing, and the extension challenge. Close: what the checks prove and don't, that there was no tryout, one next
step, human and AI contributions, and the revision shown.

## Prompts inside the film's evidence

None. The sprites seen in the takes were generated in earlier steps (prompts in `gen/log/`); the film shows no
prompt text from them.
