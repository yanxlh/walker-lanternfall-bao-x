extends RefCounted
## Deploying turrets (CHANGE-BRIEF P2, R7). A T press is a request until the next tick, which deploys only when
## can_deploy() allows it; otherwise the press does nothing and is not kept. The deploy cooldown counts simulation
## ticks, so it stops with the run in LEVELUP and PAUSED.

const Tuning = preload("res://features/tuning.gd")

## Ticks left until the next deploy may happen.
var cooldown := 0
## Set by a T press between ticks, consumed by the next tick.
var requested := false

## Exercise X1: true only when a turret may be deployed now (tutorial, X1).
func can_deploy(alive: bool, unlocked: bool, active: int, cap: int) -> bool:
	return false

## Once per tick, before the courier moves. Returns true when a turret is to be deployed on this tick.
func step(alive: bool, unlocked: bool, active: int, cap: int) -> bool:
	if cooldown > 0:
		cooldown -= 1
	if not requested:
		return false
	requested = false
	if not can_deploy(alive, unlocked, active, cap):
		return false
	cooldown = Tuning.TURRET_DEPLOY_COOLDOWN_TICKS
	return true
