extends "res://tests/turret_fixture.gd"
## Assignment 9: the F5 turret debug view (CHANGE-BRIEF D1) at --fixed-fps 60. F5 is pressed with
## Input.parse_input_event. The view draws nothing headless, so the checks read what it would draw: each turret's
## label (state and HP) and its target line, every tick, against the state the rule suites assert.
## Whether it is readable over a dense wave is a human check.

func run() -> void:
	suite = "turret_debug"
	await setup_game()
	fresh()
	var view = game.turret_debug
	var off_at_start: bool = not view.visible
	send_key(KEY_F5)
	var on_after_press: bool = view.visible
	var a = enemy("A", at_tiles(4, 90), "moth", 2.0)
	var a_at: Vector2 = a.position
	var seen := []
	for k in 30:
		await ticks(1)
		var t = game.turrets[0]
		seen.append([game.tick_count, view.labels()[0], view.line_end(t), t.brain.state_name(), t.hp])
	check("D1-off-at-start-and-F5-turns-it-on", off_at_start and on_after_press, {"off_at_start": off_at_start, "on_after_press": on_after_press})
	var mismatch := []
	for row in seen:
		if row[1] != "%s  HP %d" % [row[3], row[4]]:
			mismatch.append(row)
	check("D1-label-shows-the-state-and-hp-each-tick", mismatch.is_empty() and seen[0][1] == "Track  HP 6", {"first": seen[0], "mismatch": mismatch.slice(0, 3)})
	var line_ok: bool = seen[0][2] == a_at
	check("D1-line-ends-on-the-held-target", line_ok, {"tick1_line_end": seen[0][2]})
	var kill_tick: int = shots[0]["tick"] if not shots.is_empty() else 999
	var after_kill = seen.filter(func(r): return r[0] > kill_tick)
	check("D1-no-line-once-the-target-is-gone", kill_tick == 21 and not after_kill.is_empty() and after_kill.all(func(r): return r[2] == null) and not is_instance_valid(a),
		{"kill_tick": kill_tick, "rows_after": after_kill.size(), "first_after": after_kill[0] if not after_kill.is_empty() else null})
	send_key(KEY_F5)
	var off_after_second: bool = not view.visible
	send_key(KEY_F5)
	game.start_run(SEED)
	check("D1-second-press-turns-it-off-and-a-new-run-starts-off", off_after_second and not view.visible, {"off_after_second": off_after_second, "after_restart": view.visible})
	completed = true
