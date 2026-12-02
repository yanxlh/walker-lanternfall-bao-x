# Credits: `pc_sheet.png` (the courier sheet used by both Assignment 7 clips)

| Item | Value |
|---|---|
| File | `godot/assets/art/pc_sheet.png`, 320 × 32 px, SHA-256 `7e13d91efeba2d60a43a6212b51aa5a7ad12054fa1073bec4803ad61d89913c9`, unchanged since `5d1cc9b` (29 September 2026) |
| Import settings | `godot/assets/art/pc_sheet.png.import` (Godot-generated) |
| Source | Generated for this project in Assignment 2 (asset ART-PC-01), not a found or course sheet |
| Model | [black-forest-labs/FLUX.1-schnell](https://huggingface.co/black-forest-labs/FLUX.1-schnell), revision `741f7c3`, run locally with mflux (`SOURCES.md`) |
| Licence | Apache-2.0, checked on the model page on 13 November 2026. It allows a public repository and a published film; no credit line is required, and this file credits the model anyway |
| Prompts and settings | every run in `gen/log/ART-PC-01/`; the chosen frames, palette and processing in `gen/mappings/ART-PC-01.json`, applied by `gen/art_process.py`; the review in `ASSET-LOG.md` (section ART-PC-01) |
| Editable source | the generation log and mapping above. The raw model outputs (`gen/raw/`) are not committed; `gen/reproduce.py` regenerates any logged run |
| Slicing used in Assignment 7 | 32 × 32 px cells, 10 columns × 1 row, no padding; frame order 0 turn_front, 1 idle, 2 walk_contact, 3 walk_passing, 4 cast, 5 hurt, 6 levelup, 7 sunflare, 8 defeat, 9 victory |
| Derivative use | none: the dash rig draws region rectangles of cell 2 at run time; no edited copy of the sheet exists |
| Named artists, brands, characters | none in the prompts (Assignment 2 rule; `gen/log/ART-PC-01/`) |

# Credits: `engineer_sheet.png` (the Engineer, Assignment 9)

| Item | Value |
|---|---|
| File | `godot/assets/art/engineer_sheet.png`, 320 × 32 px, SHA-256 `23900f07fc8e39940c1d1e29ed7433280bf74c14f8aeb48b88fda2725497f59b` |
| Import settings | `godot/assets/art/engineer_sheet.png.import` (Godot-generated) |
| Source | Generated for this project in Assignment 9 (asset ART-PC-02); the look is Bao's (CHANGE-BRIEF design decisions, 30 November 2026) |
| Model | [black-forest-labs/FLUX.1-schnell](https://huggingface.co/black-forest-labs/FLUX.1-schnell), the same local 4-bit copy as ART-PC-01, run locally with mflux 0.20.0 |
| Licence | Apache-2.0 (FLUX.1-schnell weights); outputs usable without restriction |
| Prompts and settings | every run in `gen/log/ART-PC-02/` (seeds 11 and 23 for each of the ten poses); Bao chose seed 23 for all ten; the frames, palette (`engineer` in `palettes.json`) and processing in `gen/mappings/ART-PC-02.json`, applied by `gen/art_process.py`; the review in `ASSET-LOG.md` (section ART-PC-02) |
| Slicing | the same as `pc_sheet.png`: 32 × 32 px cells, 10 columns × 1 row, frame order 0 turn_front … 9 victory; the courier's clips play it |
| Named artists, brands, characters | none in the prompts |

# Credits: `turret.png` (the deployable turret, Assignment 9)

| Item | Value |
|---|---|
| File | `godot/assets/art/turret.png`, 24 × 24 px, SHA-256 `df320c2e7ec5a140092873de0fbe0d500b23378b5d7cc2c87c93d504b1b666d4` |
| Import settings | `godot/assets/art/turret.png.import` (Godot-generated) |
| Source | Generated for this project in Assignment 9 (asset ART-TU-01); the look is Bao's (orange and grey, a blue indicator light) |
| Model | as above |
| Licence | Apache-2.0 (FLUX.1-schnell weights); outputs usable without restriction |
| Prompts and settings | every run in `gen/log/ART-TU-01/` (seeds 3, 7 and 9); Bao chose seed 7; the palette (`turret`) and processing in `gen/mappings/ART-TU-01.json`; the review in `ASSET-LOG.md` (section ART-TU-01) |
| Use | seen from above with the barrel to the right; the game turns the whole sprite to the barrel's angle |
| Named artists, brands, characters | none in the prompts |
