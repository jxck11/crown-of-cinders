"""The ruined throne hall. Procedural model, Cycles render.
usage: python scene.py <base|feature|fg|fgfeature|loading|loadingfeature> <size> <samples> <out.png>
Writes <out>.json with projected brazier fire positions (pixel coords, top-left origin).
"""
import sys, os, math, random, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from mathutils import Vector, Matrix, Euler
from bpy_extras.object_utils import world_to_camera_view
from lib3d import *

MODE, SIZE, SAMPLES, OUT = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
FEATURE = 'feature' in MODE
FG = MODE.startswith('fg')
LOADING = MODE.startswith('loading')
random.seed(11)

sc = reset()
COL_MAIN = bpy.data.collections.new('main'); sc.collection.children.link(COL_MAIN)
COL_FG = bpy.data.collections.new('fg'); sc.collection.children.link(COL_FG)

# ------------------------------------------------------------------ layout constants
NAVE = 5.0            # pier centre x
PW = 1.7              # pier width
BAY = 7.0
PIERS_Y = [0.0, 7.0, 14.0, 21.0, 28.0]
SPRING = 5.6          # arcade spring
ARC_TOP = 10.0        # top of spandrel wall
ROOF = 14.5
APSE_Y = 30.5
AISLE = 10.5
SUN_DIR = Vector((0.38, -0.42, -0.82)).normalized()


# ------------------------------------------------------------------ materials
def mat_stone(name='stone', tone=1.0, wet=0.0, ash=0.0, scale=1.0):
    m, nt, b, co = new_mat(name)
    att = node(nt, 'ShaderNodeAttribute', attribute_name='rnd').outputs['Fac']
    n1 = noise(nt, co, 0.9 * scale, 8, 0.62)
    n2 = noise(nt, co, 5.0 * scale, 8, 0.7)
    n3 = noise(nt, co, 34.0 * scale, 4, 0.7)
    big = noise(nt, co, 0.13, 3, 0.5)
    base = mix(nt, ramp(nt, n1, [(0.3, g(0)), (0.72, g(1))]), (0.028, 0.032, 0.042, 1), (0.105, 0.115, 0.135, 1))
    base = mix(nt, ramp(nt, n2, [(0.42, g(0)), (0.7, g(1))]), base, (0.16, 0.165, 0.175, 1))     # pale lichen/ash freckle
    # per block tone
    tonev = math_(nt, 'ADD', math_(nt, 'MULTIPLY', att, 0.9), 0.5)
    base = mix(nt, 1.0, base, mix(nt, 0.0, g(tone), g(tone)), 'MULTIPLY')
    bt = node(nt, 'ShaderNodeMix', data_type='RGBA', blend_type='MULTIPLY')
    bt.inputs[0].default_value = 1.0
    S(nt, bt.inputs[6], base)
    cmb = node(nt, 'ShaderNodeCombineColor')
    S(nt, cmb.inputs[0], tonev); S(nt, cmb.inputs[1], tonev); S(nt, cmb.inputs[2], tonev)
    S(nt, bt.inputs[7], cmb.outputs[0])
    base = bt.outputs[2]
    # soot: big dark smears, stronger high up
    sep = node(nt, 'ShaderNodeSeparateXYZ'); S(nt, sep.inputs[0], co)
    zup = ramp(nt, math_(nt, 'DIVIDE', sep.outputs[2], 12.0), [(0.0, g(0.15)), (1.0, g(0.8))])
    soot = math_(nt, 'MULTIPLY', ramp(nt, big, [(0.38, g(0)), (0.62, g(1))]), zup)
    base = mix(nt, soot, base, (0.006, 0.006, 0.008, 1))
    # vertical water / soot streaks
    streak = noise(nt, vec_scale(nt, co, (3.0, 3.0, 0.22)), 1.0, 5, 0.6)
    base = mix(nt, math_(nt, 'MULTIPLY', ramp(nt, streak, [(0.52, g(0)), (0.7, g(1))]), 0.75), base, (0.012, 0.013, 0.016, 1))
    base = mix(nt, math_(nt, 'MULTIPLY', ramp(nt, streak, [(0.2, g(1)), (0.36, g(0))]), 0.35), base, (0.2, 0.21, 0.22, 1))
    rough = ramp(nt, n2, [(0.3, g(0.62)), (0.8, g(0.95))])
    height = math_(nt, 'ADD', math_(nt, 'MULTIPLY', n1, 1.2), math_(nt, 'ADD', math_(nt, 'MULTIPLY', n2, 0.5), math_(nt, 'MULTIPLY', n3, 0.3)))
    pits = voronoi(nt, warped(nt, co, 3.0, 0.3), 7.0 * scale)
    height = math_(nt, 'ADD', height, math_(nt, 'MULTIPLY', ramp(nt, pits, [(0.0, g(0)), (0.22, g(1))]), 0.35))
    cr = voronoi(nt, warped(nt, co, 2.4, 0.5), 2.6 * scale, feature='DISTANCE_TO_EDGE')
    crk = ramp(nt, cr, [(0.0, g(0.3)), (0.008, g(1))])
    crk = mix(nt, ramp(nt, noise(nt, co, 0.6, 2), [(0.45, g(0)), (0.6, g(1))]), g(1), crk)
    height = math_(nt, 'ADD', height, math_(nt, 'MULTIPLY', crk, 0.5))
    base = mix(nt, crk, (0.01, 0.01, 0.012, 1), base)
    if wet:
        pud = ramp(nt, noise(nt, co, 0.35, 4, 0.55), [(0.5, g(0)), (0.62, g(1))])
        pud = math_(nt, 'MULTIPLY', pud, wet)
        rough = mix(nt, pud, rough, g(0.07))
        base = mix(nt, pud, base, (0.012, 0.014, 0.02, 1))
        height = mix(nt, pud, height, g(1.1))
    if ash:
        am = ramp(nt, noise(nt, co, 0.5, 6, 0.65), [(0.48, g(0)), (0.7, g(1))])
        am = math_(nt, 'MULTIPLY', am, ash)
        base = mix(nt, am, base, (0.11, 0.108, 0.105, 1))
        rough = mix(nt, am, rough, g(1.0))
    S(nt, b.inputs['Base Color'], base)
    S(nt, b.inputs['Roughness'], rough)
    bump(nt, b, height, 1.0, 0.09)
    return m


