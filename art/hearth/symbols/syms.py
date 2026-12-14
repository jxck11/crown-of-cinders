"""The twelve Hearth symbols, modelled procedurally. Each builder returns a dict:
elev/lens/margin for the camera, and anim(t) (t in 0..1, t=0 is the rest pose used for the still)."""
import math, random
import bpy, bmesh
from mathutils import Vector
import lib
from lib import *

RUBY = (1.0, 0.03, 0.06)
AMBER = (1.0, 0.62, 0.02)
EMERALD = (0.02, 0.85, 0.22)
SAPPHIRE = (0.05, 0.3, 1.0)
AMETHYST = (0.62, 0.12, 1.0)
EMBER = (1.0, 0.13, 0.0)
EMBER_HI = (1.0, 0.5, 0.06)


def ease(t):
    return t * t * (3 - 2 * t)


def bell(t, c=0.5, w=0.25):
    """smooth 0..1..0 bump centred at c with half-width w"""
    d = abs(t - c) / w
    return 0.0 if d >= 1 else (math.cos(d * PI) + 1) / 2


def circ(R, y, r, n=10):
    """closed small circular profile for shape_lathe: list of (scale, y, inset)"""
    return [(1.0, y + r * math.sin(2 * PI * k / n), R + r * math.cos(2 * PI * k / n)) for k in range(n)]


# ------------------------------------------------------------------ lows: forged iron badges
def badge(outline, gem_n, color, rivet_n, gem_scale=0.5, rivet_phase=0.0, step=False, gem_outline=None,
          inlay=True, corner_studs=None, seed=0):
    iron = mat_iron(); trim = mat_gold(0.55, 'trim', (0.95, 0.68, 0.3)); gem = mat_gem(color, 0.9, n=gem_n if gem_n > 5 else gem_n * 2, size=gem_scale)
    grp = empty('badge')
    # plate: back, side wall, raised rim, recessed field, raised boss, gem seat
    prof = [(0.0, 0.16), (1.0, 0.16, 0.05), (1.0, 0.12, 0.0), (1.0, -0.06, 0.0), (1.0, -0.12, 0.04), (1.0, -0.12, 0.15),
            (1.0, -0.03, 0.20), (1.0, -0.03, 0.26),
            (gem_scale + 0.2, -0.05), (gem_scale + 0.15, -0.14), (gem_scale + 0.06, -0.15), (gem_scale + 0.02, -0.08), (0.0, -0.08)]
    pl = shape_lathe('plate', outline, prof, iron, parent=grp)
    mod_bevel(pl, 0.022, 3, 28)
    go = gem_outline or outline
    c = sum(outline, Vector((0, 0))) / len(outline)
    gpts = [c + (Vector(p) - c) * gem_scale for p in go]
    gm = gem_cut('gem', gpts, gem, gem_n, table=0.46, crown=0.2, pav=0.06, parent=grp, step=step)
    gm.location.y = -0.135
    # bezel around the gem and a thin inlay line in the field
    shape_lathe('bezel', gpts, circ(-0.035, -0.155, 0.04), trim, closed=True, parent=grp)
    if inlay:
        shape_lathe('inlay', outline, circ(0.215, -0.04, 0.022, 8), trim, closed=True, parent=grp)
    rivets(outline, 1.0, -0.125, 0.05, iron, rivet_n, inset=0.095, phase=rivet_phase, parent=grp)
    if corner_studs:
        for (x, z, r) in corner_studs:
            s = ico('stud', trim, r, 2, smooth=True, parent=grp); s.scale = (1, 0.7, 1); s.location = (x, -0.13, z)
    grp.rotation_euler = (math.radians(4), 0, math.radians(-13))

    def anim(t):
        # 3D wobble that swings the speculars across the facets, with a gem flash at the turn
        grp.rotation_euler = (math.radians(4 + 5 * math.sin(4 * PI * t) * bell(t, 0.5, 0.5)), 0,
                              math.radians(-13 + 30 * math.sin(2 * PI * t)))
        set_em('gem', 1.0 + 2.2 * bell(t, 0.3, 0.28) + 1.2 * bell(t, 0.75, 0.2))
    return dict(elev=6, lens=90, margin=1.34, anim=anim)


def build_L1():
    o = outline_circle(1.0, 200, 8, 0.045)
    return badge(o, 10, RUBY, 8, 0.5, 0.5, gem_outline=outline_circle(1.0, 200))


def build_L2():
    o = outline_ngon(6, 1.08, 0.0, 180, 3)
    return badge(o, 6, AMBER, 6, 0.5, 0.0, step=True)


def build_L3():
    o = outline_poly([(0, 1.22), (-1.0, 0), (0, -1.22), (1.0, 0)], 180, 3)
    return badge(o, 4, EMERALD, 4, 0.48, 0.0, step=True)


def build_L4():
    o = outline_kite(0.86, 0.98, -1.28, 180)
    return badge(o, 9, SAPPHIRE, 7, 0.5, 0.0, step=False)


def build_L5():
    o = outline_teardrop(1.12, 1.22, 180, 1.5)
    return badge(o, 9, AMETHYST, 7, 0.5, 0.5)



