class_name Depreciation
extends RefCounted

const YEARLY_LOSS_BPS := 1500       ## 15 % per year of age
const MILEAGE_STEP_KM := 10000      ## one penalty step per FULL 10,000 km
const MILEAGE_STEP_BPS := 100       ## 1 % per step
const MILEAGE_CAP_BPS := 3000       ## mileage penalty never above 30 %
const FLOOR_BPS := 1000             ## a car is never worth less than 10 % of base


## Current value of `car` in `current_year`, in cents.
##
## 1. age = current_year - car.year. If age < 0 or car.mileage_km < 0, return -1 (invalid).
## 2. Start from car.base_price_cents. For EACH year of age, subtract
##    Money.apply_bps(value, YEARLY_LOSS_BPS) from the current value (compounding,
##    rounded every year, not once at the end).
## 3. Mileage: steps = full multiples of MILEAGE_STEP_KM; penalty_bps =
##    min(steps * MILEAGE_STEP_BPS, MILEAGE_CAP_BPS); subtract
##    Money.apply_bps(value, penalty_bps) from the value from step 2.
## 4. floor = Money.apply_bps(car.base_price_cents, FLOOR_BPS). Return max(value, floor).
static func value_cents(car: Car, current_year: int) -> int:
	var age := current_year - car.year
	if age < 0 or car.mileage_km < 0:
		return -1
	var value := car.base_price_cents
	for i in age:
		value -= Money.apply_bps(value, YEARLY_LOSS_BPS)
	var steps := car.mileage_km / MILEAGE_STEP_KM
	var penalty_bps := mini(steps * MILEAGE_STEP_BPS, MILEAGE_CAP_BPS)
	value -= Money.apply_bps(value, penalty_bps)
	var min_value := Money.apply_bps(car.base_price_cents, FLOOR_BPS)
	return maxi(value, min_value)
