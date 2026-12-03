extends "res://tests/turret_fixture.gd"
## Assignment 9: the turret's timing rules R4, R5 and R6 (end of cooldown) at the rate the run is pinned to: run at
## --fixed-fps 30, 60 and 144 (F3, F4). Fixtures as in turret_fixture.gd, plus: the barrel's starting angle set for
## the seam case, and the two damage-card flags set directly (the cards themselves arrive with deploying).

var rate := 0

func run() -> void:
	rate = await measured_fps()
	suite = "turret_timing_%dfps" % rate
	await setup_game()
	await turning()
	await seam()
	await shot_interval()
	await damage_per_card()
	await target_lost_in_cooldown()
	await new_target_in_cooldown()
	completed = true

## The render rate this run is pinned to: the median process delta is 1 / N under --fixed-fps N.
func measured_fps() -> int:
	var deltas := []
	for i in 9:
		await process_frame
		deltas.append(root.get_process_delta_time())
	deltas.sort()
	return roundi(1.0 / deltas[4])

## R4: at most 4 degrees per tick, the short way round; R5: it fires once the aim error is 6 degrees or less.
func turning() -> void:
	fresh()
	enemy("A", at_tiles(4, 90))
	await ticks(21)
	var want := []
	for k in range(1, 22):
		want.append(4.0 * mini(k, 21))
	var got := column("angle", 1, 21)
	var same := true
	for i in want.size():
		same = same and is_equal_approx(float(got[i]), want[i])
	check("R4-turns-4-degrees-per-tick-at-%dfps" % rate, same, {"angles": got})
	check("R5-fires-when-within-6-degrees-at-%dfps" % rate, not shots.is_empty() and shots[0]["tick"] == 21 and column("state", 1, 20).count("Track") == 20,
		{"shots": _shot_rows(), "angle_at_shot": turret_at(21).get("angle")})
	fresh()
	enemy("B", at_tiles(4, -170))
	await ticks(1)
	check("R4-turns-the-short-way-at-%dfps" % rate, is_equal_approx(float(turret_at(1).get("angle", INF)), -4.0), {"tick1": turret_at(1)})

## F3: the aim error wraps at +-180 degrees.
func seam() -> void:
	var s = fresh()
	s.brain.angle = deg_to_rad(175.0)
	enemy("C", at_tiles(4, -179))
	await ticks(1)
	check("R5-within-6-degrees-across-the-seam-fires-before-the-barrel-crosses-at-%dfps" % rate,
		shots.size() == 1 and shots[0]["tick"] == 1 and is_equal_approx(float(turret_at(1).get("angle", INF)), 179.0), {"shots": _shot_rows(), "tick1": turret_at(1)})
	var t = fresh()
	t.brain.angle = deg_to_rad(179.0)
	enemy("A", at_tiles(4, -179))
	await ticks(1)
	check("R4-2-degrees-across-the-seam-fires-at-once-at-%dfps" % rate, shots.size() == 1 and shots[0]["tick"] == 1 and is_equal_approx(float(turret_at(1).get("angle", INF)), -179.0),
		{"shots": _shot_rows(), "tick1": turret_at(1)})
	fresh()
	enemy("B", at_tiles(4, 180))
	await ticks(45)
	check("R4-half-turn-fires-within-45-ticks-at-%dfps" % rate, not shots.is_empty() and shots[0]["tick"] <= 45, {"shots": _shot_rows()})

## R5 and F4: 45 ticks from shot to shot, whatever the render rate.
func shot_interval() -> void:
	fresh()
	enemy("A", at_tiles(4))
	await ticks(140)
	var at: Array = shots.map(func(s): return s["tick"])
	var frames: Array = []
	for i in range(1, shots.size()):
		frames.append(shots[i]["frame"] - shots[i - 1]["frame"])
	check("R5-45-ticks-between-shots-at-%dfps" % rate, at == [1, 46, 91, 136], {"shot_ticks": at, "rendered_frames_between": frames})
	check("R5-cooldown-then-track-at-%dfps" % rate, column("state", 2, 45).count("Cooldown") == 44 and turret_at(46).get("state") == "Fire",
		{"tick2": turret_at(2), "tick45": turret_at(45), "tick46": turret_at(46)})
	check("real-loop-one-tick-per-physics-step-at-%dfps" % rate, rows.map(func(r): return r["tick"]) == range(1, 141), {"rows": rows.size()})

## R5: 2 x (1 + 0.2 with card A + 0.3 with card B), read at the moment of firing.
func damage_per_card() -> void:
	var got := []
	for flags in [[false, false], [true, false], [false, true], [true, true]]:
		fresh()
		game.prog.turret_damage_a = flags[0]
		game.prog.turret_damage_b = flags[1]
		var e = enemy("A", at_tiles(4), "wraith", 100.0)
		await ticks(1)
		got.append([shots[0]["amount"] if not shots.is_empty() else null, 100.0 - e.hp])
	var want := [2.0, 2.4, 2.6, 3.0]
	var ok := true
	for i in 4:
		ok = ok and got[i][0] != null and is_equal_approx(got[i][0], want[i]) and is_equal_approx(got[i][1], want[i])
	check("R5-damage-2-2.4-2.6-3-at-%dfps" % rate, ok, {"shot_and_hp_lost": got, "want": want})
	fresh()
	var e = enemy("A", at_tiles(4), "wraith", 100.0)
	await ticks(10)
	game.prog.turret_damage_a = true
	await ticks(36)
	check("R5-damage-read-when-firing-at-%dfps" % rate, _shot_rows() == [[1, "A", 2.0], [46, "A", 2.4]] and is_equal_approx(100.0 - e.hp, 4.4),
		{"shots": _shot_rows(), "hp_lost": 100.0 - e.hp})

## R6: a target lost during Cooldown leaves the turret cooling down, then Idle.
func target_lost_in_cooldown() -> void:
	fresh()
	var e = enemy("A", at_tiles(4))
	await ticks(9)
	e.position = T0 + at_tiles(9)
	await ticks(40)
	check("R6-target-lost-in-cooldown-then-idle-at-%dfps" % rate,
		turret_at(9).get("target") == "A" and turret_at(10).get("target") == "" and column("state", 10, 45).count("Cooldown") == 36 and turret_at(46).get("state") == "Idle" and shots.size() == 1,
		{"tick9": turret_at(9), "tick10": turret_at(10), "tick45": turret_at(45), "tick46": turret_at(46), "shots": _shot_rows()})

## R6 (Revision 2): losing a target never resets or skips the cooldown, so a new target held during Cooldown, already
## in the barrel's line, is fired at 45 ticks after the last shot and not before.
func new_target_in_cooldown() -> void:
	fresh()
	enemy("A", at_tiles(3), "moth", 2.0)
	enemy("B", at_tiles(5), "wraith", 9999.0)
	await ticks(50)
	check("R6-new-target-in-cooldown-fires-no-earlier-at-%dfps" % rate,
		_shot_rows() == [[1, "A", 2.0], [46, "B", 2.0]] and turret_at(2).get("target") == "B" and turret_at(2).get("state") == "Cooldown",
		{"shots": _shot_rows(), "tick2": turret_at(2)})

func _shot_rows() -> Array:
	return shots.map(func(s): return [s["tick"], s["target"], s["amount"]])
