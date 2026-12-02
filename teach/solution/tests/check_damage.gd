extends "res://tests/check_base.gd"
## X3 (CHANGE-BRIEF O3): shot damage with the two cards. Scenario "damage": the turret starts locked on a training
## dummy (100 HP) 4 tiles away and already aimed, so it fires on the first tick and every 45 ticks. Card A and card B
## are switched on with the A and B keys. The check reads each shot's damage and the HP the dummy lost.

func shoot(a: bool, b: bool, n_ticks: int) -> Array:
	await open("damage")
	if a:
		press(KEY_A)
	if b:
		press(KEY_B)
	var shots := []
	scene.fired.connect(func(_t, _target, amount): shots.append(amount))
	await go()
	await ticks(n_ticks)
	return [shots, 100.0 - scene.enemies[0].hp if not scene.enemies.is_empty() else null]

func run() -> void:
	suite = "check_damage"
	var cases := [[false, false, 2.0, "no card"], [true, false, 2.4, "card A only"], [false, true, 2.6, "card B only"]]
	for c in cases:
		var got: Array = await shoot(c[0], c[1], 1)
		var dealt = got[1]
		check("damage-%s" % c[3].replace(" ", "-"), dealt != null and is_equal_approx(dealt, c[2]),
			"Expected %s damage with %s, got %s." % [c[2], c[3], dealt], {"hp_lost": dealt, "expected": c[2]})
	var both: Array = await shoot(true, true, 1)
	check("damage-both-cards", both[1] != null and is_equal_approx(both[1], 3.0),
		"With both cards on, the damage is not what was expected. Check how the bonuses combine, and whether the base damage was changed.",
		{"hp_lost": both[1], "expected": 3.0})
	var twice: Array = await shoot(true, true, 46)
	check("damage-repeated-shots-do-not-accumulate", twice[0].size() == 2 and twice[1] != null and is_equal_approx(twice[1], 6.0),
		"Two shots with both cards should each deal 3, 6 in all.", {"shots": twice[0], "hp_lost": twice[1]})
