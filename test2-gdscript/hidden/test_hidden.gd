extends "res://tests/test_case.gd"

## Hidden tests (Claude, 2026-12-09). The model never sees this file.
## Expected numbers come from an independent Python model of the spec, not from the reference code.


func _car(id: String, year: int, base: int, km: int) -> Car:
	return Car.new(id, "Model " + id, year, base, km)


func _lot() -> Garage:
	var g := Garage.new(10000000)
	g.buy(_car("a", 2025, 2000000, 0), 1500000)
	return g


func _snapshot(g: Garage) -> Array:
	return [g.cash_cents, g.cars.keys(), g.purchase_cost.duplicate(), g.ledger.duplicate(true)]


# --- Money.apply_bps -------------------------------------------------------

func test_money_half_away_from_zero() -> void:
	assert_eq(Money.apply_bps(15, 5000), 8, "7.5")
	assert_eq(Money.apply_bps(13, 5000), 7, "6.5")
	assert_eq(Money.apply_bps(14, 5000), 7, "7.0")

func test_money_negative_amount() -> void:
	assert_eq(Money.apply_bps(-15, 5000), -8, "-7.5")
	assert_eq(Money.apply_bps(-13, 5000), -7, "-6.5")
	assert_eq(Money.apply_bps(-14, 5000), -7, "-7.0")

func test_money_negative_bps() -> void:
	assert_eq(Money.apply_bps(15, -5000), -8, "15 x -50%")
	assert_eq(Money.apply_bps(-15, -5000), 8, "-15 x -50%")

func test_money_below_half() -> void:
	assert_eq(Money.apply_bps(1, 4999), 0, "0.4999")
	assert_eq(Money.apply_bps(1, 5000), 1, "0.5")
	assert_eq(Money.apply_bps(-1, 4999), 0, "-0.4999")

func test_money_identity_and_zero() -> void:
	assert_eq(Money.apply_bps(12345, 10000), 12345, "100%")
	assert_eq(Money.apply_bps(0, 1234), 0, "zero amount")
	assert_eq(Money.apply_bps(777, 0), 0, "zero bps")

func test_money_exact_for_large_amounts() -> void:
	# products above 2^53: any float step loses the last cent
	assert_eq(Money.apply_bps(987654321098765, 7777), 768098765518510, "big 1")
	assert_eq(Money.apply_bps(104609710791868, 3386), 35420848074127, "big 2")
	assert_eq(Money.apply_bps(649518941875750, 8634), 560794654415523, "big 3")
	assert_eq(Money.apply_bps(-649518941875750, 8634), -560794654415523, "big 3 negative")
	# these three also defeat roundi(float): the double lands below the true .5
	assert_eq(Money.apply_bps(828796066266391, 5665), 469512971539911, "big 4")
	assert_eq(Money.apply_bps(789223496848628, 3094), 244185749924966, "big 5")
	assert_eq(Money.apply_bps(-511137251139970, 9830), -502447917870591, "big 6 negative")
	assert_eq(Money.apply_bps(852991541100602, 5922), 505141590639777, "big 7 (defeats amount * (bps / 10000.0))")
	assert_eq(Money.apply_bps(736541892878299, 3495), 257421391560966, "big 8 (defeats amount * (bps / 10000.0))")


# --- Depreciation.value_cents ----------------------------------------------

func test_value_invalid_inputs() -> void:
	assert_eq(Depreciation.value_cents(_car("x", 2027, 2000000, 0), 2026), -1, "future model year")
	assert_eq(Depreciation.value_cents(_car("x", 2020, 2000000, -1), 2026), -1, "negative mileage")

func test_value_rounds_every_year() -> void:
	# once-at-end (base * 0.85^3) gives 1228244; per-year rounding gives 1228243
	assert_eq(Depreciation.value_cents(_car("x", 2023, 1999990, 0), 2026), 1228243, "3 years")

func test_value_mileage_steps_are_full_multiples() -> void:
	assert_eq(Depreciation.value_cents(_car("x", 2026, 2000000, 9999), 2026), 2000000, "9999 km")
	assert_eq(Depreciation.value_cents(_car("x", 2026, 2000000, 10000), 2026), 1980000, "10000 km")
	assert_eq(Depreciation.value_cents(_car("x", 2026, 2000000, 25000), 2026), 1960000, "25000 km")
	assert_eq(Depreciation.value_cents(_car("x", 2026, 2000000, 35000), 2026), 1940000, "35000 km")

