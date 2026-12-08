extends Node2D
## One teaching scenario, in greybox. It runs the same turret code as Lanternfall (features/turrets/) on the same
## clock: one decision tick per physics step, 60 per second. The scenario never calls the parts you write directly:
## the tick calls the deployer and each turret's brain, exactly as the game's session does.
## Scenarios (`scenario`): "deploy" (the Engineer and T), "target" (one turret among several enemies), "damage" (a
## turret locked on a training dummy, with the two damage cards on A and B), "release" (a turret tracking one enemy
## you move with the arrow keys). In "target", E places two enemies at equal distance and R restores the default
## ones; in "deploy", X removes the turret. Nothing here is random.

const Tuning = preload("res://features/tuning.gd")
const Brain = preload("res://features/turrets/turret_brain.gd")
const Deployer = preload("res://features/turrets/turret_deployer.gd")

signal fired(turret: int, target: String, amount: float)

## An enemy, a training dummy: what the brain reads is `position` and `dead`.
class Dummy extends RefCounted:
	var label := ""
	var position := Vector2.ZERO
	var hp := 1e9
	var dead := false

## A deployed turret: its brain decides; this record keeps where it stands.
class Turret extends RefCounted:
	var brain = Brain.new()
	var position := Vector2.ZERO

@export var scenario := "deploy"

var tick_count := 0
var enemies: Array = []
var turrets: Array = []
var deployer = Deployer.new()
var engineer_alive := true
var engineer_position := Vector2(160, 200)
var card_a := false
var card_b := false
var last_shot := 0.0
var moved: Dummy
## The release scenario's enemy distance in tenths of a tile, so the distance shown is the distance used (no drift).
var moved_tenths := 50
var tie_left_first := true

func _ready() -> void:
	_ensure_inputs()
	match scenario:
		"target":
			place_turret(Vector2(200, 180))
			_target_enemies()
		"damage":
			var t := place_turret(Vector2(200, 180))
			t.brain.target = enemy("dummy", Vector2(200 + 4 * Tuning.TILE_PX, 180), 100.0)
		"release":
			var t := place_turret(Vector2(160, 180))
			moved = enemy("enemy", Vector2(160 + 5 * Tuning.TILE_PX, 180))
			t.brain.target = moved

func _physics_process(_d: float) -> void:
	tick()

## One decision tick, in the game's order: a pending T press, then each turret decides, then its shot lands.
func tick() -> void:
	tick_count += 1
	if deployer.step(engineer_alive, true, turrets.size(), Tuning.TURRET_CAP_START):
		place_turret(engineer_position)
	for i in turrets.size():
		var t: Turret = turrets[i]
		var amount: float = t.brain.decide(enemies, card_a, card_b)
		if amount > 0.0:
			var target: Dummy = t.brain.target
			last_shot = amount
			target.hp -= amount
			fired.emit(i, target.label, amount)
			if target.hp <= 0.0:
				target.dead = true
	# Dead enemies leave the list after every turret has decided, as in the game.
	enemies = enemies.filter(func(e): return not e.dead)
	queue_redraw()

## The target scenario's enemies: one in range, one exactly on the 6-tile edge, one beyond it.
func _target_enemies() -> void:
	enemies.clear()
	turrets[0].brain.target = null
	enemy("near", Vector2(200 + 3 * Tuning.TILE_PX, 180 - 2 * Tuning.TILE_PX))
	enemy("edge", Vector2(200, 180 + 6 * Tuning.TILE_PX))
	enemy("far", Vector2(200 + 7 * Tuning.TILE_PX, 180))

## Two enemies 4 tiles from the turret, on either side; each press swaps which one is spawned first (R3).
func _equal_distance() -> void:
	enemies.clear()
	turrets[0].brain.target = null
	var at: Vector2 = turrets[0].position
	var order := ["left", "right"] if tie_left_first else ["right", "left"]
	for side in order:
		enemy(side + " (spawned %s)" % ("first" if side == order[0] else "second"), at + Vector2(-4 * Tuning.TILE_PX if side == "left" else 4 * Tuning.TILE_PX, 0))
	tie_left_first = not tie_left_first

func place_turret(at: Vector2) -> Turret:
	var t := Turret.new()
	t.position = at
	t.brain.position = at
	turrets.append(t)
	return t

func enemy(label: String, at: Vector2, hp := 1e9) -> Dummy:
	var e := Dummy.new()
	e.label = label
	e.position = at
	e.hp = hp
	enemies.append(e)
	return e

