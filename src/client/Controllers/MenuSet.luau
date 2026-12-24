-- Разделы ангара: по каким полкам разложена техника, авиация и оружие, и описания самолётов.
-- Пустой раздел в меню не показывается: появится первая САУ, появится и полка.
local RS = game:GetService("ReplicatedStorage")
local Cat = require(RS.Shared.Catalog)
local Set = {}
Set.List = {
	machine = { { "tank", "Танки" }, { "apc", "БТР" }, { "car", "Машины" }, { "sau", "САУ" }, { "arty", "Артиллерия" }, { "aa", "ПВО" }, { "fight", "Истребители" }, { "strike", "Штурмовики" }, { "bomber", "Бомбардировщики" }, { "heli", "Вертолёты" } },
	gun = { { "rifle", "Автоматы" }, { "smg", "ПП" }, { "mg", "Пулемёты" }, { "sniper", "Снайперские" }, { "shot", "Дробовики" }, { "pistol", "Пистолеты" }, { "rocket", "Гранатомёты" }, { "nade", "Гранаты" }, { "tool", "Инструменты" }, { "med", "Медицина" } },
} :: { [string]: { { string } } }
local OF = {
	scar = "rifle", famas = "rifle", m16 = "rifle", mp7 = "smg", p90 = "smg", uzi = "smg", ppsh = "smg", pkp = "mg", rpk74 = "mg", flame = "mg", awm = "sniper", mosin = "sniper", obrez = "shot", glock = "pistol", deagle = "pistol", rpg26 = "rocket", gustaf = "rocket", m9knife = "tool", mpl50 = "tool",
	ak12 = "rifle", ak74m = "rifle", m4 = "rifle", pp19 = "smg", pkm = "mg", m249 = "mg", svd = "sniper", m82 = "sniper", shotgun = "shot", pm = "pistol", m9 = "pistol",
	rpg7 = "rocket", javelin = "rocket", igla = "rocket", stinger = "rocket", rgd5 = "nade", m18 = "nade", molotov = "nade", tm62 = "nade", hammer = "tool", saw = "tool", wrench = "tool", medkit = "med", bandage = "med",
	mig27 = "strike", su17 = "strike", su25 = "strike", su24 = "bomber", su34 = "bomber", tu160 = "bomber", b2 = "bomber", m3 = "bomber",
}
function Set.of(id: string): string
	local c = Cat.By[id]
	return OF[id] or c and (c.class or c.kind == "heli" and "heli" or c.air and "fight" or c.kind == "tank" and "tank" or c.seats > 8 and "apc" or "car") or ""
end
-- одним словом, что это за техника
local ONE = { tank = "Танк", apc = "БТР", car = "Бронемашина", sau = "САУ", arty = "Артиллерия", aa = "ПВО", fight = "Истребитель", strike = "Штурмовик", bomber = "Бомбардировщик", heli = "Вертолёт" }
function Set.kind(id: string): string return id == "sr71" and "Разведчик" or ONE[Set.of(id)] or "" end
function Set.tab(id: string): string local c = Cat.By[id] return c and "machine" or "gun" end
-- полки, на которых что-то лежит
function Set.shelves(tab: string, ids: { string }): { { string } }
	local has, r = {}, {}
	for _, id in ids do has[Set.of(id)] = true end
	for _, q in Set.List[tab] or {} do if has[q[1]] then table.insert(r, q) end end
	return r
end
Set.TEXT = {
	mig21 = "Лёгкий и дешёвый. Бьёт в упор и быстро уходит", mig23 = "Крыло меняет размах. Ракеты видят дальше, чем у МиГ-21", mig27 = "Бронированный нос и шестиствольная пушка против танков", mig25 = "Самый быстрый в игре. Поворачивает тяжело, пушки нет",
	mig31 = "Дальние ракеты: сбивает, пока его ещё не видно", mig29 = "Вёрткий истребитель для ближнего боя", mig35 = "МиГ-29 нового поколения: резче и с большим запасом ловушек", su17 = "Штурмовик с ракетами и бомбами, держит попадания",
	su24 = "Летит низко и быстро, несёт много бомб", su25 = "«Грач»: летит медленно, зато в броне и с неуправляемыми ракетами", su27 = "Быстрый, вёрткий и дальнобойный", su30 = "Легче всех Су разворачивается на месте", su33 = "Морской Су-27: короткий разбег",
	su34 = "Бронированная кабина и большие бомбы", su35 = "Сильнейший из семейства Су: разгон, поворот, ракеты", su57 = "Ракеты спрятаны внутри, чужой радар ловит его плохо", f4 = "Две пушки скорости и запас ракет. Тяжёлый в повороте",
	sr71 = "Разведчик: 3000 км/ч, всего две ракеты. Сам находит вражескую авиацию и показывает её всем своим",
	tu160 = "Огромный. Несёт ядерную бомбу, одну за бой", m3 = "Один вылет, одна ядерная бомба", b2 = "Летающее крыло. Почти незаметен для ракет", mi24 = "Броня, пулемёт в носу и 8 мест для десанта", uh60 = "Возит 12 бойцов и прикрывает их пулемётом", ah64 = "Пушка следит за взглядом стрелка, ракеты пробивают любой танк",
} :: { [string]: string }
return Set
