-- Edit: нижний край каждого оружия по настоящей модели, чтобы на стене зала оно лежало на крючках. Печатает src/shared/HallPegs.luau (./lua.sh pegs.luau Edit > ...)
-- Числа в местах оружия: z и y опоры спереди, потом сзади.
local RS, AS = game:GetService("ReplicatedStorage"), game:GetService("AssetService")
local V = Vector3.new
local o = { "-- Пишет tools/studio/pegs.luau, руками не править. Где оружие на стене лежит на крючках: z, y переднего и z, y заднего.", "return {" }
local L = RS.GunArt:GetChildren() table.sort(L, function(a, b) return a.Name < b.Name end)
for _, g in L do
	local lo, hi, ms = V(1, 1, 1) * 1e3, V(1, 1, 1) * -1e3, {}
	for _, p in g:GetChildren() do if p:IsA("MeshPart") then
		local h = p.Size / 2
		for i = 0, 7 do local c = p.CFrame * V(i % 2 == 0 and h.X or -h.X, i // 2 % 2 == 0 and h.Y or -h.Y, i // 4 == 0 and h.Z or -h.Z) lo = lo:Min(c) hi = hi:Max(c) end
		local ok, m = pcall(AS.CreateEditableMeshAsync, AS, Content.fromUri(p.MeshId))
		if ok and m then
			-- своя рамка модели: растягиваем до размера части
			local a, b = V(1, 1, 1) * 1e6, V(1, 1, 1) * -1e6 for _, v in m:GetVertices() do local q = m:GetPosition(v) a = a:Min(q) b = b:Max(q) end
			table.insert(ms, { p = p, m = m, c = (a + b) / 2, k = p.Size / (b - a):Max(V(1e-6, 1e-6, 1e-6)) })
		end
	end end
	local e = hi - lo
	if #ms == 0 or e.Z < 0.05 then continue end
	local N, R = 48, math.max(0.03, e.Z * 0.012)
	local low = {}
	for i = 0, N do
		local z, best = lo.Z + e.Z * i / N, 1e3
		local W = g.Name == "saw" and 14 or 3 -- шина пилы тонкая
		for dz = -1, 1 do for xi = -W, W do
			local from = V((lo.X + hi.X) / 2 + xi / W * e.X * 0.46, lo.Y - 1, z + dz * R)
			for _, q in ms do
				local f = q.p.CFrame:PointToObjectSpace(from) / q.k + q.c
				local d = q.p.CFrame:VectorToObjectSpace(V(0, e.Y + 2, 0)) / q.k
				local t = q.m:RaycastLocal(f, d)
				if t then
					local _, pt = q.m:RaycastLocal(f, d)
					if pt then local w = q.p.CFrame * ((pt - q.c) * q.k) if w.Y < best then best = w.Y end end
				end
			end
		end end
		low[i] = best
	end
	local function pick(a, b, want)
		local top = -1e3 for i = math.floor(N * a), math.ceil(N * b) do if low[i] < 1e2 then top = math.max(top, low[i]) end end
		local at, far = nil, 9 for i = math.floor(N * a), math.ceil(N * b) do if low[i] < 1e2 and low[i] > top - e.Y * 0.1 and math.abs(i / N - want) < far then far = math.abs(i / N - want) at = i end end
		return at and string.format("%.4f, %.4f", lo.Z + e.Z * at / N, low[at]) or "0, 0"
	end
	table.insert(o, "\t" .. g.Name .. " = { " .. pick(0.1, 0.42, 0.25) .. ", " .. pick(0.6, 0.92, 0.78) .. " },")
	for _, q in ms do q.m:Destroy() end
end
table.insert(o, "}")
return table.concat(o, "\n")
