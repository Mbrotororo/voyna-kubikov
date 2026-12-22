exec(compile(open(HERE_ + "/jugg.py", encoding="utf-8").read(), "jugg.py", "exec"), globals()); exec(compile(open(HERE_ + "/_fp.py", encoding="utf-8").read(), "_fp.py", "exec"), globals()); HIDE = False
def plates(g, L, w, z0, z1, p="arm"):
    m, h = (z0 + z1) / 2, (z1 - z0) / 2
    for s in (-1, 1): slab(g, p, oct_(w * .74, h, .12), s * w * .9, s * (w + .16), .88, .04, 3, z0=m); side(g, p, oct_(w * .74, h, .12), s * w * .9, s * (w + .16), .88, .04, 3, z=m)
def build():
    g = "hand"; tub(g, "blk", [(-.8, .36, .36, .13), (-.7, .4, .4, .15), (.8, .4, .4, .15)], .05, 2); slab(g, "arm", oct_(.3, .34, .08), .38, .5, .9, .03, 2, z0=.1); slab(g, "arm", oct_(.3, .34, .08), -.38, -.5, .9, .03, 2, z0=.1); [side(g, "armd", oct_(.28, .3, .08), s * .38, s * .47, .9, .03, 2, z=.1) for s in (-1, 1)]; [box(g, "armd", (0, s * .41, -.44), (.62, .08, .22), None, .03, 2) for s in (-1, 1)]
    g = "low"; quilt(g, -1.35, 1.35, .5, .5, .17, 6); plates(g, 2.7, .5, -.95, .75); tub(g, "geard", [(-1.36, .5, .5, .17), (-1.12, .53, .53, .18)], .03, 2); bolts(g, [(s * .24, z) for s in (-1, 1) for z in (-.7, .5)], -.65); bolts(g, [(s * .24, z) for s in (-1, 1) for z in (-.7, .5)], .65, s=1)
    g = "up"; quilt(g, -1.5, 1.5, .52, .52, .17, 6); plates(g, 3, .52, -.9, .9)
