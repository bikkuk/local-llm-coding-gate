class_name Money
extends RefCounted

## All money in this project is integer cents. Floats are never used for money.
## Rates are basis points (bps): 10000 bps = 100 %.


## Return `amount_cents * bps / 10000`, rounded to the nearest cent.
## Exact halves round AWAY from zero (7.5 -> 8, -7.5 -> -8).
## Integer math only: the result must be exact for any amount whose product
## with bps fits in a 64-bit int (no float conversion anywhere).
## Negative amounts and negative bps are allowed.
static func apply_bps(amount_cents: int, bps: int) -> int:
	var product := amount_cents * bps
	var sign := 1
	if product < 0:
		sign = -1
		product = -product
	var quotient := product / 10000
	var remainder := product % 10000
	if remainder * 2 >= 10000:
		quotient += 1
	return sign * quotient
