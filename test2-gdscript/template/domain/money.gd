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
	return int(amount_cents * bps / 10000.0)
