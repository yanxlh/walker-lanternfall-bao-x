extends CanvasLayer
## All on-screen text and bars. Every event that has a sound also has a visual here or on the sprite.

const GameState = preload("res://game/game_state.gd")
const Tuning = preload("res://features/tuning.gd")
const Progression = preload("res://features/progression/progression.gd")
const PlayerScript = preload("res://features/player/player.gd")
const Art = preload("res://features/art.gd")

const W := 640.0
const H := 360.0
const LEVELUP_PORTRAIT_RECT := Rect2(8, H - 104, 96, 96)
const INK := Color("#14121C")
const CREAM := Color("#FFF1C9")
const GOLD := Color("#F2B84B")
const RED := Color("#B5523B")
const MIST := Color("#C7D0E0")

var session
var view: Control
var card_cursor := 0
var portrait: Texture2D
## Held for the post office screen: a texture loaded inside _draw() and not kept is freed before it is rendered,
## and draws as a white square (Bao's play check, 4 December 2026).
var engineer_portrait: Texture2D
var _lines := PackedStringArray()

func setup(s) -> void:
	session = s
	layer = 10
	view = Control.new()
	view.size = Vector2(W, H)
	view.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(view)
	view.draw.connect(_draw_view)
	portrait = Art.texture(Art.PC_SHEET)
	engineer_portrait = Art.texture(Art.ENGINEER_SHEET)
	s.state.changed.connect(_on_state_changed)

func _on_state_changed(_from: int, to: int) -> void:
	if to == GameState.LEVELUP:
		card_cursor = 0

func _process(_d: float) -> void:
	view.queue_redraw()

func move_card(delta: int) -> void:
	card_cursor = wrapi(card_cursor + delta, 0, maxi(1, session.offered.size()))

## Text currently on screen; rebuilt from state so tests can read it without drawing.
func lines() -> PackedStringArray:
	_lines = PackedStringArray()
	var st: int = session.state.current
	_lines.append("MUSIC %s  SFX %s  [M/9/0]" % ["off" if _muted("Music") or _muted("Master") else "on", "off" if _muted("SFX") or _muted("Master") else "on"])
	if st == GameState.MENU:
		_lines.append_array(["LANTERNFALL", "Survive the fog for 3:00", "Move: WASD / arrows / left stick", "Enter / A to start"])
		# E1: the post office's courier choice, with the chosen courier's starting weapon and specialty.
		var c: Dictionary = Tuning.COURIERS[session.courier_kind]
		_lines.append("<  %s  >   left / right to choose" % c["name"])
		_lines.append("%s · %s · %d HP" % [c["weapon"], c["specialty"], int(c["hp"])])
		return _lines
	var secs: int = session.tick_count / Tuning.TICK_HZ
	_lines.append("%d:%02d" % [secs / 60, secs % 60])
	_lines.append("HP %d/%d" % [session.player.hp, session.player.max_hp])
	_lines.append("Lv %d   XP %d/%d" % [session.prog.level, session.prog.xp, session.prog.xp_needed()])
	_lines.append("Kills %d" % session.kills)
	if session.prog.evolved_sunflare:
		_lines.append("Sunflare Lighthouse")
	else:
		_lines.append("Beam %d/3  Moths %d/3" % [session.prog.beam_level, session.prog.moth_level])
	if session.prog.turret_unlocked:
		_lines[-1] += "   " + turret_status()
	if session.banner_ticks > 0 and st == GameState.PLAYING:
		_lines.append("SUNFLARE LIGHTHOUSE")
	match st:
		GameState.LEVELUP:
			for i in session.offered.size():
				var t: Array = Progression.CARD_TEXT[session.offered[i]]
				_lines.append("[%d] %s — %s" % [i + 1, session.prog.card_title(session.offered[i]), t[1]])
		GameState.PAUSED:
			_lines.append("PAUSED — Esc/P resume · R restart")
		GameState.LOST:
			_lines.append("The lamp went out — %d:%02d" % [secs / 60, secs % 60])
			_lines.append("R / Y to retry")
		GameState.WON:
			_lines.append("3:00 — The fog lifts")
			_lines.append("R / Y to play again")
	return _lines

