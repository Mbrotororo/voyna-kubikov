--!strict
-- Всё оружие и вещи в руках: числа и точки на модели. Модели в GunParts (пишет tools/guns/data.py), картинки там же.
-- Точки в стадах от оси ствола: X вправо, Y вверх, перёд -Z. 1 метр = 3,57 стада.
local V = Vector3.new
local M = 3.57
export type Aim = { eye: Vector3, to: Vector3 }
export type Gun = {
	id: string, name: string, kind: string, slot: number, style: string,
	auto: boolean?, rpm: number?, mag: number?, spare: number?, dmg: number?, wall: number?, pen: number?, speed: number?, pellets: number?,
	kick: Vector3?, calm: number?, hip: number?, sharp: number?, -- отдача: вверх, вбок, назад; возврат; разброс от бедра и в прицеле, градусы
	aim: Aim?, fov: number?, scope: string?, aimT: number?, reload: number?,
	grip: Vector3, fore: Vector3?, at: Vector3?, mz: Vector3?, eject: Vector3?, slide: string?, back: number?, shell: string?, size: number?,
	knob: Vector3?, tilt: number?, cd: number?, use: number?, count: number?, r: number?,
	full: number?, reach: number?, snipe: boolean?, -- полный урон до, летит до (метры); снайперка в голову всегда 100
}
local L: { Gun } = {
	-- автоматы
	{ id = "ak12", name = "АК-12", kind = "gun", slot = 1, style = "ak", auto = true, rpm = 700, mag = 30, spare = 120, dmg = 34, wall = 40, pen = 10, speed = 900 * M, kick = V(0.66, 0.32, 0.12), calm = 9, hip = 1.7, sharp = 0.05,
		aim = { eye = V(0, 0.183, 1.12), to = V(0, 0.196, -0.97) }, fov = 52, aimT = 0.24, reload = 2.4, grip = V(0, -0.36, 0.71), fore = V(0, -0.02, -0.55), mz = V(0, 0, -1.67), eject = V(0.1, 0.06, 0.12), slide = "bolt", back = 0.3, shell = "rifle" },
	{ id = "ak74m", name = "АК-74М", kind = "gun", slot = 1, style = "ak", auto = true, rpm = 650, mag = 30, spare = 120, dmg = 33, wall = 40, pen = 10, speed = 900 * M, kick = V(0.78, 0.4, 0.14), calm = 8.5, hip = 1.8, sharp = 0.06,
		aim = { eye = V(0, 0.186, 0.86), to = V(0, 0.17, -1.25) }, fov = 54, aimT = 0.25, reload = 2.5, grip = V(0, -0.34, 0.66), fore = V(0, 0, -0.52), mz = V(0, 0, -1.68), eject = V(0.1, 0.06, 0.09), slide = "bolt", back = 0.3, shell = "rifle" },
	{ id = "m4", name = "М4", kind = "gun", slot = 1, style = "m4", auto = true, rpm = 800, mag = 30, spare = 120, dmg = 30, wall = 36, pen = 9, speed = 880 * M, kick = V(0.56, 0.28, 0.1), calm = 10, hip = 1.6, sharp = 0.05,
		aim = { eye = V(0, 0.186, 1.1), to = V(0, 0.2, -0.88) }, fov = 52, aimT = 0.22, reload = 2.2, grip = V(0, -0.38, 0.56), fore = V(0, 0, -0.5), mz = V(0, 0, -1.5), eject = V(0.08, 0.03, 0.15), slide = "bolt", back = 0.2, shell = "rifle" },
	-- выбор 1DEX1 от 23.12.2026: ещё автоматы
	{ id = "scar", name = "SCAR-H", kind = "gun", slot = 1, style = "m4", auto = true, rpm = 600, mag = 20, spare = 100, dmg = 42, wall = 58, pen = 13, speed = 800 * M, kick = V(1.02, 0.42, 0.17), calm = 8, hip = 2, sharp = 0.05,
		aim = { eye = V(0, 0.283, 1.1), to = V(0, 0.283, -0.625) }, fov = 52, aimT = 0.27, reload = 2.4, grip = V(0, -0.334, 0.636), fore = V(0, 0, -0.485), mz = V(0, 0, -1.73), eject = V(0.1, 0.01, 0.19), slide = "bolt", back = 0.24, shell = "rifle", size = 1.25 },
	{ id = "famas", name = "FAMAS", kind = "gun", slot = 1, style = "m4", auto = true, rpm = 950, mag = 25, spare = 125, dmg = 28, wall = 36, pen = 9, speed = 925 * M, kick = V(0.6, 0.36, 0.1), calm = 9.5, hip = 1.4, sharp = 0.06,
		aim = { eye = V(0, 0.407, 0.72), to = V(0, 0.407, -0.81) }, fov = 54, aimT = 0.22, reload = 2.6, grip = V(0, -0.31, 0.12), fore = V(0, -0.05, -0.4), mz = V(0, 0, -1.36), eject = V(0.09, 0.01, 0.6), slide = "bolt", back = 0.16, shell = "rifle" },
	{ id = "m16", name = "М16", kind = "gun", slot = 1, style = "m4", auto = true, rpm = 750, mag = 30, spare = 120, dmg = 32, wall = 40, pen = 10, speed = 945 * M, kick = V(0.58, 0.26, 0.11), calm = 9.5, hip = 1.9, sharp = 0.04,
		aim = { eye = V(0, 0.269, 1.12), to = V(0, 0.262, -1.167) }, fov = 50, aimT = 0.26, reload = 2.2, grip = V(0, -0.367, 0.8), fore = V(0, 0, -0.4), mz = V(0, 0, -1.87), eject = V(0.08, 0.01, 0.39), slide = "bolt", back = 0.2, shell = "rifle" },
	-- пулемёты
	{ id = "pkm", name = "ПКМ", kind = "gun", slot = 1, style = "box", auto = true, rpm = 700, mag = 100, spare = 200, dmg = 46, wall = 70, pen = 14, speed = 825 * M, kick = V(0.92, 0.46, 0.18), calm = 7, hip = 3, sharp = 0.09,
		aim = { eye = V(0, 0.222, 1.55), to = V(0, 0.2, -1.55) }, fov = 56, aimT = 0.42, reload = 5.2, grip = V(0, -0.42, 1.06), fore = V(0, -0.06, -0.3), mz = V(0, 0, -1.94), eject = V(-0.14, -0.04, 0.4), slide = "bolt", back = 0.36, shell = "rifle", size = 1.35 },
	{ id = "pkp", name = "Печенег", kind = "gun", slot = 1, style = "box", auto = true, rpm = 650, mag = 100, spare = 200, dmg = 47, wall = 70, pen = 14, speed = 825 * M, kick = V(0.8, 0.38, 0.17), calm = 7.4, hip = 3, sharp = 0.06,
		aim = { eye = V(0, 0.222, 1.55), to = V(0, 0.2, -1.55) }, fov = 56, aimT = 0.42, reload = 5.2, grip = V(0, -0.42, 1.06), fore = V(0, -0.06, -0.3), mz = V(0, 0, -1.96), eject = V(-0.14, -0.04, 0.4), slide = "bolt", back = 0.36, shell = "rifle", size = 1.35 },
	{ id = "rpk74", name = "РПК-74", kind = "gun", slot = 1, style = "ak", auto = true, rpm = 600, mag = 45, spare = 180, dmg = 35, wall = 40, pen = 10, speed = 960 * M, kick = V(0.56, 0.3, 0.12), calm = 8, hip = 2.4, sharp = 0.05,
		aim = { eye = V(0, 0.1836, 0.86), to = V(0, 0.17, -1.85) }, fov = 54, aimT = 0.32, reload = 2.9, grip = V(0, -0.34, 0.66), fore = V(0, 0, -0.52), mz = V(0, 0, -2.11), eject = V(0.1, 0.06, 0.09), slide = "bolt", back = 0.3, shell = "rifle" },
	{ id = "m249", name = "М249", kind = "gun", slot = 1, style = "box", auto = true, rpm = 800, mag = 100, spare = 200, dmg = 32, wall = 40, pen = 9, speed = 915 * M, kick = V(0.68, 0.38, 0.13), calm = 8, hip = 2.7, sharp = 0.08,
		aim = { eye = V(0, 0.25, 2.8), to = V(0, 0.235, 0.05) }, fov = 56, aimT = 0.38, reload = 4.8, grip = V(0, -0.46, 1.96), fore = V(0, -0.12, 0.92), mz = V(0, 0, -0.35), eject = V(0.15, -0.05, 1.6), slide = "bolt", back = 0.34, shell = "rifle" },
	-- снайперские
	{ id = "svd", name = "СВД", kind = "gun", slot = 1, style = "ak", rpm = 160, mag = 10, spare = 40, dmg = 86, wall = 90, pen = 16, speed = 830 * M, kick = V(2.9, 0.7, 0.26), calm = 5, hip = 3.4, sharp = 0.012,
		aim = { eye = V(0, 0.25, 1.75), to = V(0, 0.25, -1) }, fov = 13, scope = "pso", aimT = 0.34, reload = 2.9, grip = V(0, -0.38, 1.2), fore = V(0, 0, -0.2), mz = V(0, 0, -2.2), eject = V(0.1, 0.04, 0.6), slide = "bolt", back = 0.34, shell = "rifle", size = 1.35 },
	{ id = "m82", name = "М82", kind = "gun", slot = 1, style = "m4", rpm = 75, mag = 10, spare = 20, dmg = 190, wall = 700, pen = 28, speed = 853 * M, kick = V(6.2, 1.6, 0.5), calm = 3.6, hip = 5, sharp = 0.008,
		aim = { eye = V(0, 0.27, 1.6), to = V(0, 0.27, -1) }, fov = 8, scope = "mil", aimT = 0.46, reload = 3.4, grip = V(0, -0.48, 1.32), fore = V(0, -0.1, -0.05), mz = V(0, 0, -2.6), eject = V(0.13, 0.02, 0.7), slide = "bolt", back = 0.42, shell = "rifle", size = 2.5 },
	-- затворные: после выстрела правая рука передёргивает затвор за рукоять (knob)
	{ id = "awm", name = "AWM", kind = "gun", slot = 1, style = "bolt", rpm = 42, mag = 5, spare = 25, dmg = 160, wall = 260, pen = 22, speed = 900 * M, kick = V(4.6, 1.1, 0.38), calm = 4.2, hip = 4.4, sharp = 0.006, knob = V(0.18, -0.163, 0.735),
		aim = { eye = V(0, 0.191, 1.5), to = V(0, 0.191, -1) }, fov = 9, scope = "mil", aimT = 0.42, reload = 3.2, grip = V(0, -0.35, 0.9), fore = V(0, -0.1, -0.5), mz = V(0, 0, -2.32), eject = V(0.1, 0.05, 0.32), slide = "bolt", back = 0.36, shell = "rifle", size = 1.8 },
	{ id = "mosin", name = "Винтовка Мосина", kind = "gun", slot = 1, style = "clip", rpm = 38, mag = 5, spare = 35, dmg = 98, wall = 110, pen = 17, speed = 865 * M, kick = V(3.6, 0.9, 0.3), calm = 4.6, hip = 3.6, sharp = 0.012, knob = V(0.127, -0.145, 0.688),
		aim = { eye = V(0, 0.2245, 1.5), to = V(0, 0.2245, -1) }, fov = 15, scope = "pso", aimT = 0.36, reload = 3.4, grip = V(0, -0.17, 1.12), fore = V(0, -0.07, -0.2), mz = V(0, 0, -2.23), eject = V(0.06, 0.06, 0.55), slide = "bolt", back = 0.3, shell = "rifle", size = 1.35 },
	-- вблизи
	{ id = "pp19", name = "ПП-19", kind = "gun", slot = 1, style = "ak", auto = true, rpm = 750, mag = 30, spare = 150, dmg = 25, wall = 18, pen = 4, speed = 460 * M, kick = V(0.42, 0.24, 0.08), calm = 11, hip = 1.3, sharp = 0.12,
		aim = { eye = V(0, 0.192, 0.95), to = V(0, 0.168, -0.8) }, fov = 56, aimT = 0.2, reload = 2.2, grip = V(0, -0.31, 0.57), fore = V(0, 0, -0.45), mz = V(0, 0, -0.93), eject = V(0.1, 0.07, 0.1), slide = "bolt", back = 0.24, shell = "pistol", size = 0.75 },
	{ id = "shotgun", name = "Дробовик", kind = "gun", slot = 1, style = "pump", rpm = 70, mag = 7, spare = 35, dmg = 17, wall = 26, pen = 3, speed = 400 * M, pellets = 9, kick = V(4.2, 1, 0.38), calm = 5, hip = 3, sharp = 2,
		aim = { eye = V(0, 0.085, 1.05), to = V(0, 0.056, -1.6) }, fov = 58, aimT = 0.24, reload = 0.62, grip = V(0, -0.2, 0.66), fore = V(0, -0.08, -0.4), mz = V(0, 0, -1.75), eject = V(0.1, 0, 0.05), slide = "pump", back = 0.36, shell = "shell", size = 0.85 },
	{ id = "mp7", name = "MP7", kind = "gun", slot = 1, style = "m4", auto = true, rpm = 950, mag = 40, spare = 160, dmg = 23, wall = 22, pen = 7, speed = 720 * M, kick = V(0.36, 0.22, 0.07), calm = 11, hip = 1.2, sharp = 0.1,
		aim = { eye = V(0, 0.292, 0.92), to = V(0, 0.292, -0.348) }, fov = 56, aimT = 0.18, reload = 2, grip = V(0, -0.26, 0.218), fore = V(0, -0.12, -0.268), mz = V(0, 0, -0.77), eject = V(0.09, 0.02, 0.268), slide = "bolt", back = 0.14, shell = "pistol", size = 0.6 },
	{ id = "p90", name = "P90", kind = "gun", slot = 1, style = "m4", auto = true, rpm = 900, mag = 50, spare = 150, dmg = 24, wall = 22, pen = 7, speed = 715 * M, kick = V(0.38, 0.24, 0.07), calm = 11, hip = 1.2, sharp = 0.1,
		aim = { eye = V(0, 0.315, 0.05), to = V(0, 0.315, -0.649) }, fov = 54, aimT = 0.19, reload = 2.5, grip = V(0, -0.19, -0.19), fore = V(0, -0.23, -0.53), at = V(0.4, -0.46, -1.35), mz = V(0, 0, -0.92), eject = V(0.02, -0.34, 0.05), slide = "bolt", back = 0.08, shell = "pistol", size = 0.6 },
	{ id = "uzi", name = "Узи", kind = "gun", slot = 1, style = "m4", auto = true, rpm = 600, mag = 32, spare = 128, dmg = 25, wall = 14, pen = 3, speed = 400 * M, kick = V(0.4, 0.3, 0.08), calm = 10.5, hip = 1.4, sharp = 0.15,
		aim = { eye = V(0, 0.166, 1.08), to = V(0, 0.166, -0.484) }, fov = 58, aimT = 0.18, reload = 2, grip = V(0, -0.29, 0.177), fore = V(0, -0.03, -0.29), mz = V(0, 0, -0.88), eject = V(0.08, 0.05, 0.155), slide = "charge", back = 0.2, shell = "pistol", size = 0.7 },
	{ id = "ppsh", name = "ППШ-41", kind = "gun", slot = 1, style = "ak", auto = true, rpm = 950, mag = 71, spare = 142, dmg = 22, wall = 16, pen = 4, speed = 500 * M, kick = V(0.4, 0.32, 0.08), calm = 10, hip = 1.6, sharp = 0.18,
		aim = { eye = V(0, 0.159, 1.18), to = V(0, 0.133, -0.993) }, fov = 56, aimT = 0.24, reload = 3.2, grip = V(0, -0.148, 0.76), fore = V(0, -0.08, 0.16), mz = V(0, 0, -1.26), eject = V(0.05, 0.1, 0.2), slide = "bolt", back = 0.2, shell = "pistol", size = 0.75 },
	{ id = "obrez", name = "Обрез", kind = "gun", slot = 2, style = "double", rpm = 260, mag = 2, spare = 24, dmg = 19, wall = 26, pen = 3, speed = 360 * M, pellets = 9, kick = V(6.4, 1.6, 0.5), calm = 4.5, hip = 4, sharp = 3.2,
		aim = { eye = V(0, 0.082, 1.35), to = V(0, 0.0607, -1.04) }, fov = 60, aimT = 0.2, reload = 2.3, grip = V(0, -0.17, 0.58), fore = V(0, -0.05, -0.36), at = V(0.4, -0.55, -1.15), mz = V(0, 0, -1.08), shell = nil },
	-- огнемёт: струя горящей смеси летит дугой до 40 метров, где упала, там горит
	{ id = "flame", name = "Огнемёт М2", kind = "gun", slot = 1, style = "flame", auto = true, rpm = 540, mag = 90, spare = 90, dmg = 9, wall = 0, pen = 999, speed = 42 * M, kick = V(0.12, 0.16, 0.03), calm = 9, hip = 1.6, sharp = 0.9,
		aim = { eye = V(-0.12, 0.34, 1.3), to = V(-0.02, 0.1, -3) }, fov = 60, aimT = 0.3, reload = 4.4, grip = V(0, -0.4, 0.99), fore = V(0, -0.37, -0.353), at = V(0.5, -0.62, -0.62), mz = V(0, 0, -1.37) },
	-- пистолеты
	{ id = "pm", name = "ПМ", kind = "gun", slot = 2, style = "pistol", rpm = 380, mag = 8, spare = 40, dmg = 29, wall = 12, pen = 2, speed = 315 * M, kick = V(2.1, 0.6, 0.16), calm = 10, hip = 1.4, sharp = 0.2,
		aim = { eye = V(0, 0.056, 1.9), to = V(0, 0.046, -0.27) }, fov = 60, aimT = 0.17, reload = 1.7, grip = V(0, -0.25, 0.14), mz = V(0, 0, -0.3), eject = V(0.05, 0.02, 0.02), slide = "slide", back = 0.12, shell = "pistol", size = 0.65 },
	{ id = "m9", name = "М9", kind = "gun", slot = 2, style = "pistol", rpm = 400, mag = 15, spare = 60, dmg = 28, wall = 12, pen = 2, speed = 380 * M, kick = V(2, 0.55, 0.15), calm = 10, hip = 1.4, sharp = 0.18,
		aim = { eye = V(0, 0.058, 1.95), to = V(0, 0.05, -0.36) }, fov = 60, aimT = 0.17, reload = 1.7, grip = V(0, -0.3, 0.22), mz = V(0, 0, -0.4), eject = V(0.05, 0.02, 0), slide = "slide", back = 0.15, shell = "pistol", size = 0.7 },
	{ id = "glock", name = "Глок-17", kind = "gun", slot = 2, style = "pistol", rpm = 430, mag = 17, spare = 68, dmg = 27, wall = 12, pen = 2, speed = 375 * M, kick = V(1.8, 0.5, 0.14), calm = 10.5, hip = 1.3, sharp = 0.18,
		aim = { eye = V(0, 0.0595, 1.9), to = V(0, 0.0472, -0.3126) }, fov = 60, aimT = 0.16, reload = 1.6, grip = V(0, -0.27, 0.27), mz = V(0, 0, -0.35), eject = V(0.05, 0.02, 0.05), slide = "slide", back = 0.13, shell = "pistol", size = 0.7 },
	{ id = "deagle", name = "Дезерт Игл", kind = "gun", slot = 2, style = "pistol", rpm = 210, mag = 7, spare = 35, dmg = 62, wall = 34, pen = 7, speed = 470 * M, kick = V(4.6, 1.1, 0.34), calm = 7, hip = 2, sharp = 0.16,
		aim = { eye = V(0, 0.0617, 1.95), to = V(0, 0.0679, -0.442) }, fov = 58, aimT = 0.21, reload = 1.9, grip = V(0, -0.3, 0.27), mz = V(0, 0, -0.49), eject = V(0.06, 0.02, 0), slide = "slide", back = 0.14, shell = "pistol", size = 1.1 },
	-- против техники
	{ id = "rpg7", name = "РПГ-7", kind = "launch", slot = 3, style = "rocket", mag = 1, spare = 5, dmg = 160, pen = 500, speed = 115 * M, r = 7, kick = V(5, 1.6, 0.4), calm = 3, hip = 2, sharp = 0.25,
		aim = { eye = V(-0.1785, 0.13, 0.1), to = V(-0.1785, 0.13, -3) }, fov = 34, scope = "pgo", aimT = 0.4, reload = 3.4, grip = V(0, -0.42, -1.08), fore = V(0, -0.3, -0.56), mz = V(0, 0, -2.82), cd = 0.4 },
	{ id = "javelin", name = "Джавелин", kind = "launch", slot = 3, style = "tube", mag = 1, spare = 2, dmg = 200, pen = 750, speed = 140 * M, r = 8, kick = V(3, 0.8, 0.3), calm = 3, hip = 2, sharp = 0.2,
		aim = { eye = V(-0.553, 0.036, -0.3), to = V(-0.553, 0.036, -3) }, fov = 18, scope = "clu", aimT = 0.55, reload = 5, grip = V(-0.26, -0.52, -0.98), fore = V(-0.99, -0.52, -0.98), at = V(0.3, -0.98, -1.1), mz = V(0, 0, -2.15), cd = 0.5 },
	{ id = "igla", name = "Игла", kind = "launch", slot = 3, style = "tube", mag = 1, spare = 3, dmg = 180, pen = 60, speed = 570 * M, r = 6, kick = V(2.4, 0.8, 0.3), calm = 3, hip = 2, sharp = 0.2,
		aim = { eye = V(-0.036, 0.3, 1.2), to = V(-0.036, 0.3, -1) }, fov = 45, aimT = 0.4, reload = 4.2, grip = V(0, -0.5, -0.39), fore = V(0, -0.02, -1.35), mz = V(0, 0, -1.9), cd = 0.5 },
	{ id = "stinger", name = "Стингер", kind = "launch", slot = 3, style = "tube", mag = 1, spare = 3, dmg = 180, pen = 60, speed = 750 * M, r = 6, kick = V(2.4, 0.8, 0.3), calm = 3, hip = 2, sharp = 0.2,
		aim = { eye = V(-0.093, 0.385, 0.6), to = V(-0.093, 0.385, -2) }, fov = 45, aimT = 0.4, reload = 4.2, grip = V(0, -0.42, -0.86), fore = V(0, -0.5, -1.62), mz = V(0, 0, -2.72), cd = 0.5 },
	{ id = "rpg26", name = "РПГ-26", kind = "launch", slot = 3, style = "tube", mag = 1, spare = 2, dmg = 170, pen = 560, speed = 144 * M, r = 7, kick = V(4, 1.2, 0.35), calm = 3, hip = 2.4, sharp = 0.35,
		aim = { eye = V(0, 0.2285, 0.95), to = V(0, 0.2285, -0.69) }, fov = 50, aimT = 0.32, reload = 3.4, grip = V(0, -0.2, -0.1), fore = V(0, -0.2, -0.62), mz = V(0, 0, -1.42), cd = 0.4 },
	{ id = "gustaf", name = "Карл Густав", kind = "launch", slot = 3, style = "tube", mag = 1, spare = 4, dmg = 190, pen = 620, speed = 255 * M, r = 8, kick = V(5.4, 1.4, 0.45), calm = 3, hip = 2.2, sharp = 0.15,
		aim = { eye = V(-0.2, 0.168, 0), to = V(-0.2, 0.168, -3) }, fov = 26, scope = "pgo", aimT = 0.46, reload = 4.6, grip = V(0, -0.39, -0.59), fore = V(0, -0.4, -1.325), mz = V(0, 0, -1.72), cd = 0.4 },
	-- гранаты
	{ id = "rgd5", name = "Граната", kind = "throw", slot = 4, style = "throw", grip = V(0, -0.05, 0), at = V(0.5, -0.5, -1.1), count = 3, use = 0.95, dmg = 130, r = 4.5, speed = 72 },
	{ id = "m18", name = "Смок", kind = "throw", slot = 4, style = "throw", grip = V(0, -0.05, 0), at = V(0.5, -0.5, -1.1), count = 3, use = 0.95, speed = 72 },
	{ id = "molotov", name = "Молотов", kind = "throw", slot = 4, style = "throw", grip = V(0, -0.15, 0), at = V(0.5, -0.62, -1.15), count = 2, use = 0.95, dmg = 12, r = 2.5, speed = 62 },
	-- инструменты и помощь: первой в ячейке 5 лежит кувалда, она есть у всех
	{ id = "hammer", name = "Кувалда", kind = "melee", slot = 5, style = "hammer", grip = V(0, 0, 0.98), fore = V(0, 0, 0.42), at = V(0.3, -0.5, -1.12), use = 0.85, dmg = 25, wall = 900, r = 1.5 },
	{ id = "saw", name = "Бензопила", kind = "melee", slot = 5, style = "saw", auto = true, grip = V(0, 0.27, 0.72), fore = V(0, 0.55, -0.19), at = V(0.45, -0.5, -0.75), use = 0.12, dmg = 14, r = 1.2 },
	{ id = "wrench", name = "Ремонтный ключ", kind = "melee", slot = 5, style = "wrench", grip = V(0, 0, 0.42), at = V(0.48, -0.55, -1.0), use = 0.7, dmg = 25 },
	{ id = "m9knife", name = "Нож М9", kind = "melee", slot = 5, style = "knife", grip = V(0, 0, 0.32), at = V(0.42, -0.42, -0.95), use = 0.5, dmg = 40 },
	{ id = "mpl50", name = "Сапёрная лопатка", kind = "melee", slot = 5, style = "wrench", grip = V(0, 0, 0.55), at = V(0.46, -0.52, -1.0), use = 0.72, dmg = 45, r = 0.9 },
	{ id = "tm62", name = "Мина", kind = "mine", slot = 5, style = "two", grip = V(0.55, -0.02, 0.1), fore = V(-0.55, -0.02, 0.1), at = V(0.55, -0.85, -1.55), count = 3, use = 1.6, pen = 400, dmg = 220, r = 6 },
	{ id = "medkit", name = "Аптечка", kind = "heal", slot = 6, style = "medkit", grip = V(-0.46, -0.05, 0), at = V(0.62, -0.62, -1.5), count = 1, use = 3.4 },
	{ id = "bandage", name = "Бинт", kind = "heal", slot = 6, style = "bandage", grip = V(0, 0, 0), at = V(0.45, -0.55, -1.2), count = 2, use = 2.8 },
}
local Guns = { List = L, By = {} :: { [string]: Gun }, G = 9.81 * M, M = M }
for _, g in L do Guns.By[g.id] = g end
-- дальность в метрах: до первой полный урон, дальше второй пуля не летит (PLAN.md, «Дальность танков и оружия»)
for id, q in {
	m82 = { 1000, 2000 }, svd = { 600, 1300 }, pkm = { 300, 1000 }, m249 = { 200, 800 }, ak12 = { 150, 300 }, ak74m = { 150, 300 }, m4 = { 150, 300 },
	pp19 = { 50, 250 }, shotgun = { 15, 70 }, pm = { 25, 200 }, m9 = { 25, 200 }, rpg7 = { 500, 500 }, javelin = { 2000, 2000 }, igla = { 2000, 2000 }, stinger = { 2000, 2000 },
	awm = { 800, 1500 }, mosin = { 500, 1000 }, pkp = { 300, 1000 }, rpk74 = { 200, 800 }, scar = { 150, 300 }, famas = { 150, 300 }, m16 = { 150, 300 }, mp7 = { 50, 250 }, p90 = { 50, 250 }, uzi = { 50, 250 }, ppsh = { 50, 250 },
	deagle = { 40, 200 }, glock = { 25, 200 }, obrez = { 7, 35 }, gustaf = { 700, 700 }, rpg26 = { 250, 250 }, flame = { 40, 40 },
} do
	local g = Guns.By[id]
	if g then g.full, g.reach, g.snipe = q[1], q[2], g.scope == "pso" or g.scope == "mil" or nil end
