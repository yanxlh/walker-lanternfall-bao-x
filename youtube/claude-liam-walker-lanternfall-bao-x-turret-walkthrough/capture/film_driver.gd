extends Node
## Film take driver for the Assignment 9 film. Used only in an isolated copy of the game at the film's source revision
## (`git archive <rev> godot`), never in the repository. It plays Lanternfall through the real input map: every key is
## an event parsed with Input.parse_input_event and flushed before the session's physics step, so the session reads it
## on that tick. Enemies spawn as in a normal run. Disclosed fixtures, also printed on screen: the run's rng set to
## seed 7270 right after Enter (Enter starts an unseeded run); in the "turrets" take, the Turret Kit and two Turret
## Mount cards applied at the start of the run, as scripts/play-turrets.command does, and a wraith with 9999 HP placed
## 60 px from the courier at tick 2350, so one enemy survives the shots and walks out of the turrets' range, removed 60
## ticks after no turret holds it any more, so it plays no part in what happens to the courier afterwards; in the
## "engineer" take, a wraith with 9999 HP held still on the Engineer's turret from tick 750 until the turret is
## destroyed, then removed. A level-up screen is answered with the card key 1. The script is the same in the window and
## in the headless dry run.
##
##   godot --path . res://film_main.tscn --write-movie <out>/take-<name>.avi --fixed-fps 30 -- <name> <out>/take-<name>-log.jsonl
##   godot --headless --path . res://film_main.tscn --fixed-fps 30 -- <name> <out>/take-<name>-dryrun.jsonl
##
## "turrets" (the Lamp-Head): Enter at driver step 30; then, in game ticks (60 per second): F5 at 10; T at 20 (turret 1,
## where the courier stands); right from 390 to 510, T at 530 (turret 2); up from 610 to 710, T at 850 (turret 3); the
## wraith placed at 2350; left from 2370 to 2545, about 11 tiles from turret 3 (the level-up card at tick 2519 is a speed
## card), so all three turrets stay in view while the wraith follows the courier out of turret 3's range; the wraith
## removed 60 ticks after it is released; left again from 30 ticks after that, for 300 ticks, away from the turrets,
## where the courier then stands. If the run is lost, the defeat panel stays up for 120 driver steps, then R restarts
## it (seed 7270 again, a fixture) and the take ends 150 steps later; otherwise it ends at tick 6000.
## "engineer": right on the menu at driver step 60 (the Engineer), Enter and T at step 150; then, in ticks: F5 at 10;
## right from 250 to 370 (6 tiles from the turret); the wraith on the turret at 750, removed once the turret is gone;
## left from 1350 to 1470, back where the turret stood; T at 1490 (a new turret: the place is free); the end at 2250.
## A level-up screen stays up for 90 driver steps (1.5 s at 60 steps a second), then the card key 1 answers it.
## One log row per rendered frame: movie frame N is row N.

const GS = preload("res://game/game_state.gd")
const MAIN := "res://game/main.tscn"
const SEED := 7270
const LABELS := {
	"turrets": "Real engine capture · scripted input · fixtures: seed 7270 after Enter and R; Turret Kit + two Turret Mounts applied at the start; a 9999-HP wraith placed at tick 2350, removed 1 s after release",
	"engineer": "Real engine capture · scripted input · fixtures: seed 7270 after Enter; a 9999-HP wraith held still on the turret from tick 750 until it is destroyed",
}

var take := "turrets"
var game
var step := 0
var frame := -1
var log_file: FileAccess
var events: Array = []
var held := false        # this iteration is held: the window cannot draw (see _hold_for_window)
var held_frame := -1
var ids := {}
var wraith
var started := false
var done := {}
var levelup_hold := 0
var tail := 0
var end_tick := 3570
var lost_hold := 0
var restarted_at := -1
var released_at := -1
const LEVELUP_HOLD_STEPS := 90

class Hook extends Node:
	var on_step: Callable
	func _physics_process(_d: float) -> void:
		on_step.call()