## Shown once deploying is unlocked: how many turrets are up, and whether T deploys now.
func turret_status() -> String:
	var d = session.deployer
	var cap: int = session.prog.turret_cap()
	var n: int = session.turrets.size()
	var now := "T ready" if n < cap and d.cooldown == 0 else ("full" if n >= cap else "T in %.1fs" % (d.cooldown / float(Tuning.TICK_HZ)))
	return "Turrets %d/%d · %s" % [n, cap, now]

func _muted(bus: String) -> bool:
	var i := AudioServer.get_bus_index(bus)
	return i >= 0 and AudioServer.is_bus_mute(i)

func _text(pos: Vector2, s: String, size := 12, color := CREAM, align := HORIZONTAL_ALIGNMENT_LEFT, width := -1.0) -> void:
	view.draw_string(ThemeDB.fallback_font, pos, s, align, width, size, color)

func levelup_particle_anchor() -> Vector2:
	# Same torso origin used by the world sprite, mapped into the UI portrait.
	return view.get_transform() * (LEVELUP_PORTRAIT_RECT.position + PlayerScript.SPRITE_ORIGIN * LEVELUP_PORTRAIT_RECT.size / 32.0)

## The Engineer's greybox, drawn only if its art is missing: the same shapes the courier draws.
func _engineer_greybox(rect: Rect2) -> void:
	var u := rect.size.x / 32.0
	var o := rect.position + Vector2(16, 23) * u
	view.draw_rect(Rect2(o + Vector2(-5, -6) * u, Vector2(10, 12) * u), Color("#E8A12B"))
	view.draw_rect(Rect2(o + Vector2(-4, -5) * u, Vector2(8, 6) * u), Color("#3A3D44"))
	view.draw_rect(Rect2(o + Vector2(-9, -2) * u, Vector2(4, 5) * u), Color("#5A4A3A"))
	view.draw_circle(o + Vector2(0, -12) * u, 6 * u, Color("#E0C9A6"))
	view.draw_rect(Rect2(o + Vector2(-6, -19) * u, Vector2(12, 5) * u), Color("#F2C230"))
	view.draw_line(o + Vector2(-2, 6) * u, o + Vector2(-2, 11) * u, INK, 2.0 * u)
	view.draw_line(o + Vector2(2, 6) * u, o + Vector2(2, 11) * u, INK, 2.0 * u)

## A pose cell from the courier in play (or `sheet`, for the post office screen).
func _pose(p: String, rect: Rect2, sheet: Texture2D = null) -> void:
	var tex: Texture2D = sheet if sheet else (session.player.sheet if session.player.sheet else null)
	if tex == null and session.player.kind != "courier":
		_engineer_greybox(rect)
		return
	if tex:
		var i := PlayerScript.POSES.find(p)
		view.draw_texture_rect_region(tex, rect, Rect2(i * 32, 0, 32, 32))
		return
	if portrait:
		var i := PlayerScript.POSES.find(p)
		view.draw_texture_rect_region(portrait, rect, Rect2(i * 32, 0, 32, 32))

