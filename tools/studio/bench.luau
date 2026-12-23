-- замер ядра без картинки: скорость и правильность
local S = game.ReplicatedStorage.Shared:Clone() S.Parent = game.ServerStorage
local Vox, Homes = require(S.Vox), require(S.MapHomes)
local out = {}
local function P(...) local t = {...} for i, v in t do t[i] = tostring(v) end table.insert(out, table.concat(t, " ")) end
local function ms(f) local t = os.clock() local r = f() return (os.clock() - t) * 1000, r end
local function parts(b)
	local n, tmp = 0, {}
	for cy = 0, (b.ny - 1) // 16 do for cz = 0, (b.nz - 1) // 16 do for cx = 0, (b.nx - 1) // 16 do n += Vox.mesh(b, cx, cy, cz, tmp) / 7 end end end
	return n
end
for seed = 1, 4 do
	local t, b = ms(function() return Homes.make("house", (seed - 1) % Homes.Count.house, 0, false) end)
	local tm, n = ms(function() return parts(b) end)
	local full = b.n
	local tc0, r0 = ms(function() return Vox.collapse(b, 1, b.ny - 1) end)
	P("дом", seed, b.nx .. "x" .. b.ny .. "x" .. b.nz, "кубиков", full, "блоков", n, "нагрузка", string.format("%.0f на слое %d", Vox.load(b)), string.format("чертёж %.1f мс, сборка %.1f мс, проверка целого %.1f мс", t, tm, tc0), "упало у целого:", #r0)
	for _, p in r0 do P("   кусок", p.body.n, "на высоте", p.y) end
end
-- одна дыра от снаряда: дом должен стоять
do
	local b = Homes.make("house", 0, 0, false)
	local tb, h = ms(function() return Vox.blast(b, 20, 20, 3, 6, 11, true) end)
	local tc, r = ms(function() return Vox.collapse(b, h.y0, h.y1) end)
	P("снаряд в стену: выбито", h.n, string.format("%.2f мс, проверка %.2f мс", tb, tc), "упало кусков", #r, "осталось", b.n)
	for _, p in r do P("   кусок", p.body.n, "на высоте", p.y) end
	P("блоков после дыры", parts(b))
end
-- снаряды по одному в первый этаж, пока не рухнет
do
	local b = Homes.make("house", 0, 0, false)
	local full, worst = b.n, 0
	for i = 1, 40 do
		local x = 4 + (i * 9) % (b.nx - 8)
		local z = i % 2 == 0 and 4 or b.nz - 5
		local h = Vox.blast(b, x, 7, z, 6, i, true)
		if h then
			local tc, r = ms(function() return Vox.collapse(b, h.y0, h.y1) end)
			worst = math.max(worst, tc)
			local big = 0 for _, p in r do big = math.max(big, p.body.n) end
			if big > 1500 then
				local tr, heap = ms(function() return (Vox.rubble(r[1], 5)) end)
				P("РУХНУЛ после", i, "снарядов, кусок", big, "из", full, "наклон", r[1].lean[1], r[1].lean[2], string.format("куча %.1f мс", tr), heap.n, "блоков кучи", parts(heap), "высота", heap.ny)
				break
			end
		end
		if i == 40 then P("за 40 снарядов не рухнул") end
	end
	P(string.format("самая долгая проверка %.1f мс", worst))
end
-- вышка: рубим кувалдой одну сторону
do
	local b = Homes.make("tower", 0, 0, false)
	for i = 1, 60 do
		local leg = i % 2 == 0 and 4 or 17
		local h = Vox.blast(b, leg + 0.5, 5, 4 + (i // 8), 1.6, i)
		if h then
			local r = Vox.collapse(b, h.y0, h.y1)
			if #r > 0 and r[1].body.n > 1000 then P("вышка упала после", i, "ударов, наклон", string.format("%.2f %.2f", r[1].lean[1], r[1].lean[2]), "кусок", r[1].body.n) break end
		end
		if i == 60 then P("вышка стоит после 60 ударов") end
	end
end
-- одинаковость счёта
do
	local a, b = Homes.make("house", 2, 0, false), Homes.make("house", 2, 0, false)
	for i = 1, 12 do for _, q in { a, b } do local h = Vox.blast(q, 8 + i * 3, 10, 5, 5, i, true) if h then Vox.collapse(q, h.y0, h.y1) end end end
	P("два одинаковых счёта совпали:", Vox.sum(a) == Vox.sum(b), a.n, b.n)
end
S:Destroy()
return table.concat(out, "\n")