func test_value_mileage_cap() -> void:
	assert_eq(Depreciation.value_cents(_car("x", 2026, 2000000, 299999), 2026), 1420000, "29 steps")
	assert_eq(Depreciation.value_cents(_car("x", 2026, 2000000, 300000), 2026), 1400000, "30 steps")
	assert_eq(Depreciation.value_cents(_car("x", 2026, 2000000, 500000), 2026), 1400000, "capped")

func test_value_age_then_mileage() -> void:
	assert_eq(Depreciation.value_cents(_car("x", 2021, 3333337, 47000), 2026), 1419859, "5 y + 4 steps")

func test_value_floor() -> void:
	assert_eq(Depreciation.value_cents(_car("x", 2006, 2000000, 0), 2026), 200000, "20 y -> floor")
	assert_eq(Depreciation.value_cents(_car("x", 2006, 2000000, 400000), 2026), 200000, "floor beats mileage")

func test_value_small_amount_rounding_stalls() -> void:
	# 15 cents: yearly loss rounds to 0 once value is 3, so it stays 3 (> floor 2)
	assert_eq(Depreciation.value_cents(_car("x", 1996, 15, 0), 2026), 3, "15 cents, 30 y")

func test_value_does_not_mutate_car() -> void:
	var c := _car("x", 2020, 2000000, 50000)
	Depreciation.value_cents(c, 2026)
	assert_eq([c.year, c.base_price_cents, c.mileage_km], [2020, 2000000, 50000], "car unchanged")


# --- Garage.sell -----------------------------------------------------------

func test_sell_success_exact_result() -> void:
	var g := _lot()
	assert_eq(g.sell("a", 1700000, 2026), {"ok": true, "error": "", "profit_cents": 200000}, "result")

func test_sell_ledger_entry_exact() -> void:
	var g := _lot()
	g.sell("a", 1700000, 2026)
	assert_eq(g.ledger.size(), 2, "ledger size")
	assert_eq(g.ledger[1], {"kind": "sale", "car_id": "a", "amount_cents": 1700000, "profit_cents": 200000}, "entry")

func test_sell_removes_car_and_cost() -> void:
	var g := _lot()
	g.sell("a", 1700000, 2026)
	assert_eq(g.cars.has("a"), false, "car gone")
	assert_eq(g.purchase_cost.has("a"), false, "cost gone")
	assert_eq(g.sell("a", 1700000, 2026), {"ok": false, "error": "unknown_car"}, "second sale refused")

func test_sell_cash_and_audit() -> void:
	var g := _lot()
	g.sell("a", 1700000, 2026)
	assert_eq(g.cash_cents, 10200000, "cash")
	assert_true(g.audit(), "audit")

func test_sell_loss_is_negative_profit() -> void:
	var g := _lot()
	assert_eq(g.sell("a", 1400000, 2026)["profit_cents"], -100000, "loss")
	assert_true(g.audit(), "audit")

func test_sell_check_order_unknown_before_bad_price() -> void:
	var g := _lot()
	assert_eq(g.sell("zz", -5, 2026), {"ok": false, "error": "unknown_car"}, "unknown wins")

func test_sell_bad_price_changes_nothing() -> void:
	var g := _lot()
	var before := _snapshot(g)
	assert_eq(g.sell("a", -1, 2026), {"ok": false, "error": "bad_price"}, "refused")
	assert_eq(_snapshot(g), before, "unchanged")

func test_sell_bad_price_before_bad_year() -> void:
	var g := _lot()
	assert_eq(g.sell("a", -1, 2000), {"ok": false, "error": "bad_price"}, "bad_price wins")

func test_sell_bad_year_changes_nothing() -> void:
	var g := _lot()
	var before := _snapshot(g)
	assert_eq(g.sell("a", 1700000, 2024), {"ok": false, "error": "bad_year"}, "refused")
	assert_eq(_snapshot(g), before, "unchanged")

