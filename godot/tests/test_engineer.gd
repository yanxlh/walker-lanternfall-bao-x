extends "res://tests/turret_fixture.gd"
## Assignment 9: the post office's courier choice and the Engineer, E1-E3 (CHANGE-BRIEF, Revision 1), at
## --fixed-fps 60. Every case starts from a new main scene on its MENU screen; left, right, Enter, T, R and movement
## go through Input.parse_input_event. Fixtures as in turret_fixture.gd, plus: levels granted with add_xp(), and one
## enemy placed for the Beam case with the courier's weapons on, and the run's rng re-seeded to 7270 right after
## Enter (the menu starts an unseeded run). Whether the Engineer reads at 1280 x 720 is a human
## check.

func run() -> void:
	suite = "engineer"
	var manifest = JSON.parse_string(FileAccess.get_file_as_string("res://assets/manifest-a9.json"))
	var missing := []
	for asset_id in manifest:
		for rel in manifest[asset_id]:
			var res_path: String = "res://" + str(rel).trim_prefix("godot/")
			if not ResourceLoader.exists(res_path) or load(res_path) == null:
				missing.append(res_path)
	check("A9-generated-assets-load", missing.is_empty() and manifest.size() == 2, {"assets": manifest.size(), "not_loaded": missing})
	await setup_game()
	await default_is_today()
	await choose_on_the_menu()
	await engineer_from_tick_1()
	await engineer_pool()
	await engineer_keeps_the_beam()
	await speed_card_builds_on_the_couriers_speed()
	card_text_fits_wrapped()
	hud_holds_what_it_draws()
	completed = true

## A new main scene on its MENU screen, the same switches as setup_game().
func menu_game(weapons := false) -> void:
	game.queue_free()
	await physics_frame
	game = load(MAIN).instantiate()
	game.test_no_spawn = true
	game.test_no_weapons = not weapons
	root.add_child(game)
	game.turret_fired.connect(func(t, target, amount): shots.append({"tick": game.tick_count, "turret": game.turrets.find(t), "target": name_of(target), "amount": amount, "frame": Engine.get_process_frames()}))
	rows.clear()
	shots.clear()
	await physics_frame

## Enter on the menu, then the seed every suite uses, before the run's first tick draws from the rng.
func enter_run() -> void:
	send_key(KEY_ENTER)
	game.rng.seed = SEED

func walk_right(n: int) -> float:
	var x0: float = game.player.position.x
	send_action("move_right", true)
	await ticks(n)
	send_action("move_right", false)
	return game.player.position.x - x0

func menu_has(text: String) -> bool:
	for l in game.hud.lines():
		if text in l:
			return true
	return false

## E1: Enter alone starts the same run as before: the current courier, 10 HP, 90 px/s, no turrets.
func default_is_today() -> void:
	await menu_game()
	var shown := menu_has("Lamp-Head") and menu_has("Beam")
	enter_run()
	await ticks(1)
	var p = game.player
	var dx: float = await walk_right(40)
	check("E1-enter-alone-starts-the-current-courier", shown and p.kind == "courier" and p.hp == 10 and p.max_hp == 10 and is_equal_approx(dx, 60.0) and not game.prog.turret_unlocked and p.sheet != null,
		{"kind": p.kind, "hp": p.hp, "dx_in_40_ticks": dx, "turret_unlocked": game.prog.turret_unlocked})
	send_key(KEY_T)
	await ticks(2)
	check("E1-current-courier-cannot-deploy-at-the-start", game.turrets.is_empty(), {"turrets": game.turrets.size()})

## E1: left and right switch between the couriers and show each one's weapon and specialty; Enter starts the one shown.
func choose_on_the_menu() -> void:
	await menu_game()
	send_key(KEY_RIGHT)
	var right_shows := menu_has("Engineer") and menu_has("Deploys turrets") and menu_has("14 HP")
	send_key(KEY_RIGHT)
	var wraps := menu_has("Lamp-Head") and menu_has("10 HP")
	send_key(KEY_LEFT)
	var left_back := menu_has("Engineer")
	send_key(KEY_A)
	var a_key := menu_has("Lamp-Head")
	send_key(KEY_D)
	check("E1-left-right-switch-and-show-weapon-and-specialty", right_shows and wraps and left_back and a_key and menu_has("Engineer") and game.state.current == GS.MENU,
		{"lines": Array(game.hud.lines())})
	enter_run()
	await ticks(1)
	check("E1-enter-starts-the-courier-shown", game.player.kind == "engineer" and game.state.current == GS.PLAYING, {"kind": game.player.kind})