def mat_ash():
    m, nt, b, co = new_mat('ash')
    n1 = noise(nt, co, 2.0, 8, 0.7)
    n3 = noise(nt, co, 40.0, 3, 0.7)
    base = mix(nt, n1, (0.055, 0.053, 0.052, 1), (0.17, 0.165, 0.16, 1))
    spk = ramp(nt, voronoi(nt, co, 60.0), [(0.0, g(1)), (0.12, g(0))])
    base = mix(nt, math_(nt, 'MULTIPLY', spk, 0.7), base, (0.01, 0.01, 0.01, 1))   # charcoal flecks
    S(nt, b.inputs['Base Color'], base)
    b.inputs['Roughness'].default_value = 1.0
    bump(nt, b, math_(nt, 'ADD', n1, math_(nt, 'MULTIPLY', n3, 0.15)), 0.5, 0.05)
    return m


def mat_iron():
    m, nt, b, co = new_mat('iron')
    n1 = noise(nt, co, 9.0, 6, 0.7)
    base = mix(nt, ramp(nt, n1, [(0.4, g(0)), (0.7, g(1))]), (0.012, 0.012, 0.015, 1), (0.05, 0.04, 0.035, 1))
    S(nt, b.inputs['Base Color'], base)
    b.inputs['Metallic'].default_value = 0.9
    S(nt, b.inputs['Roughness'], ramp(nt, n1, [(0.3, g(0.35)), (0.8, g(0.75))]))
    bump(nt, b, n1, 0.6, 0.02)
    return m


def mat_wood():
    m, nt, b, co = new_mat('charwood')
    st = vec_scale(nt, co, (1.0, 1.0, 1.0))
    n1 = noise(nt, st, 6.0, 6, 0.7)
    v = voronoi(nt, warped(nt, co, 2.0, 0.4), 9.0, feature='DISTANCE_TO_EDGE')
    base = mix(nt, n1, (0.006, 0.006, 0.007, 1), (0.03, 0.028, 0.03, 1))
    S(nt, b.inputs['Base Color'], base)
    S(nt, b.inputs['Roughness'], ramp(nt, n1, [(0.3, g(0.35)), (0.8, g(0.9))]))
    bump(nt, b, math_(nt, 'ADD', n1, ramp(nt, v, [(0, g(0)), (0.08, g(1))])), 1.0, 0.05)
    return m


def mat_cloth():
    m, nt, b, co = new_mat('cloth', 'Generated')
    n1 = noise(nt, co, 3.0, 6, 0.7)
    base = mix(nt, n1, (0.02, 0.022, 0.035, 1), (0.05, 0.055, 0.08, 1))
    # heraldic stripe (desaturated)
    sep = node(nt, 'ShaderNodeSeparateXYZ'); S(nt, sep.inputs[0], co)
    stripe = ramp(nt, math_(nt, 'ABSOLUTE', math_(nt, 'SUBTRACT', sep.outputs[0], 0.5)), [(0.10, g(1)), (0.13, g(0))])
    base = mix(nt, math_(nt, 'MULTIPLY', stripe, 0.8), base, (0.10, 0.095, 0.08, 1))
    S(nt, b.inputs['Base Color'], base)
    b.inputs['Roughness'].default_value = 0.95
    # tattered alpha: holes + ragged hem
    hole = ramp(nt, noise(nt, co, 5.0, 5, 0.7), [(0.60, g(1)), (0.64, g(0))])
    hem = math_(nt, 'ADD', sep.outputs[2], math_(nt, 'MULTIPLY', noise(nt, vec_scale(nt, co, (14, 1, 1)), 1.0, 3), 0.55))
    hemm = ramp(nt, hem, [(0.36, g(0)), (0.38, g(1))])
    S(nt, b.inputs['Alpha'], math_(nt, 'MULTIPLY', hole, hemm))
    bump(nt, b, n1, 0.4, 0.02)
    return m


def mat_coal(strength):
    m, nt, b, co = new_mat('coal')
    v = voronoi(nt, warped(nt, co, 6.0, 0.2), 14.0, feature='DISTANCE_TO_EDGE')
    n1 = noise(nt, co, 7.0, 4, 0.6)
    hot = math_(nt, 'MULTIPLY', ramp(nt, v, [(0.0, g(1)), (0.12, g(0))]), ramp(nt, n1, [(0.35, g(0)), (0.65, g(1))]))
    hot = math_(nt, 'ADD', hot, math_(nt, 'MULTIPLY', ramp(nt, n1, [(0.5, g(0)), (0.8, g(1))]), 0.5), clamp=True)
    S(nt, b.inputs['Base Color'], (0.01, 0.008, 0.008, 1))
    b.inputs['Roughness'].default_value = 0.9
    S(nt, b.inputs['Emission Color'], ramp(nt, hot, [(0.0, (0.5, 0.02, 0.0)), (0.5, (1.0, 0.16, 0.01)), (1.0, (1.0, 0.55, 0.12))]))
    S(nt, b.inputs['Emission Strength'], math_(nt, 'MULTIPLY', hot, strength))
    return m


M_STONE = mat_stone('stone')
M_FLOOR = mat_stone('floor', tone=0.75, wet=1.0, ash=0.9)
M_DARK = mat_stone('stonedark', tone=0.6)
M_ASH = mat_ash()
M_IRON = mat_iron()
M_WOOD = mat_wood()
M_CLOTH = mat_cloth()
M_COAL = mat_coal(24.0 if FEATURE else 9.0)
FIRES = []        # (name, world position of flame base, scale)


# ------------------------------------------------------------------ architecture
def pier(B, x, y, top=SPRING):
    course = 0.46
    # plinth
    B.box((x, y, 0.22), (PW + 0.5, PW + 0.5, 0.44), rot=(0, 0, random.uniform(-0.01, 0.01)))
    B.box((x, y, 0.60), (PW + 0.26, PW + 0.26, 0.34))
    z = 0.77
    k = 0
    while z < top - 0.4:
        h = 0.31 * random.uniform(0.9, 1.1)
        s = PW / 2
        cuts = [-s, -s / 3 + random.uniform(-.16, .16), s / 3 + random.uniform(-.16, .16), s]
        cuts2 = [-s, -s / 3 + random.uniform(-.16, .16), s / 3 + random.uniform(-.16, .16), s]
        for i in range(3):
            for j in range(3):
                if i == 1 and j == 1:
                    continue
                sx, sy = cuts[i + 1] - cuts[i], cuts2[j + 1] - cuts2[j]
                push = random.choice((0, 0, 0, 0.012, -0.02))
                if random.random() < 0.035 and z > 1.2:
                    push = -0.12                     # missing / spalled block
                B.box((x + (cuts[i] + cuts[i + 1]) / 2 + (i - 1) * push, y + (cuts2[j] + cuts2[j + 1]) / 2 + (j - 1) * push, z + h / 2),
                      (sx - 0.012, sy - 0.012, h - 0.012), rot=(0, 0, random.uniform(-0.01, 0.01)))
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if random.random() < 0.04 and z > 1.5:
                continue
            B.cyl((x + dx * (PW / 2 + 0.06), y + dy * (PW / 2 + 0.06), z + h / 2), 0.29, 0.29, h - 0.01, seg=12)
        z += h
        k += 1
    # capital
    B.box((x, y, z + 0.12), (PW + 0.3, PW + 0.3, 0.24))
    B.box((x, y, z + 0.36), (PW + 0.62, PW + 0.62, 0.24))
    return z + 0.48


