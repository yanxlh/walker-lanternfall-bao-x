extends RefCounted
## A turret's decisions (CHANGE-BRIEF R1-R6): Idle, Track, Fire, Cooldown. Pure logic, the same file in
## teach/solution/. It reads enemies (anything with `position` and `dead`) and never writes them or game state:
## decide() returns the damage of the shot fired this tick, and the caller deals it through session.damage().

const Tuning = preload("res://features/tuning.gd")

enum { IDLE, TRACK, FIRE, COOLDOWN }
const NAMES := ["Idle", "Track", "Fire", "Cooldown"]

var state := IDLE
var position := Vector2.ZERO
var target = null
## Barrel direction in radians; 0 points right.
var angle := 0.0
## Ticks left until the next shot may fire.
var cooldown := 0

func tile_distance(a: Vector2, b: Vector2) -> float:
	return a.distance_to(b) / Tuning.TILE_PX

## Exercise X2: the enemy this turret should target, or null (tutorial, X2).
func select_target(enemies: Array):
	return null

## Exercise X5: true when the turret should give up its target at this distance, in tiles (tutorial, X5).
func should_release_target(distance: float) -> bool:
	return false

## Exercise X3: the damage of one shot (tutorial, X3).
func calculate_damage(has_card_a: bool, has_card_b: bool) -> float:
	return 0.0

func aim_error() -> float:
	if target == null:
		return INF
	return absf(angle_difference(angle, (target.position - position).angle()))

## One decision tick. Returns the shot's damage, or 0.0 when the turret does not fire.
func decide(enemies: Array, has_card_a: bool, has_card_b: bool) -> float:
	# R6 and R2: a target that died, was freed or went beyond the release range is lost.
	if target != null and (not is_instance_valid(target) or target.dead):
		target = null
	if target != null and should_release_target(tile_distance(position, target.position)):
		target = null
	if target == null:
		target = select_target(enemies)
	if state == FIRE:
		state = COOLDOWN
	if state == COOLDOWN:
		cooldown -= 1
		if cooldown > 0:
			_turn()
			return 0.0
	# R1, R6: with a target the turret tracks it; without one it is idle.
	if target == null:
		state = IDLE
		return 0.0
	state = TRACK
	_turn()
	# R5: fire when the aim error is within the limit.
	if aim_error() <= deg_to_rad(Tuning.TURRET_FIRE_ERROR_DEG) + 1e-6:
		state = FIRE
		cooldown = Tuning.TURRET_FIRE_COOLDOWN_TICKS
		return calculate_damage(has_card_a, has_card_b)
	return 0.0

## R4: at most TURRET_TURN_DEG per tick, the short way round.
func _turn() -> void:
	if target == null:
		return
	angle = wrapf(rotate_toward(angle, (target.position - position).angle(), deg_to_rad(Tuning.TURRET_TURN_DEG)), -PI, PI)

func state_name() -> String:
	return NAMES[state]
