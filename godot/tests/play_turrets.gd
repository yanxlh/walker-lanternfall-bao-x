extends SceneTree
## Assignment 9 playtest launcher: the real main scene, played by hand, with the Turret Kit already taken at the
## start of every run (Enter, R), so turrets can be tried without waiting for the card. Nothing else differs from the
## game, and the game never loads this script. T deploys, F5 shows the turret debug view. Run windowed:
##   Godot --path godot --script res://tests/play_turrets.gd [-- --mounts 2]   (--mounts: Turret Mount cards, 0-2)

func _initialize() -> void:
	call_deferred("_main")

func _main() -> void:
	var mounts := 0
	var args := OS.get_cmdline_user_args()
	var at := args.find("--mounts")
	if at >= 0 and at + 1 < args.size():
		mounts = clampi(int(args[at + 1]), 0, 2)
	var game = load("res://game/main.tscn").instantiate()
	root.add_child(game)
	game.run_started.connect(func():
		game.prog.apply("turret_kit")
		for i in mounts:
			game.prog.apply("turret_mount"))
	print("play_turrets: Turret Kit taken at the start of every run, %d Turret Mount card(s); T deploys, F5 debug view" % mounts)
