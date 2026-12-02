#!/usr/bin/env python3
"""Review sheet for the turret candidates (Assignment 9): per candidate, the raw thumbnail, the palette-locked 24 x 24
game sprite (x4) on the game's ground colour, and the same sprite turned to 45, 135 and 270 degrees, as the game turns
the whole sprite to the barrel's angle.

    gen/.venv-art/bin/python gen/turret_review.py ART-TU-01   -> gen/rejected/ART-TU-01-review.png
"""
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from art_process import fit, key_background, lock_palette, rgb

ROOT = Path(__file__).resolve().parents[1]
SIZE = 24


def main() -> None:
    asset = sys.argv[1]
    palette = [rgb(c) for c in json.loads((ROOT / "godot/assets/art/palettes.json").read_text())["turret"]]
    sides = [json.loads(p.read_text()) for p in sorted((ROOT / "gen" / "log" / asset).glob("*.json"))]
    cw, ch = 760, 160
    sheet = Image.new("RGB", (cw, len(sides) * ch), "#0E1020")
    d = ImageDraw.Draw(sheet)
    small = ImageFont.load_default()
    for r, m in enumerate(sides):
        y0 = r * ch
        raw = Image.open(ROOT / m["raw_outputs"][0]).convert("RGB")
        raw.thumbnail((150, 150))
        sheet.paste(raw, (5, y0 + 5))
        k = 4
        im = key_background(Image.open(ROOT / m["raw_outputs"][0]).convert("RGBA"), 235)
        sprite = lock_palette(fit(im, SIZE * k, SIZE * k, 0.95, "center"), palette, rgb("#14121C"), 14.0, supersample=k)
        for i, deg in enumerate([0, 45, 135, 270]):
            ground = Image.new("RGBA", (SIZE + 8, SIZE + 8), "#1F2540")
            turned = sprite.rotate(-deg, resample=Image.NEAREST, expand=False)
            ground.alpha_composite(turned, (4, 4))
            sheet.paste(ground.convert("RGB").resize((128, 128), Image.NEAREST), (165 + i * 148, y0 + 10))
            d.text((165 + i * 148, y0 + 142), f"{deg} deg", fill="#C7D0E0", font=small)
        verdict = ((m.get("decision") or {}).get("verdict") or "pending").upper()
        d.text((5, y0 + 142), f"s{m['settings']['seed']} {verdict}", fill="#FFF1C9", font=small)
    out = ROOT / "gen" / "rejected" / f"{asset}-review.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out, optimize=True)
    print(out)


if __name__ == "__main__":
    main()