func _ready() -> void:
	# No real keyboard reaches the take: an unfocusable window ignores OS key input; the parsed events still arrive.
	DisplayServer.window_set_flag(DisplayServer.WINDOW_FLAG_NO_FOCUS, true)
	var args := OS.get_cmdline_user_args()
	take = args[0] if args.size() > 0 else "turrets"
	var log_path: String = args[1] if args.size() > 1 else ProjectSettings.globalize_path("res://take-%s-log.jsonl" % take)
	end_tick = 6000 if take == "turrets" else 2250
	log_file = FileAccess.open(log_path, FileAccess.WRITE)
	AudioServer.set_bus_mute(0, true)
	game = load(MAIN).instantiate()
	game.process_mode = Node.PROCESS_MODE_PAUSABLE   # paused while the window cannot draw; the driver is ALWAYS
	add_child(game)
	var layer := CanvasLayer.new()
	layer.layer = 100
	var label := Label.new()
	label.text = LABELS[take]
	label.position = Vector2(8, 344)
	label.add_theme_font_size_override("font_size", 8)
	label.add_theme_color_override("font_color", Color(1, 0.95, 0.8, 0.9))
	layer.add_child(label)
	add_child(layer)
	var hook := Hook.new()
	hook.process_physics_priority = -100
	hook.on_step = _drive
	add_child(hook)
	game.turret_fired.connect(func(t, target, amount): events.append("shot turret=%d target=%d amount=%.1f" % [game.turrets.find(t), _id(target), amount]))
	game.player.damaged.connect(func(hp: int): events.append("courier hit hp=%d" % hp))
	game.state.changed.connect(func(from: int, to: int): events.append("state %s>%s" % [GS.NAMES[from], GS.NAMES[to]]))
	process_priority = 100000
	process_mode = Node.PROCESS_MODE_ALWAYS

func _id(e) -> int:
	if e == null or not is_instance_valid(e):
		return -1
	var k: int = e.get_instance_id()
	if not ids.has(k):
		ids[k] = ids.size()
	return ids[k]

func _action(name: String, pressed: bool) -> void:
	var ev := InputEventAction.new()
	ev.action = name
	ev.pressed = pressed
	ev.strength = 1.0 if pressed else 0.0
	Input.parse_input_event(ev)
	events.append("%s %s" % [name, "down" if pressed else "up"])

func _key(code: Key, name: String) -> void:
	for pressed in [true, false]:
		var ev := InputEventKey.new()
		ev.physical_keycode = code
		ev.keycode = code
		ev.pressed = pressed
		Input.parse_input_event(ev)
	events.append("key " + name)

func _start() -> void:
	_key(KEY_ENTER, "Enter")
	Input.flush_buffered_events()
	started = true
	game.rng.seed = SEED
	events.append("fixture: seed %d" % SEED)
	if take == "turrets":
		for card in ["turret_kit", "turret_mount", "turret_mount"]:
			game.prog.apply(card)
		events.append("fixture: Turret Kit and two Turret Mount cards applied")

## Events after Enter are keyed to game ticks, so the 1.5 s spent on a level-up screen (the game paused, the driver
## still stepping) adds frames without moving anything in the run.
func _at(t: int, key := "") -> bool:
	var k := "%d%s" % [t, key]
	if started and game.tick_count == t and not done.has(k):
		done[k] = true
		return true
	return false

## Movie Maker writes one frame per engine iteration, but macOS does not let a window draw while it is occluded, and the
## writer then repeats the last picture (the first turrets take froze that way from frame 520 on). So the window is
## asked once per iteration, at its first physics step, whether it can draw. While it cannot, the whole tree is paused,
## the driver does not step, and the frame's log row says "stale"; tools/clean_take.py drops those frames, and the
## remaining rows are compared with the dry run. Dry runs draw nothing, so they never hold.
func _hold_for_window() -> bool:
	if DisplayServer.get_name() == "headless":
		return false
	var it := Engine.get_process_frames()
	if it != held_frame:
		held_frame = it
		held = not DisplayServer.window_can_draw()
		get_tree().paused = held
	return held

