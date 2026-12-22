# Дымовая граната: 146 мм, диаметр 64 мм
exec(compile(open(HERE_ + "/rgd5.py", encoding="utf-8").read().split("def build")[0], "rgd5.py", "exec"))
def build():
    lz("body", "olive", [(-.56, .26), (-.56, .3), (-.54, .33), (-.51, .33), (-.49, .312), (.38, .312), (.4, .33), (.43, .33), (.45, .3), (.44, .15), (.46, .14)]); lz("body", "olived", [(.24, .3125), (.241, .316), (.36, .316), (.361, .3125)]); lz("body", "white", [(-.1, .3122), (-.099, .3145), (.02, .3145), (.021, .3122)])
    for i in range(5): a = (i - 2) * .26; box("body", "white", (math.sin(a) * .311, -math.cos(a) * .311, -.26), (.03, .008, .1), M.Rotation(a, 4, "Z"), 0)
    for k in range(4): a = k * pi / 2 + .4; cyl("body", "hole", (math.sin(a) * .2, math.cos(a) * .2, .445), (math.sin(a) * .2, math.cos(a) * .2, .4535), .045, n=14, bevel=0)
    lever("lever", "ring", .46, .335, .9, .08)
