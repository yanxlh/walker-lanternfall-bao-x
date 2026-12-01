extends SceneTree
func _init() -> void:
	print("angle_difference(0, 3.5) = ", angle_difference(0.0, 3.5))
	print("angle_difference(deg_to_rad(179), deg_to_rad(-179)) deg = ", rad_to_deg(angle_difference(deg_to_rad(179.0), deg_to_rad(-179.0))))
	print("wrapf(4.0, -PI, PI) = ", wrapf(4.0, -PI, PI))
	print("rotate_toward(0, 3, 0.1) = ", rotate_toward(0.0, 3.0, 0.1))
	print("Vector2.distance_to = ", Vector2(0, 0).distance_to(Vector2(144, 0)))
	print("Vector2.angle = ", Vector2(0, 1).angle())
	print("has Engine.get_physics_frames: ", Engine.get_physics_frames() >= 0)
	print("ClassDB AnimationNodeStateMachine: ", ClassDB.class_exists("AnimationNodeStateMachine"), " StateMachine: ", ClassDB.class_exists("StateMachine"), " BehaviorTree: ", ClassDB.class_exists("BehaviorTree"))
	quit()