func _drive() -> void:
	if _hold_for_window():
		return
	if game.state.current == GS.LEVELUP:
		levelup_hold += 1
		if levelup_hold == 1:
			events.append("level-up offer: " + ",".join(game.offered))
		if levelup_hold >= LEVELUP_HOLD_STEPS:
			_key(KEY_1, "1")
			levelup_hold = 0
	if game.state.current == GS.LOST and restarted_at < 0:
		lost_hold += 1
		if lost_hold >= 120:
			_key(KEY_R, "R")
			Input.flush_buffered_events()
			game.rng.seed = SEED
			events.append("fixture: seed %d after R" % SEED)
			restarted_at = step
	if take == "turrets":
		if step == 30:
			_start()
		if _at(10): _key(KEY_F5, "F5")
		if _at(20) or _at(530) or _at(850): _key(KEY_T, "T")
		if _at(390): _action("move_right", true)
		if _at(510): _action("move_right", false)
		if _at(610): _action("move_up", true)
		if _at(710): _action("move_up", false)
		if _at(2350):
			wraith = game.spawn_enemy("wraith", game.player.position + Vector2(60, 0))
			wraith.hp = 9999.0
			events.append("fixture: wraith (9999 HP) placed, id %d" % _id(wraith))
		if _at(2370): _action("move_left", true)
		if _at(2545): _action("move_left", false)
		if wraith and is_instance_valid(wraith) and released_at < 0 and game.tick_count > 2352 \
				and game.turrets.all(func(t): return t.brain.target != wraith):
			released_at = game.tick_count
			events.append("wraith held by no turret")
		if released_at > 0 and _at(released_at + 60, "remove") and wraith and is_instance_valid(wraith):
			game.enemies.erase(wraith)
			wraith.free()
			wraith = null
			events.append("fixture: wraith removed (released 60 ticks ago)")
		if released_at > 0 and _at(released_at + 90, "leave"): _action("move_left", true)
		if released_at > 0 and _at(released_at + 390, "stop"): _action("move_left", false)
	else:
		if step == 60:
			_key(KEY_RIGHT, "Right")
		if step == 150:
			_start()
			_key(KEY_T, "T")
		if _at(10): _key(KEY_F5, "F5")
		if _at(250): _action("move_right", true)
		if _at(370): _action("move_right", false)
		if _at(750):
			wraith = game.spawn_enemy("wraith", game.turrets[0].position)
			wraith.hp = 9999.0
			wraith.speed = 0.0
			events.append("fixture: wraith (9999 HP, held still) placed on the turret, id %d" % _id(wraith))
		if _at(1350): _action("move_left", true)
		if _at(1470): _action("move_left", false)
		if _at(1490): _key(KEY_T, "T")
		if wraith and is_instance_valid(wraith) and game.turrets.is_empty():
			game.enemies.erase(wraith)
			wraith.free()
			wraith = null
			events.append("fixture: wraith removed (the turret is gone)")
	Input.flush_buffered_events()
	step += 1
	if (started and game.tick_count >= end_tick and restarted_at < 0) or (restarted_at >= 0 and step - restarted_at >= 120):
		tail += 1
	if tail > 30 and log_file:
		log_file.close()
		log_file = null
		get_tree().quit()

func _process(_d: float) -> void:
	if log_file == null:
		return
	frame += 1
	if held:
		log_file.store_line(JSON.stringify({"frame": frame, "stale": true}))
		log_file.flush()
		return
	var p = game.player
	var ts := []
	for t in game.turrets:
		var b = t.brain
		var d := -1.0
		if b.target != null and is_instance_valid(b.target):
			d = snappedf(b.tile_distance(b.position, b.target.position), 0.01)
		ts.append({"state": b.state_name(), "target": _id(b.target), "tiles": d, "hp": t.hp, "angle": snappedf(rad_to_deg(b.angle), 0.1),
			"x": snappedf(t.position.x, 0.1), "y": snappedf(t.position.y, 0.1)})
	var w := {}
	if wraith and is_instance_valid(wraith):
		w = {"id": _id(wraith), "x": snappedf(wraith.position.x, 0.1), "y": snappedf(wraith.position.y, 0.1), "hp": snappedf(wraith.hp, 0.1)}
	log_file.store_line(JSON.stringify({"frame": frame, "step": step, "tick": game.tick_count, "state": GS.NAMES[game.state.current],
		"courier": p.kind, "x": snappedf(p.position.x, 0.01), "y": snappedf(p.position.y, 0.01), "hp": p.hp, "max_hp": p.max_hp,
		"enemies": game.enemies.size(), "turrets": ts, "wraith": w, "debug_view": game.turret_debug.visible, "deploy_cooldown": game.deployer.cooldown,
		"events": events}))
	log_file.flush()
	events = []
