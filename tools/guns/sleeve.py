# рукав: предплечье и плечо, отдельно светлая манжета рубашки. Сама лепка в hands.py
exec(compile(open(HERE_ + "/hands.py", encoding="utf-8").read(), "hands.py", "exec"))
def build(): sleeve("low", 2.7, 1.0, .84, True); sleeve("up", 3.0, 1.02, .98, False); cuff("cuff", .78, .5); spread()