# ------------------------------------------------------------------ H1 the Crown of Cinders
def build_H1():
    gold = mat_gold(0.3); iron = mat_iron(); gem = mat_gem(EMBER, 0.95, deep=(0.25, 0.0, 0.0), hi=EMBER_HI)
    grp = empty('crown')
    R, bh, N = 1.0, 0.5, 8
    nth, nv = N * 36, 22
    heights = {0: 1.22, 1: 0.95, 7: 0.95, 2: 0.9, 6: 0.9}     # k=0 faces the camera

    def spike(theta):
        u = (theta + PI / 2) * N / (2 * PI)
        k = round(u); d = abs(u - k) * 2
        hk = heights.get(k % N, 0.5)
        s = max(0.0, 1 - d * 1.12)
        return 0.1 + hk * (s ** 1.25 * 0.8 + 0.2 * s ** 0.5)

    def rad(z):
        t = max(0.0, z - bh)
        return R + 0.2 * t ** 1.5 + 0.025 * math.sin(min(z, bh) / bh * PI)

    bm = bmesh.new(); grid = []
    for i in range(nth):
        th = 2 * PI * i / nth; H = bh + spike(th); col = []
        for j in range(nv + 1):
            z = H * j / nv; r = rad(z)
            col.append(bm.verts.new((r * math.cos(th), r * math.sin(th), z)))
        grid.append(col)
    for i in range(nth):
        a, b = grid[i], grid[(i + 1) % nth]
        for j in range(nv):
            bm.faces.new((a[j], b[j], b[j + 1], a[j + 1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new('wall'); bm.to_mesh(me); bm.free()
    wall = add_obj('wall', me, gold, parent=grp)
    sd = wall.modifiers.new('sol', 'SOLIDIFY'); sd.thickness = 0.12; sd.offset = 0
    mod_bevel(wall, 0.02, 2, 50); mod_split(wall, 50)
    # scorched iron band with gold rims
    band = lathe('band', [(R + 0.065, 0.07), (R + 0.1, 0.1), (R + 0.105, bh - 0.1), (R + 0.07, bh - 0.07), (R + 0.02, bh - 0.07), (R + 0.02, 0.07)],
                 iron, 128, True, parent=grp)
    mod_bevel(band, 0.012, 2, 30)
    torus('rim', R + 0.07, 0.085, gold, 0.02, parent=grp)
    torus('rim', R + 0.075, 0.06, gold, bh - 0.02, parent=grp)
    for k in range(56):   # beaded wire under the upper rim
        th = 2 * PI * k / 56
        bd = ico('bead', gold, 0.03, 1, smooth=True, parent=grp); bd.location = ((R + 0.115) * math.cos(th), (R + 0.115) * math.sin(th), bh - 0.105)
    # raised ridge up each spike, ball finials, gems
    for k in range(N):
        th = -PI / 2 + 2 * PI * k / N
        H = bh + spike(th)
        front = k in (0, 1, 7)
        zs = [bh + 0.04 + (H - bh - 0.06) * t / 10 for t in range(11)]
        pts = [((rad(z) + 0.065) * math.cos(th), (rad(z) + 0.065) * math.sin(th), z) for z in zs]
        tube('rib', pts, [0.05 * (1 - 0.7 * t / 10) for t in range(11)], gold, parent=grp)
        fin = ico('finial', gold, 0.115 if k == 0 else 0.095, 3, smooth=True, parent=grp)
        fin.location = (rad(H) * math.cos(th), rad(H) * math.sin(th), H + 0.05)
        zc = bh * 0.5
        if k % 2 == 0:
            o = outline_circle(1.0, 48)
            sx, sz = (0.2, 0.17) if k == 0 else (0.15, 0.13)
            gpts = [Vector((p.x * sx, p.y * sz)) for p in o]
            gm = gem_cut('gem', gpts, gem, 8, 0.5, 0.09, 0.03, parent=grp)
            bz = shape_lathe('bezel', gpts, circ(-0.02, 0.0, 0.035), gold, closed=True, parent=grp)
            for ob_ in (gm, bz):
                ob_.rotation_euler = (0, 0, th + PI / 2)
                ob_.location = ((R + 0.13) * math.cos(th), (R + 0.13) * math.sin(th), zc)
        else:
            gpts = [Vector(p) for p in ((0, 0.13), (-0.1, 0), (0, -0.13), (0.1, 0))]
            gm = gem_cut('gem', gpts, gem, 4, 0.45, 0.07, 0.03, parent=grp, step=True)
            bz = shape_lathe('bezel', gpts, circ(-0.015, 0.0, 0.028), gold, closed=True, parent=grp)
            for ob_ in (gm, bz):
                ob_.rotation_euler = (0, 0, th + PI / 2)
                ob_.location = ((R + 0.125) * math.cos(th), (R + 0.125) * math.sin(th), zc)
        for dth in (-0.2, 0.2):
            rv = ico('rivet', gold, 0.035, 2, smooth=True, parent=grp)
            rv.location = ((R + 0.11) * math.cos(th + dth), (R + 0.11) * math.sin(th + dth), zc)
        if k == 0:   # ember set in the tall front spike
            zz = bh + (H - bh) * 0.36
            gpts = [Vector(p) for p in ((0, 0.16), (-0.085, 0), (0, -0.13), (0.085, 0))]
            gm = gem_cut('gem', gpts, gem, 4, 0.4, 0.06, 0.03, parent=grp, step=True)
            bz = shape_lathe('bezel', gpts, circ(-0.012, 0.0, 0.024), gold, closed=True, parent=grp)
            for ob_ in (gm, bz):
                ob_.rotation_euler = (math.radians(-10), 0, 0)
                ob_.location = (0, -(rad(zz) + 0.11), zz)
    # bed of cinders inside
    cin = lathe('cinders', [(0.0, 0.42), (0.6, 0.38), (R - 0.02, 0.3)], mat_molten(5.0, 4.0, 0.52), 48, parent=grp)
    fire_light((0, 0, 0.55), 60, 0.3, parent=grp)
    f = fire((0, 0, 0.3), 0.95, 2.0, 1.0)
    f['ob'].parent = grp
    sp = sparks(9, (1.0, 0.6, 0.9, 1.9), 4)
    grp.rotation_euler = (math.radians(-2), math.radians(4), 0)

    def anim(t):
        a = bell(t, 0.5, 0.5)
        k = ease(a)
        grp.rotation_euler = (math.radians(-2 - 9 * k), math.radians(4 + 9 * math.sin(2 * PI * t)), math.radians(10 * math.sin(2 * PI * t)))
        grp.location = (0, 0, 0.1 * k)
        set_em('gem', 1 + 2.0 * k); set_em('fire', 1 + 1.5 * k); set_lights(1 + 3 * k)
        fire_set(t * 2, power=0.9 * k, hscale=0.35 + 0.65 * k)
        for i, s in enumerate(sp):
            s.location.z = 0.9 + ((i * 0.37 + t * 2) % 1.0) * 1.2
    return dict(elev=13, lens=80, margin=1.16, anim=anim)


# ------------------------------------------------------------------ H2 the King's Sword
def build_H2():
    steel = mat_steel(); gold = mat_gold(0.3); gem = mat_gem(EMBER, 0.95, deep=(0.25, 0.0, 0.0), hi=EMBER_HI)
    grp = empty('sword'); grp.rotation_mode = 'ZYX'
    L = 2.15

    def wf(s):
        return 0.34 * (1 - 0.22 * s) * (1.0 if s < 0.8 else max(0.0, 1 - ((s - 0.8) / 0.2) ** 1.7))

    b = blade('blade', L, wf, lambda s: 0.07 * (1 - 0.5 * s), steel, 60, fuller=0.15, parent=grp)
    b.location.z = 0.1
    mod_bevel(b, 0.006, 2, 25)
    # molten fuller: an emissive core lying in the groove on both faces
    mol = mat_molten(16.0, 5.0, 0.36, group='fuller')
    for side in (-1, 1):
        fu = blade('fuller', L * 0.74, lambda s: 0.1 * (1 - s ** 6), lambda s: 0.012, mol, 30, ridge=False, parent=grp)
        fu.location = (0, side * 0.019, 0.16)
    # crossguard
    pts = [(-0.86, 0, 0.26), (-0.7, 0, 0.14), (-0.4, 0, 0.03), (0, 0, 0.0), (0.4, 0, 0.03), (0.7, 0, 0.14), (0.86, 0, 0.26)]
    tube('guard', pts, [0.09, 0.1, 0.12, 0.15, 0.12, 0.1, 0.09], gold, 8, parent=grp, kind='NURBS')
    for sx in (-1, 1):
        e = ico('gend', gold, 0.15, 3, smooth=True, parent=grp); e.location = (sx * 0.88, 0, 0.28)
        for q in (0.45, 0.62):
            c = torus('gring', 0.12, 0.034, gold, 0, 24, 8, parent=grp)
            c.rotation_euler = (0, math.radians(90 - sx * 14), 0); c.location = (sx * q, 0, 0.04 + (q - 0.4) * 0.3)
    boss = lathe('boss', [(0.0, -0.17), (0.2, -0.16), (0.25, -0.1), (0.25, 0.1), (0.2, 0.16), (0.0, 0.17)], gold, 8, parent=grp)
    boss.rotation_euler = (math.radians(90), 0, math.radians(22.5)); boss.location = (0, 0, 0.02)
    mod_bevel(boss, 0.02, 2, 20)
    for p in boss.data.polygons:
        p.use_smooth = False
    for side in (-1, 1):
        gm = gem_cut('gem', outline_circle(0.15, 32), gem, 8, 0.5, 0.07, 0.02, parent=grp)
        gm.location = (0, side * 0.17, 0.02)
        if side > 0:
            gm.rotation_euler = (0, 0, PI)
    collar = lathe('collar', [(0.12, 0.08), (0.36, 0.1), (0.39, 0.17), (0.34, 0.24), (0.12, 0.24)], gold, 4, parent=grp)
    collar.scale = (1, 0.42, 1); collar.rotation_euler = (0, 0, PI / 4)
    mod_bevel(collar, 0.015, 2, 30)
    # grip: leather with gold wire, wheel pommel
    grip = lathe('grip', [(0.085, -0.08), (0.11, -0.2), (0.12, -0.42), (0.105, -0.66), (0.09, -0.76)], mat_leather(), 24, parent=grp)
    hel = []
    for i in range(121):
        t = i / 120; z = -0.1 - 0.64 * t; a = t * 2 * PI * 7
        r = 0.115 + 0.012 * math.sin(t * PI)
        hel.append((r * math.cos(a), r * math.sin(a), z))
    tube('wire', hel, 0.014, gold, 3, parent=grp)
    for z in (-0.09, -0.76):
        torus('ferrule', 0.105, 0.04, gold, z, 32, 10, parent=grp)
    pom = lathe('pommel', [(0.0, -0.11), (0.17, -0.11), (0.28, -0.055), (0.28, 0.055), (0.17, 0.11), (0.0, 0.11)], gold, 10, parent=grp)
    pom.rotation_euler = (math.radians(90), 0, 0); pom.location = (0, 0, -1.0)
    mod_bevel(pom, 0.02, 2, 20)
    for side in (-1, 1):
        gm = gem_cut('gem', outline_circle(0.11, 24), gem, 6, 0.5, 0.05, 0.02, parent=grp)
        gm.location = (0, side * 0.11, -1.0)
        if side > 0:
            gm.rotation_euler = (0, 0, PI)
    fire_light((0, -0.25, 0.9), 14, 0.2, parent=grp)
    base = (0, math.radians(43), math.radians(12))
    grp.rotation_euler = base
    grp.location = (-0.4, 0, -0.4)

    def anim(t):
        k = ease(bell(t, 0.45, 0.45))
        pull = -0.12 * bell(t, 0.15, 0.15) + 0.1 * bell(t, 0.5, 0.3)
        d = Vector((math.sin(base[1]), 0, math.cos(base[1])))
        grp.location = Vector((-0.4, 0, -0.4)) + d * pull
        grp.rotation_euler = (0, base[1] + math.radians(3 * math.sin(2 * PI * t)), base[2] + math.radians(46 * math.sin(2 * PI * t) * (1 - 0.3 * k)))
        set_em('fuller', 1 + 2.6 * k); set_em('gem', 1 + 2 * k); set_lights(1 + 4 * k)
    return dict(elev=8, lens=90, margin=1.13, anim=anim)


# ------------------------------------------------------------------ H3 the Chalice of coals
def build_H3():
    gold = mat_gold(0.25); iron = mat_iron(); gem = mat_gem(EMBER, 0.95, deep=(0.25, 0.0, 0.0), hi=EMBER_HI)
    grp = empty('chalice')
    outer = [(0.0, 0.0), (0.66, 0.0), (0.72, 0.05), (0.7, 0.12), (0.5, 0.17), (0.26, 0.26), (0.16, 0.42), (0.14, 0.52)]
    stem = [(0.14, 0.8), (0.16, 0.9), (0.32, 0.97), (0.66, 1.12), (0.9, 1.42), (0.98, 1.8), (1.0, 2.0), (1.04, 2.06)]
    inner = [(0.96, 2.06), (0.9, 1.75), (0.8, 1.45), (0.5, 1.25), (0.0, 1.2)]
    cup = lathe('cup', outer + stem + inner, gold, 72, parent=grp)
    mod_subsurf(cup, 2)
    knop = lathe('knop', [(0.12, 0.5), (0.24, 0.54), (0.33, 0.62), (0.34, 0.68), (0.33, 0.74), (0.24, 0.82), (0.12, 0.86)], iron, 10, parent=grp)
    mod_bevel(knop, 0.02, 2, 20)
    for p in knop.data.polygons:
        p.use_smooth = False
    band = lathe('band', [(0.985, 1.84), (1.03, 1.84), (1.05, 1.87), (1.06, 2.03), (1.07, 2.08), (1.02, 2.11), (0.95, 2.08), (0.95, 1.95)], iron, 96, True, parent=grp)
    mod_bevel(band, 0.012, 2, 30)
    rv_n = 14
    for k in range(rv_n):
        th = 2 * PI * (k + 0.5) / rv_n
        rv = ico('rivet', gold, 0.035, 2, smooth=True, parent=grp); rv.location = (1.07 * math.cos(th), 1.07 * math.sin(th), 1.96)
    torus('ring', 0.17, 0.045, gold, 0.47, parent=grp); torus('ring', 0.17, 0.045, gold, 0.88, parent=grp)
    torus('footring', 0.69, 0.05, gold, 0.1, parent=grp)

    def rz(z):
        P = stem[2:]
        for (r0, z0), (r1, z1) in zip(P[:-1], P[1:]):
            if z0 <= z <= z1:
                return r0 + (r1 - r0) * (z - z0) / (z1 - z0)
        return P[-1][0]
    # gadroon lobes on the lower bowl, gems round the upper bowl
    for k in range(12):
        th = -PI / 2 + 2 * PI * (k + 0.5) / 12
        zs = [1.0 + (1.38 - 1.0) * t / 8 for t in range(9)]
        pts = [((rz(z) + 0.0) * math.cos(th), (rz(z) + 0.0) * math.sin(th), z) for z in zs]
        tube('lobe', pts, [0.03 + 0.085 * math.sin(PI * t / 8) ** 0.7 for t in range(9)], gold, 5, parent=grp)
    for k in range(6):
        th = -PI / 2 + 2 * PI * k / 6
        o = outline_circle(1.0, 40)
        gpts = [Vector((p.x * 0.14, p.y * 0.2)) for p in o]
        gm = gem_cut('gem', gpts, gem, 8, 0.5, 0.07, 0.03, parent=grp)
        bz = shape_lathe('bezel', gpts, circ(-0.02, 0.0, 0.032), gold, closed=True, parent=grp)
        for ob_ in (gm, bz):
            ob_.rotation_euler = (math.radians(-12), 0, th + PI / 2)
            ob_.location = (0.975 * math.cos(th), 0.975 * math.sin(th), 1.62)
    coal = mat_coal(5.0)
    rnd = random.Random(11)
    for i in range(30):
        a = rnd.uniform(0, 2 * PI); rr = 0.78 * math.sqrt(rnd.random())
        c = ico('coal', coal, rnd.uniform(0.16, 0.27), 2, 0.5, i, smooth=False, parent=grp)
        c.location = (rr * math.cos(a), rr * math.sin(a), 2.0 + 0.34 * (1 - rr / 0.78) + rnd.uniform(-0.03, 0.05))
        c.rotation_euler = (rnd.uniform(0, 6), rnd.uniform(0, 6), rnd.uniform(0, 6))
    bed = lathe('bed', [(0.0, 2.02), (0.93, 1.98)], mat_molten(7.0, 5.0, 0.45), 32, parent=grp)
    fire_light((0, 0, 2.7), 70, 0.3, parent=grp)
    f = fire((0, 0, 2.0), 0.92, 1.3, 1.0, seed=4)
    f['ob'].parent = grp
    sp = sparks(8, (0.8, 0.4, 2.6, 3.5), 9)
    grp.rotation_euler = (0, math.radians(-4), 0)

    def anim(t):
        k = ease(bell(t, 0.45, 0.45))
        fire_set(t, power=1 + 1.6 * k, hscale=1 + 0.5 * k)
        set_em('gem', 1 + 2 * k); set_em('fire', 1 + 1.2 * k); set_lights(1 + 2 * k)
        sq = 0.05 * bell(t, 0.12, 0.12) - 0.04 * bell(t, 0.4, 0.25)
        grp.scale = (1 + sq, 1 + sq, 1 - sq)
        grp.rotation_euler = (0, math.radians(-4 + 5 * math.sin(2 * PI * t)), 0)
        for i, s in enumerate(sp):
            s.location.z = 2.5 + ((i * 0.37 + t) % 1.0) * 1.3
    return dict(elev=14, lens=80, margin=1.06, extra=[(0, 0, 3.4)], anim=anim)


# ------------------------------------------------------------------ H4 the Signet ring
def build_H4():
    gold = mat_gold(0.3); iron = mat_iron(); gem = mat_gem((1.0, 0.16, 0.0), 0.7, deep=(0.25, 0.0, 0.0), hi=(1.0, 0.4, 0.03), size=0.43, coat=0.12, ior=1.45)
    grp = empty('ring')
    R = 0.8
    n = 96
    pts, rad = [], []
    for i in range(n):
        a = 2 * PI * i / n
        pts.append((R * math.sin(a), 0, -R * math.cos(a)))
        top = (1 - math.cos(a)) / 2          # 0 at the bottom, 1 at the head
        rad.append(0.085 + 0.1 * top ** 2.2)
    band = tube('band', pts, rad, gold, 8, parent=grp, cyclic=True)
    band.scale = (1, 1.7, 1)
    # engraved shoulders: bead rows either side of the head
    for sx in (-1, 1):
        for j, a in enumerate((0.5, 0.68, 0.86, 1.04)):
            aa = PI - sx * a
            rr = 0.085 + 0.1 * ((1 - math.cos(aa)) / 2) ** 2.2
            bd = ico('bead', gold, 0.05 - j * 0.004, 2, smooth=True, parent=grp)
            bd.location = ((R + rr * 0.9) * math.sin(aa) , -rr * 1.55, -(R) * math.cos(aa))
    head = lathe('head', [(0.0, 0.62), (0.3, 0.64), (0.4, 0.8), (0.52, 1.02), (0.56, 1.1), (0.5, 1.14), (0.42, 1.1), (0.0, 1.08)], gold, 8, parent=grp)
    head.rotation_euler = (0, 0, PI / 8)
    mod_bevel(head, 0.025, 2, 20)
    for p in head.data.polygons:
        p.use_smooth = False
    go = outline_ngon(8, 0.43, PI / 8, 64, 0)
    gm = gem_cut('gem', go, gem, 8, 0.56, 0.12, 0.05, parent=grp, step=True)
    gm.rotation_euler = (math.radians(-90), 0, 0); gm.location = (0, 0, 1.11)
    for k in range(8):   # claws
        a = PI / 8 + 2 * PI * k / 8
        c = ico('claw', gold, 0.06, 2, smooth=True, parent=grp); c.location = (0.47 * math.cos(a), 0.47 * math.sin(a), 1.15)
    fire_light((0.3, -0.9, 0.2), 8, 0.2, parent=grp)
    grp.rotation_mode = 'ZXY'
    base = (math.radians(42), 0, math.radians(-30))
    grp.rotation_euler = base

    def anim(t):
        k = ease(bell(t, 0.45, 0.45))
        grp.rotation_euler = (base[0] + math.radians(8 * k), 0, base[2] + math.radians(38 * math.sin(2 * PI * t)))
        grp.location = (0, 0, 0.08 * k)
        set_em('gem', 1 + 2.4 * k); set_lights(1 + 5 * k)
    return dict(elev=8, lens=90, margin=1.2, anim=anim)


# ------------------------------------------------------------------ W the Wild seal
def build_W():
    gold = mat_gold(0.25); iron = mat_iron()
    bright = mat_gold(0.0, 'goldbright', (1.0, 0.8, 0.36))
    bb = bright.node_tree.nodes['Principled BSDF']
    bb.inputs['Emission Color'].default_value = (1.0, 0.62, 0.16, 1)
    S(bright.node_tree, bb.inputs['Emission Strength'], em_socket(bright.node_tree, 1.0, 'letters', 0.85))
    grp = empty('seal')
    rnd = random.Random(3)
    ph = [rnd.uniform(0, 6.28) for _ in range(4)]
    o = []
    for i in range(220):
        a = 2 * PI * i / 220
        r = 1.04 + 0.008 * math.sin(5 * a + ph[0]) + 0.006 * math.sin(9 * a + ph[1])
        o.append(Vector((r * math.cos(a), r * math.sin(a))))
    half = [(0.0, -0.1), (0.66, -0.1), (0.7, -0.19), (0.76, -0.215), (0.83, -0.19), (0.88, -0.14), (0.95, -0.15), (1.0, -0.08)]
    prof = half + [(sx, -y) for sx, y in half[::-1]]
    disc = shape_lathe('disc', o, prof, gold, parent=grp)
    mod_bevel(disc, 0.015, 2, 25)
    mol = mat_molten(5.5, 3.2, 0.5, group='fire')
    bar_o = outline_poly([(-1.42, 0.0), (-1.2, -0.42), (1.2, -0.42), (1.42, 0.0), (1.2, 0.42), (-1.2, 0.42)], 200, 2)
    soot = mat_soot()
    frame = shape_lathe('frame', bar_o, [(0.0, -0.17), (1.0, -0.17, 0.09), (1.0, -0.24, 0.07), (1.0, -0.24, 0.02), (1.0, -0.19, 0.0),
                                         (1.0, 0.19, 0.0), (1.0, 0.24, 0.02), (1.0, 0.24, 0.07), (1.0, 0.17, 0.09), (0.0, 0.17)], gold, parent=grp)
    mod_bevel(frame, 0.012, 2, 25)
    for side in (-1, 1):
        fld = lathe('field', [(0.0, 0.0), (0.67, 0.0)], mol, 48, parent=grp)
        fld.rotation_euler = (math.radians(90), 0, 0); fld.location = (0, side * 0.105, 0)
        if side > 0:
            fld.rotation_euler = (math.radians(-90), 0, 0)
        sg = empty('side', grp); sg.rotation_euler = (0, 0, 0 if side < 0 else PI)
        plate = shape_lathe('plate', bar_o, [(0.0, -0.175), (1.0, -0.175, 0.08)], soot, parent=sg)
        txt, (tw, th_) = text_mesh('WILD', 0.62, 0.05, 0.012, bright, 1.08, parent=sg)
        k = min(2.3 / tw, 0.66 / th_)
        txt.scale = (k, 1, k); txt.location = (0, -0.225, 0.0)
        for sx in (-1, 1):
            rv = ico('rivet', gold, 0.035, 2, smooth=True, parent=sg); rv.location = (sx * 1.27, -0.19, 0)
        # beads round the rim
        rivets(o, 0.915, -0.165, 0.032, gold, 28, parent=sg)
    fire_light((0, -0.6, 0.55), 22, 0.3, parent=grp); fire_light((0, -0.6, -0.55), 22, 0.3, parent=grp)
    f = fire((0, 0.35, -0.4), 1.25, 2.3, 0.9, seed=5, spread=0.62)
    sp = sparks(8, (1.2, 0.3, 0.4, 1.6), 12)
    grp.rotation_euler = (math.radians(3), 0, math.radians(-4))

    def anim(t):
        k = ease(bell(t, 0.5, 0.5))
        tt = min(1.0, max(0.0, (t - 0.08) / 0.8))
        spin = ease(ease(tt)) * 2 * PI - math.radians(14) * bell(t, 0.05, 0.09)
        grp.rotation_euler = (math.radians(3), 0, math.radians(-4) + spin)
        set_em('letters', 1 + 1.2 * k)
        s_ = 1 + 0.07 * k
        grp.scale = (s_, s_, s_)
        set_em('fire', 1 + 1.6 * k); set_lights(1 + 2.5 * k)
        fire_set(t, power=1 + 1.3 * k, hscale=1 + 0.22 * k)
        for i, s in enumerate(sp):
            s.location.z = 0.4 + ((i * 0.37 + t) % 1.0) * 1.3
    return dict(elev=5, lens=100, margin=1.08, extra=[(0, 0, 1.7)], anim=anim)


# ------------------------------------------------------------------ S the Bonus brazier
def build_S():
    iron = mat_iron(); gold = mat_gold(0.3)
    grp = empty('brazier')
    bowl = lathe('bowl', [(0.0, 0.92), (0.4, 0.94), (0.8, 1.08), (1.02, 1.3), (1.1, 1.52), (1.16, 1.56), (1.1, 1.62), (1.0, 1.58),
                          (0.92, 1.36), (0.7, 1.16), (0.0, 1.1)], iron, 72, parent=grp)
    mod_bevel(bowl, 0.02, 2, 30)
    torus('rim', 1.12, 0.065, gold, 1.59, parent=grp)
    torus('rim2', 0.96, 0.04, gold, 1.24, parent=grp)
    for k in range(16):
        th = 2 * PI * (k + 0.5) / 16
        rv = ico('rivet', gold, 0.045, 2, smooth=True, parent=grp); rv.location = (1.07 * math.cos(th), 1.07 * math.sin(th), 1.42)
    for a in (210, 330, 90):
        th = math.radians(a); c, s_ = math.cos(th), math.sin(th)
        pts = [(0.55 * c, 0.55 * s_, 1.02), (0.5 * c, 0.5 * s_, 0.75), (0.62 * c, 0.62 * s_, 0.42), (0.88 * c, 0.88 * s_, 0.14), (1.05 * c, 1.05 * s_, 0.02), (1.2 * c, 1.2 * s_, 0.1)]
        tube('leg', pts, [0.1, 0.085, 0.08, 0.085, 0.1, 0.07], iron, 6, parent=grp, kind='NURBS')
        ft = ico('foot', gold, 0.1, 2, smooth=True, parent=grp); ft.location = (1.2 * c, 1.2 * s_, 0.12)
    torus('brace', 0.6, 0.045, iron, 0.5, parent=grp)
    drop = lathe('drop', [(0.0, 0.66), (0.1, 0.72), (0.16, 0.84), (0.1, 0.92), (0.0, 0.94)], gold, 16, parent=grp)
    # coals and fire
    coal = mat_coal(5.0)
    rnd = random.Random(21)
    for i in range(34):
        a = rnd.uniform(0, 2 * PI); rr = 0.86 * math.sqrt(rnd.random())
        c = ico('coal', coal, rnd.uniform(0.17, 0.28), 2, 0.5, i, smooth=False, parent=grp)
        c.location = (rr * math.cos(a), rr * math.sin(a), 1.55 + 0.3 * (1 - rr / 0.86) + rnd.uniform(-0.03, 0.05))
        c.rotation_euler = (rnd.uniform(0, 6), rnd.uniform(0, 6), rnd.uniform(0, 6))
    lathe('bed', [(0.0, 1.56), (0.98, 1.52)], mat_molten(7.0, 5.0, 0.45), 32, parent=grp)
    fire_light((0, 0, 2.2), 110, 0.3, parent=grp)
    f = fire((0, 0, 1.5), 1.15, 2.0, 1.15, seed=2, spread=0.6)
    # BONUS plaque: iron plate, gold frame, letters cut through to the fire
    pg = empty('plaque', grp); pg.location = (0, -1.0, 0.42); pg.rotation_euler = (math.radians(-6), 0, 0)
    po = outline_poly([(-1.25, 0.4), (-1.34, 0.0), (-1.25, -0.4), (1.25, -0.4), (1.34, 0.0), (1.25, 0.4)], 200, 2)
    fr = shape_lathe('pframe', po, [(0.0, 0.06), (1.0, 0.06), (1.0, -0.07, 0.0), (1.0, -0.07, 0.065), (1.0, -0.02, 0.08), (0.0, -0.02)], gold, parent=pg)
    mod_bevel(fr, 0.012, 2, 25)
    shape_lathe('pplate', po, [(0.0, -0.025), (1.0, -0.025, 0.075)], mat_soot(), parent=pg)
    txt, (tw, th_) = text_mesh('BONUS', 0.6, 0.03, 0.008, mat_molten(3.2, 4.0, 0.2, group='letters'), 1.1, parent=pg)
    k = min(2.2 / tw, 0.56 / th_)
    txt.scale = (k, 1, k); txt.location = (0, -0.045, 0.0)
    for sx in (-1, 1):
        ch = tube('chain', [(sx * 1.0, 0.0, 0.36), (sx * 1.03, 0.25, 0.75), (sx * 0.95, 0.75, 1.15)], 0.03, iron, 4, parent=pg)
        rv = ico('rivet', gold, 0.05, 2, smooth=True, parent=pg); rv.location = (sx * 1.17, -0.07, 0.0)
    fire_light((0, -1.5, 0.45), 6, 0.3, parent=grp)
    sp = sparks(10, (1.0, 0.4, 2.2, 3.6), 7)

    def anim(t):
        k = ease(bell(t, 0.45, 0.45))
        sq = 0.06 * bell(t, 0.1, 0.1) - 0.05 * bell(t, 0.38, 0.25)
        grp.scale = (1 + sq, 1 + sq, 1 - sq)
        fire_set(t, power=1 + 1.5 * k, hscale=1 + 0.2 * k)
        set_em('letters', 1 + 2.5 * bell(t, 0.5, 0.4)); set_em('fire', 1 + 1.3 * k); set_lights(1 + 2 * k)
        pg.rotation_euler = (math.radians(-6 - 10 * math.sin(2 * PI * t) * (1 - t)), 0, 0)
        for i, s in enumerate(sp):
            s.location.z = 2.2 + ((i * 0.37 + t) % 1.0) * 1.5
    return dict(elev=10, lens=85, margin=1.05, extra=[(0, 0, 3.8)], anim=anim)


# ------------------------------------------------------------------ P the golden Phoenix
def build_P():
    gold = mat_gold(0.2, 'pgold', (1.0, 0.78, 0.34)); fgold = mat_gold(0.2, 'fgold', (1.0, 0.76, 0.32), hot=0.5, hotglow=5.0)
    grp = empty('phoenix')
    core = mat_emit((1.0, 0.72, 0.32), 9.0, 'core')
    eye = mat_emit((1.0, 0.4, 0.05), 6.0, 'core')

    def feather(L, W, parent, mat=fgold, curve=0.0):
        fb = blade('feather', L, lambda s: W * min(1.0, (s * 6 + 0.02) ** 0.5) * (1 - s ** 2.4) ** 0.7,
                   lambda s: 0.05 * (1 - 0.6 * s), mat, 20, parent=parent)
        if curve:
            for v in fb.data.vertices:
                t = v.co.z / L
                v.co.x += curve * L * t * t
        return fb
    wings = []; wgs = []
    for sx in (-1, 1):
        wg = empty('wing', grp); wg.location = (sx * 0.2, 0.0, 0.34)
        wgs.append((wg, sx))
        A1 = Vector((0.62, 0.0, 0.8))
        for j in range(6):          # primaries fan from the wrist, tips up
            u = j / 5
            th = math.radians(-4 + 70 * u)
            fb = feather(1.2 - 0.22 * u, 0.2, wg, curve=sx * 0.1)
            bp = A1 * (1 - 0.05 * j)
            fb.location = (sx * bp.x, 0.03 + 0.014 * j, bp.z); fb.rotation_euler = (0, sx * th, 0)
            wings.append((fb, sx, th))
        for j in range(6):          # secondaries hang along the arm
            u = j / 5
            th = math.radians(80 + 52 * u)
            fb = feather(1.05 - 0.42 * u, 0.2, wg, curve=sx * 0.08)
            bp = A1 * (0.82 - 0.7 * u)
            fb.location = (sx * bp.x, 0.05 + 0.012 * j, bp.z); fb.rotation_euler = (0, sx * th, 0)
            wings.append((fb, sx, th))
        for j in range(7):          # coverts over the arm
            u = j / 6
            th = math.radians(28 + 92 * (1 - u))
            fb = feather(0.5 - 0.12 * (1 - u), 0.15, wg, gold, curve=sx * 0.08)
            bp = A1 * (0.1 + 0.9 * u)
            fb.location = (sx * bp.x, -0.04 - 0.006 * j, bp.z); fb.rotation_euler = (0, sx * th, 0)
            wings.append((fb, sx, th))
        tube('arm', [(0, -0.06, 0), (sx * A1.x * 0.5, -0.09, A1.z * 0.55), (sx * A1.x, -0.08, A1.z), (sx * (A1.x + 0.04), -0.07, A1.z + 0.16)],
             [0.13, 0.1, 0.085, 0.04], gold, 8, parent=wg, kind='NURBS')
        sh = ico('shoulder', gold, 0.17, 3, smooth=True, parent=wg); sh.scale = (1, 0.6, 1); sh.location = (sx * 0.02, -0.07, 0.0)
    # tail
    tails = []
    for j, (a, L) in enumerate(((0, 1.4), (-17, 1.22), (17, 1.22), (-34, 0.98), (34, 0.98))):
        fb = feather(L, 0.19, grp, curve=0.12 * (1 if a > 0 else -1 if a < 0 else 0))
        fb.location = (0, 0.03 + 0.01 * abs(a) / 17, -0.28); fb.rotation_euler = (0, math.radians(180 + a), 0)
        tails.append((fb, a))
    # body, neck, head
    body = lathe('body', [(0.0, -0.62), (0.12, -0.5), (0.26, -0.2), (0.33, 0.12), (0.3, 0.38), (0.2, 0.58), (0.13, 0.75), (0.0, 0.8)], gold, 32, parent=grp)
    body.scale = (1, 0.7, 1)
    for row in range(3):            # breast feathers as overlapping scales
        for q in range(-row - 1, row + 2):
            if abs(q) > 2:
                continue
            sc_ = ico('scale', gold, 0.085, 2, smooth=True, parent=grp)
            sc_.scale = (0.9, 0.35, 1.2); sc_.location = (q * 0.12, -0.2 + 0.03 * abs(q), 0.0 - row * 0.16 + 0.0)
    gm = ico('core', core, 0.16, 3, smooth=True, parent=grp); gm.scale = (1, 0.5, 1.15); gm.location = (0, -0.21, 0.27)
    cg = gem_cut('coregem', outline_circle(0.17, 32), mat_gem((1.0, 0.55, 0.1), 2.2, 'core', deep=(0.9, 0.2, 0.0), hi=(1.0, 0.95, 0.75)), 8, 0.5, 0.07, 0.02, parent=grp)
    cg.location = (0, -0.25, 0.27); cg.scale = (1, 1, 1.15)
    gm.hide_render = True
    torus_ = shape_lathe('corebez', [Vector((p.x, p.y * 1.15)) for p in outline_circle(0.17, 48)], circ(-0.02, 0.0, 0.035), gold, closed=True, parent=grp)
    torus_.location = (0, -0.245, 0.27)
    neck = tube('neck', [(0, 0, 0.6), (0.03, -0.02, 0.82), (-0.02, -0.03, 1.0), (-0.1, -0.03, 1.1)], [0.14, 0.11, 0.1, 0.1], gold, 8, parent=grp, kind='NURBS')
    head = ico('head', gold, 0.15, 3, smooth=True, parent=grp); head.scale = (1.4, 1.0, 1.25); head.location = (-0.12, -0.03, 1.14)
    beak = lathe('beak', [(0.0, 0.0), (0.1, 0.02), (0.08, 0.14), (0.0, 0.36)], gold, 12, parent=grp)
    beak.rotation_euler = (0, math.radians(-105), 0); beak.location = (-0.26, -0.03, 1.13)
    ey = ico('eye', eye, 0.035, 2, smooth=True, parent=grp); ey.location = (-0.17, -0.18, 1.19)
    for j, (a, L) in enumerate(((35, 0.42), (58, 0.36), (80, 0.28))):
        fb = feather(L * 1.2, 0.075, grp, curve=0.25)
        fb.location = (-0.04, 0.0, 1.24); fb.rotation_euler = (0, math.radians(a - 20), 0)
    fire_light((0, -0.7, 0.27), 16, 0.2, (1.0, 0.6, 0.25), parent=grp)
    f = fire((0, 0.3, -0.5), 1.5, 2.6, 1.0, seed=9, spread=0.7)
    sp = sparks(8, (1.3, 0.3, -0.5, 1.6), 15)

    def anim(t):
        # anticipation (fold) -> spread wide with overshoot -> settle; core ignites, flame aura rises
        fold = -0.3 * bell(t, 0.14, 0.14) + 0.2 * bell(t, 0.42, 0.2) + 0.08 * bell(t, 0.7, 0.2)
        k = ease(bell(t, 0.5, 0.42))
        for wg, sx in wgs:
            wg.rotation_euler = (0, sx * math.radians(-48 * fold), 0)
        for fb, sx, th in wings:
            fb.rotation_euler = (0, sx * (th + (th - 0.9) * 0.35 * fold), 0)
        for fb, a in tails:
            fb.rotation_euler = (0, math.radians(180 + a * (1 + 0.8 * k)), 0)
        grp.location = (0, 0, -0.1 * bell(t, 0.14, 0.14) + 0.12 * k)
        set_em('core', 1 + 2.0 * k); set_em('tips', 1 + 1.3 * k); set_lights(1 + 4 * k)
        fire_set(t, power=0.75 * k, hscale=0.5 + 0.5 * k)
        for i, s in enumerate(sp):
            s.location.z = -0.5 + ((i * 0.37 + t) % 1.0) * 2.2
    return dict(elev=4, lens=90, margin=1.1, anim=anim)


def build_FT():
    f = fire((0, 0, 0), 0.8, 1.6, 1.0)
    lathe('bed', [(0.0, 0.0), (0.8, 0.0)], mat_molten(7.0, 5.0, 0.45), 32)
    return dict(elev=10, lens=80, margin=1.0, extra=[(0, 0, 1.7)], anim=lambda t: fire_set(t))


BUILD = dict(FT=build_FT, W=build_W, S=build_S, P=build_P, L1=build_L1, L2=build_L2, L3=build_L3, L4=build_L4, L5=build_L5, H1=build_H1, H2=build_H2, H3=build_H3, H4=build_H4)
