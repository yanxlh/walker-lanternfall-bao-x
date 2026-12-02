extends Node2D
## A deployed turret: its brain decides, this node keeps its HP and draws it (greybox until its art is chosen).
## It never moves. The session steps it once per tick and applies its shots through damage() (CHANGE-BRIEF R8-R10).

const Tuning = preload("res://features/tuning.gd")
const Brain = preload("res://features/turrets/turret_brain.gd")
const Art = preload("res://features/art.gd")

const ORANGE := Color("#E8892B")
const GREY := Color("#4A4E57")
const LIGHT := Color("#5FC8FF")

var brain = Brain.new()
var hp: int = Tuning.TURRET_HP
var iframes := 0
var tracer_ticks := 0
var tracer_to := Vector2.ZERO
## ART-TU-01, seen from above with the barrel to the right; null draws the greybox.
var sprite: Texture2D = Art.texture(Art.TURRET)

func setup(at: Vector2) -> void:
	position = at
	brain.position = at

## R10: contact damage, then TURRET_IFRAME_TICKS before the next hit can land. Returns true when it landed.
func take_hit(dmg: int) -> bool:
	if iframes > 0 or hp <= 0:
		return false
	hp = maxi(0, hp - dmg)
	iframes = Tuning.TURRET_IFRAME_TICKS
	queue_redraw()
	return true

## Called by the session at the start of the turret's step, before it decides.
func on_tick() -> void:
	if iframes > 0:
		iframes -= 1
	if tracer_ticks > 0:
		tracer_ticks -= 1
	queue_redraw()

func on_fired(at: Vector2) -> void:
	tracer_ticks = Tuning.TURRET_TRACER_TICKS
	tracer_to = at
	queue_redraw()

func _draw() -> void:
	var flashing := iframes > 0 and (iframes / 4) % 2 == 0
	if sprite:
		# The whole sprite turns to the barrel's angle.
		draw_set_transform(Vector2.ZERO, brain.angle)
		draw_texture(sprite, -sprite.get_size() / 2.0, Color(1.6, 1.6, 1.6) if flashing else Color.WHITE)
		draw_set_transform(Vector2.ZERO)
	else:
		draw_rect(Rect2(-7, -7, 14, 14), GREY.lightened(0.3) if flashing else GREY)
		draw_circle(Vector2.ZERO, 5.0, ORANGE)
		draw_line(Vector2.ZERO, Vector2.from_angle(brain.angle) * 11.0, GREY.darkened(0.3), 3.0)
		draw_circle(Vector2(0, -4), 1.5, LIGHT)
	if tracer_ticks > 0:
		draw_line(Vector2.from_angle(brain.angle) * 11.0, tracer_to - position, Color(LIGHT, 0.8), 1.0)
	# HP bar under the base, so a worn-down turret reads as damaged without the debug view (R10, human check).
	draw_rect(Rect2(-7, 9, 14, 2), Color(0, 0, 0, 0.6))
	draw_rect(Rect2(-7, 9, 14.0 * hp / Tuning.TURRET_HP, 2), ORANGE)