def voussoirs(B, pts, x, thick, depth, axis='y', skip=lambda i, n: False):
    n = len(pts) - 1
    for i in range(n):
        if skip(i, n):
            continue
        (u0, z0, a0), (u1, z1, a1) = pts[i], pts[i + 1]
        u, z = (u0 + u1) / 2, (z0 + z1) / 2
        L = math.hypot(u1 - u0, z1 - z0) * 0.97
        ang = math.atan2(z1 - z0, u1 - u0)
        # push outward by half depth (normal)
        nx, nz = -math.sin(ang), math.cos(ang)
        if nz < 0:
            nx, nz = -nx, -nz
        if axis == 'y':
            B.box((x, u + nx * depth / 2, z + nz * depth / 2), (thick, L, depth), rot=(ang, 0, 0), jitter=0.012)
        else:
            B.box((u + nx * depth / 2, x, z + nz * depth / 2), (L, thick, depth), rot=(0, -ang, 0), jitter=0.012)


def arcade(B, W, x, broken=()):
    side = 1 if x > 0 else -1
    for bi in range(len(PIERS_Y) - 1):
        a = PIERS_Y[bi] + PW / 2 + 0.05
        b = PIERS_Y[bi + 1] - PW / 2 - 0.05
        L, R, apex = pointed_arc(a, b, SPRING + 0.48, 0.8, 7)
        dead = bi in broken
        if dead:
            voussoirs(B, L, x, 1.3, 0.55, skip=lambda i, n: i > 3)
            voussoirs(B, R, x, 1.3, 0.55, skip=lambda i, n: i < n - 2)
        else:
            voussoirs(B, L, x, 1.3, 0.55)
            voussoirs(B, R, x, 1.3, 0.55)
        # spandrel wall above the arch (outline in y,z)
        if not dead:
            off = 0.55
            out = [(PIERS_Y[bi], SPRING + 0.48)]
            out += [(u, z + off) for u, z, _ in L[1:]] + [(u, z + off) for u, z, _ in R[1:-1]]
            out += [(PIERS_Y[bi + 1], SPRING + 0.48), (PIERS_Y[bi + 1], ARC_TOP), (PIERS_Y[bi], ARC_TOP)]
            W.prism(out, x - 0.5, x + 0.5)
            # string course
            B.box((x, (PIERS_Y[bi] + PIERS_Y[bi + 1]) / 2, ARC_TOP + 0.12), (1.3, BAY, 0.24))
            # clerestory: wall with a window opening
            y0, y1 = PIERS_Y[bi], PIERS_Y[bi + 1]
            wy0, wy1 = (y0 + y1) / 2 - 1.0, (y0 + y1) / 2 + 1.0
            zt = ROOF
            W.box((x, (y0 + wy0) / 2, (ARC_TOP + zt) / 2), (0.9, wy0 - y0, zt - ARC_TOP))
            W.box((x, (wy1 + y1) / 2, (ARC_TOP + zt) / 2), (0.9, y1 - wy1, zt - ARC_TOP))
            W.box((x, (wy0 + wy1) / 2, ARC_TOP + 0.5), (0.9, 2.0, 1.0))
            # pointed head of the window
            Lw, Rw, ap = pointed_arc(wy0, wy1, ROOF - 2.2, 0.85, 4)
            out = [(wy0, ROOF - 2.2)] + [(u, z) for u, z, _ in Lw[1:]] + [(u, z) for u, z, _ in Rw[1:]] + [(wy1, zt), (wy0, zt)]
            W.prism(out, x - 0.45, x + 0.45)
            B.box((x, (wy0 + wy1) / 2, (ARC_TOP + 1.0 + ROOF - 1.0) / 2), (0.25, 0.22, ROOF - ARC_TOP - 2.2))   # mullion
        else:
            # ragged remains of the wall on each side
            y0, y1 = PIERS_Y[bi], PIERS_Y[bi + 1]
            for (ya, yb, zt) in ((y0, y0 + 1.6, ARC_TOP + 2.5), (y0 + 1.6, y0 + 2.5, ARC_TOP - 1.2), (y1 - 1.2, y1, ARC_TOP + 0.6)):
                W.box((x, (ya + yb) / 2, (SPRING + 2.5 + zt) / 2), (1.0, yb - ya, zt - SPRING - 2.5), jitter=0.12)
    # wall shafts up to the roof on each pier
    for py in PIERS_Y:
        z = SPRING + 0.48
        while z < ROOF - 0.2:
            h = 0.36
            B.box((x - side * 0.45, py, z + h / 2), (0.75, 1.0, h - 0.015), rot=(0, 0, random.uniform(-.01, .01)))
            B.cyl((x - side * 0.86, py, z + h / 2), 0.22, 0.22, h - 0.012, seg=10)
            z += h


