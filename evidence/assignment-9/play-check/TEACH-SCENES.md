# Play check of the teaching scenes (HUMAN CHECK, Bao)

The procedure is Bao's (2 December 2026): enter the four scenes in turn, and record the actual result, whether it matches,
and any problem found. Open `teach/solution/project.godot` (and, for the starter's behaviour, `teach/starter/`) in the
Godot 4.7 editor, press F5, then 1–4 for a scene and Esc for the menu. Nothing below is filled in until Bao has looked.

| Scene | What to check | Expected | Actual | Matches? | Problems |
|---|---|---|---|---|---|
| deploy (1) | the three deploy conditions: T with the Engineer up (K toggles), during the cooldown, with a turret on the field (X removes it) | a turret appears only when the Engineer is up, the cooldown reads 0 and no turret is on the field | "I saw the Engineer's alive state, the deploy cooldown and the number of turrets. With all three conditions met, T made a turret appear; with the Engineer down, the cooldown not over or a turret already there, T added no turret. K switches down / up, and X removes the turret." | yes | none |
| target (2) | the nearest target, and on equal distance the one spawned first (E places two enemies 4 tiles away; E again swaps the order; R restores) | holds "near"; with E, holds the one labelled "spawned first" both times | "At first it held 'near'. After E, two enemies at equal distance appeared, and the turret held the one labelled 'spawned first'; after E again swapped the spawn order, it still held the enemy spawned first. R restored the starting layout." | yes | none |
| damage (3) | A and B switch the cards; "last shot" shows the damage | 2, 2.4, 2.6 and 3 | "Switching the cards with A and B and waiting for the next shot, 'last shot' showed 2, 2.4, 2.6 and 3 with no card, A only, B only and both cards." | yes | none |
| release (4) | left and right move the enemy 0.1 tile; cross the boundaries | it keeps the target up to and at 8.0 tiles and lets go beyond 8 on the next step; it does not start tracking again until the enemy is within 6 tiles | "Moving the enemy with left and right, at 8.0 tiles it still held the target, and beyond 8 it released it. When the enemy came back within 6 tiles (6 included), the turret locked on again. With the target going back and forth near the 6-tile edge, a lock it had was not lost again and again." | yes | none |

## Result

**4 December 2026, Bao, `teach/solution` at `a103e85`:** Bao looked at the four scenes and said: "Tried it, no problems."
That covers the four `teach/solution` scenes only. Bao then wrote down what was seen in each scene, quoted in the table
above (4 December). Not covered: the starter in the editor, and play in the game itself (Lamp-Head with turrets, the
Engineer).

## The starter in the editor (Bao, 4 December 2026)

"With Godot 4.7, I opened `teach/starter/project.godot`. After F5 the menu came up, 1–4 opened the matching scenes, and
Esc returned. The keys in every scene responded, with no script errors. The four functions are not written yet, so
nothing can be deployed, no target is chosen, the damage is 0, or the target is not released: the expected unfinished
behaviour."

Bao's further notes on the starter, the same day, are in `GAME.md` ("The starter").
