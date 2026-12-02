extends "res://tests/check_base.gd"
## X5 (CHANGE-BRIEF O5): letting a target go, the hysteresis between Idle and Track. Scenario "release": the turret
## starts tracking one enemy 5 tiles away. The check moves that enemy to exact distances (set directly; the arrow keys
## move it 0.1 tile at a time when you play) and reads, one tick later, whether the turret still holds it. "Tracking"
## means holding the target, in Track, Fire or Cooldown.

const TILE := 24.0

func move_to(tiles: float) -> void:
	scene.moved.position = scene.turrets[0].position + Vector2(tiles * TILE, 0)

func run() -> void:
	suite = "check_release"
	await open("release")
	await go()
	await ticks(1)
	check("release-tracks-at-5-tiles", scene.held(0) == "enemy" and scene.state_of(0) != "Idle",
		"At 5 tiles the turret is not tracking the enemy.", {"held": scene.held(0), "state": scene.state_of(0)})
	move_to(7.0)
	await ticks(1)
	check("release-keeps-tracking-at-7-tiles", scene.held(0) == "enemy",
		"The turret stopped tracking when the enemy moved to 7 tiles. Check whether starting and giving up use different thresholds.",
		{"held": scene.held(0), "state": scene.state_of(0)})
	move_to(8.0)
	await ticks(1)
	check("release-keeps-tracking-at-exactly-8-tiles", scene.held(0) == "enemy",
		"The turret stopped tracking when the enemy was exactly 8 tiles away. Check whether the rule includes the boundary.",
		{"held": scene.held(0), "state": scene.state_of(0)})
	move_to(8.1)
	await ticks(1)
	check("release-lets-go-beyond-8-tiles-within-one-tick", scene.held(0) == "",
		"The enemy is past the give-up distance, but the turret is still tracking it. Check whether the release test returns the right result.",
		{"held": scene.held(0), "state": scene.state_of(0)})
	await open("release")
	await go()
	var held := []
	var states := []
	for k in 120:
		move_to(5.9 if k % 2 == 0 else 6.1)
		await ticks(1)
		held.append(scene.held(0))
		states.append(scene.state_of(0))
	check("release-no-switching-between-5.9-and-6.1-tiles", held.count("enemy") == 120 and not ("Idle" in states),
		"The turret stopped tracking when the enemy moved to 6.1 tiles. Check whether starting and giving up use different thresholds.",
		{"ticks_held": held.count("enemy"), "ticks_idle": states.count("Idle")})