def build_hall():
    B = Builder('blocks')       # bevelled block masonry
    W = Builder('walls')        # big wall masses
    for py in PIERS_Y:
        for sx in (-1, 1):
            pier(B, sx * NAVE, py)
    arcade(B, W, -NAVE, broken=(2,))
    arcade(B, W, NAVE, broken=())
    # transverse arches across the nave (mostly broken stumps)
    for i, py in enumerate(PIERS_Y[1:]):
        L, R, apex = pointed_arc(-NAVE + 1.1, NAVE - 1.1, 10.6, 0.72, 10)
        keepL = (4, 10, 3, 10)[i]
        keepR = (6, 10, 5, 10)[i]
        voussoirs(B, L, py, 0.9, 0.6, axis='x', skip=lambda k, n: k >= keepL)
        voussoirs(B, R, py, 0.9, 0.6, axis='x', skip=lambda k, n: k < n - keepR)
    # apse wall with the great window
    wy = APSE_Y
    wl, wr = -3.1, 3.1
    zs, zt = 4.0, ROOF + 3.0
    Lw, Rw, ap = pointed_arc(wl, wr, 9.2, 0.85, 8)
    # outline in (x, z) -> build with prism along y by swapping axes: do it manually
    out = [(-AISLE, 0), (-AISLE, zt), (AISLE, zt), (AISLE, 0), (wr + 0.01, 0), (wr, zs)]
    out += [(u, z) for u, z, _ in reversed(Rw[:-1])] + [(u, z) for u, z, _ in reversed(Lw)] + [(wl, zs), (wl - 0.01, 0)]
    bm = W.bm
    v0 = [bm.verts.new((x, wy, z)) for x, z in out]
    v1 = [bm.verts.new((x, wy + 1.2, z)) for x, z in out]
    fs = [bm.faces.new(v0), bm.faces.new(list(reversed(v1)))]
    for i in range(len(out)):
        j = (i + 1) % len(out)
        fs.append(bm.faces.new((v0[j], v0[i], v1[i], v1[j])))
    W._tag(fs)
    W.box((0, wy + 0.6, zs / 2), (wr - wl + 0.1, 1.2, zs))      # wall below the sill
    # window tracery: mullions + arch ribs, some broken
    for mx, top in ((-1.05, 13.0), (1.05, 10.4)):
        B.box((mx, wy + 0.5, (zs + top) / 2), (0.2, 0.3, top - zs))
    voussoirs(B, Lw, wy + 0.5, 0.5, 0.3, axis='x')
    voussoirs(B, Rw, wy + 0.5, 0.5, 0.3, axis='x')
    for k in range(10):
        a = k / 10 * 2 * PI
        if k in (2, 3, 7):
            continue
        B.box((0.0 + 1.15 * math.cos(a), wy + 0.5, 12.6 + 1.15 * math.sin(a)), (0.75, 0.26, 0.17), rot=(0, -(a + PI / 2), 0))
    B.box((0, wy + 0.5, 9.1), (6.1, 0.3, 0.2))
    # aisle outer walls with tall window gaps, aisle lean-to roofs
    for sx in (-1, 1):
        x = sx * AISLE
        for bi in range(len(PIERS_Y) - 1):
            y0, y1 = PIERS_Y[bi], PIERS_Y[bi + 1]
            c = (y0 + y1) / 2
            W.box((x, (y0 + c - 0.9) / 2, 5.0), (1.0, c - 0.9 - y0, 10.0))
            W.box((x, (c + 0.9 + y1) / 2, 5.0), (1.0, y1 - c - 0.9, 10.0))
            W.box((x, c, 0.9), (1.0, 1.8, 1.8))
            W.box((x, c, 9.2), (1.0, 1.8, 1.6))
            if not (sx < 0 and bi == 2):
                W.box((sx * (NAVE + AISLE) / 2, c, ARC_TOP - 0.3), (AISLE - NAVE + 0.6, BAY, 0.3), rot=(0, 0, 0))
    # back wall behind the camera is not needed.  Throne dais
    for k in range(5):
        d = 0.36
        B.box((0, 23.3 + k * 0.45, d * (k + 0.5)), (9.6 - k * 0.9, 7.6 - k * 0.9, d), rot=(0, 0, random.uniform(-.004, .004)))
    B.finish(M_STONE, bevel=0.035, collection=COL_MAIN)
    W.finish(M_DARK, bevel=0.04, collection=COL_MAIN)


def build_throne():
    T = Builder('throne')
    base_z = 1.8
    rot = (math.radians(-5), math.radians(9), math.radians(-7))   # toppled: leaning sideways off its plinth
    R = Euler(rot).to_matrix()
    o = Vector((0.35, 23.6, base_z - 0.1))
    TS = 1.3

    def tb(c, s, r=(0, 0, 0)):
        cc = o + R @ (Vector(c) * TS)
        e = (R @ Euler(r).to_matrix()).to_euler()
        T.box(cc, [q * TS for q in s], rot=e)
    tb((0, 0, 0.5), (2.3, 1.9, 1.0))                                  # seat block
    tb((0, -0.2, 0.06), (2.9, 2.6, 0.24))                              # footing
    tb((-1.2, 0, 1.4), (0.3, 1.9, 1.2)); tb((1.2, 0, 1.4), (0.3, 1.9, 1.2))    # arms
    tb((-1.2, -0.9, 2.15), (0.42, 0.42, 0.42), (0, 0, PI / 4)); tb((1.2, -0.9, 2.15), (0.42, 0.42, 0.42), (0, 0, PI / 4))
    tb((-1.17, 0.85, 3.4), (0.36, 0.45, 6.8)); tb((1.17, 0.85, 2.7), (0.36, 0.45, 5.4))  # posts (right one broken)
    tb((0, 0.85, 2.0), (2.0, 0.3, 2.6))                                # lower back panel
    tb((0, 0.85, 4.75), (2.2, 0.32, 0.3))                              # crossbar: open tracery between
    tb((-0.38, 0.85, 4.0), (0.14, 0.24, 1.3)); tb((0.38, 0.85, 4.0), (0.14, 0.24, 1.3))
    tb((-1.17, 0.85, 7.2), (0.22, 0.22, 0.9), (0, 0, PI / 4))                              # finial left
    tb((-0.58, 0.85, 5.75), (1.75, 0.3, 0.34), (0, math.radians(-42), 0))                   # gable
    tb((0.52, 0.85, 5.8), (1.5, 0.3, 0.34), (0, math.radians(42), 0))
    tb((0, 0.85, 6.9), (0.24, 0.24, 1.5))
    tb((0, 0.85, 7.2), (0.8, 0.2, 0.2))                                                   # cross finial
    T.finish(M_DARK, bevel=0.05, collection=COL_MAIN)
    # plinth under it (stays level)
    P = Builder('plinth')
    P.box((0, 23.9, base_z + 0.02 - 0.2), (4.4, 3.6, 0.5))
    P.finish(M_STONE, bevel=0.04, collection=COL_MAIN)


def build_floor():
    F = Builder('floor')
    y = -1.5
    row = 0
    while y < APSE_Y:
        d = random.choice((0.6, 0.72, 0.85))
        x = -AISLE - random.uniform(0, 0.6)
        while x < AISLE:
            w = random.choice((0.7, 0.95, 1.2))
            if not (21.0 < y < 26 and abs(x) < 4):
                tilt = (random.uniform(-.012, .012), random.uniform(-.012, .012), 0)
                F.box((x + w / 2, y + d / 2, -0.1 + random.uniform(-0.012, 0.012)), (w - 0.03, d - 0.03, 0.2), rot=tilt)
            x += w
        y += d
        row += 1
    F.box((0, 14, -0.3), (2 * AISLE + 2, 40, 0.2))      # dark under-layer in the joints
    F.finish(M_FLOOR, bevel=0.02, collection=COL_MAIN)


