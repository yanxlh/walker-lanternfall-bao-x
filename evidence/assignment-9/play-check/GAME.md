# Play check in the game, and the starter in the editor (HUMAN CHECK, Bao)

Bao's own checks, 4 December 2026, on `4db9603` (the game code unchanged since `a103e85`). Bao's words, in English.
Asked who did them, Bao answered: "I looked myself."

## The starter (`teach/starter`)

- The Godot 4.7.2 editor can open the project.
- Run on its own, 1–4 enter the four scenes, and Esc returns.
- K switches the Engineer between light and dark; E creates the equal-distance targets; A and B switch the cards' display.
- No deploy, no lock, damage 0: as expected for the empty functions.
- No script errors in the run log. Starting with F5 in the editor, moving with the arrow keys and the remaining keys
  are not yet fully confirmed; the tool had intermittent input failures.

## Lamp-Head with turrets (`scripts/play-turrets.command`)

- T deploys a turret at the character's feet; after the character moves, the turret stays where it was.
- F5 shows the distance rings, the line to the target and the state; Idle and Cooldown were seen, and the turret's
  facing changes with the target.
- With many enemies, the state text and the lines are still readable.
- Movement, pause / resume, choosing a level-up card, and R to restart after dying all worked when tried.
- The dash's effect, and the turret's hit flash and small HP bar, are not yet reliably confirmed.
- Found: long level-up card descriptions are cut off; Turret Mount's, for example, stops at "up to".

## The Engineer (the game's menu: right, then Enter)

- Right on the menu selects the Engineer; in the game it shows 14/14 HP.
- T deploys without first choosing a level-up card; the turret was seen in Track and Cooldown, and its HP going from 6
  to 5.
- The character moves normally, and the orange-yellow art is visible in the game; at the small size the details are
  hard to make out.
- The menu preview once showed a white square, but the character art in the game and on the level-up screen is
  normal. Whether it happens again still needs checking.
- Movement and the HP display are confirmed; that is not yet enough to judge the overall speed and how it feels to
  survive.

## Second look (Bao, 4 December 2026, after the card wrap `0eb739c`)

| Item | What Bao saw |
|---|---|
| Card wrap | The long descriptions of Hotter Flame, Beam: Long Wick and Lamp-Moths split cleanly into two lines, with nothing cut off, overlapping or running out of the card. |
| The dash | With the launcher that unlocks the dash, Space gives a clearly fast displacement; the short motion and the trail could not be caught reliably, so whether its look is clear enough cannot be confirmed yet. |
| Turret HP bar | HP went from 6 to 5; with the debug view off, the small orange bar at the bottom is still visible, but in a crowded fight it is small and easily hidden by enemies and effects. |
| Turret hit flash | A hit happened, but the light–dark alternation was not reliably caught; it cannot be written down as "the flash is clear". |
| The Engineer's menu preview | The white square came back, and was still there after switching couriers back and forth; the Engineer's art in the game and on the level-up screen is normal. |

The white square was then reproduced from the terminal and fixed; see TEST-REPORT ("Inspect and revise, the menu
preview") and `evidence/assignment-9/menu-white-square/`.

## After the fixes (Bao, 4 December 2026, in FRICTIONAL)

"After the fixes, the descriptions I checked wrapped inside their cards, and the Engineer preview displayed its
sprite." The dash's brief effects and the turret's hit flash stay unconfirmed: "I am leaving those visual checks
incomplete."
