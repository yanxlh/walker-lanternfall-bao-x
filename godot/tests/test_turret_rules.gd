extends "res://tests/turret_fixture.gd"
## Assignment 9: the turret's observable rules R1, R2, R3, R6, R8, R9 and R10 (CHANGE-BRIEF), through the real main
## scene and its own physics loop at --fixed-fps 60, seeded run 7270. Fixtures as in turret_fixture.gd. Tick k of a
## case is the k-th tick after fresh(); one tile is 24 px; the turret starts with its barrel at 0 degrees.

func run() -> void:
	suite = "turret_rules"
	await setup_game()
	await acquire()
	await hysteresis()
	await selection()
	await lost_target()
	await reads_only()
	await contact()
	await frozen_outside_playing()
	completed = true

## R1: Idle -> Track on the first tick a living enemy is within 6 tiles, the boundary included.
func acquire() -> void:
	fresh()
	enemy("A", Vector2(144, 0))
	await ticks(1)
	check("R1-acquires-at-exactly-6-tiles", turret_at(1).get("target") == "A" and turret_at(1).get("state") != "Idle", {"tick1": turret_at(1)})
	fresh()
	var b = enemy("B", Vector2(144.5, 0))
	await ticks(3)
	check("R1-idle-just-beyond-6-tiles", column("state", 1, 3) == ["Idle", "Idle", "Idle"] and column("target", 1, 3) == ["", "", ""],
		{"states": column("state", 1, 3)})
	b.position = T0 + Vector2(144, 0)
	await ticks(1)
	check("R1-switches-on-the-first-tick-in-range", turret_at(3).get("state") == "Idle" and turret_at(4).get("target") == "B" and turret_at(4).get("state") != "Idle",
		{"tick3": turret_at(3), "tick4": turret_at(4)})

## R2: once held, a target is kept up to and on 8 tiles and released beyond; no flicker around 6 tiles (F1).
func hysteresis() -> void:
	fresh()
	var a = enemy("A", at_tiles(5))
	await ticks(1)
	a.position = T0 + at_tiles(7)
	await ticks(1)
	a.position = T0 + at_tiles(8)
	await ticks(1)
	check("R2-keeps-target-at-7-and-exactly-8-tiles", column("target", 1, 3) == ["A", "A", "A"], {"targets": column("target", 1, 3)})
	a.position = T0 + at_tiles(8.1)
	await ticks(1)
	check("R2-releases-beyond-8-tiles-within-one-tick", turret_at(4).get("target") == "", {"tick4": turret_at(4)})
	await ticks(50)
	check("R2-idle-once-the-fire-cooldown-ends", turret_at(54).get("state") == "Idle" and turret_at(54).get("target") == "", {"tick54": turret_at(54)})
	fresh()
	var c = enemy("C", at_tiles(5.9))
	for k in 120:
		c.position = T0 + at_tiles(5.9 if k % 2 == 0 else 6.1)
		await ticks(1)
	check("R2-held-enemy-between-5.9-and-6.1-tiles-never-flips-to-idle", column("target", 1, 120).count("C") == 120 and not ("Idle" in column("state", 1, 120)),
		{"states_seen": _distinct(column("state", 1, 120)), "targets_seen": _distinct(column("target", 1, 120))})
	fresh()
	var d = enemy("D", at_tiles(6.1))
	for k in 120:
		d.position = T0 + at_tiles(6.1 if k % 2 == 0 else 7.9)
		await ticks(1)
	check("R2-idle-enemy-between-6.1-and-7.9-tiles-never-acquired", column("state", 1, 120).count("Idle") == 120 and shots.is_empty(),
		{"states_seen": _distinct(column("state", 1, 120))})