end
-- самонаведение: T секунд захват, v м/с, turn градусов в секунду. air ловит самолёты, иначе наземную технику сверху
Guns.By.igla.seek = { air = true, T = 1.3, cone = 0.982, v = 210, turn = 75 }
Guns.By.stinger.seek = { air = true, T = 1.1, cone = 0.982, v = 230, turn = 80 }
Guns.By.javelin.seek = { T = 1.8, cone = 0.9925, v = 140, turn = 95 }
-- какая доля урона осталась на d метрах
function Guns.fade(g: Gun, d: number): number
	local a, b = g.full or 60, g.reach or 960
	return d <= a and 1 or 1 - (g.pellets and 0.65 or 0.5) * math.clamp((d - a) / math.max(b - a, 1), 0, 1)
end

-- части тела R15 -> место раны
Guns.Limb = {
	Head = "head", UpperTorso = "body", LowerTorso = "body", HumanoidRootPart = "body",
	LeftUpperArm = "larm", LeftLowerArm = "larm", LeftHand = "larm", RightUpperArm = "rarm", RightLowerArm = "rarm", RightHand = "rarm",
	LeftUpperLeg = "lleg", LeftLowerLeg = "lleg", LeftFoot = "lleg", RightUpperLeg = "rleg", RightLowerLeg = "rleg", RightFoot = "rleg",
} :: { [string]: string }
Guns.Wrap = { head = "Head", body = "UpperTorso", larm = "LeftLowerArm", rarm = "RightLowerArm", lleg = "LeftLowerLeg", rleg = "RightLowerLeg" } :: { [string]: string }
Guns.LimbName = { head = "голова", body = "грудь", larm = "левая рука", rarm = "правая рука", lleg = "левая нога", rleg = "правая нога" } :: { [string]: string }
Guns.LimbK = { head = 3, body = 1, larm = 0.7, rarm = 0.7, lleg = 0.75, rleg = 0.75 } :: { [string]: number }
return Guns
