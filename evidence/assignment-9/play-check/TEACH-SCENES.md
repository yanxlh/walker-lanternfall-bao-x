# Play check of the teaching scenes (HUMAN CHECK, Bao)

The procedure is Bao's (2 December 2026): enter the four scenes in turn, and record the actual result, whether it matches,
and any problem found. Open `teach/solution/project.godot` (and, for the starter's behaviour, `teach/starter/`) in the
Godot 4.7 editor, press F5, then 1–4 for a scene and Esc for the menu. Nothing below is filled in until Bao has looked.

| Scene | What to check | Expected | Actual | Matches? | Problems |
|---|---|---|---|---|---|
| deploy (1) | the three deploy conditions: T with the Engineer up (K toggles), during the cooldown, with a turret on the field (X removes it) | a turret appears only when the Engineer is up, the cooldown reads 0 and no turret is on the field | | | |
| target (2) | the nearest target, and on equal distance the one spawned first (E places two enemies 4 tiles away; E again swaps the order; R restores) | holds "near"; with E, holds the one labelled "spawned first" both times | | | |
| damage (3) | A and B switch the cards; "last shot" shows the damage | 2, 2.4, 2.6 and 3 | | | |
| release (4) | left and right move the enemy 0.1 tile; cross the boundaries | it keeps the target up to and at 8.0 tiles and lets go beyond 8 on the next step; it does not start tracking again until the enemy is within 6 tiles | | | |

Date, revision and Bao's words go here once the check has been done.