def build_roof():
    Rf = Builder('roof')
    holes = [(-2.2, 24.5, 3.4), (2.2, 13.0, 2.6), (-0.5, 27.5, 2.6), (-3.2, 8.0, 2.2), (-7.5, 17.5, 3.0), (3.0, 4.0, 2.0), (-3.6, 16.0, 0.9), (-0.8, 18.0, 0.8), (-3.9, 12.2, 0.8), (1.0, 21.0, 0.7)]

    def inhole(x, y):
        best = 9
        for hx, hy, hr in holes:
            best = min(best, math.hypot(x - hx, (y - hy) * 0.8) / hr)
        return best
    s = 1.25
    x = -AISLE
    while x < AISLE:
        y = -2.0
        while y < APSE_Y:
            if abs(x + s / 2) < NAVE + 0.5 or True:
                q = inhole(x + s / 2, y + s / 2) + random.uniform(-0.15, 0.15)
                zr = ROOF + 0.15 if abs(x + s / 2) < NAVE + 0.6 else ARC_TOP - 0.1
                if abs(x + s / 2) < NAVE + 0.6:
                    if q > 1.0:
                        Rf.box((x + s / 2, y + s / 2, zr), (s - 0.03, s - 0.03, 0.22))
                    elif q > 0.82:
                        Rf.box((x + s / 2, y + s / 2, zr - 0.25), (s * 0.8, s * 0.7, 0.2),
                               rot=(random.uniform(-.5, .5), random.uniform(-.5, .5), random.uniform(0, 3)))
            y += s
        x += s
    Rf.finish(M_DARK, bevel=0.03, collection=COL_MAIN)
    Wd = Builder('beams')
    for i, y in enumerate([1.5, 5.0, 8.5, 12.0, 15.5, 19.0, 22.5, 26.0, 29.0]):
        q = inhole(0, y)
        if q > 1.05:
            Wd.box((0, y, ROOF - 0.3), (2 * NAVE, 0.4, 0.5), rot=(random.uniform(-.02, .02), 0, 0))
        else:
            # broken: two stubs, one hanging
            Wd.box((-NAVE + 1.6, y, ROOF - 0.5), (3.4, 0.4, 0.5), rot=(0, math.radians(random.uniform(4, 14)), random.uniform(-.1, .1)))
            Wd.box((NAVE - 1.3, y, ROOF - 0.9), (3.0, 0.4, 0.5), rot=(0, math.radians(-random.uniform(15, 34)), random.uniform(-.1, .1)))
    # fallen beams leaning into the hall
    Wd.box((-3.4, 16.5, 5.2), (0.42, 0.5, 13.0), rot=(math.radians(18), math.radians(24), 0))
    Wd.box((4.2, 19.0, 3.4), (0.4, 0.45, 9.5), rot=(math.radians(-25), math.radians(-28), 0.2))
    Wd.box((1.2, 12.3, 0.35), (0.4, 0.45, 6.5), rot=(math.radians(90), 0, math.radians(62)))
    Wd.finish(M_WOOD, bevel=0.03, collection=COL_MAIN)


def chunk(B, c, r):
    vs = B.box(c, (r * random.uniform(0.7, 1.5), r * random.uniform(0.7, 1.4), r * random.uniform(0.5, 1.1)),
               rot=(random.uniform(-.6, .6), random.uniform(-.6, .6), random.uniform(0, 6.3)), jitter=r * 0.22)


def rocky(ob, strength, size):
    md = ob.modifiers.new('sub', 'SUBSURF'); md.subdivision_type = 'SIMPLE'; md.levels = 2; md.render_levels = 2
    tex = bpy.data.textures.new('rk', 'CLOUDS'); tex.noise_scale = size; tex.noise_depth = 3
    d = ob.modifiers.new('disp', 'DISPLACE'); d.texture = tex; d.strength = strength; d.texture_coords = 'GLOBAL'; d.mid_level = 0.5
    tex2 = bpy.data.textures.new('rk2', 'VORONOI'); tex2.noise_scale = size * 0.6
    d2 = ob.modifiers.new('disp2', 'DISPLACE'); d2.texture = tex2; d2.strength = strength * 0.6; d2.texture_coords = 'GLOBAL'; d2.mid_level = 0.5
    return ob


def build_rubble():
    Rb = Builder('rubble')
    piles = [(-1.9, 17.8, 2.0, 100, 0.5), (2.6, 13.5, 1.6, 60, 0.42), (-4.2, 17.5, 1.8, 90, 0.5), (-3.5, 8.5, 1.3, 40, 0.36),
             (4.0, 21.5, 1.4, 50, 0.45), (-2.4, 21.2, 1.2, 40, 0.4), (3.9, 8.0, 0.9, 22, 0.3), (-2.7, 3.2, 0.8, 26, 0.22), (2.9, 3.4, 0.9, 30, 0.24), (-3.9, 5.2, 0.8, 24, 0.3), (4.0, 5.3, 0.8, 24, 0.3), (-7.5, 17.5, 2.0, 60, 0.5),
             (2.3, 21.6, 1.0, 26, 0.36)]
    for (px, py, pr, n, sz) in piles:
        for i in range(n):
            a = random.uniform(0, 2 * PI)
            d = abs(random.gauss(0, pr * 0.55))
            r = sz * random.uniform(0.25, 1.0) * (1.0 - 0.4 * min(1, d / pr))
            zc = max(0.0, (1 - d / pr)) * pr * 0.42 * random.uniform(0.3, 1.0)
            chunk(Rb, (px + d * math.cos(a), py + d * math.sin(a), r * 0.35 + zc), r)
    # scattered small debris everywhere
    for i in range(260):
        x = random.uniform(-9, 9); y = random.uniform(2.6, 29)
        if abs(x) < 1.6 and y < 9:
            continue
        r = random.uniform(0.05, 0.2)
        chunk(Rb, (x, y, r * 0.3), r)
    # a fallen column drum and capital
    Rb.cyl((2.7, 16.2, 0.55), 0.55, 0.55, 1.5, rot=(PI / 2, 0, 0.5), seg=14)
    Rb.cyl((3.9, 17.6, 0.5), 0.5, 0.5, 1.0, rot=(PI / 2 - 0.2, 0, -0.9), seg=14)
    Rb.box((-2.9, 12.2, 0.3), (1.5, 1.5, 0.5), rot=(0.25, 0.1, 0.4))
    rocky(Rb.finish(M_STONE, bevel=0.0, collection=COL_MAIN), 0.11, 0.45)


