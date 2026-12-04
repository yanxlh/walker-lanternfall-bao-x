extends SceneTree
## Assignment 9: screenshots of the post office screen with each courier selected, windowed (a headless run draws
## nothing). Made to reproduce Bao's white square in the Engineer preview (4 December 2026).
## Usage: Godot --path godot --resolution 1280x720 --script res://tests/capture_menu_couriers.gd -- <out-dir>
var out := ""
func _initialize() -> void:
	out = OS.get_cmdline_user_args()[0]
	call_deferred("_main")
func key(code: Key) -> void:
	for pressed in [true, false]:
		var ev := InputEventKey.new()
		ev.physical_keycode = code
		ev.keycode = code
		ev.pressed = pressed
		Input.parse_input_event(ev)
	Input.flush_buffered_events()
func shot(name: String) -> void:
	for i in 10:
		await process_frame
	await RenderingServer.frame_post_draw
	root.get_viewport().get_texture().get_image().save_png(out + "/" + name + ".png")
func _main() -> void:
	var game = load("res://game/main.tscn").instantiate()
	root.add_child(game)
	await shot("menu-courier")
	key(KEY_RIGHT)
	await shot("menu-engineer")
	var tex = load("res://assets/art/engineer_sheet.png")
	print("engineer tex: ", tex, " size ", tex.get_size() if tex else null, " class ", tex.get_class() if tex else null)
	var pc = load("res://assets/art/pc_sheet.png")
	print("pc tex: ", pc.get_size(), " ", pc.get_class())
	quit()
