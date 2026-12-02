extends "res://tests/check_base.gd"
## X1 (CHANGE-BRIEF O1): the Engineer's deploy condition. Scenario "deploy" (cap of one turret). For each of the 8
## combinations of the Engineer alive or down (K), the deploy cooldown over or still running, and a turret already on
## the field or not, T is pressed and the check counts the turrets two ticks later. A turret must appear only when
## the Engineer is alive, the cooldown is over and no turret is active. Set directly: the running cooldown (120 ticks
## left) and the turret already on the field.

func run() -> void:
	suite = "check_deploy"
	for alive in [true, false]:
		for cooled in [true, false]:
			for active in [false, true]:
				await open("deploy")
				if not alive:
					press(KEY_K)
				if not cooled:
					scene.deployer.cooldown = 120
				if active:
					scene.place_turret(Vector2(360, 200))
				var before: int = scene.turrets.size()
				await go()
				press(KEY_T)
				await ticks(2)
				var appeared: bool = scene.turrets.size() == before + 1
				var allowed: bool = alive and cooled and not active
				var hint := ""
				if allowed:
					hint = "No turret appeared although the Engineer is alive, the deploy cooldown is over and no turret is active."
				elif not alive:
					hint = "A turret appeared while the Engineer was down."
				elif not cooled:
					hint = "A turret appeared while the deploy cooldown was still running."
				else:
					hint = "A second turret appeared after the cooldown ended. Check whether the deploy condition misses the existing turret."
				check("deploy-%s-%s-%s" % ["alive" if alive else "down", "cooldown-over" if cooled else "cooldown-running", "turret-active" if active else "no-turret"],
					appeared == allowed, hint, {"turret_appeared": appeared, "should_appear": allowed})
