#!/bin/bash
# Assignment 9 playtest. Double-click, or run with a number of Turret Mount cards (0-2): scripts/play-turrets.command 2
# Each run starts with the Turret Kit taken (godot/tests/play_turrets.gd). Enter starts, T deploys, F5 debug view, R restarts.
cd "$(dirname "$0")/.."
G=/Applications/Godot.app/Contents/MacOS/Godot
[ -d godot/.godot/imported ] || "$G" --headless --path godot --import --quit
exec "$G" --path godot --script res://tests/play_turrets.gd -- --mounts "${1:-0}"
