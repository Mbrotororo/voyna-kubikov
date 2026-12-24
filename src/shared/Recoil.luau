-- Отдача: у каждого оружия свой рисунок, как в настоящих шутерах. Первый выстрел подбрасывает сильнее, дальше ствол ползёт вверх и водит вбок
-- всегда одинаково, поэтому к своему автомату можно привыкнуть и вести мышь навстречу. Сила в Guns (kick), тут только характер.
-- pull: куда тянет в начале очереди (минус вправо), wave и len: насколько и как часто водит потом, first: первый выстрел, hold: длинная очередь, back: какая доля сама возвращается
local Recoil = {}
local WAY: { [string]: { pull: number, wave: number, len: number, first: number, hold: number, back: number } } = {
	ak74m = { pull = -0.9, wave = 1.5, len = 15, first = 1.5, hold = 0.62, back = 0.45 }, -- сначала вправо и вверх, потом широко водит
	ak12 = { pull = -0.5, wave = 1.1, len = 17, first = 1.3, hold = 0.6, back = 0.5 }, -- ровнее старшего брата
	m4 = { pull = 0.35, wave = 1.0, len = 11, first = 1.15, hold = 0.72, back = 0.55 }, -- почти прямо вверх, мелкая дрожь
	pp19 = { pull = -0.3, wave = 0.9, len = 13, first = 1.1, hold = 0.7, back = 0.6 },
	pkm = { pull = 0.8, wave = 1.5, len = 19, first = 1.35, hold = 0.55, back = 0.35 }, -- тяжёлый: уводит надолго в одну сторону
	m249 = { pull = -0.6, wave = 1.7, len = 16, first = 1.2, hold = 0.58, back = 0.4 },
	svd = { pull = -0.8, wave = 0.6, len = 6, first = 1, hold = 1, back = 0.7 },
	m82 = { pull = -0.6, wave = 0.5, len = 5, first = 1, hold = 1, back = 0.72 },
	shotgun = { pull = 0.5, wave = 0.5, len = 5, first = 1, hold = 1, back = 0.75 },
	pm = { pull = -0.5, wave = 0.8, len = 7, first = 1, hold = 0.95, back = 0.7 },
	m9 = { pull = 0.4, wave = 0.8, len = 7, first = 1, hold = 0.95, back = 0.72 },
	scar = { pull = -0.7, wave = 1.2, len = 10, first = 1.55, hold = 0.7, back = 0.45 }, -- тяжёлый патрон: каждый выстрел чувствуется
	famas = { pull = 0.6, wave = 1.6, len = 9, first = 1.05, hold = 0.78, back = 0.5 }, -- самый быстрый, быстро гуляет
	m16 = { pull = 0.2, wave = 0.8, len = 13, first = 1.2, hold = 0.66, back = 0.58 },
	mp7 = { pull = 0.3, wave = 0.8, len = 12, first = 1, hold = 0.72, back = 0.62 }, p90 = { pull = -0.2, wave = 1, len = 16, first = 1, hold = 0.7, back = 0.6 },
	uzi = { pull = 0.6, wave = 1.2, len = 12, first = 1.1, hold = 0.75, back = 0.55 }, ppsh = { pull = -0.7, wave = 1.7, len = 14, first = 1.05, hold = 0.72, back = 0.5 },
	pkp = { pull = 0.6, wave = 1.2, len = 21, first = 1.3, hold = 0.5, back = 0.38 }, rpk74 = { pull = -0.6, wave = 1.2, len = 18, first = 1.25, hold = 0.56, back = 0.45 },
	awm = { pull = 0.6, wave = 0.5, len = 5, first = 1, hold = 1, back = 0.74 }, mosin = { pull = -0.7, wave = 0.5, len = 5, first = 1, hold = 1, back = 0.7 },
	obrez = { pull = -0.6, wave = 0.4, len = 4, first = 1, hold = 1, back = 0.7 }, flame = { pull = 0, wave = 0.5, len = 20, first = 1, hold = 0.8, back = 0.8 },
	glock = { pull = -0.3, wave = 0.8, len = 7, first = 1, hold = 0.95, back = 0.74 }, deagle = { pull = 0.6, wave = 0.7, len = 5, first = 1, hold = 1, back = 0.66 },
}
local ANY = { pull = 0, wave = 0.6, len = 9, first = 1, hold = 0.9, back = 0.7 }

-- n: который выстрел подряд. Отдаёт толчок вверх и вбок в градусах и долю, которая вернётся сама
function Recoil.step(q: any, n: number): (number, number, number)
	local w = WAY[q.id] or ANY
	local up = q.kick.X * (n <= 1 and w.first or n <= 6 and 1.08 or n <= 14 and (1.08 + w.hold) / 2 or w.hold)
	local start, far = math.clamp(1.2 - n / 9, 0, 1), math.clamp((n - 3) / 6, 0, 1)
	local side = w.pull * start + w.wave * far * math.sin((n - 4) / w.len * math.pi * 2)
	return up * (0.92 + math.random() * 0.16), q.kick.Y * (side + (math.random() * 2 - 1) * 0.35), w.back
end
-- одним словом для карточки в ангаре и доля полоски
function Recoil.word(q: any): (string, number)
	local x = q.kick and q.kick.X * math.min((q.auto and q.rpm or 200) / 420, 1.7) or 0
	return x < 1 and "слабая" or x < 1.4 and "средняя" or x < 3 and "сильная" or "огромная", math.clamp(x / 4, 0.06, 1)
end
return Recoil
