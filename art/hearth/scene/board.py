"""The board: hearth bed (kerb + coal bed), charcoal slab cells and the eight ember (multiplier) states.
usage: python board.py <slabs|bed|icon> <samples> <out.png>
slabs: 4x3 grid at 384 px pitch (cells are the centre 256 px + margin for chips): row0 slab_0..3, row1 ember_1..4, row2 ember_5..8
bed:   1380x1180 (200 px per cell, 90 px kerb)  inner rect x=90 y=90 w=1200 h=1000
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from mathutils import Vector, Matrix, Euler
from lib3d import *

MODE, SAMPLES, OUT = sys.argv[1], int(sys.argv[2]), sys.argv[3]
random.seed(5)
sc = reset()


def smoothstep_nodes(nt, x, a, b):
    return ramp(nt, math_(nt, 'DIVIDE', math_(nt, 'SUBTRACT', x, a), b - a), [(0, g(0)), (1, g(1))], 'EASE')


def mat_slab(level=0, seed=0.0):
    """level 0: cold charcoal slab; 1..8 ember states"""
    m, nt, b, co0 = new_mat('slab%d_%s' % (level, seed))
    co = vec_add(nt, co0, None)
    co.node.inputs[1].default_value = (seed * 7.3, seed * 3.1, seed * 5.7) if level == 0 else (0, 0, 0)
    co = co.node.outputs[0]
    h = 0.0 if level == 0 else (level - 1) / 7.0
    # --- charcoal surface: alligator checking + fine grain
    wc = warped(nt, co, 3.0, 0.12)
    al = voronoi(nt, vec_scale(nt, wc, (1.0, 1.7, 1.0)), 13.0, feature='DISTANCE_TO_EDGE')
    alm = ramp(nt, al, [(0.0, g(0.35)), (0.05, g(1))])
    alm = mix(nt, ramp(nt, noise(nt, co, 1.7, 3, 0.5), [(0.35, g(0)), (0.65, g(1))]), g(1), alm)
    n1 = noise(nt, co, 4.0, 6, 0.65)
    n2 = noise(nt, co, 30.0, 4, 0.7)
    cellc = voronoi(nt, vec_scale(nt, wc, (1.0, 1.7, 1.0)), 13.0, out='Color')
    sepc = node(nt, 'ShaderNodeSeparateColor'); S(nt, sepc.inputs[0], cellc)
    base = mix(nt, n1, (0.012, 0.012, 0.014, 1), (0.05, 0.05, 0.056, 1))
    base = mix(nt, math_(nt, 'MULTIPLY', sepc.outputs[0], 0.3), base, (0.06, 0.061, 0.07, 1))
    base = mix(nt, alm, (0.004, 0.004, 0.005, 1), base)
    rough = mix(nt, n1, g(0.38), g(0.75))
    height = math_(nt, 'ADD', math_(nt, 'MULTIPLY', alm, 0.3), math_(nt, 'ADD', math_(nt, 'MULTIPLY', n1, 0.7),
                   math_(nt, 'ADD', math_(nt, 'MULTIPLY', n2, 0.1), math_(nt, 'MULTIPLY', sepc.outputs[1], 0.1))))
    if level > 0:
        w1 = 0.012 + 0.03 * h
        wco = warped(nt, co, 2.2, 0.22)
        d1 = voronoi(nt, wco, 3.3, feature='DISTANCE_TO_EDGE')
        d2 = voronoi(nt, warped(nt, co, 5.0, 0.1), 8.0, feature='DISTANCE_TO_EDGE')
        core1 = ramp(nt, d1, [(0.0, g(1)), (w1, g(0))])
        halo1 = ramp(nt, d1, [(0.0, g(1)), (w1 * 4 + 0.05, g(0))], 'EASE')
        s2 = max(0.0, min(1.0, (h - 0.2) * 1.5))
        core2 = math_(nt, 'MULTIPLY', ramp(nt, d2, [(0.0, g(1)), (0.012 + 0.02 * h, g(0))]), s2)
        halo2 = math_(nt, 'MULTIPLY', ramp(nt, d2, [(0.0, g(1)), (0.1, g(0))], 'EASE'), s2)
        # region: cracks creep in from the rim toward the centre as the slab heats
        sep = node(nt, 'ShaderNodeSeparateXYZ'); S(nt, sep.inputs[0], co0)
        sq = math_(nt, 'MAXIMUM', math_(nt, 'ABSOLUTE', sep.outputs[0]), math_(nt, 'ABSOLUTE', sep.outputs[1]))
        rn = math_(nt, 'ADD', math_(nt, 'MULTIPLY', sq, 1.5), math_(nt, 'MULTIPLY', noise(nt, co, 2.6, 3, 0.5), 0.75))
        thr = 0.98 - 1.0 * min(1.0, h / 0.6) ** 0.8
        region = smoothstep_nodes(nt, rn, thr, thr + 0.16)
        heat = math_(nt, 'MULTIPLY', math_(nt, 'MAXIMUM', core1, math_(nt, 'MULTIPLY', core2, 0.75)), region)
        halo = math_(nt, 'MULTIPLY', math_(nt, 'MAXIMUM', halo1, math_(nt, 'MULTIPLY', halo2, 0.6)), region)
        pg_amt = max(0.0, (h - 0.3) / 0.7) ** 1.3
        pgn = ramp(nt, noise(nt, co, 3.0, 4, 0.6), [(0.3, g(0.15)), (0.75, g(1))])
        pg = math_(nt, 'MULTIPLY', math_(nt, 'MULTIPLY', pgn, region), pg_amt)
        t = math_(nt, 'ADD', math_(nt, 'MULTIPLY', heat, 0.30 + 0.70 * h ** 1.2), math_(nt, 'MULTIPLY', pg, 0.22 + 0.2 * h), clamp=True)
        t = math_(nt, 'ADD', t, math_(nt, 'MULTIPLY', halo, 0.10 + 0.22 * h), clamp=True)
        col = ramp(nt, t, [(0.0, (0.45, 0.01, 0.0)), (0.3, (1.0, 0.07, 0.0)), (0.55, (1.0, 0.30, 0.02)), (0.78, (1.0, 0.68, 0.2)), (1.0, (1.0, 0.96, 0.82))])
        st = math_(nt, 'ADD', math_(nt, 'MULTIPLY', heat, 1.5 + 1.3 * h),
                   math_(nt, 'ADD', math_(nt, 'MULTIPLY', halo, 0.3 + 0.8 * h), math_(nt, 'MULTIPLY', pg, 0.5 + 0.75 * h)))
        S(nt, b.inputs['Emission Color'], col)
        S(nt, b.inputs['Emission Strength'], st)
        # white ash crust on the hot plates, scorched halo around cracks
        ashm = math_(nt, 'MULTIPLY', ramp(nt, noise(nt, co, 9.0, 5, 0.7), [(0.5, g(0)), (0.72, g(1))]), 0.2 + 0.3 * h)
        ashm = math_(nt, 'MULTIPLY', ashm, math_(nt, 'SUBTRACT', 1.0, halo, clamp=True))
        base = mix(nt, ashm, base, (0.32, 0.30, 0.28, 1))
        rough = mix(nt, ashm, rough, g(1.0))
        base = mix(nt, halo, base, (0.10, 0.012, 0.0, 1))
        height = math_(nt, 'SUBTRACT', height, math_(nt, 'MULTIPLY', halo, 2.2))
        pc = voronoi(nt, wco, 3.3, out='Color')
        sp = node(nt, 'ShaderNodeSeparateColor'); S(nt, sp.inputs[0], pc)
        height = math_(nt, 'ADD', height, math_(nt, 'MULTIPLY', sp.outputs[0], 0.5 + 1.2 * h))
    S(nt, b.inputs['Base Color'], base)
    S(nt, b.inputs['Roughness'], rough)
    try:
        b.inputs['Specular IOR Level'].default_value = 0.6
    except Exception:
        pass
    bump(nt, b, height, 0.85, 0.05)
    return m


def slab_object(x, y, mat, seed, size=0.94, thick=0.16):
    rnd = random.Random(seed)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Diagonal((size, size, thick, 1)))
    # chip corners / edges a little: move verts
    for v in bm.verts:
        v.co.x += rnd.uniform(-0.012, 0.012); v.co.y += rnd.uniform(-0.012, 0.012)
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=0.028, segments=2, affect='EDGES')
    bmesh.ops.subdivide_edges(bm, edges=list(bm.edges), cuts=10, use_grid_fill=True)
    from mathutils import noise as mn
    for v in bm.verts:
        e = max(abs(v.co.x), abs(v.co.y)) / (size / 2)
        if e > 0.9:
            n = mn.noise(Vector((v.co.x * 6 + seed * 9.1, v.co.y * 6, v.co.z * 6 + seed)))
            n2 = mn.noise(Vector((v.co.x * 17 + seed * 3.3, v.co.y * 17, v.co.z * 9)))
            pull = (max(0, n) * 0.045 + max(0, n2) * 0.02) * (e - 0.9) / 0.1
            v.co.x -= math.copysign(pull, v.co.x) if abs(v.co.x) > size / 2 * 0.9 else 0
            v.co.y -= math.copysign(pull, v.co.y) if abs(v.co.y) > size / 2 * 0.9 else 0
    me = bpy.data.meshes.new('slab'); bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new('slab', me)
    sc.collection.objects.link(ob)
    ob.location = (x, y, 0)
    ob.data.materials.append(mat)
    return ob


def lights(kind='slabs'):
    w = sc.world; w.use_nodes = True
    bg = w.node_tree.nodes.get('Background')
    bg.inputs[0].default_value = (0.05, 0.07, 0.12, 1); bg.inputs[1].default_value = 0.35
    L = bpy.data.lights.new('key', 'SUN'); L.energy = 3.4; L.color = (0.78, 0.86, 1.0); L.angle = math.radians(12)
    o = bpy.data.objects.new('key', L); sc.collection.objects.link(o)
    o.rotation_euler = Vector((0.55, -0.6, -0.58)).normalized().to_track_quat('-Z', 'Y').to_euler()     # from top-left
    L = bpy.data.lights.new('rim', 'SUN'); L.energy = 1.5; L.color = (1.0, 0.36, 0.1); L.angle = math.radians(20)
    o = bpy.data.objects.new('rim', L); sc.collection.objects.link(o)
    o.rotation_euler = Vector((-0.15, 0.9, -0.25)).normalized().to_track_quat('-Z', 'Y').to_euler()      # warm, from below


def ortho(cx, cy, width, height_ratio=1.0):
    cam = bpy.data.cameras.new('cam'); cam.type = 'ORTHO'; cam.ortho_scale = width
    ob = bpy.data.objects.new('cam', cam); sc.collection.objects.link(ob)
    ob.location = (cx, cy, 10); sc.camera = ob
    return ob


if MODE == 'slabs':
    PITCH = 1.5
    k = 0
    for row in range(3):
        for colm in range(4):
            lvl = 0 if row == 0 else (row - 1) * 4 + colm + 1
            seed = colm + 1 if row == 0 else 20
            slab_object(colm * PITCH, -row * PITCH, mat_slab(lvl, seed), seed + (0 if row == 0 else 0))
    lights()
    ortho(1.5 * PITCH, -1.0 * PITCH, 4 * PITCH)
    PX = int(os.environ.get('PX', '384'))
    setup_cycles(sc, 4 * PX, 3 * PX, SAMPLES, transparent=True, look='Standard', threads=int(os.environ.get('THREADS', '4')))
    render(sc, OUT)

elif MODE == 'bed':
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    # reuse the hall stone/iron/ash looks at a smaller texture scale
    import importlib.util
    CW, CH, RIM = 6.0, 5.0, 0.45
    # materials (local simplified copies to avoid importing scene.py, which renders on import)
    def mat_kerb():
        m, nt, b, co = new_mat('kerb')
        att = node(nt, 'ShaderNodeAttribute', attribute_name='rnd').outputs['Fac']
        n1 = noise(nt, co, 2.2, 8, 0.65); n2 = noise(nt, co, 11.0, 6, 0.7); n3 = noise(nt, co, 60.0, 3, 0.7)
        base = mix(nt, ramp(nt, n1, [(0.3, g(0)), (0.72, g(1))]), (0.028, 0.031, 0.04, 1), (0.10, 0.108, 0.125, 1))
        base = mix(nt, ramp(nt, n2, [(0.45, g(0)), (0.72, g(1))]), base, (0.15, 0.152, 0.16, 1))
        tone = math_(nt, 'ADD', math_(nt, 'MULTIPLY', att, 0.8), 0.55)
        cmb = node(nt, 'ShaderNodeCombineColor'); S(nt, cmb.inputs[0], tone); S(nt, cmb.inputs[1], tone); S(nt, cmb.inputs[2], tone)
        base = mix(nt, 1.0, base, cmb.outputs[0], 'MULTIPLY')
        soot = ramp(nt, noise(nt, co, 0.9, 4, 0.6), [(0.4, g(0)), (0.62, g(1))])
        base = mix(nt, math_(nt, 'MULTIPLY', soot, 0.85), base, (0.008, 0.008, 0.01, 1))
        S(nt, b.inputs['Base Color'], base)
        S(nt, b.inputs['Roughness'], ramp(nt, n2, [(0.3, g(0.55)), (0.8, g(0.95))]))
        pits = voronoi(nt, warped(nt, co, 6.0, 0.2), 16.0)
        cr = voronoi(nt, warped(nt, co, 3.0, 0.4), 3.0, feature='DISTANCE_TO_EDGE')
        hgt = math_(nt, 'ADD', math_(nt, 'ADD', math_(nt, 'MULTIPLY', n1, 1.0), math_(nt, 'MULTIPLY', n2, 0.5)),
                    math_(nt, 'ADD', math_(nt, 'MULTIPLY', ramp(nt, pits, [(0, g(0)), (0.2, g(1))]), 0.3), math_(nt, 'MULTIPLY', ramp(nt, cr, [(0, g(0)), (0.012, g(1))]), 0.5)))
        hgt = math_(nt, 'ADD', hgt, math_(nt, 'MULTIPLY', n3, 0.15))
        bump(nt, b, hgt, 1.0, 0.05)
        return m

    def mat_iron2():
        m, nt, b, co = new_mat('iron')
        n1 = noise(nt, co, 14.0, 6, 0.7)
        base = mix(nt, ramp(nt, n1, [(0.4, g(0)), (0.7, g(1))]), (0.02, 0.02, 0.024, 1), (0.085, 0.06, 0.045, 1))
        S(nt, b.inputs['Base Color'], base)
        b.inputs['Metallic'].default_value = 0.92
        S(nt, b.inputs['Roughness'], ramp(nt, n1, [(0.3, g(0.3)), (0.8, g(0.7))]))
        bump(nt, b, math_(nt, 'ADD', n1, math_(nt, 'MULTIPLY', noise(nt, co, 60, 3), 0.3)), 0.6, 0.02)
        return m

    def mat_coalbed():
        m, nt, b, co = new_mat('coalbed')
        v = voronoi(nt, warped(nt, co, 5.0, 0.2), 9.0, feature='DISTANCE_TO_EDGE')
        n1 = noise(nt, co, 1.3, 4, 0.6)
        n2 = noise(nt, co, 6.0, 4, 0.6)
        hot = math_(nt, 'MULTIPLY', ramp(nt, v, [(0.0, g(1)), (0.14, g(0))], 'EASE'), ramp(nt, n1, [(0.3, g(0.1)), (0.7, g(1))]))
        hot = math_(nt, 'ADD', hot, math_(nt, 'MULTIPLY', ramp(nt, n2, [(0.55, g(0)), (0.8, g(1))]), 0.35), clamp=True)
        S(nt, b.inputs['Base Color'], (0.012, 0.01, 0.01, 1))
        b.inputs['Roughness'].default_value = 0.9
        S(nt, b.inputs['Emission Color'], ramp(nt, hot, [(0.0, (0.35, 0.01, 0.0)), (0.6, (1.0, 0.13, 0.01)), (1.0, (1.0, 0.45, 0.08))]))
        S(nt, b.inputs['Emission Strength'], math_(nt, 'MULTIPLY', hot, 2.6))
        bump(nt, b, math_(nt, 'ADD', v, n2), 1.0, 0.05)
        return m

    def mat_ash2():
        m, nt, b, co = new_mat('ash')
        n1 = noise(nt, co, 5.0, 8, 0.7)
        S(nt, b.inputs['Base Color'], mix(nt, n1, (0.05, 0.05, 0.052, 1), (0.16, 0.158, 0.155, 1)))
        b.inputs['Roughness'].default_value = 1.0
        bump(nt, b, math_(nt, 'ADD', n1, math_(nt, 'MULTIPLY', noise(nt, co, 50, 3), 0.2)), 0.5, 0.03)
        return m

    B = Builder('kerb')
    hw, hh = CW / 2, CH / 2
    r = RIM
    # kerb stones around the bed: irregular lengths, slight misalignment, a few broken
    def run(horizontal, fixed, a, b):
        u = a
        while u < b - 0.01:
            L = min(random.choice((0.8, 1.0, 1.25, 1.45)), b - u)
            if b - (u + L) < 0.45:
                L = b - u
            wj = random.uniform(-0.03, 0.02)
            zt = random.uniform(0.2, 0.27)
            c = u + L / 2
            rot = (random.uniform(-.015, .015), random.uniform(-.015, .015), random.uniform(-.012, .012))
            d = r - 0.07 + wj
            off = (r - 0.07) / 2 + 0.035 + wj / 2
            sgn = 1 if fixed > 0 else -1
            if horizontal:
                B.box((c, fixed + sgn * off, zt / 2), (L - 0.025, d, zt), rot=rot, jitter=0.008)
            else:
                B.box((fixed + sgn * off, c, zt / 2), (d, L - 0.025, zt), rot=rot, jitter=0.008)
            u += L
    run(True, hh, -hw - r + 0.03, hw + r - 0.03)
    run(True, -hh, -hw - r + 0.03, hw + r - 0.03)
    run(False, hw, -hh, hh)
    run(False, -hw, -hh, hh)
    kerb = B.finish(mat_kerb(), bevel=0.03, seg=3)
    I = Builder('iron')
    # inner iron band lining the bed, riveted
    t = 0.035
    for (c, s) in (((0, hh + t / 2 + 0.005, 0.13), (CW + 2 * t + 0.01, t, 0.3)), ((0, -hh - t / 2 - 0.005, 0.13), (CW + 2 * t + 0.01, t, 0.3)),
                   ((hw + t / 2 + 0.005, 0, 0.13), (t, CH + 0.01, 0.3)), ((-hw - t / 2 - 0.005, 0, 0.13), (t, CH + 0.01, 0.3))):
        I.box(c, s)
    # corner straps with rivets
    for sx in (-1, 1):
        for sy in (-1, 1):
            cx, cy = sx * (hw + r / 2), sy * (hh + r / 2)
            I.box((cx, cy + sy * 0.0, 0.285), (r + 0.04, 0.12, 0.03), rot=(0, 0, sx * sy * -PI / 4))
            I.box((sx * (hw + r - 0.035), sy * (hh + r / 2 - 0.15), 0.15), (0.03, r + 0.3, 0.33))
            I.box((sx * (hw + r / 2 - 0.15), sy * (hh + r - 0.035), 0.15), (r + 0.3, 0.03, 0.33))
            for q in (-0.2, 0.0, 0.2):
                I.ico((cx + q * sx * 0.7, cy - q * sy * 0.7, 0.305), 0.026, sub=2, scale=(1, 1, 0.6))
    # iron staples clamping the kerb stones here and there
    for i in range(7):
        side = random.choice('tblr'); u = random.uniform(-0.8, 0.8)
        if side in 'tb':
            p = (u * hw, (hh + r * 0.5) * (1 if side == 't' else -1), 0.27); sz = (0.34, 0.05, 0.03)
        else:
            p = ((hw + r * 0.5) * (1 if side == 'r' else -1), u * hh, 0.27); sz = (0.05, 0.34, 0.03)
        I.box(p, sz, rot=(0, 0, random.uniform(-0.2, 0.2)))
        for e in (-1, 1):
            I.ico((p[0] + e * sz[0] * 0.42, p[1] + e * sz[1] * 0.42, 0.29), 0.022, sub=2, scale=(1, 1, 0.6))
    I.finish(mat_iron2(), bevel=0.006)
    # coal bed floor (emissive veins) + lumps
    C = Builder('bed')
    C.box((0, 0, -0.02), (CW + 0.02, CH + 0.02, 0.04))
    for i in range(1500):
        C.ico((random.uniform(-hw, hw), random.uniform(-hh, hh), 0.0), random.uniform(0.04, 0.1), sub=1, jitter=0.3, scale=(1, 1, 0.6))
    C.finish(mat_coalbed())
    # ash dusted over the kerb in a few places
    A = Builder('ashk')
    for i in range(16):
        side = random.choice('tblr'); u = random.uniform(-1, 1)
        if side in 'tb':
            p = (u * (hw + r), (hh + r * random.uniform(0.3, 1.0)) * (1 if side == 't' else -1))
        else:
            p = ((hw + r * random.uniform(0.3, 1.0)) * (1 if side == 'r' else -1), u * (hh + r))
        A.ico((p[0], p[1], 0.18), random.uniform(0.18, 0.4), sub=3, jitter=0.04, scale=(1.3, 1, 0.42))
    for i in range(60):
        a = random.uniform(0, 2 * PI)
        side = random.choice('tblr'); u = random.uniform(-1.03, 1.03)
        d = r + random.uniform(-0.02, 0.1)
        p = (u * (hw + r), (hh + d) * (1 if side == 't' else -1)) if side in 'tb' else ((hw + d) * (1 if side == 'r' else -1), u * (hh + r))
        A.ico((p[0], p[1], 0.02), random.uniform(0.06, 0.2), sub=2, jitter=0.1, scale=(1.4, 1.1, 0.5))
    A.finish(mat_ash2(), smooth=True)
    lights()
    W, H = int((CW + 2 * r) * 200), int((CH + 2 * r) * 200)
    PAD = 100                      # room for ash spill and the drop shadow
    ortho(0, 0, (W + 2 * PAD) / 200.0)
    setup_cycles(sc, W + 2 * PAD, H + 2 * PAD, SAMPLES, transparent=True, look='Standard')
    render(sc, OUT)

elif MODE == 'icon':
    # a white-hot ember slab seen at three quarters, for the game icon
    ob = slab_object(0, 0, mat_slab(8, 20), 20)
    ob2 = slab_object(-1.02, 0.1, mat_slab(0, 2), 2); ob3 = slab_object(1.03, -0.05, mat_slab(3, 20), 20)
    ob4 = slab_object(0.02, 1.02, mat_slab(0, 3), 3); ob5 = slab_object(-0.03, -1.03, mat_slab(0, 1), 1)
    lights()
    cam = bpy.data.cameras.new('cam'); cam.lens = 60
    co = bpy.data.objects.new('cam', cam); sc.collection.objects.link(co); sc.camera = co
    co.location = (0.9, -2.1, 2.0)
    co.rotation_euler = (Vector((0, 0.08, 0)) - Vector(co.location)).to_track_quat('-Z', 'Y').to_euler()
    setup_cycles(sc, 512, 512, SAMPLES, transparent=True, look='Standard')
    render(sc, OUT)
print('DONE', OUT)
