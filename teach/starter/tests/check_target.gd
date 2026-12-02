extends "res://tests/check_base.gd"
## X2 (CHANGE-BRIEF O2): target selection. Scenario "target" with its enemies replaced by the ones each case names,
## placed directly at exact distances from the turret (one tile is 24 px). After one tick the check reads which enemy
## the turret holds. One enemy is set dead while it is still in the list, as one killed earlier in the same tick is.

const TILE := 24.0

func setup(enemies: Array) -> void:
	await open("target")
	scene.enemies.clear()
	var at: Vector2 = scene.turrets[0].position
	for e in enemies:
		var d = scene.enemy(e[0], at + Vector2.from_angle(deg_to_rad(e[2])) * e[1] * TILE)
		if e.size() > 3 and e[3] == "dead":
			d.dead = true
	await go()
	await ticks(1)

func run() -> void:
	suite = "check_target"
	await setup([["far", 5.0, 0.0], ["near", 3.0, 90.0]])
	check("target-nearest-living-enemy-in-range", scene.held(0) == "near", "The turret did not pick the nearest living enemy within 6 tiles.", {"held": scene.held(0)})
	await setup([["edge", 6.0, 0.0]])
	check("target-exactly-6-tiles-can-be-chosen", scene.held(0) == "edge",
		"An enemy exactly on the range boundary was not chosen. Check the boundary comparison and the distance unit.", {"held": scene.held(0)})
	await setup([["beyond", 6.1, 0.0]])
	check("target-6.1-tiles-cannot-be-chosen", scene.held(0) == "", "An enemy 6.1 tiles away was chosen; the range is 6 tiles.", {"held": scene.held(0)})
	await setup([["corpse", 2.0, 0.0, "dead"], ["alive", 4.0, 180.0]])
	check("target-dead-enemy-cannot-be-chosen", scene.held(0) == "alive",
		"With a dead enemy nearer and a living one farther, the turret did not choose the living one.", {"held": scene.held(0)})
	await setup([["outside", 7.0, 0.0]])
	check("target-none-in-range-gives-no-target", scene.held(0) == "" and scene.state_of(0) == "Idle",
		"The turret held a target although no enemy was within 6 tiles.", {"held": scene.held(0), "state": scene.state_of(0)})
