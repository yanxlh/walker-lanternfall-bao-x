extends SceneTree
## Shared by the exercise checks. A check opens one scenario scene and lets it run on its own physics loop: one
## decision tick per physics step, at the rate --fixed-fps pins. Keys go in through Input.parse_input_event; the
## check reads what happens in the scene (a turret appears, which enemy a turret holds, how much HP is lost). It never
## calls the function you write. One PASS or FAIL line per assertion; under a FAIL, a hint; exit 1 on any failure.
## Setups the scene cannot make by itself (an enemy at an exact distance, a turret already on the field, a deploy
## cooldown still running) are set directly and named in each check.

var suite := "check"
var checks := 0
var failures := 0
var scene

func _initialize() -> void:
	call_deferred("_main")

func _main() -> void:
	await run()
	print("%s: %d checks, %d failures" % [suite, checks, failures])
	quit(1 if failures else 0)

func run() -> void:
	pass

## A fresh scenario, paused until setup() is done: nothing ticks until go() is called.
func open(scenario: String) -> void:
	if scene:
		scene.queue_free()
		await process_frame
	scene = load("res://scenes/%s.tscn" % scenario).instantiate()
	root.add_child(scene)
	scene.set_physics_process(false)

## Starts the scene's clock; the next physics step is its first tick.
func go() -> void:
	await physics_frame
	scene.set_physics_process(true)

func ticks(n: int) -> void:
	for i in n:
		await physics_frame

func press(code: Key) -> void:
	for pressed in [true, false]:
		var ev := InputEventKey.new()
		ev.physical_keycode = code
		ev.keycode = code
		ev.pressed = pressed
		Input.parse_input_event(ev)
	Input.flush_buffered_events()

func check(id: String, passed: bool, hint: String, observed: Dictionary = {}) -> void:
	checks += 1
	print(("PASS " if passed else "FAIL ") + id + " " + JSON.stringify(observed))
	if not passed:
		failures += 1
		print("  hint: " + hint)