def build_ash():
    # heightfield of soft drifts
    mounds = [(-1.9, 17.8, 2.8, 0.5), (-4.2, 17.5, 2.6, 0.7), (2.6, 13.5, 2.2, 0.4), (-3.9, 7.0, 1.7, 0.45), (3.9, 7.0, 1.7, 0.45),
              (-3.9, 14.0, 1.7, 0.5), (3.9, 14.0, 1.6, 0.4), (3.9, 21.0, 1.8, 0.5), (-3.8, 21.0, 1.5, 0.4), (0, 21.6, 3.5, 0.3),
              (-2.3, 2.6, 1.3, 0.26), (2.5, 2.9, 1.4, 0.28), (0.1, 1.2, 1.3, 0.07), (-3.6, 4.6, 1.5, 0.4), (3.7, 4.8, 1.5, 0.4), (0.4, 9.0, 2.5, 0.12), (-6.5, 10, 3, 0.5), (6.8, 12, 3, 0.5)]
    bm = bmesh.new()
    nx, ny = 150, 230
    x0, x1, y0, y1 = -9.0, 9.0, 0.5, 30.0
    from mathutils import noise as mn
    grid = []
    for j in range(ny + 1):
        row = []
        for i in range(nx + 1):
            x = x0 + (x1 - x0) * i / nx
            y = y0 + (y1 - y0) * j / ny
            z = -0.06
            for (mx, my, mr, mh) in mounds:
                d2 = ((x - mx) ** 2 + (y - my) ** 2) / (mr * mr)
                z += mh * math.exp(-d2 * 2.2)
            z += 0.10 * (mn.noise(Vector((x * 0.6, y * 0.6, 0))) ) + 0.035 * mn.noise(Vector((x * 2.2, y * 2.2, 3)))
            row.append(bm.verts.new((x, y, z)))
        grid.append(row)
    for j in range(ny):
        for i in range(nx):
            vs = (grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i])
            if max(v.co.z for v in vs) > -0.01:
                bm.faces.new(vs)
    me = bpy.data.meshes.new('ash')
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new('ash', me)
    COL_MAIN.objects.link(ob)
    ob.data.materials.append(M_ASH)
    for p in me.polygons:
        p.use_smooth = True


def ring(B, c, R, r, seg=28, rot=None):
    m = Matrix.Translation(c) @ (rot or Matrix.Identity(4))
    for k in range(seg):
        a0 = k * 2 * PI / seg
        p = Vector((R * math.cos(a0), R * math.sin(a0), 0))
        L = 2 * PI * R / seg * 1.06
        B.cyl(m @ p, r, r, L, rot=(m.to_3x3() @ Euler((PI / 2, 0, a0)).to_matrix()).to_euler(), seg=6)


def brazier(B, C, x, y, z0=0.0, h=1.5, r=0.42, name='b', coll=None):
    """iron fire basket on a splayed tripod; B iron builder, C coal builder"""
    zb = z0 + h * 0.62                       # basket floor
    for k in range(3):
        a = k * 2 * PI / 3 + 0.4
        top = Vector((x, y, zb - 0.02)) + Vector((math.cos(a), math.sin(a), 0)) * 0.1
        knee = Vector((x, y, z0 + h * 0.3)) + Vector((math.cos(a), math.sin(a), 0)) * 0.2
        foot = Vector((x, y, z0 + 0.02)) + Vector((math.cos(a), math.sin(a), 0)) * 0.5
        for p0, p1, rr in ((top, knee, 0.03), (knee, foot, 0.028)):
            d = p1 - p0
            B.cyl((p0 + p1) / 2, rr, rr, d.length, rot=d.to_track_quat('Z', 'Y').to_euler(), seg=8)
        B.cyl(foot + Vector((math.cos(a), math.sin(a), 0)) * 0.05, 0.05, 0.035, 0.04, seg=8)
        B.ico(knee, 0.045, sub=1)
    ring(B, (x, y, z0 + h * 0.3), 0.2, 0.016, seg=18)
    B.cyl((x, y, zb - 0.05), 0.09, 0.13, 0.1, seg=12)
    B.cyl((x, y, zb), r * 0.6, r * 0.66, 0.045, seg=24)
    nb = 14
    for k in range(nb):
        a = k * 2 * PI / nb
        p0 = Vector((x + math.cos(a) * r * 0.63, y + math.sin(a) * r * 0.63, zb))
        p1 = Vector((x + math.cos(a) * r * 1.0, y + math.sin(a) * r * 1.0, z0 + h))
        d = p1 - p0
        B.cyl((p0 + p1) / 2, 0.016, 0.016, d.length, rot=d.to_track_quat('Z', 'Y').to_euler(), seg=6)
        B.ico(p1 + Vector((0, 0, 0.03)), 0.03, sub=1, scale=(1, 1, 1.6))          # spike finials
    for (t, rr) in ((0.34, 0.02), (0.68, 0.02), (1.0, 0.03)):
        ring(B, (x, y, zb + (z0 + h - zb) * t), r * (0.63 + 0.37 * t) + 0.012, rr)
    for i in range(60):
        a = random.uniform(0, 2 * PI); d = random.uniform(0, r * 0.62)
        zz = zb + random.uniform(0.04, (z0 + h - zb) * 0.62) - d * 0.1
        C.ico((x + d * math.cos(a), y + d * math.sin(a), zz), random.uniform(0.05, 0.085), sub=1, jitter=0.25)
    FIRES.append((name, (x, y, zb + (z0 + h - zb) * 0.7), r / 0.42))


