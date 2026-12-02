extends SceneTree
## Assignment 9 cost measurement for the turrets; not a pass/fail test (CHANGE-BRIEF budget: at most 0.1 ms per turret
## per tick with 3 turrets and 220 enemies). Assignment 6's method: one condition per fresh process, 60 warm-up frames,
## then 300 timed frames, headless at --fixed-fps 60 (one simulation tick per frame), the debug view off.
## Two clocks per frame: frame_us, the wall time between consecutive process frames (headless and unthrottled, so the
## CPU cost of the whole frame); tick_us, the wall time from a node that runs before the session's physics step to one
## that runs after it, which brackets the game's tick (courier, weapons, turrets, enemies, gems).
## Conditions (--cond):
##   empty            an empty scene tree: the engine's own frame;
##   enemies          the main scene, a seeded run, 220 enemies (the cap) held still in a grid, no turret;
##   turrets-idle     the same plus 3 turrets with every enemy beyond 6 tiles, so each turret scans all 220 every tick
##                    and every enemy is checked against every turret: the most decision work the design allows;
##   turrets-engaged  3 turrets with the 220 enemies spread between 2 and 5 tiles of them, so they hold targets,
##                    turn and fire (shots go through damage(), so hit effects and sounds are included).
## Disclosed fixtures: no spawns, the courier's own weapons off, enemies placed with spawn_enemy(), speed 0 and HP 1e9.
## Usage: Godot --headless --path godot --fixed-fps 60 --script res://tests/cost_turrets.gd -- --cond <c> --out <file> [--rev <sha>]
const MAIN := "res://game/main.tscn"
const GS = preload("res://game/game_state.gd")
const Tuning = preload("res://features/tuning.gd")
const WARMUP := 60
const FRAMES := 300
const SEED := 7270
const TURRETS := [Vector2(-400, -200), Vector2(-400, 0), Vector2(-400, 200)]

var cond := "empty"
var out_path := ""
var rev := "unknown"
var game
var tick_start := 0
var tick_us := -1

class Hook extends Node:
	var on_step: Callable
	func _physics_process(_d: float) -> void:
		on_step.call()

func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	for k in ["--cond", "--out", "--rev"]:
		var at := args.find(k)
		if at >= 0 and at + 1 < args.size():
			match k:
				"--cond": cond = args[at + 1]
				"--out": out_path = args[at + 1]
				"--rev": rev = args[at + 1]
	AudioServer.set_bus_mute(0, true)
	call_deferred("_main")

func _main() -> void:
	if cond != "empty":
		game = load(MAIN).instantiate()
		game.test_no_spawn = true
		game.test_no_weapons = true
		root.add_child(game)
		var before := Hook.new()
		before.on_step = func(): tick_start = Time.get_ticks_usec()
		before.process_physics_priority = -100
		root.add_child(before)
		var after := Hook.new()
		after.on_step = func(): tick_us = Time.get_ticks_usec() - tick_start
		after.process_physics_priority = 100
		root.add_child(after)
		await physics_frame
		game.start_run(SEED)
		_place()
	for i in WARMUP:
		await process_frame
	var frame_us := []
	var ticks := []
	var last := Time.get_ticks_usec()
	var tick0: int = game.tick_count if game else 0
	for i in FRAMES:
		tick_us = -1
		await process_frame
		var now := Time.get_ticks_usec()
		frame_us.append(now - last)
		last = now
		ticks.append(tick_us)
	var result := {
		"cond": cond, "rev": rev, "engine": Engine.get_version_info().string, "warmup": WARMUP, "frames": FRAMES,
		"enemies": game.enemies.size() if game else 0, "turrets": game.turrets.size() if game else 0,
		"ticks_run": (game.tick_count - tick0) if game else 0, "debug_view": game.turret_debug.visible if game else false,
		"run_state": GS.NAMES[game.state.current] if game else "", "frame_us": frame_us, "tick_us": ticks,
		"turret_states": _states(),
	}
	var f := FileAccess.open(out_path, FileAccess.WRITE)
	f.store_string(JSON.stringify(result))
	f.close()
	print("cost_turrets %s: %d frames, %d enemies, %d turrets, %d ticks" % [cond, FRAMES, result["enemies"], result["turrets"], result["ticks_run"]])
	quit(0)

func _place() -> void:
	match cond:
		"enemies", "turrets-idle":
			# A 20 x 11 grid from (300, -150), 30 px apart: at least 700 px from every turret and 300 px from the courier.
			for i in Tuning.MAX_ENEMIES:
				_enemy(Vector2(300 + 30 * (i % 20), -150 + 30 * (i / 20)))
		"turrets-engaged":
			for i in Tuning.MAX_ENEMIES:
				var t: Vector2 = TURRETS[i % 3]
				var r := Tuning.TILE_PX * (2.0 + 3.0 * float(i) / Tuning.MAX_ENEMIES)
				_enemy(t + Vector2.from_angle(TAU * float(i) / 73.0) * r)
	if cond.begins_with("turrets"):
		for at in TURRETS:
			game.place_turret(at)

func _enemy(at: Vector2) -> void:
	var e = game.spawn_enemy("moth" if game.enemies.size() % 2 == 0 else "wraith", at)
	e.speed = 0.0
	e.hp = 1e9

func _states() -> Array:
	if game == null:
		return []
	return game.turrets.map(func(t): return t.brain.state_name())
