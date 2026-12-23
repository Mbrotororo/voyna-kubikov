-- Клавиши игрока: какое действие на какой клавише. Все остальные спрашивают отсюда, своих клавиш в коде ни у кого нет.
-- Окно настроек в MenuKeys, хранится в профиле (признак игрока keys).
local UIS = game:GetService("UserInputService")
local Gs = game:GetService("GuiService")
local Http = game:GetService("HttpService")
local RS = game:GetService("ReplicatedStorage")
local me = game:GetService("Players").LocalPlayer
local Keys = { open = false, down = {}, set = {}, num = {} }
local changed = Instance.new("BindableEvent") Keys.changed = changed.Event

local function weapons(p, n, word) local r = {} for i = 1, n do table.insert(r, { p .. i, word .. " " .. i, ({ "One", "Two", "Three", "Four", "Five", "Six" })[i] }) end return r end
local function join(...) local r = {} for _, l in { ... } do for _, q in l do table.insert(r, q) end end return r end
-- раздел: приставка, имя, действия { id, имя, клавиша по умолчанию }, мышь: { чувствительность, можно ли перевернуть }
Keys.Groups = {
	{ id = "", name = "Общее", list = { { "use", "Сесть, выйти, прыгнуть", "E" }, { "hangar", "Магазин и ангар", "H" }, { "sight", "Свой прицел", "B" }, { "keys", "Управление", "P" } } },
	{ id = "g_", name = "Боец", mouse = true, list = join({ { "g_fwd", "Вперёд", "W" }, { "g_back", "Назад", "S" }, { "g_left", "Влево", "A" }, { "g_right", "Вправо", "D" }, { "g_jump", "Прыжок", "Space" }, { "g_fire", "Огонь", "MouseButton1" }, { "g_aim", "Прицелиться", "MouseButton2" }, { "g_reload", "Перезарядка", "R" }, { "g_run", "Бег", "LeftShift" }, }, weapons("g_", 6, "Ячейка")) },
	{ id = "t_", name = "Танки и БТР", mouse = true, flip = true, list = join({ { "t_fwd", "Вперёд", "W" }, { "t_back", "Назад", "S" }, { "t_left", "Влево", "A" }, { "t_right", "Вправо", "D" }, { "t_brake", "Тормоз", "LeftControl" }, { "t_fix", "Ремонт", "R" }, { "t_seat", "Пересесть", "F" },
		{ "t_fire", "Пушка, ракета", "MouseButton1" }, { "t_second", "Второе оружие", "Space" }, { "t_lock", "Осмотреться, башня стоит", "MouseButton2" }, { "t_aim", "Прицел", "LeftShift" }, { "t_heat", "Тепловизор", "N" } }, weapons("t_", 4, "Снаряд"), { { "t_lu", "Прицел вверх", "Up" }, { "t_ld", "Прицел вниз", "Down" }, { "t_ll", "Прицел влево", "Left" }, { "t_lr", "Прицел вправо", "Right" } }) },
	{ id = "p_", name = "Самолёт", mouse = true, flip = true, list = join({ { "p_fwd", "Больше газ", "W" }, { "p_back", "Меньше газ", "S" }, { "p_left", "Крен влево", "A" }, { "p_right", "Крен вправо", "D" }, { "p_lu", "Нос вверх", "Up" }, { "p_ld", "Нос вниз", "Down" }, { "p_ll", "Нос влево", "Left" }, { "p_lr", "Нос вправо", "Right" }, { "p_brake", "Тормоз", "LeftControl" }, { "p_cobra", "Кобра", "Z" }, { "p_look", "Оглядеться", "C" },
		{ "p_fire", "Пушка", "MouseButton1" }, { "p_second", "Пуск, сброс", "Space" }, { "p_aim", "Приблизить", "MouseButton2" }, { "p_cab", "Глазами лётчика", "V" }, { "p_heat", "Тепловизор", "N" }, { "p_flare", "Ловушки", "X" }, { "p_fix", "Ремонт", "R" } }, weapons("p_", 6, "Подвеска")) },
	{ id = "h_", name = "Вертолёт", mouse = true, flip = true, list = join({ { "h_fwd", "Вперёд", "W" }, { "h_back", "Назад", "S" }, { "h_left", "Влево", "A" }, { "h_right", "Вправо", "D" }, { "h_up", "Выше", "LeftShift" }, { "h_down", "Ниже", "LeftControl" }, { "h_lu", "Нос вверх", "Up" }, { "h_ld", "Нос вниз", "Down" }, { "h_ll", "Нос влево", "Left" }, { "h_lr", "Нос вправо", "Right" }, { "h_look", "Оглядеться", "C" },
		{ "h_fire", "Пушка", "MouseButton1" }, { "h_second", "Пуск", "Space" }, { "h_aim", "Прицел", "MouseButton2" }, { "h_cab", "Глазами лётчика", "V" }, { "h_heat", "Тепловизор", "N" }, { "h_flare", "Ловушки", "X" }, { "h_fix", "Ремонт", "R" }, { "h_seat", "Пересесть", "F" } }, weapons("h_", 5, "Подвеска")) },
}
local Def, Group = {}, {}
for _, g in Keys.Groups do for _, q in g.list do Def[q[1]] = q[3] Group[q[1]] = g end end