def build_props():
    I = Builder('iron'); C = Builder('coals')
    brazier(I, C, -3.25, 6.3, name='near_left')
    brazier(I, C, 3.3, 6.5, name='near_right')
    brazier(I, C, -3.1, 22.6, z0=0.72, h=1.7, r=0.5, name='dais_left')
    brazier(I, C, 3.2, 22.6, z0=0.72, h=1.7, r=0.5, name='dais_right')
    # low hearth fire bowls at the foot of the hearth (bottom of frame)
    for sx, nm in ((-1, 'foot_left'), (1, 'foot_right')):
        x, y = sx * 0.62, 1.52
        I.cyl((x, y, 0.14), 0.11, 0.17, 0.1, seg=24)
        I.cyl((x, y, 0.05), 0.12, 0.08, 0.1, seg=12)
        bmesh.ops.create_cone(I.bm, cap_ends=False, segments=24, radius1=0.17, radius2=0.18, depth=0.03, matrix=Matrix.Translation((x, y, 0.2)))
        for i in range(40):
            a = random.uniform(0, 2 * PI); d = random.uniform(0, 0.135)
            C.ico((x + d * math.cos(a), y + d * math.sin(a), 0.2 + random.uniform(0, 0.03) - d * 0.1), random.uniform(0.018, 0.032), sub=1, jitter=0.25)
        FIRES.append((nm, (x, y, 0.23), 0.36))
    # spilled cinders at the foot of the hearth
    for i in range(44):
        x = random.gauss(0, 1.3); y = random.uniform(1.2, 3.6)
        C.ico((x, y, 0.012), random.uniform(0.008, 0.02), sub=1, jitter=0.3)
    # dead iron ring chandelier hanging askew from chains
    cx, cy, cz = 0.4, 15.0, 9.4
    tilt = Euler((math.radians(14), math.radians(-9), 0)).to_matrix().to_4x4()
    M = Matrix.Translation((cx, cy, cz)) @ tilt
    for rr in (1.9, 1.75):
        bmesh.ops.create_cone(I.bm, cap_ends=False, segments=40, radius1=rr, radius2=rr, depth=0.22, matrix=M)
    for k in range(10):
        a = k * 2 * PI / 10
        p = M @ Vector((1.82 * math.cos(a), 1.82 * math.sin(a), 0.22))
        I.cyl(p, 0.07, 0.05, 0.3, seg=8)
        I.cyl(M @ Vector((1.82 * math.cos(a), 1.82 * math.sin(a), 0.02)), 0.14, 0.1, 0.05, seg=10)
    for k in range(3):
        a = k * 2 * PI / 3
        p0 = M @ Vector((1.82 * math.cos(a), 1.82 * math.sin(a), 0.1))
        p1 = Vector((cx, cy, cz + 3.2))
        mid = (p0 + p1) / 2
        d = p1 - p0
        I.cyl(mid, 0.03, 0.03, d.length, rot=d.to_track_quat('Z', 'Y').to_euler(), seg=6)
    I.cyl((cx, cy, (cz + 3.2 + ROOF) / 2), 0.035, 0.035, ROOF - cz - 3.2, seg=6)
    # iron gate bars in the great window (bent)
    I.finish(M_IRON, bevel=0.0, collection=COL_MAIN)
    C.finish(M_COAL, collection=COL_MAIN)
    # banners on the right piers (lit by the moon)
    for (x, y, zt, ln, ang) in ((NAVE - PW / 2 - 0.36, 14.0, 9.6, 5.2, 0.0), (NAVE - PW / 2 - 0.36, 21.0, 9.6, 4.2, 0.0),
                                (-NAVE + PW / 2 + 0.36, 21.0, 9.6, 5.0, 0.0), (-NAVE + PW / 2 + 0.36, 7.0, 9.6, 4.6, 0.0)):
        bm = bmesh.new()
        nxs, nzs = 10, 30
        w = 1.25
        from mathutils import noise as mn
        gridv = []
        for j in range(nzs + 1):
            row = []
            for i in range(nxs + 1):
                u = i / nxs; v = j / nzs
                fold = 0.07 * math.sin(u * 9 + y) * (1 - v * 0.3) + 0.05 * mn.noise(Vector((u * 2, v * 3, y)))
                side = 1 if x > 0 else -1
                row.append(bm.verts.new((x - side * (0.03 + fold + (1 - v) * 0.05), y - w / 2 + u * w, zt - (1 - v) * ln)))
            gridv.append(row)
        uv = bm.loops.layers.uv.new('uv')
        for j in range(nzs):
            for i in range(nxs):
                f = bm.faces.new((gridv[j][i], gridv[j][i + 1], gridv[j + 1][i + 1], gridv[j + 1][i]))
        me = bpy.data.meshes.new('banner'); bm.to_mesh(me); bm.free()
        ob = bpy.data.objects.new('banner', me); COL_MAIN.objects.link(ob)
        ob.data.materials.append(M_CLOTH)
        for p in me.polygons:
            p.use_smooth = True
        I2 = Builder('rod')
        I2.cyl((x, y, zt + 0.03), 0.03, 0.03, w + 0.3, rot=(PI / 2, 0, 0), seg=8)
        I2.finish(M_IRON, collection=COL_MAIN)


def build_foreground():
    """Near-camera silhouettes rendered as a separate alpha layer (parallax)."""
    Rb = Builder('fg_rubble')
    for sx in (-1, 1):
        for i in range(34):
            x = sx * (1.05 + abs(random.gauss(0, 0.42)))
            y = 1.25 + random.uniform(-0.12, 0.5)
            r = random.uniform(0.06, 0.24) * (1.4 if abs(x) > 1.5 else 1.0)
            zc = max(0, (abs(x) - 1.1)) * random.uniform(0.0, 0.45)
            chunk(Rb, (x, y, r * 0.35 + zc), r)
        # broken column stump at the outer edge
        Rb.cyl((sx * 2.05, 1.7, 0.45), 0.36, 0.34, 0.9, seg=14)
        Rb.cyl((sx * 2.05, 1.7, 0.06), 0.46, 0.44, 0.14, seg=14)
        Rb.box((sx * 1.5, 1.45, 0.12), (0.7, 0.5, 0.22), rot=(0.1, 0.05, sx * 0.4))
    rocky(Rb.finish(M_STONE, bevel=0.0, collection=COL_FG), 0.05, 0.25)
    Wd = Builder('fg_beam')
    Wd.box((-1.75, 1.55, 0.55), (0.16, 0.2, 2.6), rot=(math.radians(8), math.radians(-52), 0.2))
    Wd.box((1.9, 1.6, 0.95), (0.14, 0.16, 2.0), rot=(math.radians(-10), math.radians(24), 0.4))
    Wd.finish(M_WOOD, bevel=0.012, collection=COL_FG)
    I = Builder('fg_iron')
    # fallen iron candle stand + chain links
    I.cyl((1.25, 1.35, 0.07), 0.03, 0.03, 1.3, rot=(PI / 2, 0.0, 1.1), seg=8)
    I.cyl((1.75, 1.6, 0.1), 0.2, 0.05, 0.12, rot=(PI / 2, 0, 1.1), seg=12)
    for k in range(9):
        bmesh.ops.create_cone(I.bm, cap_ends=False, segments=10, radius1=0.045, radius2=0.045, depth=0.02,
                              matrix=Matrix.Translation((-1.0 - k * 0.075, 1.2 + 0.03 * math.sin(k), 0.03)) @ Euler((PI / 2 * (k % 2), 0.3 * k, 0)).to_matrix().to_4x4())
    I.finish(M_IRON, collection=COL_FG)


