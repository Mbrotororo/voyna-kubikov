--!strict
-- Проверочная улица. Список тел мира: номер, чертёж, seed, угол в стадах.
local Map = {}
export type Item = { id: number, kind: string, seed: number, at: Vector3 }
local list: { Item } = {}
local function add(kind: string, seed: number, x: number, z: number) table.insert(list, { id = #list + 1, kind = kind, seed = seed, at = Vector3.new(x, 0, z) }) end
for i = 0, 3 do add("house", i + 1, -140 + i * 74, 46) end
for i = 0, 3 do add("house", i + 11, -140 + i * 74, -92) end
add("tower", 1, 160, 10)
add("tower", 2, -180, -8)
for i = 0, 3 do add("wall", i, -90 + i * 41, 30) end
Map.Items = list
Map.FirstFree = 1000
Map.Spawn = Vector3.new(0, 4, 0)
return Map
