class_name Garage
extends RefCounted

## A dealer's lot: cars in stock, cash, and an append-only ledger.
## Invariant (economy rule): cash_cents == starting_cash_cents + sum of every
## ledger entry's "amount_cents". audit() checks it. A refused operation must
## change NOTHING (no cash, stock or ledger change).

var starting_cash_cents: int
var cash_cents: int
var max_discount_bps: int          ## how far below value a sale may go
var cars: Dictionary = {}          ## car id (String) -> Car
var purchase_cost: Dictionary = {} ## car id (String) -> int cents paid
var ledger: Array[Dictionary] = []


func _init(p_cash_cents: int, p_max_discount_bps: int = 2000) -> void:
	starting_cash_cents = p_cash_cents
	cash_cents = p_cash_cents
	max_discount_bps = p_max_discount_bps


## Buy `car` for `price_cents`. Checks in this order:
## duplicate id -> "duplicate_car"; price_cents < 0 -> "bad_price"; price_cents > cash -> "no_cash".
## On success: cash falls, car is stocked, cost remembered, and the ledger gets
## {"kind": "purchase", "car_id": id, "amount_cents": -price_cents}.
func buy(car: Car, price_cents: int) -> Dictionary:
	if cars.has(car.id):
		return {"ok": false, "error": "duplicate_car"}
	if price_cents < 0:
		return {"ok": false, "error": "bad_price"}
	if price_cents > cash_cents:
		return {"ok": false, "error": "no_cash"}
	cash_cents -= price_cents
	cars[car.id] = car
	purchase_cost[car.id] = price_cents
	ledger.append({"kind": "purchase", "car_id": car.id, "amount_cents": -price_cents})
	return {"ok": true, "error": ""}


## Sell the car `car_id` for `price_cents` in `current_year`. Checks in this order:
## 1. car not in stock -> "unknown_car"
## 2. price_cents < 0 -> "bad_price"
## 3. value = Depreciation.value_cents(car, current_year); value < 0 -> "bad_year"
## 4. floor = value - Money.apply_bps(value, max_discount_bps); price_cents < floor -> "below_floor"
## Refusals return {"ok": false, "error": <code>} and change nothing.
## On success: the car and its purchase cost leave the lot, cash rises by price_cents,
## the ledger gets {"kind": "sale", "car_id": id, "amount_cents": price_cents,
## "profit_cents": price_cents - purchase cost}, and the call returns
## {"ok": true, "error": "", "profit_cents": <same profit>}.
func sell(car_id: String, price_cents: int, current_year: int) -> Dictionary:
	# TODO: implement
	return {"ok": false, "error": "not_implemented"}


## Ids of all cars in stock, most valuable first (Depreciation.value_cents in
## current_year). Equal values: id ascending ("a" before "b"). Returns Array[String].
func ids_by_value(current_year: int) -> Array[String]:
	# TODO: implement
	return []


func audit() -> bool:
	var total := 0
	for entry in ledger:
		total += int(entry["amount_cents"])
	return cash_cents == starting_cash_cents + total
