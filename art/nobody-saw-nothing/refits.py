"""Ship refits: one bolt-on part per upgrade. Each sits on z = 0 with -Y pointing outward."""
from kit import *
from alien import INK

STEEL, PALE, DARK, COPPER = '#7f8d92', '#e6e2d3', '#2b3136', '#c9773f'


def ringm(r, z, w, c):
    return tube([(math.cos(a) * r, math.sin(a) * r, z) for a in [i / 20 * math.tau for i in range(20)]], w, mat(c), close=True)


def beam():  # emitter horn on the front lip
    o = [lathe([(0, .02), (.1, .0), (.13, .16), (.2, .34), (.27, .42), (.25, .46), (.17, .36), (0, .3)], mat(PALE), sub=1, seg=28), ball((0, 0, .39), (.17, .17, .09), mat('#dcff7a', glow=2), seg=20), ringm(.135, .14, .028, INK), ball((0, 0, .02), .15, mat(STEEL), seg=20)]
    for p in o:
        p.data.transform(Matrix.LocRotScale(V((0, 0, .02)), Euler((2.0, 0, 0)), None))
    return o


def pull():  # copper induction coil
    return [lathe([(0, 0), (.27, 0), (.27, .07), (.16, .1), (.13, .5), (0, .5)], mat(DARK), sub=1, seg=24)] + [ringm(.2 - i * .012, .14 + i * .085, .048, COPPER) for i in range(5)] + [ball((0, 0, .6), .13, mat('#8fe6ff', glow=2), seg=20)]


def cell():  # fat battery in a cradle
    o = [tube([(-.3, 0, .2), (.3, 0, .2)], .17, mat('#e2b43a'), caps=False), tube([(-.31, 0, .2), (-.19, 0, .2)], .178, mat(DARK), caps=False), ball((.33, 0, .2), (.05, .08, .08), mat(PALE), seg=16), tube([(.34, 0, .2), (.42, .08, .2), (.42, .12, .02)], .025, mat('#ff5a3c'))]
    o += [box((x, 0, .08), (.07, .42, .16), mat(STEEL), bevel=.02) for x in (-.13, .19)]
    return o + [box((.03 + i * .06, -.13, .28), (.035, .03, .07), mat('#a9ff6a', glow=1.6), (.75, 0, 0), .008) for i in range(3)]


def guns():  # finned laser cannon
    b = [tube([(0, .25, .2), (0, -.2, .2)], .13, mat(STEEL)), tube([(0, -.2, .2), (0, -.72, .2)], .062, mat(PALE), caps=False), ball((0, -.76, .2), (.095, .07, .095), mat('#ff4a22', glow=2), seg=20), box((0, .05, .06), (.2, .3, .14), mat(DARK), bevel=.03)]
    for i in range(3):
        q = lathe([(.1, -.018), (.125, -.018), (.125, .018), (.1, .018)], mat(DARK), (0, -.36 - i * .11, .2), (math.pi / 2, 0, 0), sub=0, seg=20)
        b.append(q)
    return b


def armour():  # riveted patch plate
    o = [box((0, 0, .05), (.78, .62, .09), mat('#a7553c'), bevel=.035)]
    return o + [ball((x, y, .1), (.045, .045, .03), mat(PALE), seg=14) for x in (-.29, 0, .29) for y in (-.21, .21)]


def jets():  # rocket nozzle, exhaust toward -Y
    o = [lathe([(0, -.42), (.14, -.36), (.24, -.1), (.25, .16), (.17, .28), (.2, .38), (.27, .5), (.24, .5), (.14, .36), (0, .33)], mat('#d9dcd2'), sub=1, seg=28), ringm(.255, .05, .03, '#ff5a3c'), ringm(.262, .5, .024, INK), ball((0, 0, .42), (.17, .17, .05), mat('#ffd98a', glow=2), seg=20)]
    for p in o:
        p.data.transform(Matrix.LocRotScale(V((0, 0, .27)), Euler((math.pi / 2, 0, 0)), None))
    return o + [box((0, .1, .06), (.12, .4, .2), mat(DARK), bevel=.03)]


def hush():  # car muffler with a bent tailpipe
    return [tube([(-.26, 0, .19), (.26, 0, .19)], .15, mat('#8d8a86')), tube([(.3, 0, .19), (.46, 0, .2), (.52, -.06, .36), (.52, -.1, .5)], .055, mat(STEEL), caps=False), tube([(-.12, 0, .19), (-.08, 0, .19)], .163, mat(DARK), caps=False), tube([(.1, 0, .19), (.14, 0, .19)], .163, mat(DARK), caps=False), box((0, 0, .05), (.34, .2, .1), mat(DARK), bevel=.02)]


def dish():  # call-jamming dish
    o = [lathe([(0, 0), (.16, .02), (.33, .1), (.44, .22), (.42, .24), (.31, .13), (.15, .05), (0, .035)], mat(PALE), sub=1, seg=32), ringm(.435, .23, .02, INK), tube([(0, 0, .03), (0, 0, .34)], .022, mat(DARK)), ball((0, 0, .37), .06, mat('#ff4a22', glow=2), seg=16)]
    for p in o:
        p.data.transform(Matrix.LocRotScale(V((0, 0, .44)), Euler((.85, 0, 0)), None))
    return o + [tube([(0, .02, 0), (0, .03, .43)], .055, mat(STEEL)), ball((0, .03, .43), .085, mat(DARK), seg=16), lathe([(0, 0), (.17, 0), (.15, .07), (0, .08)], mat(DARK), sub=1, seg=20)]
