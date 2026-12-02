extends Node2D
## The tutorial's scenarios: press a number to open one, Esc in a scenario to come back.

const SCENES := {KEY_1: "deploy", KEY_2: "target", KEY_3: "damage", KEY_4: "release"}

func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo and SCENES.has(event.physical_keycode):
		get_tree().change_scene_to_file("res://scenes/%s.tscn" % SCENES[event.physical_keycode])

func _draw() -> void:
	var font := ThemeDB.fallback_font
	var lines := ["Lanternfall turret tutorial", "1  deploy: the Engineer's deploy condition (X1)", "2  target: choosing a target (X2)",
		"3  damage: shot damage with the cards (X3)", "4  release: letting a target go (X5)"]
	for i in lines.size():
		draw_string(font, Vector2(40, 60 + i * 28), lines[i], HORIZONTAL_ALIGNMENT_LEFT, -1, 18 if i == 0 else 13)
