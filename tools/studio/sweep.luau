local S = game.ReplicatedStorage.Shared:Clone() S.Parent = game.ServerStorage
local Vox, Homes = require(S.Vox), require(S.MapHomes)
local out = {}
for _, lim in { 50, 60, 70, 80, 100 } do
	Vox.LIMIT = lim
	local row = {}
	for seed = 1, 4 do
		-- танк бьёт по низу дома вдоль фасада, потом с торца
		local b = Homes.make("house", (seed - 1) % Homes.Count.house, 0, false)
		local full, fell = b.n, "нет"
		for i = 1, 60 do
			local x, z
			if i <= 6 then x, z = 4 + (i - 1) * (b.nx - 8) / 5, 4 elseif i <= 10 then x, z = 4, 4 + (i - 7) * (b.nz - 8) / 3 elseif i <= 16 then x, z = 4 + (i - 11) * (b.nx - 8) / 5, b.nz - 5 else x, z = b.nx - 5, 4 + ((i - 17) % 4) * (b.nz - 8) / 3 end
			local h = Vox.blast(b, x, 7, z, 6, i, true)
			if h then local r = Vox.collapse(b, h.y0, h.y1) local m = 0 for _, p in r do m = math.max(m, p.body.n) end if m > full * 0.25 then fell = i .. "(" .. math.floor(m / full * 100) .. "%, нак " .. string.format("%.1f %.1f", r[1].lean[1], r[1].lean[2]) .. ")" break end end
		end
		-- кувалда: r=1.3, обход по кругу под корень
		local c = Homes.make("house", (seed - 1) % Homes.Count.house, 0, false)
		local n, done = 0, "нет"
		local pts = {}
		for x = 3, c.nx - 4, 2 do table.insert(pts, { x, 3.5 }) end
		for z = 3, c.nz - 4, 2 do table.insert(pts, { c.nx - 4.5, z }) end
		for x = c.nx - 4, 3, -2 do table.insert(pts, { x, c.nz - 4.5 }) end
		for z = c.nz - 4, 3, -2 do table.insert(pts, { 3.5, z }) end
		for _, p in pts do
			n += 1
			local h = Vox.blast(c, p[1], 4, p[2], 1.5, n)
			if h then local r = Vox.collapse(c, h.y0, h.y1) local m = 0 for _, q in r do m = math.max(m, q.body.n) end if m > full * 0.25 then done = n .. " из " .. #pts break end end
		end
		table.insert(row, "снарядов " .. fell .. ", кувалда " .. done)
	end
	table.insert(out, "предел " .. lim .. ": " .. table.concat(row, " | "))
end
S:Destroy()
return table.concat(out, "\n")
