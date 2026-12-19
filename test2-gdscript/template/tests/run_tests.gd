extends SceneTree

## Runs every res://tests/test_*.gd file: each method named test_* is one test.
## A test passes when it made at least one assertion and none failed.
## Prints one PASS/FAIL line per test, then "RESULT: <passed> passed, <failed> failed".

func _init() -> void:
	var passed := 0
	var failed := 0
	var dir := DirAccess.open("res://tests")
	var files: Array[String] = []
	for f in dir.get_files():
		if f.begins_with("test_") and f.ends_with(".gd") and f != "test_case.gd":
			files.append(f)
	files.sort()
	for f in files:
		var script = load("res://tests/" + f)
		if script == null or not script.can_instantiate():
			print("FAIL %s: could not load" % f)
			failed += 1
			continue
		var names: Array[String] = []
		for m in script.get_script_method_list():
			if String(m["name"]).begins_with("test_") and not names.has(m["name"]):
				names.append(m["name"])
		names.sort()
		for n in names:
			var tc = script.new()
			tc.call(n)
			if tc.asserts > 0 and tc.failures.is_empty():
				passed += 1
				print("PASS %s::%s" % [f, n])
			else:
				failed += 1
				var why := "no assertions ran" if tc.asserts == 0 else "; ".join(tc.failures)
				print("FAIL %s::%s: %s" % [f, n, why])
	print("RESULT: %d passed, %d failed" % [passed, failed])
	quit(0 if failed == 0 else 1)