## R3: the nearest living enemy within 6 tiles; on equal distance, the one spawned first.
func selection() -> void:
	fresh()
	enemy("far", at_tiles(5))
	enemy("near", at_tiles(3, 90))
	await ticks(1)
	check("R3-nearest-in-range", turret_at(1).get("target") == "near", {"tick1": turret_at(1)})
	fresh()
	enemy("out", at_tiles(6.5))
	enemy("in", at_tiles(5.5, 180))
	await ticks(1)
	check("R3-ignores-a-nearer-to-the-courier-but-out-of-range-enemy", turret_at(1).get("target") == "in", {"tick1": turret_at(1)})
	fresh()
	enemy("right", Vector2(96, 0))
	enemy("left", Vector2(-96, 0))
	await ticks(1)
	var first: String = turret_at(1).get("target")
	fresh()
	enemy("left", Vector2(-96, 0))
	enemy("right", Vector2(96, 0))
	await ticks(1)
	check("R3-tie-goes-to-the-first-spawned", first == "right" and turret_at(1).get("target") == "left",
		{"right-first": first, "left-first": turret_at(1).get("target")})

## R6: a target that dies is dropped; the turret picks a new one on the next tick or goes idle (F2: the freed one is
## never read, or run-test.sh fails the run on the SCRIPT ERROR).
func lost_target() -> void:
	fresh()
	var a = enemy("A", at_tiles(3), "moth", 2.0)
	enemy("B", at_tiles(5, 30))
	await ticks(2)
	check("R6-own-shot-kills-the-target", not shots.is_empty() and shots[0]["tick"] == 1 and shots[0]["target"] == "A" and not is_instance_valid(a),
		{"shots": _shot_rows()})
	check("R6-new-target-on-the-next-tick", turret_at(2).get("target") == "B", {"tick2": turret_at(2)})
	fresh()
	var c = enemy("C", at_tiles(3, 90))
	await ticks(3)
	var before := turret_at(3)
	game.damage(c, 99999.0)
	await ticks(1)
	check("R6-idle-when-the-target-dies-and-none-is-left", before.get("state") == "Track" and turret_at(4).get("state") == "Idle" and turret_at(4).get("target") == "",
		{"tick3": before, "tick4": turret_at(4)})
	await ticks(2)
	check("R6-freed-target-not-read", turret_at(6).get("state") == "Idle" and not is_instance_valid(c), {"tick6": turret_at(6)})

## R9: the turret reads enemies and never writes them or game state; its shots deal damage only through damage().
func reads_only() -> void:
	fresh()
	var h = enemy("H", at_tiles(4), "wraith", 9999.0)
	var hits := [0]
	var transitions := []
	var on_hit := func(_p: Vector2): hits[0] += 1
	var on_change := func(from: int, to: int): transitions.append([from, to])
	game.weapon_hit.connect(on_hit)
	game.state.changed.connect(on_change)
	var hp0: float = h.hp
	var pos0: Vector2 = h.position
	await ticks(1)
	var courier0: Vector2 = game.player.position
	await ticks(99)
	game.weapon_hit.disconnect(on_hit)
	game.state.changed.disconnect(on_change)
	var dealt := 0.0
	for s in shots:
		dealt += s["amount"]
	check("R9-every-hit-is-a-turret-shot-through-damage", shots.size() == 3 and hits[0] == shots.size() and is_equal_approx(hp0 - h.hp, dealt),
		{"shots": _shot_rows(), "weapon_hit": hits[0], "hp_lost": hp0 - h.hp})
	check("R9-turret-moves-nothing", h.position == pos0 and game.turrets[0].position == T0 and game.player.position == courier0 and transitions.is_empty(),
		{"enemy": h.position, "turret": game.turrets[0].position, "courier": game.player.position, "transitions": transitions})
	var found := []
	var re := RegEx.create_from_string("session|\\bdamage\\(|queue_free|\\.hp\\b|state\\.go|GameState")
	for line in FileAccess.get_file_as_string("res://features/turrets/turret_brain.gd").split("\n"):
		var code := line.split("#")[0]
		if re.search(code) != null:
			found.append(line.strip_edges())
	check("R9-brain-holds-no-game-reference", found.is_empty(), {"lines": found})