# ------------------------------------------------------------------ lights / atmosphere
def build_lights():
    w = sc.world
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes.get('Background') or node(nt, 'ShaderNodeBackground')
    out = nt.nodes.get('World Output') or node(nt, 'ShaderNodeOutputWorld')
    nt.links.new(bg.outputs[0], out.inputs[0])
    if FEATURE:
        bg.inputs[0].default_value = (0.10, 0.03, 0.02, 1)
        bg.inputs[1].default_value = 0.06
    else:
        bg.inputs[0].default_value = (0.045, 0.075, 0.14, 1)
        bg.inputs[1].default_value = 0.16

    def sun(color, strength, angle=1.2, d=SUN_DIR):
        L = bpy.data.lights.new('moon', 'SUN')
        L.color = color; L.energy = strength; L.angle = math.radians(angle)
        o = bpy.data.objects.new('moon', L); sc.collection.objects.link(o)
        o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
        return o

    def point(p, color, power, radius=0.2):
        L = bpy.data.lights.new('pt', 'POINT')
        L.color = color; L.energy = power; L.shadow_soft_size = radius
        o = bpy.data.objects.new('pt', L); sc.collection.objects.link(o)
        o.location = p
        return o

    def area(p, target, color, power, size):
        L = bpy.data.lights.new('ar', 'AREA')
        L.color = color; L.energy = power; L.size = size
        o = bpy.data.objects.new('ar', L); sc.collection.objects.link(o)
        o.location = p
        o.rotation_euler = (Vector(target) - Vector(p)).to_track_quat('-Z', 'Y').to_euler()
        return o

    if FEATURE:
        sun((1.0, 0.55, 0.18), 13.0, 2.5)                                      # phoenix light from above
        h = sun((1.0, 0.13, 0.02), 2.2, 14.0, d=Vector((0.0, 1.0, 0.16)).normalized())   # the roaring hearth, low behind the viewer
        h.data.volume_factor = 0.0
        h2 = area((0, 1.0, 0.2), (0, 1.0, 8.0), (1.0, 0.25, 0.04), 260, 3.0)
        h2.data.volume_factor = 0.3
        area((0, APSE_Y + 4, 10), (0, 20, 6), (1.0, 0.40, 0.12), 2400, 5.0)
        area((-9, 10, 8), (0, 16, 2), (0.3, 0.45, 1.0), 500, 6.0)      # glow in the great window
        for nm, p, s in FIRES:
            pl = point((p[0], p[1], p[2] + 0.35), (1.0, 0.34, 0.07), 300 * s * s, 0.2)
            pl.data.volume_factor = 0.4
    else:
        sun((0.50, 0.66, 1.0), 26.0)
        area((0, APSE_Y + 4, 10), (0, 20, 5), (0.42, 0.6, 1.0), 6500, 5.0)     # moon haze through the great window
        area((-3, 17, 9), (0.3, 23.6, 4), (0.4, 0.55, 1.0), 900, 3.0)
        area((0, -3, 6), (0, 12, 2), (0.35, 0.5, 1.0), 260, 8.0)               # very dim cold fill from behind the viewer
        for nm, p, s in FIRES:
            point((p[0], p[1], p[2] + 0.2), (1.0, 0.33, 0.07), 70 * s * s, 0.15)
    # haze
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 13, 8.5))
    vol = bpy.context.active_object
    vol.scale = (2 * AISLE + 3, 40, 18)
    m = bpy.data.materials.new('haze'); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    v = node(nt, 'ShaderNodeVolumePrincipled')
    v.inputs['Color'].default_value = (0.8, 0.86, 1.0, 1) if not FEATURE else (1.0, 0.9, 0.8, 1)
    v.inputs['Density'].default_value = 0.021 if not FEATURE else 0.018
    v.inputs['Anisotropy'].default_value = 0.45
    o = node(nt, 'ShaderNodeOutputMaterial')
    nt.links.new(v.outputs[0], o.inputs['Volume'])
    vol.data.materials.append(m)
    vol.name = 'haze'
    for c in list(vol.users_collection):
        c.objects.unlink(vol)
    sc.collection.objects.link(vol)
    return vol


def build_camera():
    cam = bpy.data.cameras.new('cam')
    ob = bpy.data.objects.new('cam', cam)
    sc.collection.objects.link(ob)
    sc.camera = ob
    cam.sensor_width = 36
    cam.sensor_fit = 'HORIZONTAL'
    if LOADING:
        cam.lens = 30
        ob.location = (-1.6, 9.5, 1.15)
        ob.rotation_euler = (math.radians(90), 0, math.radians(-4.5))
        cam.shift_y = 0.16
    else:
        cam.lens = 20.0
        ob.location = (0, 0, 1.1)
        ob.rotation_euler = (math.radians(90), 0, 0)
        cam.shift_y = -0.06
    cam.clip_start = 0.05
    cam.clip_end = 200
    return ob


build_hall(); build_throne(); build_floor(); build_roof(); build_rubble(); build_ash(); build_props(); build_foreground()
cam = build_camera()
vol = build_lights()
setup_cycles(sc, SIZE, SIZE, SAMPLES, transparent=FG)
sc.view_settings.exposure = 0.0
if os.environ.get('BORDER'):
    bx = [float(q) for q in os.environ['BORDER'].split(',')]
    sc.render.use_border = True; sc.render.use_crop_to_border = True
    sc.render.border_min_x, sc.render.border_max_x, sc.render.border_min_y, sc.render.border_max_y = bx
sc.render.threads = int(os.environ.get('THREADS', '4'))

if FG:
    # foreground only; everything else invisible to camera but still shadowing/bouncing
    for ob in COL_MAIN.objects:
        ob.visible_camera = False
    vol.hide_render = True
else:
    for ob in COL_FG.objects:
        ob.hide_render = True
if LOADING:
    for ob in COL_FG.objects:
        ob.hide_render = True

bpy.context.view_layer.update()
fires = {}
for nm, p, s in FIRES:
    v = world_to_camera_view(sc, cam, Vector(p))
    fires[nm] = {'x': round(v.x * SIZE, 1), 'y': round((1 - v.y) * SIZE, 1), 'depth': round(v.z, 2),
                 'scale': round(s * 20.0 / 36 * SIZE / v.z / 1000 * (cam.data.lens / 20.0), 4)}
json.dump({'size': SIZE, 'fires': fires}, open(OUT + '.json', 'w'), indent=1)
render(sc, OUT)
print('DONE', OUT)