func _draw_view() -> void:
	var l := lines()
	var st: int = session.state.current
	_text(Vector2(0, 14), l[0], 9, MIST, HORIZONTAL_ALIGNMENT_RIGHT, W - 6)
	if st == GameState.MENU:
		view.draw_rect(Rect2(0, 0, W, H), Color(INK, 0.55))
		_pose("turn_front", Rect2(W / 2 - 48, 70, 96, 96), portrait if session.courier_kind == "courier" else engineer_portrait)
		_text(Vector2(0, 200), l[1], 32, GOLD, HORIZONTAL_ALIGNMENT_CENTER, W)
		_text(Vector2(0, 222), l[2], 12, CREAM, HORIZONTAL_ALIGNMENT_CENTER, W)
		_text(Vector2(0, 240), l[3], 10, MIST, HORIZONTAL_ALIGNMENT_CENTER, W)
		_text(Vector2(0, 266), l[5], 13, GOLD, HORIZONTAL_ALIGNMENT_CENTER, W)
		_text(Vector2(0, 282), l[6], 10, CREAM, HORIZONTAL_ALIGNMENT_CENTER, W)
		_text(Vector2(0, 314), l[4], 14, GOLD, HORIZONTAL_ALIGNMENT_CENTER, W)
		return
	var p = session.player
	if p.iframes > Tuning.IFRAME_TICKS - 10:
		view.draw_rect(Rect2(0, 0, W, H), Color(RED, 0.22))
	view.draw_rect(Rect2(8, 8, 120, 10), Color(INK, 0.8))
	view.draw_rect(Rect2(8, 8, 120.0 * p.hp / p.max_hp, 10), RED)
	_text(Vector2(10, 30), l[2], 10)
	_text(Vector2(0, 20), l[1], 16, CREAM, HORIZONTAL_ALIGNMENT_CENTER, W)
	_text(Vector2(10, 44), l[3] + "   " + l[4], 10, MIST)
	_text(Vector2(10, 58), l[5], 10, GOLD)
	var prog = session.prog
	view.draw_rect(Rect2(0, H - 6, W, 6), Color(INK, 0.8))
	view.draw_rect(Rect2(0, H - 6, W * float(prog.xp) / prog.xp_needed(), 6), GOLD)
	if session.banner_ticks > 0 and st == GameState.PLAYING:
		view.draw_rect(Rect2(0, 120, W, 40), Color(INK, 0.7))
		_text(Vector2(0, 148), "SUNFLARE LIGHTHOUSE", 22, GOLD, HORIZONTAL_ALIGNMENT_CENTER, W)
	match st:
		GameState.LEVELUP:
			view.draw_rect(Rect2(0, 0, W, H), Color(INK, 0.6))
			_text(Vector2(0, 70), "LEVEL UP — choose one", 18, GOLD, HORIZONTAL_ALIGNMENT_CENTER, W)
			for i in session.offered.size():
				var r := Rect2(40 + i * 195, 90, 175, 190)
				var t: Array = Progression.CARD_TEXT[session.offered[i]]
				view.draw_rect(r, CREAM if i != card_cursor else GOLD)
				view.draw_rect(r, INK, false, 2.0)
				_text(r.position + Vector2(8, 22), "[%d]" % (i + 1), 12, INK)
				_text(r.position + Vector2(8, 60), session.prog.card_title(session.offered[i]), 13, INK, HORIZONTAL_ALIGNMENT_LEFT, r.size.x - 16)
				# Wrapped to the card's width (Assignment 9): seven descriptions are wider than one line.
				view.draw_multiline_string(ThemeDB.fallback_font, r.position + Vector2(8, 90), t[1], HORIZONTAL_ALIGNMENT_LEFT,
					r.size.x - 16, 10, -1, INK)
			_pose("levelup", LEVELUP_PORTRAIT_RECT)
		GameState.PAUSED:
			view.draw_rect(Rect2(0, 0, W, H), Color(INK, 0.6))
			_text(Vector2(0, 180), "PAUSED", 28, GOLD, HORIZONTAL_ALIGNMENT_CENTER, W)
			_text(Vector2(0, 210), "Esc/P resume · R restart · M/9/0 audio", 11, CREAM, HORIZONTAL_ALIGNMENT_CENTER, W)
		GameState.LOST, GameState.WON:
			var won := st == GameState.WON
			if won:
				# P9: the fog lifts — the screen washes towards mist while the camera pulls back
				view.draw_rect(Rect2(0, 0, W, H), Color(MIST, 0.45 * session.camera.fog_lift()))
				view.draw_rect(Rect2(0, 44, W, 262), Color(INK, 0.55))
			else:
				view.draw_rect(Rect2(0, 0, W, H), Color(INK, 0.65))
			_pose("victory" if won else "defeat", Rect2(W / 2 - 64, 60, 128, 128))
			_text(Vector2(0, 220), l[-2], 22, GOLD if won else CREAM, HORIZONTAL_ALIGNMENT_CENTER, W)
			_text(Vector2(0, 246), "Kills %d · Level %d" % [session.kills, prog.level], 12, MIST, HORIZONTAL_ALIGNMENT_CENTER, W)
			_text(Vector2(0, 280), l[-1], 14, GOLD, HORIZONTAL_ALIGNMENT_CENTER, W)