## R10: touching enemies hurt the turret (moth 1, wraith 2), 48 ticks apart, and keep their path; at 0 HP it is removed.
func contact() -> void:
	fresh()
	enemy("M", Vector2.ZERO, "moth")
	await ticks(100)
	var drops := []
	for k in range(1, 101):
		var prev: int = Tuning.TURRET_HP if k == 1 else int(turret_at(k - 1).get("hp", 0))
		if int(turret_at(k).get("hp", 0)) < prev:
			drops.append([k, prev - int(turret_at(k).get("hp", 0))])
	check("R10-moth-hits-for-1-every-48-ticks", drops == [[1, 1], [49, 1], [97, 1]], {"drops": drops})
	var t = fresh()
	enemy("W", Vector2.ZERO, "wraith")
	await ticks(97)
	check("R10-wraith-hits-for-2", turret_at(1).get("hp") == 4 and turret_at(49).get("hp") == 2 and turret_at(96).get("hp") == 2, {"t1": turret_at(1), "t49": turret_at(49), "t96": turret_at(96)})
	check("R10-removed-at-0-hp", game.turrets.is_empty() and turret_at(97).is_empty(), {"turrets": game.turrets.size()})
	await ticks(1)
	check("R10-removed-turret-is-freed", not is_instance_valid(t))
	fresh()
	var w = enemy("walker", Vector2(-60, 0), "moth", 9999.0, false)
	var xs := []
	for k in 120:
		await ticks(1)
		xs.append(w.position)
	var off_path := []
	var step := Tuning.ENEMIES["moth"]["speed"] / float(Tuning.TICK_HZ)
	for k in xs.size():
		var want := T0 + Vector2(-60 + step * (k + 1), 0)
		if xs[k].distance_to(want) > 0.01:
			off_path.append([k + 1, xs[k], want])
	check("R10-enemy-keeps-its-path-over-the-turret", off_path.is_empty() and int(turret_at(120).get("hp", 0)) < Tuning.TURRET_HP,
		{"off_path": off_path.slice(0, 3), "turret_hp": turret_at(120).get("hp")})

## R8: no decision, no turning and no cooldown progress while PAUSED or LEVELUP.
func frozen_outside_playing() -> void:
	fresh()
	enemy("P", at_tiles(4, 60), "wraith", 9999.0)
	await ticks(10)
	var turning := turret_at(10)
	var shots_before := shots.size()
	send_key(KEY_P)
	await ticks(60)
	var paused_rows := rows.filter(func(r): return r["run"] == "paused")
	check("R8-paused-no-decision", paused_rows.size() == 60 and paused_rows.all(func(r): return r["tick"] == 10 and JSON.stringify(r["turrets"][0]) == JSON.stringify(turning)) and shots.size() == shots_before,
		{"paused_rows": paused_rows.size(), "tick10": turning})
	send_key(KEY_P)
	await ticks(1)
	check("R8-turning-resumes-where-it-stopped", turning.get("state") == "Track" and is_equal_approx(float(turret_at(11).get("angle", INF)), float(turning.get("angle", INF)) + Tuning.TURRET_TURN_DEG),
		{"tick10": turning, "tick11": turret_at(11)})
	await ticks(9)
	game.prog.add_xp(game.prog.xp_needed())
	await ticks(1)
	var cooling := turret_at(21)
	await ticks(60)
	var level_rows := rows.filter(func(r): return r["run"] == "levelup")
	check("R8-levelup-no-decision", level_rows.size() >= 60 and level_rows.all(func(r): return r["tick"] == 21 and JSON.stringify(r["turrets"][0]) == JSON.stringify(cooling)),
		{"levelup_rows": level_rows.size(), "tick21": cooling})
	send_key(KEY_1)
	await ticks(1)
	check("R8-cooldown-resumes-after-the-card", cooling.get("state") == "Cooldown" and turret_at(22).get("cooldown", -99) == cooling.get("cooldown", 0) - 1,
		{"tick21": cooling, "tick22": turret_at(22)})

func _distinct(values: Array) -> Array:
	var out := []
	for v in values:
		if not (v in out):
			out.append(v)
	return out

func _shot_rows() -> Array:
	return shots.map(func(s): return [s["tick"], s["target"], s["amount"]])
