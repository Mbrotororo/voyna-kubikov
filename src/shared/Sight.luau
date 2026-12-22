--!strict
-- Свой прицел: рисунок 31 на 31 точку. Хранится строкой «размер|цвета через пробел|клетки».
-- Клетка это знак из ABC: номер цвета в списке, точка значит пусто. Проверка строки одинаковая на сервере и у игрока.
local Sight = { N = 31, COLORS = 60 }
local N = Sight.N
local ABC = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"
export type Pic = { size: number, cells: { Color3? } } -- cells: 1..N*N по строкам

function Sight.blank(): Pic return { size = 2, cells = table.create(N * N, nil) } end
function Sight.pack(p: Pic): string
	local list: { string }, index: { [string]: number }, out = {}, {}, table.create(N * N)
	for i = 1, N * N do
		local c = p.cells[i]
		if not c then out[i] = "." continue end
		local h = c:ToHex()
		if not index[h] then
			if #list >= Sight.COLORS then -- слишком много цветов: берём самый похожий
				local best, bd = 1, math.huge
				for k, q in list do local o = Color3.fromHex(q) local d = (o.R - c.R) ^ 2 + (o.G - c.G) ^ 2 + (o.B - c.B) ^ 2 if d < bd then best, bd = k, d end end
				index[h] = best
			else table.insert(list, h) index[h] = #list end
		end
		local k = index[h]
		out[i] = ABC:sub(k, k)
	end
	return p.size .. "|" .. table.concat(list, " ") .. "|" .. table.concat(out)
end
function Sight.read(s: any): Pic?
	if type(s) ~= "string" or #s > 1600 then return nil end
	local size, cols, cells = s:match("^([1-3])|([%x ]*)|([%w%.]+)$")
	if not size or #(cells :: string) ~= N * N then return nil end
	local list: { Color3 } = {}
	for h in (cols :: string):gmatch("%S+") do if #h ~= 6 then return nil end table.insert(list, Color3.fromHex(h)) end
	if #list > Sight.COLORS then return nil end
	local p = Sight.blank()
	p.size = tonumber(size) :: number
	for i = 1, N * N do
		local ch = (cells :: string):sub(i, i)
		if ch ~= "." then
			local k = ABC:find(ch, 1, true)
			if not k or not list[k] then return nil end
			p.cells[i] = list[k]
		end
	end
	return p
end
-- сложить рисунок из рамок: соседние клетки одного цвета сливаются в одну
function Sight.draw(home: Instance, p: Pic, px: number, z: number?): Frame
	local f = Instance.new("Frame") f.BackgroundTransparency = 1 f.AnchorPoint = Vector2.new(0.5, 0.5) f.Position = UDim2.fromScale(0.5, 0.5) f.Size = UDim2.fromOffset(N * px, N * px) f.Name = "Свой" f.ZIndex = z or 1
	local used: { [number]: boolean } = {}
	for y = 0, N - 1 do
		local x = 0
		while x < N do
			local i = y * N + x + 1
			local c = p.cells[i]
			if not c or used[i] then x += 1 continue end
			local w = 1
			while x + w < N and p.cells[i + w] == c and not used[i + w] do w += 1 end
			local h = 1
			while y + h < N do
				local same = true
				for k = 0, w - 1 do local j = (y + h) * N + x + k + 1 if p.cells[j] ~= c or used[j] then same = false break end end
				if not same then break end
				h += 1
			end
			for a = 0, h - 1 do for k = 0, w - 1 do used[(y + a) * N + x + k + 1] = true end end
			local q = Instance.new("Frame") q.BorderSizePixel = 0 q.BackgroundColor3 = c q.Position = UDim2.fromOffset(x * px, y * px) q.Size = UDim2.fromOffset(w * px, h * px) q.ZIndex = z or 1 q.Parent = f
			x += w
		end
	end
	f.Parent = home
	return f
end
return Sight
