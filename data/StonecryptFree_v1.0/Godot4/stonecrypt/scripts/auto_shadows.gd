@tool
class_name AutoShadows
extends TileMapLayer
## Paints wall shadows on this layer, reading the walls from another TileMapLayer.
##
## 1. Add a TileMapLayer above your floor/wall layer and attach this script.
## 2. Set `walls_layer` to the layer with the dungeon wall tiles.
## 3. Tick "Rebuild" in the Inspector (or call rebuild() from code after generating a map).
##
## A cell counts as a wall when its tile has the custom data "is_wall" = true
## (already set in stonecrypt.tres).

@export var walls_layer: TileMapLayer
@export var rebuild_now := false:
	set(v):
		rebuild_now = false
		if v:
			rebuild()

const SHADOW_SOURCE := 0   # any dungeon atlas: the shadow tiles are in all of them
const SHADOW_TOP := Vector2i(8, 4)
const SHADOW_LEFT := Vector2i(9, 4)
const SHADOW_TOP_LEFT := Vector2i(10, 4)
const SHADOW_CORNER := Vector2i(11, 4)


func rebuild() -> void:
	if walls_layer == null:
		push_warning("AutoShadows: set walls_layer first")
		return
	clear()
	var candidates := {}
	for wall in walls_layer.get_used_cells():   # sólo las celdas pegadas a una pared
		for off in [Vector2i(0, 1), Vector2i(1, 0), Vector2i(1, 1)]:
			candidates[wall + off] = true
	for cell in candidates:
		if _is_wall(cell):
			continue
		var top := _is_wall(cell + Vector2i.UP)
		var left := _is_wall(cell + Vector2i.LEFT)
		var corner := _is_wall(cell + Vector2i(-1, -1))
		var atlas := Vector2i(-1, -1)
		if top and left:
			atlas = SHADOW_TOP_LEFT
		elif top:
			atlas = SHADOW_TOP
		elif left:
			atlas = SHADOW_LEFT
		elif corner:
			atlas = SHADOW_CORNER
		if atlas.x >= 0:
			set_cell(cell, SHADOW_SOURCE, atlas)


func _is_wall(cell: Vector2i) -> bool:
	var data := walls_layer.get_cell_tile_data(cell)
	return data != null and data.get_custom_data("is_wall")