## What a check reads: the label of the enemy turret `i` holds ("" for none), and its state.
func held(i: int) -> String:
	var target = turrets[i].brain.target
	return target.label if target != null else ""

func state_of(i: int) -> String:
	return turrets[i].brain.state_name()

func tiles_between(a: Vector2, b: Vector2) -> float:
	return a.distance_to(b) / Tuning.TILE_PX

func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("deploy"):
		deployer.requested = true
	elif event.is_action_pressed("toggle_engineer"):
		engineer_alive = not engineer_alive
	elif event.is_action_pressed("card_a"):
		card_a = not card_a
	elif event.is_action_pressed("card_b"):
		card_b = not card_b
	elif scenario == "target" and event.is_action_pressed("tie_test"):
		_equal_distance()
	elif scenario == "target" and event.is_action_pressed("reset_enemies"):
		_target_enemies()
	elif scenario == "deploy" and event.is_action_pressed("remove_turret") and not turrets.is_empty():
		turrets.pop_back()
	elif moved and event.is_action_pressed("ui_right"):
		moved_tenths += 1
		moved.position.x = turrets[0].position.x + moved_tenths / 10.0 * Tuning.TILE_PX
	elif moved and event.is_action_pressed("ui_left"):
		moved_tenths -= 1
		moved.position.x = turrets[0].position.x + moved_tenths / 10.0 * Tuning.TILE_PX
	elif event.is_action_pressed("ui_cancel"):
		get_tree().change_scene_to_file("res://scenes/index.tscn")

func _ensure_inputs() -> void:
	var keys := {"deploy": KEY_T, "toggle_engineer": KEY_K, "card_a": KEY_A, "card_b": KEY_B, "tie_test": KEY_E,
		"reset_enemies": KEY_R, "remove_turret": KEY_X}
	for action in keys:
		if InputMap.has_action(action):
			continue
		InputMap.add_action(action)
		var ev := InputEventKey.new()
		ev.physical_keycode = keys[action]
		InputMap.action_add_event(action, ev)

func _draw() -> void:
	var font := ThemeDB.fallback_font
	for t in turrets:
		draw_arc(t.position, Tuning.TURRET_ACQUIRE_TILES * Tuning.TILE_PX, 0.0, TAU, 64, Color(1.0, 0.85, 0.3, 0.8), 1.0)
		draw_arc(t.position, Tuning.TURRET_RELEASE_TILES * Tuning.TILE_PX, 0.0, TAU, 64, Color(0.4, 0.8, 1.0, 0.6), 1.0)
		draw_rect(Rect2(t.position - Vector2(7, 7), Vector2(14, 14)), Color("#4A4E57"))
		draw_line(t.position, t.position + Vector2.from_angle(t.brain.angle) * 12.0, Color("#E8892B"), 3.0)
		if t.brain.target != null:
			draw_line(t.position, t.brain.target.position, Color(1.0, 0.3, 0.3, 0.9), 1.0)
		draw_string(font, t.position + Vector2(-24, -14), t.brain.state_name(), HORIZONTAL_ALIGNMENT_LEFT, -1, 9)
	for e in enemies:
		draw_circle(e.position, 5.0, Color("#6E7FA3") if not e.dead else Color("#3B4A6B"))
		var t0 = turrets[0] if not turrets.is_empty() else null
		var d := "" if t0 == null else "  %.1f tiles" % tiles_between(t0.position, e.position)
		draw_string(font, e.position + Vector2(-10, -8), e.label + d, HORIZONTAL_ALIGNMENT_LEFT, -1, 8)
	if scenario == "deploy":
		draw_rect(Rect2(engineer_position - Vector2(5, 10), Vector2(10, 20)), Color("#E8A12B") if engineer_alive else Color("#5A4A3A"))
	var lines := {
		"deploy": "T deploy  K Engineer down/up  X remove the turret  cooldown %d  turrets %d" % [deployer.cooldown, turrets.size()],
		"target": "Holds: %s   E equal distance (again: swap)  R reset" % [held(0) if not turrets.is_empty() else "-"],
		"damage": "A card A %s  B card B %s  last shot %.1f" % ["on" if card_a else "off", "on" if card_b else "off", last_shot],
		"release": "left / right move the enemy 0.1 tile",
	}
	draw_string(font, Vector2(8, 16), lines.get(scenario, "") + "   Esc: back", HORIZONTAL_ALIGNMENT_LEFT, -1, 10)
