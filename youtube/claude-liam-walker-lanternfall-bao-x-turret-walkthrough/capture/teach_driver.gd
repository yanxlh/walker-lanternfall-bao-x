extends Node
## Film take driver for the teaching projects' release scene (Assignment 9 film), run in an isolated copy of
## teach/starter or teach/solution at the film's source revision. It opens res://scenes/release.tscn and presses the
## arrow keys through Input.parse_input_event, as a learner would: the enemy starts 5 tiles from the turret, which holds
## it; right, ten steps apart, takes it to 8.0 tiles, then 8.1; left takes it back to 6.1, then 6.0. No fixture.
##
##   godot --path . res://teach_main.tscn --write-movie <out>/take-<name>.avi --fixed-fps 30 -- <name> <out>/take-<name>-log.jsonl
##
## In physics steps: right every 10 steps from 60 (30 presses, 5.0 to 8.0 tiles); right at 420 (8.1); left every 10
## steps from 560 (20 presses, back to 6.1); left at 820 (6.0); end at 960. One log row per rendered frame.

var take := ""
var scene
var step := 0
var frame := -1
var log_file: FileAccess
var events: Array = []
var held := false        # this iteration is held: the window cannot draw (see _hold_for_window)
var held_frame := -1

class Hook extends Node:
	var on_step: Callable
	func _physics_process(_d: float) -> void:
		on_step.call()

func _ready() -> void:
	# No real keyboard reaches the take: an unfocusable window ignores OS key input; the parsed events still arrive.
	DisplayServer.window_set_flag(DisplayServer.WINDOW_FLAG_NO_FOCUS, true)
	var args := OS.get_cmdline_user_args()
	take = args[0]
	log_file = FileAccess.open(args[1], FileAccess.WRITE)
	scene = load("res://scenes/release.tscn").instantiate()
	scene.process_mode = Node.PROCESS_MODE_PAUSABLE   # paused while the window cannot draw; the driver is ALWAYS
	add_child(scene)
	var layer := CanvasLayer.new()
	layer.layer = 100
	var label := Label.new()
	label.text = "Real engine capture of teach/%s · scripted input · the release scene, arrow keys only" % take.split("-")[0]
	label.position = Vector2(8, 344)
	label.add_theme_font_size_override("font_size", 8)
	label.add_theme_color_override("font_color", Color(1, 0.95, 0.8, 0.9))
	layer.add_child(label)
	add_child(layer)
	var hook := Hook.new()
	hook.process_physics_priority = -100
	hook.on_step = _drive
	add_child(hook)
	process_priority = 100000
	process_mode = Node.PROCESS_MODE_ALWAYS

func _key(code: Key, name: String) -> void:
	for pressed in [true, false]:
		var ev := InputEventKey.new()
		ev.physical_keycode = code
		ev.keycode = code
		ev.pressed = pressed
		Input.parse_input_event(ev)
	events.append("key " + name)

## Movie Maker writes one frame per engine iteration, but macOS does not let a window draw while it is occluded, and the
## writer then repeats the last picture (the first turrets take froze that way from frame 520 on). So the window is
## asked once per iteration, at its first physics step, whether it can draw. While it cannot, the whole tree is paused,
## the driver does not step, and the frame's log row says "stale"; tools/clean_take.py drops those frames, and the
## remaining rows are compared with the dry run. Dry runs draw nothing, so they never hold.
func _hold_for_window() -> bool:
	if DisplayServer.get_name() == "headless":
		return false
	var it := Engine.get_process_frames()
	if it != held_frame:
		held_frame = it
		held = not DisplayServer.window_can_draw()
		get_tree().paused = held
	return held

func _drive() -> void:
	if _hold_for_window():
		return
	if (step >= 60 and step < 360 and (step - 60) % 10 == 0) or step == 420:
		_key(KEY_RIGHT, "Right")
	if (step >= 560 and step < 760 and (step - 560) % 10 == 0) or step == 820:
		_key(KEY_LEFT, "Left")
	Input.flush_buffered_events()
	step += 1
	if step > 960 and log_file:
		log_file.close()
		log_file = null
		get_tree().quit()

func _process(_d: float) -> void:
	if log_file == null:
		return
	frame += 1
	if held:
		log_file.store_line(JSON.stringify({"frame": frame, "stale": true}))
		log_file.flush()
		return
	log_file.store_line(JSON.stringify({"frame": frame, "step": step, "tick": scene.tick_count, "tenths": scene.moved_tenths,
		"tiles": snappedf(scene.tiles_between(scene.turrets[0].position, scene.moved.position), 0.0001),
		"held": scene.held(0), "state": scene.state_of(0), "events": events}))
	log_file.flush()
	events = []
