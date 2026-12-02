extends "res://tests/harness.gd"
## Shared fixture for the turret suites (Assignment 9). The real main scene runs its own physics loop (test_mode off,
## a seeded run). The test coroutine resumes on SceneTree.physics_frame, which is emitted before any node's
## _physics_process, so what it places or presses is what that step's tick sees; a Recorder after the session logs
## every tick. Input goes through Input.parse_input_event. The turret's decide() is never called by a test.
## Disclosed fixtures: no spawns (test_no_spawn); the courier's own weapons off (test_no_weapons), so only turret
## shots deal damage; the courier stands at the origin; turrets placed with session.place_turret() (the T press and
## its conditions are tested with deploying); enemies placed with session.spawn_enemy(), held still (speed 0) unless
## a case lets them walk, with the HP each case needs; positions set between ticks where a case moves an enemy.
const GS = preload("res://game/game_state.gd")
const Tuning = preload("res://features/tuning.gd")
const MAIN := "res://game/main.tscn"
const SEED := 7270
const TILE := 24.0
## The turret stands well away from the courier, so no enemy here touches the courier.
const T0 := Vector2(-500, 0)

var game
var rows: Array = []
var shots: Array = []
var names := {}

class Recorder extends Node:
	var on_step: Callable
	func _physics_process(_d: float) -> void:
		on_step.call()

func setup_game() -> void:
	game = load(MAIN).instantiate()
	game.test_no_spawn = true
	game.test_no_weapons = true
	root.add_child(game)
	var recorder := Recorder.new()
	recorder.on_step = _record
	recorder.process_physics_priority = 100
	root.add_child(recorder)
	game.turret_fired.connect(func(t, target, amount): shots.append({"tick": game.tick_count, "turret": game.turrets.find(t), "target": name_of(target), "amount": amount, "frame": Engine.get_process_frames()}))
	await physics_frame

## A fresh seeded run with one turret at T0. Call at the start of a physics step: the run's first tick follows.
func fresh(with_turret := true):
	game.start_run(SEED)
	rows.clear()
	shots.clear()
	names.clear()
	return game.place_turret(T0) if with_turret else null

func enemy(label: String, offset: Vector2, kind := "wraith", hp := 9999.0, still := true):
	var e = game.spawn_enemy(kind, T0 + offset)
	e.hp = hp
	if still:
		e.speed = 0.0
	names[e.get_instance_id()] = label
	return e

func name_of(e) -> String:
	if e == null or not is_instance_valid(e):
		return ""
	return names.get(e.get_instance_id(), "?")

## Offset from T0 at a distance in tiles and an angle in degrees (0 = right, 90 = down).
func at_tiles(tiles: float, degrees := 0.0) -> Vector2:
	return Vector2.from_angle(deg_to_rad(degrees)) * tiles * TILE

func ticks(n: int) -> void:
	for i in n:
		await physics_frame

func _record() -> void:
	if game.state.current == GS.MENU:
		return
	var ts := []
	for t in game.turrets:
		var b = t.brain
		ts.append({"state": b.state_name(), "target": name_of(b.target), "angle": snappedf(rad_to_deg(b.angle), 0.001),
			"cooldown": b.cooldown, "hp": t.hp, "iframes": t.iframes})
	rows.append({"tick": game.tick_count, "run": GS.NAMES[game.state.current], "turrets": ts})

## The first turret's row for a tick of this run (rows are cleared by fresh()).
func turret_at(tick: int) -> Dictionary:
	for r in rows:
		if r["tick"] == tick and not r["turrets"].is_empty():
			return r["turrets"][0]
	return {}

func column(field: String, from_tick: int, to_tick: int) -> Array:
	var out := []
	for k in range(from_tick, to_tick + 1):
		out.append(turret_at(k).get(field))
	return out

func send_key(code: Key) -> void:
	for pressed in [true, false]:
		var ev := InputEventKey.new()
		ev.physical_keycode = code
		ev.keycode = code
		ev.pressed = pressed
		Input.parse_input_event(ev)
	Input.flush_buffered_events()

func send_action(action: String, pressed: bool) -> void:
	var ev := InputEventAction.new()
	ev.action = action
	ev.pressed = pressed
	ev.strength = 1.0 if pressed else 0.0
	Input.parse_input_event(ev)
	Input.flush_buffered_events()

## Waits until tick k has run; the coroutine is then at the start of the step whose tick is k + 1.
func until_tick(k: int) -> void:
	var guard := 0
	while game.tick_count < k and guard < 5000:
		await physics_frame
		guard += 1

## Level-ups through the real level-up screen until `card` is offered, taking it with its number key; any other
## offer is answered with the first card not in `avoid`. Disclosed fixture: each level is granted with add_xp().
## Returns how many level-ups it took, or -1 if the card was not offered within `limit`. Every offer is kept in
## `offers` for the pool checks.
var offers: Array = []
func take_card(card: String, limit := 40, avoid: Array = []) -> int:
	for i in limit:
		game.prog.add_xp(game.prog.xp_needed())
		await ticks(1)
		if game.state.current != GS.LEVELUP:
			return -1
		var offered: Array = Array(game.offered)
		offers.append(offered)
		var at := offered.find(card)
		if at < 0:
			at = 0
			while at < offered.size() - 1 and offered[at] in avoid:
				at += 1
		send_key([KEY_1, KEY_2, KEY_3][at])
		if offered[at] == card:
			return i + 1
	return -1
