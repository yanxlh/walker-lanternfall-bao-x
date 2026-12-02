extends "res://tests/turret_fixture.gd"
## Assignment 9: deploying turrets, P1-P3, R7, F6 and F7 (CHANGE-BRIEF), at the rate the run is pinned to: run at
## --fixed-fps 30, 60 and 144 (F4). T, the card keys, P, R and movement go through Input.parse_input_event; cards are
## chosen on the real level-up screen. Fixtures as in turret_fixture.gd, plus: levels granted with add_xp(), a wraith
## placed on a turret to wear it down, and the courier knocked to 0 HP with take_hit() for the dead case.

var rate := 0

func run() -> void:
	rate = await measured_fps()
	suite = "turret_deploy_%dfps" % rate
	await setup_game()
	await locked_until_the_kit()
	await deploy_cap_and_cooldown()
	await destroyed_turret_frees_its_place()
	await damage_cards()
	await presses_outside_playing()
	completed = true

func measured_fps() -> int:
	var deltas := []
	for i in 9:
		await process_frame
		deltas.append(root.get_process_delta_time())
	deltas.sort()
	return roundi(1.0 / deltas[4])

func id(name: String) -> String:
	return "%s-at-%dfps" % [name, rate]

func press_t() -> void:
	send_key(KEY_T)

func unlock() -> int:
	return await take_card("turret_kit")

## P1, P3: before the kit, T does nothing and only the kit is offered; it is offered until taken, never after.
func locked_until_the_kit() -> void:
	fresh(false)
	press_t()
	await ticks(2)
	check(id("P2-press-before-unlock-does-nothing"), game.turrets.is_empty() and game.deployer.cooldown == 0, {"turrets": game.turrets.size()})
	offers.clear()
	await take_card("", 12, ["turret_kit"])
	var seen_kit := offers.filter(func(o): return "turret_kit" in o).size()
	var seen_other := offers.filter(func(o): return "turret_mount" in o or "turret_dmg_a" in o or "turret_dmg_b" in o).size()
	check(id("P3-turret-cards-not-offered-before-unlock"), seen_kit > 0 and seen_other == 0 and "turret_kit" in game.prog.eligible_cards(),
		{"level_ups": offers.size(), "offers_with_kit": seen_kit, "offers_with_other_turret_cards": seen_other})
	var took: int = await unlock()
	offers.clear()
	await take_card("", 15)
	check(id("P1-kit-offered-until-taken-then-never"), took > 0 and game.prog.turret_unlocked and offers.all(func(o): return not ("turret_kit" in o)),
		{"level_ups_to_take": took, "later_offers": offers.size()})
	check(id("P3-turret-cards-offered-after-unlock"), offers.any(func(o): return "turret_mount" in o or "turret_dmg_a" in o or "turret_dmg_b" in o),
		{"later_offers": offers})

## P2, R7, F4, F6: deploy where the courier stands; cap 1, raised by Turret Mount to 3; 300 ticks between deploys,
## counted in ticks only (a pause and a level-up in between); a refused press is not kept.
func deploy_cap_and_cooldown() -> void:
	fresh(false)
	await unlock()
	send_action("move_right", true)
	await ticks(20)
	send_action("move_right", false)
	await ticks(2)
	var stand: Vector2 = game.player.position
	press_t()
	var pressed_before: int = game.tick_count
	await ticks(1)
	var d1: int = game.tick_count
	check(id("P2-deploys-where-the-courier-stands-on-the-next-tick"), game.turrets.size() == 1 and game.turrets[0].position == stand and d1 == pressed_before + 1 and stand.x > 0.0,
		{"turret": game.turrets[0].position if not game.turrets.is_empty() else null, "courier": stand})
	await until_tick(d1 + 300)
	press_t()
	await ticks(3)
	check(id("R7-cap-1-at-the-start"), game.turrets.size() == 1 and game.prog.turret_cap() == 1, {"turrets": game.turrets.size(), "cap": game.prog.turret_cap()})
	await take_card("turret_mount")
	await ticks(3)
	check(id("P2-refused-press-is-not-kept"), game.turrets.size() == 1 and game.prog.turret_cap() == 2, {"turrets": game.turrets.size(), "cap": game.prog.turret_cap()})
	press_t()
	await ticks(1)
	var d2: int = game.tick_count
	check(id("P3-mount-raises-the-cap"), game.turrets.size() == 2, {"turrets": game.turrets.size()})
	await until_tick(d2 + 100)
	var frames_at_pause: int = Engine.get_process_frames()
	send_key(KEY_P)
	await ticks(90)
	send_key(KEY_P)
	await take_card("turret_mount")
	await until_tick(d2 + 298)
	press_t()
	await ticks(1)
	var early: int = game.turrets.size()
	press_t()
	await ticks(1)
	var d3: int = game.tick_count
	check(id("P2-300-ticks-between-deploys-paused-and-level-up-not-counted"), early == 2 and game.turrets.size() == 3 and d3 == d2 + 300 and game.prog.turret_cap() == 3,
		{"at_tick_d2_plus_299": early, "deploy_ticks": [d1, d2, d3], "rendered_frames_since_pause": Engine.get_process_frames() - frames_at_pause})
	await until_tick(d3 + 300)
	press_t()
	await ticks(2)
	offers.clear()
	await take_card("", 15)
	check(id("R7-at-most-3"), game.turrets.size() == 3 and game.prog.turret_cap() == 3 and offers.all(func(o): return not ("turret_mount" in o)),
		{"turrets": game.turrets.size(), "cap": game.prog.turret_cap(), "later_offers": offers.size()})
	press_key_r()
	await ticks(1)
	press_t()
	await ticks(2)
	check(id("P2-restart-removes-turrets-and-locks-deploying"), game.turrets.is_empty() and not game.prog.turret_unlocked and game.deployer.cooldown == 0,
		{"turrets": game.turrets.size(), "unlocked": game.prog.turret_unlocked})

