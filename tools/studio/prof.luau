-- Разбор рывков: какие кадры самые долгие и что в них делал движок и скрипты. Запуск: ./prof.sh [ждать секунд] [сколько кадров показать]
-- Берёт последние 256 кадров MicroProfiler на стороне игрока. Функции скриптов за то же время даёт ScriptProfilerService.
local WAIT, TOP = %WAIT%, %TOP%
local LibMP = require("@rbx/LibMP")
local SPS, me = game:GetService("ScriptProfilerService"), game:GetService("Players").LocalPlayer
local C = LibMP.Control
C:EnableProfiler(true) C:SetFrameLimit(256) C:EnableCapture(true)
pcall(function() SPS:ClientStart(me, 1000) end)
%BEFORE%
-- буфер профилировщика короткий (доли секунды), поэтому снимаем сразу после каждого долгого кадра
local Run = game:GetService("RunService")
local shots, t0, busy, all, long33 = {}, os.clock(), false, 0, 0
local due
local hb = Run.Heartbeat:Connect(function(dt)
	if busy then busy = false return end
	if due and due[3] > 0 then due[3] -= 1 return end
	if due then busy = true table.insert(shots, { due[1], due[2], C:CaptureToBufferSync() }) due = nil return end -- кадр попадает в буфер только на следующем такте
	all += 1 if dt > 0.033 then long33 += 1 end
	if dt > %LIMIT% and #shots < 40 then due = { os.clock() - t0, dt * 1000, 2 } end
end)
task.wait(WAIT) hb:Disconnect()
local json
local con = SPS.OnNewData:Connect(function(p, j) if p then json = j end end)
pcall(function() SPS:ClientRequestData(me) end)
local t = os.clock() while not json and os.clock() - t < 3 do task.wait() end con:Disconnect() pcall(function() SPS:ClientStop(me) end)
local out = { string.format("кадров %d за %.1f с, дольше 33 мс: %d, снимков рывков: %d, attr ready=%s landReady=%s loaded=%s", all, WAIT, long33, #shots, tostring(workspace:GetAttribute("ready")), tostring(workspace:GetAttribute("landReady")), tostring(workspace:GetAttribute("loaded"))) }
table.sort(shots, function(x, y) return x[2] > y[2] end)
local keep = {} for i = 1, math.min(TOP, #shots) do keep[i] = shots[i] end
table.sort(keep, function(x, y) return x[1] < y[1] end)
for _, sh in keep do
	local s = LibMP.Session.OpenFromBuffer(sh[3])
	local ms = s:FetchGlobalDesc().TickToMsCpu
	-- нужный кадр: ближе всех по длине к тому, что поймали (сам снимок тоже долгий, его не берём)
	local id, long, near, lens = 0, 0, 1e9, {}
	for i = s:GetFrameIdMin(), s:GetFrameIdMax() do local d = s:FetchFrameDesc(i) if not d then continue end local q = (d.TickEndCpu - d.TickStartCpu) * ms if q > 25 then table.insert(lens, string.format("%.0f", q)) end if math.abs(q - sh[2]) < near then id, long, near = i, q, math.abs(q - sh[2]) end end
	local it = s:CreateLogIterator()
	it:Configure({ SkipGpuThreads = true, SkipEvents = true, EmitThreadFrameEnd = true })
	local st = it:GetState()
	it:RewindTo(id, id)
	local own, acc, whole = {}, {}, {}
	while it:Step() do
		if st:IsFrameBoundary() then continue end
		local th = st:ThreadId()
		local A = acc[th] if not A then A = {} acc[th] = A own[th] = {} whole[th] = {} end
		local function close(d, timer, a, b) local w = (b - a) * ms local e = w - (A[d + 1] or 0) A[d + 1] = 0 A[d] = (A[d] or 0) + w own[th][timer] = (own[th][timer] or 0) + e whole[th][timer] = (whole[th][timer] or 0) + w end
		if st:IsThreadFrameEnd() then
			local d = st:ThreadStackDepth() local now = st:Timestamp()
			for k = d - 1, 0, -1 do local el = it:GetCurrentThreadStackElement(k) if el then close(k, el:EnterTimerId(), el:EnterTimestampFrameLocal(), now) end end
		elseif st:IsExit() and not st:ThreadStackWasOverflowed() and not st:ThreadStackIsUnderflowed() then
			local d, timer, now = st:ThreadStackDepth(), st:TimerId(), st:Timestamp()
			local el = it:GetCurrentThreadStackElement(d) close(d, timer, el:EnterTimestampFrameLocal(), now)
		end
	end
	local function top(src, n, main)
		local l = {}
		for th, q in src do
			local tn = s:FetchThreadDesc(th).ThreadName
			for timer, w in q do if w > long * 0.025 then local nm = s:FetchTimerDesc(timer).TimerName if not nm:lower():find("sleep") and not nm:lower():find("wait") and not nm:find("Thread %(FG%)") then table.insert(l, { w, nm, tn }) end end end
		end
		table.sort(l, function(x, y) return x[1] > y[1] end)
		local r = {} for k = 1, math.min(n, #l) do table.insert(r, string.format("%s[%s] %.0f", l[k][2], (l[k][3]:gsub("RBX ", ""):gsub("^%s+", "")), l[k][1])) end
		return table.concat(r, ", ")
	end
	table.insert(out, string.format("%.2f с: кадр %.0f мс (снят %.0f, долгие в снимке: %s)\n   сами: %s\n   вместе с вложенным: %s", sh[1], sh[2], long, table.concat(lens, " "), top(own, 12), top(whole, 12)))
	it:Dispose() s:Dispose()
end
-- скрипты: функции, которые дольше всего работали сами
if json then
	local ok, d = pcall(function() return game:GetService("HttpService"):JSONDecode(json) end)
	if ok and d.Functions then
		table.sort(d.Functions, function(x, y) return (x.TotalDuration or 0) > (y.TotalDuration or 0) end)
		table.insert(out, "функции скриптов, мс всего:")
		for k = 1, math.min(26, #d.Functions) do local f = d.Functions[k] table.insert(out, string.format("  %.0f %s %s:%s", (f.TotalDuration or 0) / 1000, tostring(f.Name), tostring(f.Source or ""):match("[^%.]*$"), tostring(f.Line or ""))) end
	end
end
return table.concat(out, "\n")
