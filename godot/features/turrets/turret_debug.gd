extends Node2D
## F5 debug view (CHANGE-BRIEF D1): each turret's acquire and release rings, a line to its target, its state and HP.
## Reads the turrets and draws; writes nothing. Off at the start of every run.

const Tuning = preload("res://features/tuning.gd")

var session

func _ready() -> void:
	visible = false
	z_index = 50

func _process(_d: float) -> void:
	if visible:
		queue_redraw()

## The label drawn over each turret, in session.turrets order; rebuilt from state so tests can read it without drawing.
func labels() -> PackedStringArray:
	var out := PackedStringArray()
	for t in session.turrets:
		out.append("%s  HP %d" % [t.brain.state_name(), t.hp])
	return out

## The point each turret's target line ends at, or null without a living target.
func line_end(t):
	var target = t.brain.target
	if target != null and is_instance_valid(target) and not target.dead:
		return target.position
	return null

func _draw() -> void:
	var font := ThemeDB.fallback_font
	var text := labels()
	for i in session.turrets.size():
		var t = session.turrets[i]
		var at: Vector2 = t.position
		draw_arc(at, Tuning.TURRET_ACQUIRE_TILES * Tuning.TILE_PX, 0.0, TAU, 64, Color(1.0, 0.85, 0.3, 0.9), 1.0)
		draw_arc(at, Tuning.TURRET_RELEASE_TILES * Tuning.TILE_PX, 0.0, TAU, 64, Color(0.4, 0.8, 1.0, 0.7), 1.0)
		var end = line_end(t)
		if end != null:
			draw_line(at, end, Color(1.0, 0.3, 0.3, 0.9), 1.0)
		draw_string(font, at + Vector2(-20, -14), text[i], HORIZONTAL_ALIGNMENT_LEFT, -1, 8)
