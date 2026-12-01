extends SceneTree
func _init() -> void:
	var n := Node.new()
	var held = n
	n.free()
	print("freed: held == null -> ", held == null, ", held != null -> ", held != null, ", is_instance_valid -> ", is_instance_valid(held))
	var m := Node.new()
	var later = m
	m.queue_free()
	print("queued, same frame: later != null -> ", later != null, ", is_instance_valid -> ", is_instance_valid(later))
	await process_frame
	await process_frame
	print("queued, next frame: later != null -> ", later != null, ", is_instance_valid -> ", is_instance_valid(later))
	quit()
