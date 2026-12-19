extends "res://tests/test_case.gd"

## Visible tests. NOT exhaustive: the doc comments in domain/*.gd are the spec.


func test_apply_bps_half_rounds_up() -> void:
	assert_eq(Money.apply_bps(15, 5000), 8, "7.5 cents")


func test_value_new_car_no_mileage() -> void:
	var c := Car.new("a", "Rondo", 2026, 2000000, 0)
	assert_eq(Depreciation.value_cents(c, 2026), 2000000, "age 0")


func test_value_one_year() -> void:
	var c := Car.new("a", "Rondo", 2025, 2000000, 0)
	assert_eq(Depreciation.value_cents(c, 2026), 1700000, "15 % off")


func test_buy_then_sell_at_value() -> void:
	var g := Garage.new(5000000)
	var c := Car.new("a", "Rondo", 2025, 2000000, 0)
	assert_eq(g.buy(c, 1500000)["ok"], true, "buy")
	var r := g.sell("a", 1700000, 2026)
	assert_eq(r["ok"], true, "sell ok")
	assert_eq(r["profit_cents"], 200000, "profit")
	assert_eq(g.cash_cents, 5200000, "cash")
	assert_true(g.audit(), "audit")


func test_sell_unknown_car() -> void:
	var g := Garage.new(100)
	assert_eq(g.sell("nope", 10, 2026)["error"], "unknown_car", "unknown")