-- ---------- подписи ----------
local NAME = { MouseButton1 = "ЛКМ", MouseButton2 = "ПКМ", MouseButton3 = "СКМ", LeftShift = "Shift", RightShift = "Прав. Shift", LeftControl = "Ctrl", RightControl = "Прав. Ctrl", LeftAlt = "Alt", RightAlt = "Прав. Alt", Space = "Пробел", Return = "Enter", CapsLock = "Caps", Backspace = "Back", Up = "Вверх", Down = "Вниз", Left = "Влево", Right = "Вправо",
	Zero = "0", One = "1", Two = "2", Three = "3", Four = "4", Five = "5", Six = "6", Seven = "7", Eight = "8", Nine = "9", Minus = "-", Equals = "=", Comma = ",", Period = ".", Semicolon = ";", Quote = "'", BackSlash = "\\", LeftBracket = "[", RightBracket = "]", Insert = "Ins", Delete = "Del", PageUp = "PgUp", PageDown = "PgDn",
	KeypadZero = "Num 0", KeypadOne = "Num 1", KeypadTwo = "Num 2", KeypadThree = "Num 3", KeypadFour = "Num 4", KeypadFive = "Num 5", KeypadSix = "Num 6", KeypadSeven = "Num 7", KeypadEight = "Num 8", KeypadNine = "Num 9", KeypadPlus = "Num +", KeypadMinus = "Num -", KeypadMultiply = "Num *", KeypadDivide = "Num /", KeypadPeriod = "Num .", KeypadEnter = "Num Ent" }
-- эти клавиши забирает сам Roblox или Windows
local BUSY = { Unknown = true, Escape = true, Slash = true, Backquote = true, F9 = true, F11 = true, F12 = true, Print = true, LeftSuper = true, RightSuper = true, LeftMeta = true, RightMeta = true, Menu = true }
function Keys.word(name) return name == "" and "нет" or NAME[name] or name end
function Keys.label(id) return Keys.word(Keys.get(id)) end

-- ---------- спросить ----------
function Keys.get(id) return Keys.set[id] or Def[id] or "" end
function Keys.name(i) -- имя клавиши или кнопки мыши
	local t = i.UserInputType
	if t == Enum.UserInputType.MouseButton1 or t == Enum.UserInputType.MouseButton2 or t == Enum.UserInputType.MouseButton3 then return t.Name end
	return i.KeyCode.Name
end
function Keys.is(i, id) local k = Keys.get(id) return k ~= "" and Keys.name(i) == k end
function Keys.on(id) return not Keys.open and Keys.down[Keys.get(id)] == true end
function Keys.axis(a, b) return (Keys.on(a) and 1 or 0) - (Keys.on(b) and 1 or 0) end
function Keys.sens(g) return Keys.num[g .. "s"] or 1 end -- чувствительность мыши в разделе
function Keys.flip(g) return Keys.num[g .. "f"] == 1 and -1 or 1 end
-- нажатие ушло мимо игры? Roblox помечает «обработано» и свои клавиши камеры (I, O, стрелки), а их игрок может взять себе.
-- Поэтому клавиатура мимо игры только в чате и в меню Roblox, мышь: когда щёлкнули по кнопке
function Keys.lost(i, gp)
	if not gp then return false end
	return i.UserInputType ~= Enum.UserInputType.Keyboard or UIS:GetFocusedTextBox() ~= nil or Gs.MenuIsOpen
end
UIS.InputBegan:Connect(function(i, gp) if not Keys.lost(i, gp) then Keys.down[Keys.name(i)] = true end end)
UIS.InputEnded:Connect(function(i) Keys.down[Keys.name(i)] = nil end)
UIS.WindowFocusReleased:Connect(function() table.clear(Keys.down) end)

-- ---------- поменять ----------
local token = 0
local function save()
	changed:Fire()
	token += 1
	local t = token
	task.delay(0.8, function() if t == token then RS.Shop:FireServer("keys", Http:JSONEncode({ k = Keys.set, n = Keys.num })) end end)
end
-- поставить клавишу. Занятую не отдаём, а говорим, чем она занята (просьба 1DEX1)
function Keys.bind(id, name)
	if BUSY[name] then return false, "Клавиша занята: Roblox" end
	local g = Group[id]
	if name ~= "" then
		for _, q in Keys.Groups do
			if q ~= g and q.id ~= "" and g.id ~= "" then continue end
			for _, z in q.list do if z[1] ~= id and Keys.get(z[1]) == name then return false, "Клавиша занята: " .. z[2] end end
		end
	end
	Keys.set[id] = name ~= Def[id] and name or nil
	save()
	return true
end
function Keys.tune(key, v) Keys.num[key] = v save() end
function Keys.reset(g) for _, q in g.list do Keys.set[q[1]] = nil end Keys.num[g.id .. "s"], Keys.num[g.id .. "f"] = nil, nil save() end

local function load()
	local s = me:GetAttribute("keys")
	if type(s) ~= "string" or token > 0 then return end
	local ok, d = pcall(Http.JSONDecode, Http, s)
	if not ok or type(d) ~= "table" then return end
	Keys.set, Keys.num = {}, {}
	for id, v in type(d.k) == "table" and d.k or {} do if Def[id] and type(v) == "string" then Keys.set[id] = v end end
	for id, v in type(d.n) == "table" and d.n or {} do if type(v) == "number" then Keys.num[id] = math.clamp(v, 0, 4) end end
	changed:Fire()
end
me:GetAttributeChangedSignal("keys"):Connect(load) load()
return Keys
