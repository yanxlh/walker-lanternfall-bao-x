extends "res://tests/harness.gd"
## Assignment 9: the teaching projects stay the game's technique. Reads teach/solution and teach/starter from disk
## (they are separate Godot projects, outside this one's res://) and checks:
## - the solution's turret_brain.gd and turret_deployer.gd are byte-identical to the game's;
## - the solution's tuning.gd carries the game's turret lines unchanged;
## - the starter differs from the solution only in its project name and the four functions the learner writes, and
##   each of those is a stub that returns the default the exercise plan names (no solution code in the starter);
## - every exercise check is the same file in both projects.

const SHARED := ["features/turrets/turret_brain.gd", "features/turrets/turret_deployer.gd"]
const LEARNER := {
	"features/turrets/turret_deployer.gd": {"can_deploy": "return false"},
	"features/turrets/turret_brain.gd": {"select_target": "return null", "should_release_target": "return false", "calculate_damage": "return 0.0"},
}
const CHECKS := ["check_base.gd", "check_deploy.gd", "check_target.gd", "check_damage.gd", "check_release.gd"]

var teach := ""

func read(rel: String) -> String:
	return FileAccess.get_file_as_string(teach + rel)

## The file's top-level blocks: each "func name(" with the lines up to the next top-level line, and everything else.
func blocks(src: String) -> Dictionary:
	var out := {"": PackedStringArray()}
	var current := ""
	for line in src.split("\n"):
		if line.begins_with("func "):
			current = line.trim_prefix("func ").split("(")[0]
			out[current] = PackedStringArray([line])
		elif line != "" and not line.begins_with("\t") and not line.begins_with("#"):
			current = ""
			out[""].append(line)
		elif current == "" or line.begins_with("#"):
			if not line.begins_with("##"):
				out[""].append(line)
			current = "" if line.begins_with("#") else current
		else:
			out[current].append(line)
	return out

func body(lines: PackedStringArray) -> String:
	var kept := PackedStringArray()
	for l in lines.slice(1):
		var s := l.strip_edges()
		if s != "" and not s.begins_with("#"):
			kept.append(s)
	return "\n".join(kept)

func run() -> void:
	suite = "teach_sync"
	teach = ProjectSettings.globalize_path("res://").path_join("../teach/")
	for rel in SHARED:
		var game := FileAccess.get_file_as_string("res://" + rel)
		var sol := read("solution/" + rel)
		check("solution-%s-is-the-games" % rel.get_file(), game != "" and game == sol, {"game_bytes": game.length(), "solution_bytes": sol.length()})
	var game_tuning := FileAccess.get_file_as_string("res://features/tuning.gd")
	var start := game_tuning.find("## Turrets (Assignment 9")
	var end := game_tuning.find("## Couriers on the post office screen")
	var block := game_tuning.substr(start, end - start).strip_edges()
	check("solution-tuning-carries-the-games-turret-lines", start >= 0 and block in read("solution/features/tuning.gd") and block in read("starter/features/tuning.gd"),
		{"block_lines": block.split("\n").size()})
	var only_learner := true
	var stubs := {}
	for rel in LEARNER:
		var sol: Dictionary = blocks(read("solution/" + rel))
		var sta: Dictionary = blocks(read("starter/" + rel))
		for name in sol:
			if name in LEARNER[rel]:
				stubs[name] = body(sta.get(name, PackedStringArray([""])))
			elif "\n".join(sol[name]) != "\n".join(sta.get(name, PackedStringArray())):
				only_learner = false
				stubs["differs:" + rel.get_file() + ":" + (name if name != "" else "(top level)")] = true
	var stubbed := true
	for rel in LEARNER:
		for name in LEARNER[rel]:
			stubbed = stubbed and stubs.get(name, "") == LEARNER[rel][name]
	check("starter-differs-only-in-the-learners-functions", only_learner, {"found": stubs})
	check("starter-learner-functions-are-stubs", stubbed, {"bodies": stubs})
	var same_rest := true
	var differing := []
	for rel in ["features/tuning.gd", "sandbox/sandbox.gd", "sandbox/index.gd", "scenes/index.tscn", "scenes/deploy.tscn", "scenes/target.tscn",
			"scenes/damage.tscn", "scenes/release.tscn"]:
		if read("solution/" + rel) != read("starter/" + rel) or read("solution/" + rel) == "":
			same_rest = false
			differing.append(rel)
	var sol_project := read("solution/project.godot").replace("solution", "starter")
	check("starter-scenes-and-sandbox-are-the-solutions", same_rest and sol_project == read("starter/project.godot"), {"differing": differing})
	var same_checks := true
	for c in CHECKS:
		same_checks = same_checks and read("solution/tests/" + c) != "" and read("solution/tests/" + c) == read("starter/tests/" + c)
	check("exercise-checks-identical-in-both-projects", same_checks, {"checks": CHECKS})
	completed = true