## E2, E3: 14 HP, 72 px/s, T deploys from tick 1; R keeps the Engineer.
func engineer_from_tick_1() -> void:
	await menu_game()
	send_key(KEY_RIGHT)
	enter_run()
	send_key(KEY_T)
	await ticks(1)
	var p = game.player
	check("E2-engineer-deploys-on-tick-1", game.tick_count == 1 and game.turrets.size() == 1 and game.turrets[0].position == Vector2.ZERO,
		{"tick": game.tick_count, "turrets": game.turrets.size()})
	var dx: float = await walk_right(40)
	check("E3-engineer-14-hp-and-72-px-per-second", p.hp == 14 and p.max_hp == 14 and is_equal_approx(dx, 48.0),
		{"hp": p.hp, "max_hp": p.max_hp, "dx_in_40_ticks": dx})
	var body = p.get_node_or_null("CourierVisual/Body")
	check("E2-engineer-plays-its-own-sheet-in-the-courier-cells", p.sheet != null and p.sheet.resource_path == "res://assets/art/engineer_sheet.png"
		and p.sheet.get_width() == 32 * p.POSES.size() and body != null and body.texture == p.sheet and body.visible,
		{"sheet": p.sheet.resource_path if p.sheet else null, "body_texture": body.texture.resource_path if body and body.texture else null})
	send_key(KEY_R)
	await ticks(1)
	check("E1-restart-keeps-the-engineer", game.player.kind == "engineer" and game.player.hp == 14 and game.prog.turret_unlocked and game.turrets.is_empty(),
		{"kind": game.player.kind, "hp": game.player.hp})

## E2 and Revision 1: the Engineer is never offered the Turret Kit or the dash card; its turret cards are.
func engineer_pool() -> void:
	await menu_game()
	send_key(KEY_RIGHT)
	enter_run()
	await ticks(1)
	offers.clear()
	await take_card("", 20)
	var bad := offers.filter(func(o): return "turret_kit" in o or "dash" in o)
	var turret_cards := offers.filter(func(o): return "turret_mount" in o or "turret_dmg_a" in o or "turret_dmg_b" in o)
	check("E2-no-kit-and-no-dash-for-the-engineer", offers.size() == 20 and bad.is_empty() and not turret_cards.is_empty() and not game.player.dash_unlocked,
		{"level_ups": offers.size(), "offers_with_kit_or_dash": bad, "offers_with_turret_cards": turret_cards.size()})

## E2: the Engineer keeps the Beam.
func engineer_keeps_the_beam() -> void:
	await menu_game(true)
	send_key(KEY_RIGHT)
	enter_run()
	await ticks(1)
	var e = game.spawn_enemy("wraith", Vector2(120, 0))
	e.speed = 0.0
	e.hp = 9999.0
	await ticks(90)
	check("E2-engineer-keeps-the-beam", game.player.kind == "engineer" and e.hp < 9999.0 and game.turrets.is_empty(), {"enemy_hp_lost": 9999.0 - e.hp})

## Every level-up card's description, wrapped to the card's text width as the HUD draws it (159 px at size 10), fits
## in the card below the title (90 px of the card's 190). Bao's play check found them cut off on one line.
func card_text_fits_wrapped() -> void:
	const Progression = preload("res://features/progression/progression.gd")
	var font := ThemeDB.fallback_font
	var too_big := {}
	var widest := 0.0
	for card in Progression.CARD_TEXT:
		var size := font.get_multiline_string_size(Progression.CARD_TEXT[card][1], HORIZONTAL_ALIGNMENT_LEFT, 159.0, 10)
		widest = maxf(widest, font.get_string_size(Progression.CARD_TEXT[card][1], HORIZONTAL_ALIGNMENT_LEFT, -1, 10).x)
		if size.x > 159.0 or size.y > 90.0:
			too_big[card] = size
	check("hud-card-descriptions-fit-when-wrapped", too_big.is_empty() and widest > 159.0, {"too_big": too_big, "widest_one_line_px": widest})

## The post office's Engineer preview drew a white square (Bao's play check): the texture was loaded inside _draw() and
## freed before it was rendered. The HUD now holds both previews, and no drawing function of the HUD loads a texture.
func hud_holds_what_it_draws() -> void:
	var src := FileAccess.get_file_as_string("res://ui/hud.gd")
	var loads_in_draw := []
	var current := ""
	for line in src.split("\n"):
		if line.begins_with("func "):
			current = line.trim_prefix("func ").split("(")[0]
		elif current in ["_draw_view", "_pose", "_engineer_greybox", "_text"] and "Art.texture(" in line.split("#")[0]:
			loads_in_draw.append(current + ": " + line.strip_edges())
	var held = game.hud.get("engineer_portrait")
	check("hud-holds-the-engineer-preview-it-draws", loads_in_draw.is_empty() and held != null and held.resource_path == "res://assets/art/engineer_sheet.png",
		{"texture_loads_in_draw_functions": loads_in_draw, "held": held.resource_path if held else null})

## E3: Light Boots adds 12 px/s to each courier's own speed.
func speed_card_builds_on_the_couriers_speed() -> void:
	var got := []
	for right in [false, true]:
		await menu_game()
		if right:
			send_key(KEY_RIGHT)
		enter_run()
		await ticks(1)
		var took: int = await take_card("pass_speed")
		got.append([game.player.kind, took, game.player.speed])
	check("E3-speed-card-adds-to-each-couriers-own-speed", got[0][1] > 0 and got[1][1] > 0 and is_equal_approx(got[0][2], 102.0) and is_equal_approx(got[1][2], 84.0),
		{"kind_levelups_speed": got})
