# Рукав в камуфляже: подгиб, стропа с липучкой, шов.
exec(compile(open(HERE_ + "/army.py", encoding="utf-8").read(), "army.py", "exec"), globals()); exec(compile(open(HERE_ + "/marine.py", encoding="utf-8").read().split("def build")[0].replace("VAR =", "VM ="), "marine.py", "exec"), globals()); VAR = {**VAR, **VM}
exec(compile(open(HERE_ + "/_fp.py", encoding="utf-8").read(), "_fp.py", "exec"), globals())
def build():
    g = "low"; fsleeve(g, "camo", 2.7, 1.0, .88); cuff_(g, "camo", 2.7, .88); tub(g, "web", [(-.78, .475, .475, .17), (-.6, .48, .48, .17)], .02, 1); [box(g, "geard", (s * .485, 0, -.69), (.03, .5, .24), None, .01, 2) for s in (-1, 1)]; [seam(g, "camo", [(x, y, z * 1.2) for z in (1, 0, -.9)], .02) for x, y in ((.5, .3), (-.5, .3), (.5, -.3), (-.5, -.3))]
    g = "up"; fsleeve(g, "camo", 3.0, 1.02, .98); [box(g, "camo", (s * .53, 0, .2), (.05, .56, 1.0), None, .02, 2) for s in (-1, 1)]
