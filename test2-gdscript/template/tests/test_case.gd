extends RefCounted

## Base for test files. Strict equality: type AND value must match (null != 0).

var failures: Array[String] = []
var asserts := 0


func assert_eq(actual, expected, label: String = "") -> void:
	asserts += 1
	if typeof(actual) != typeof(expected) or actual != expected:
		failures.append("%s expected %s (%s), got %s (%s)" % [label, var_to_str(expected), type_string(typeof(expected)), var_to_str(actual), type_string(typeof(actual))])


func assert_true(cond, label: String = "") -> void:
	assert_eq(cond, true, label)
