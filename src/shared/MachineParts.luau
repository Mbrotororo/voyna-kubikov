-- Номера моделей и листов краски техники. Сами списки пишет tools/machines/parts.py в папку Parts: целиком они не влезают в один скрипт Roblox.
-- parts: модель, размер, середина, лист; sheets: картинка, шероховатость, рельеф, средний цвет
local D: { [string]: any } = {}
for _, m in (script.Parent :: any).Parts:GetChildren() do for k, v in require(m) :: any do D[k] = v end end
return D