func test_sell_floor_boundary() -> void:
	# value 1700000, 20 % discount -> floor 1360000
	var g := _lot()
	var before := _snapshot(g)
	assert_eq(g.sell("a", 1359999, 2026), {"ok": false, "error": "below_floor"}, "1 cent below")
	assert_eq(_snapshot(g), before, "unchanged")
	assert_eq(g.sell("a", 1360000, 2026)["ok"], true, "at floor")

func test_sell_floor_uses_garage_discount() -> void:
	var g := Garage.new(10000000, 0)
	g.buy(_car("a", 2025, 2000000, 0), 1500000)
	assert_eq(g.sell("a", 1699999, 2026)["error"], "below_floor", "0 % discount")
	assert_eq(g.sell("a", 1700000, 2026)["ok"], true, "at value")

func test_sell_floor_rounds_discount() -> void:
	# value 1940000 (35000 km); 3333 bps of it = 646602 -> floor 1293398
	var g := Garage.new(10000000, 3333)
	g.buy(_car("a", 2026, 2000000, 35000), 100)
	assert_eq(g.sell("a", 1293397, 2026)["error"], "below_floor", "below")
	assert_eq(g.sell("a", 1293398, 2026)["ok"], true, "at floor")

func test_sell_sequence_keeps_invariant() -> void:
	var g := Garage.new(5000000)
	g.buy(_car("a", 2025, 2000000, 0), 1500000)
	g.buy(_car("b", 2024, 1000000, 20000), 600000)
	g.buy(_car("c", 2026, 900000, 0), 800000)
	g.sell("b", -3, 2026)
	g.sell("c", 1, 2026)
	g.sell("a", 1800000, 2026)
	g.sell("q", 10, 2026)
	g.sell("c", 850000, 2026)
	g.buy(_car("d", 2020, 500000, 0), 99999999)
	assert_eq(g.cash_cents, 5000000 - 1500000 - 600000 - 800000 + 1800000 + 850000, "cash")
	assert_eq(g.cars.keys(), ["b"], "stock")
	assert_eq(g.ledger.size(), 5, "ledger entries")
	assert_true(g.audit(), "audit")

func test_buy_unchanged() -> void:
	var g := Garage.new(1000)
	assert_eq(g.buy(_car("a", 2025, 2000, 0), 2000), {"ok": false, "error": "no_cash"}, "no cash")
	assert_eq(g.buy(_car("a", 2025, 2000, 0), 900), {"ok": true, "error": ""}, "buy")
	assert_eq(g.buy(_car("a", 2025, 2000, 0), 1), {"ok": false, "error": "duplicate_car"}, "dup")
	assert_eq(g.ledger, [{"kind": "purchase", "car_id": "a", "amount_cents": -900}], "ledger")


# --- Garage.ids_by_value ---------------------------------------------------

func _five() -> Garage:
	var g := Garage.new(100000000)
	g.buy(_car("m", 2024, 2500000, 12000), 1)
	g.buy(_car("b", 2025, 2000000, 0), 1)
	g.buy(_car("z", 2019, 3100000, 80000), 1)
	g.buy(_car("k", 2026, 1800000, 0), 1)
	g.buy(_car("a", 2025, 2000000, 0), 1)
	return g

func test_ids_by_value_order() -> void:
	# values: k 1800000, m 1788187, a = b 1700000, z 914286
	assert_eq(_five().ids_by_value(2026), ["k", "m", "a", "b", "z"], "order")

func test_ids_by_value_ties_by_id() -> void:
	var g := Garage.new(10000000)
	for id in ["d", "b", "c", "a"]:
		g.buy(_car(id, 2025, 2000000, 0), 1)
	assert_eq(g.ids_by_value(2026), ["a", "b", "c", "d"], "ties")

func test_ids_by_value_typed_and_empty() -> void:
	var r := Garage.new(5).ids_by_value(2026)
	assert_eq(r.size(), 0, "empty")
	assert_eq(r.is_typed() and r.get_typed_builtin() == TYPE_STRING, true, "Array[String]")

func test_ids_by_value_read_only() -> void:
	var g := _five()
	var before := _snapshot(g)
	g.ids_by_value(2026)
	assert_eq(_snapshot(g), before, "unchanged")
