# Рукав снайпера с травой и лоскутами.
exec(compile(open(HERE_ + "/sniper.py", encoding="utf-8").read().split("def build")[0], "sniper.py", "exec"), globals()); exec(compile(open(HERE_ + "/_fp.py", encoding="utf-8").read(), "_fp.py", "exec"), globals())
def build():
    g = "low"; fsleeve(g, "camo", 2.7, 1.0, .88); cuff_(g, "camo", 2.7, .88); fur(g, 95, around(.5, .5, -.75, 1.3), (.5, .95), (.05, .1), seed=21)
    g = "up"; fsleeve(g, "camo", 3.0, 1.02, .98); fur(g, 70, around(.52, .52, -1.0, 1.4), (.5, .95), (.05, .1), seed=22)