func press_key_r() -> void:
	send_key(KEY_R)

## F7, R10: a turret worn to 0 HP frees its place under the cap.
func destroyed_turret_frees_its_place() -> void:
	fresh(false)
	await unlock()
	press_t()
	await ticks(1)
	var d1: int = game.tick_count
	var first = game.turrets[0] if not game.turrets.is_empty() else null
	send_action("move_right", true)
	await ticks(40)
	send_action("move_right", false)
	var w = game.spawn_enemy("wraith", first.position if first else Vector2.ZERO)
	w.speed = 0.0
	w.hp = 9999.0
	await ticks(100)
	var gone: bool = game.turrets.is_empty() and not is_instance_valid(first)
	game.enemies.erase(w)
	w.free()
	await until_tick(d1 + 300)
	press_t()
	await ticks(1)
	check(id("F7-destroyed-turret-frees-its-place"), gone and game.turrets.size() == 1 and game.turrets[0].position == game.player.position,
		{"first_destroyed": gone, "turrets": game.turrets.size()})

## P3: each damage card once, read by the turrets when they fire.
func damage_cards() -> void:
	fresh(false)
	await unlock()
	press_t()
	await ticks(1)
	var t = game.turrets[0]
	var e = game.spawn_enemy("wraith", t.position + Vector2(96, 0))
	e.speed = 0.0
	e.hp = 9999.0
	names[e.get_instance_id()] = "E"
	await ticks(2)
	var took_a: int = await take_card("turret_dmg_a", 40, ["turret_dmg_b"])
	await ticks(50)
	var took_b: int = await take_card("turret_dmg_b")
	await ticks(50)
	offers.clear()
	await take_card("", 12)
	var amounts: Array = shots.map(func(s): return snappedf(s["amount"], 0.001))
	check(id("P3-damage-cards-read-by-the-turret"), took_a > 0 and took_b > 0 and amounts.size() >= 3 and amounts[0] == 2.0 and 2.4 in amounts and amounts[-1] == 3.0,
		{"shot_amounts": amounts})
	check(id("P3-each-damage-card-once"), offers.all(func(o): return not ("turret_dmg_a" in o) and not ("turret_dmg_b" in o)), {"later_offers": offers.size()})

## P2: T outside PLAYING does nothing, and the press is not kept for later; a courier at 0 HP cannot deploy.
func presses_outside_playing() -> void:
	fresh(false)
	await unlock()
	send_key(KEY_P)
	press_t()
	await ticks(2)
	send_key(KEY_P)
	await ticks(2)
	var after_pause: int = game.turrets.size()
	game.prog.add_xp(game.prog.xp_needed())
	await ticks(1)
	press_t()
	send_key(KEY_1)
	await ticks(2)
	var after_levelup: int = game.turrets.size()
	check(id("P2-press-in-paused-or-levelup-does-nothing"), after_pause == 0 and after_levelup == 0, {"after_pause": after_pause, "after_levelup": after_levelup})
	game.player.take_hit(game.player.position + Vector2(1, 0), 999)
	await ticks(1)
	press_t()
	await ticks(2)
	check(id("P2-no-deploy-once-the-courier-is-down"), game.state.current == GS.LOST and game.turrets.is_empty(), {"run": GS.NAMES[game.state.current]})
