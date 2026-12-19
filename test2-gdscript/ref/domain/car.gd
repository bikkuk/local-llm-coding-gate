class_name Car
extends RefCounted

## A used car. Plain data; rules live in Depreciation and Garage.

var id: String
var model: String
var year: int             ## model year
var base_price_cents: int ## price when new
var mileage_km: int


func _init(p_id: String, p_model: String, p_year: int, p_base_price_cents: int, p_mileage_km: int) -> void:
	id = p_id
	model = p_model
	year = p_year
	base_price_cents = p_base_price_cents
	mileage_km = p_mileage_km
