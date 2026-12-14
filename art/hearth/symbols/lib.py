"""Shared helpers for the Hearth symbol set: shader nodes, materials, mesh builders, light rig, render.

Runs inside Blender's Python module (bpy 5.x). Everything is procedural; no external textures.
Convention: camera looks along +Y (sits at -Y), Z is up, symbols are built around the origin.
"""
import math, os, random
import bpy, bmesh
import numpy as np
from mathutils import Vector, noise as mnoise

HERE = os.path.dirname(os.path.abspath(__file__))
PI = math.pi
FONT_PATH = os.path.join(HERE, 'fonts', 'GrenzeGotisch-ExtraBold.ttf')

ROOT = None
EM = {}        # group -> [(socket, base value)]   emission strengths that animation / passes can scale
FIRE = []      # dicts: time socket, power socket, domain object
RIG = []       # rig light objects (hidden in the glow pass)
NOFIT = set()  # object names ignored when fitting the camera


# ------------------------------------------------------------------ node helpers
def S(nt, sock, v):
    if isinstance(v, bpy.types.NodeSocket):
        nt.links.new(v, sock)
    elif v is not None:
        sock.default_value = v


def node(nt, typ, **kw):
    n = nt.nodes.new(typ)
    for k, v in kw.items():
        setattr(n, k, v)
    return n


def mix(nt, fac, a, b):
    n = node(nt, 'ShaderNodeMix', data_type='RGBA')
    S(nt, n.inputs[0], fac); S(nt, n.inputs[6], a); S(nt, n.inputs[7], b)
    return n.outputs[2]


def math_(nt, op, a, b=None, clamp=False):
    n = node(nt, 'ShaderNodeMath', operation=op, use_clamp=clamp)
    S(nt, n.inputs[0], a)
    if b is not None:
        S(nt, n.inputs[1], b)
    return n.outputs[0]


def mul(nt, a, b): return math_(nt, 'MULTIPLY', a, b)
def add(nt, a, b): return math_(nt, 'ADD', a, b)
def sub(nt, a, b, clamp=False): return math_(nt, 'SUBTRACT', a, b, clamp)


def ramp(nt, fac, stops, interp='LINEAR'):
    n = node(nt, 'ShaderNodeValToRGB')
    cr = n.color_ramp
    cr.interpolation = interp
    while len(cr.elements) < len(stops):
        cr.elements.new(0.5)
    for e, (p, c) in zip(cr.elements, stops):
        e.position = p
        e.color = c if len(c) == 4 else (*c, 1)
    S(nt, n.inputs[0], fac)
    return n.outputs[0]


def g(v):
    return (v, v, v, 1)


def noise(nt, coord, scale, detail=6, rough=0.55, out='Fac'):
    n = node(nt, 'ShaderNodeTexNoise')
    S(nt, n.inputs['Vector'], coord)
    n.inputs['Scale'].default_value = scale
    n.inputs['Detail'].default_value = detail
    n.inputs['Roughness'].default_value = rough
    return n.outputs[out] if out in n.outputs else n.outputs[0]


def vmath(nt, op, a, b=None, scale=None):
    n = node(nt, 'ShaderNodeVectorMath', operation=op)
    S(nt, n.inputs[0], a)
    if b is not None:
        S(nt, n.inputs[1], b)
    if scale is not None:
        S(nt, n.inputs['Scale'], scale)
    return n.outputs[0] if op not in ('LENGTH', 'DOT_PRODUCT') else n.outputs['Value']


def new_mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    tc = node(nt, 'ShaderNodeTexCoord')
    return m, nt, b, tc.outputs['Object']


def edge_mask(nt, lo=0.52, hi=0.6):
    geo = node(nt, 'ShaderNodeNewGeometry')
    return ramp(nt, geo.outputs['Pointiness'], [(lo, g(0)), (hi, g(1))])


def cavity_mask(nt, lo=0.40, hi=0.49):
    geo = node(nt, 'ShaderNodeNewGeometry')
    return ramp(nt, geo.outputs['Pointiness'], [(lo, g(1)), (hi, g(0))])


def em_socket(nt, strength_in, group, base=1.0):
    """multiply node whose 2nd input is registered for animation; returns output socket"""
    n = node(nt, 'ShaderNodeMath', operation='MULTIPLY')
    S(nt, n.inputs[0], strength_in); n.inputs[1].default_value = base
    EM.setdefault(group, []).append((n.inputs[1], base))
    return n.outputs[0]


def set_em(group, k):
    for sock, base in EM.get(group, []):
        sock.default_value = base * k


def bump(nt, b, height, strength=0.4, dist=0.03, chain=None):
    bp = node(nt, 'ShaderNodeBump')
    bp.inputs['Strength'].default_value = strength
    bp.inputs['Distance'].default_value = dist
    S(nt, bp.inputs['Height'], height)
    if chain is not None:
        S(nt, bp.inputs['Normal'], chain)
    S(nt, b.inputs['Normal'], bp.outputs[0])
    return bp.outputs[0]


HOT = [(0.0, (0.75, 0.03, 0.0)), (0.45, (1.0, 0.2, 0.01)), (0.8, (1.0, 0.55, 0.08)), (1.0, (1.0, 0.85, 0.45))]


# ------------------------------------------------------------------ materials
def mat_iron(soot=0.5, hammer=1.0, name='iron'):
    """blue-black forged iron: hammered, worn bright on edges, sooty in cavities"""
    m, nt, b, co = new_mat(name)
    n1 = noise(nt, co, 3.5, 8, 0.65)
    n2 = noise(nt, co, 26.0, 4, 0.7)
    base = mix(nt, ramp(nt, n1, [(0.35, g(0)), (0.7, g(1))]), (0.02, 0.027, 0.045, 1), (0.065, 0.078, 0.115, 1))
    base = mix(nt, mul(nt, cavity_mask(nt, 0.42, 0.495), 0.9), base, (0.006, 0.006, 0.008, 1))
    wear = mul(nt, edge_mask(nt, 0.515, 0.58), ramp(nt, n2, [(0.3, g(0.45)), (0.7, g(1))]))
    base = mix(nt, wear, base, (0.62, 0.66, 0.74, 1))
    S(nt, b.inputs['Base Color'], base)
    b.inputs['Metallic'].default_value = 1.0
    rough = ramp(nt, n1, [(0.3, g(0.30)), (0.75, g(0.62))])
    S(nt, b.inputs['Roughness'], mix(nt, wear, rough, g(0.22)))
    vor = node(nt, 'ShaderNodeTexVoronoi', feature='SMOOTH_F1')
    S(nt, vor.inputs['Vector'], co); vor.inputs['Scale'].default_value = 7.0
    h = add(nt, mul(nt, vor.outputs['Distance'], 0.9 * hammer), add(nt, mul(nt, n2, 0.25), mul(nt, n1, 0.5)))
    bump(nt, b, h, 0.45, 0.035)
    return m


def mat_gold(soot=0.35, name='gold', tint=(1.0, 0.76, 0.33), hot=None, hotglow=5.0):
    """tarnished gold that still reads as gold: warm yellow, bright worn edges, brown soot in cavities"""
    m, nt, b, co = new_mat(name)
    n1 = noise(nt, co, 3.0, 6, 0.6)
    n2 = noise(nt, co, 30.0, 3, 0.6)
    dark = (tint[0] * 0.82, tint[1] * 0.66, tint[2] * 0.42, 1)
    gold = mix(nt, n1, (*tint, 1), dark)
    sootm = ramp(nt, n1, [(0.62 - soot * 0.3, g(0)), (0.9 - soot * 0.25, g(1))])
    sootm = math_(nt, 'MAXIMUM', mul(nt, sootm, 0.75), cavity_mask(nt, 0.41, 0.492))
    sootm = mul(nt, sootm, sub(nt, 1.0, edge_mask(nt, 0.5, 0.56)))
    base = mix(nt, mul(nt, sootm, 0.93), gold, (0.05, 0.03, 0.018, 1))
    base = mix(nt, mul(nt, edge_mask(nt, 0.525, 0.6), 0.75), base, (1.0, 0.88, 0.58, 1))
    S(nt, b.inputs['Base Color'], base)
    b.inputs['Metallic'].default_value = 1.0
    S(nt, b.inputs['Roughness'], mix(nt, sootm, mix(nt, n2, g(0.16), g(0.3)), g(0.6)))
    vor = node(nt, 'ShaderNodeTexVoronoi', feature='SMOOTH_F1')
    S(nt, vor.inputs['Vector'], co); vor.inputs['Scale'].default_value = 11.0
    bump(nt, b, add(nt, mul(nt, vor.outputs['Distance'], 0.5), mul(nt, n2, 0.25)), 0.22, 0.025)
    if hot is not None:   # heated towards the tip (generated Z), for feathers
        tc = node(nt, 'ShaderNodeTexCoord'); sp = node(nt, 'ShaderNodeSeparateXYZ'); S(nt, sp.inputs[0], tc.outputs['Generated'])
        e = ramp(nt, add(nt, sp.outputs['Z'], mul(nt, sub(nt, n1, 0.5), 0.25)), [(hot, g(0)), (1.0, g(1))])
        S(nt, b.inputs['Emission Color'], ramp(nt, e, HOT))
        S(nt, b.inputs['Emission Strength'], em_socket(nt, mul(nt, mul(nt, e, e), hotglow), 'tips'))
    return m


def mat_steel(name='steel'):
    """bright blade steel, cool, with fine forge scale"""
    m, nt, b, co = new_mat(name)
    n1 = noise(nt, co, 5.0, 6, 0.6)
    n2 = noise(nt, co, 40.0, 3, 0.6)
    base = mix(nt, n1, (0.2, 0.235, 0.31, 1), (0.08, 0.095, 0.14, 1))
    base = mix(nt, mul(nt, cavity_mask(nt, 0.42, 0.49), 0.8), base, (0.02, 0.02, 0.03, 1))
    base = mix(nt, edge_mask(nt, 0.52, 0.58), base, (0.92, 0.95, 1.0, 1))
    S(nt, b.inputs['Base Color'], base)
    b.inputs['Metallic'].default_value = 1.0
    S(nt, b.inputs['Roughness'], ramp(nt, n1, [(0.3, g(0.3)), (0.8, g(0.5))]))
    bump(nt, b, add(nt, mul(nt, n2, 0.3), mul(nt, n1, 0.4)), 0.15, 0.02)
    return m


def mat_gem(color, glow=0.6, group='gem', deep=None, name='gem', hi=None, n=8, size=0.5, coat=1.0, ior=2.0):
    """faceted gem: dark glassy body, saturated inner fire that varies per facet with view angle,
    hard clear-coat sparkle. (Real refraction was tried; at sprite size it only adds noise.)"""
    m, nt, b, co = new_mat(name)
    deep = deep or tuple(c * 0.12 for c in color)
    lw = node(nt, 'ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.42
    face = sub(nt, 1.0, lw.outputs['Facing'])
    geo = node(nt, 'ShaderNodeNewGeometry')
    # per-facet variation from the true (flat) normal, so each facet gets its own brightness
    dotn = vmath(nt, 'DOT_PRODUCT', geo.outputs['True Normal'], (0.37, -0.55, 0.75))
    facet = ramp(nt, dotn, [(0.0, g(0.15)), (0.55, g(0.55)), (0.8, g(1.0))])
    # pavilion facets seen through the table: alternating wedges, flipped ring by ring
    sp = node(nt, 'ShaderNodeSeparateXYZ'); S(nt, sp.inputs[0], co)
    ang = math_(nt, 'ARCTAN2', sp.outputs['Z'], sp.outputs['X'])
    fr = math_(nt, 'FRACT', add(nt, mul(nt, ang, n / (2 * PI)), 50.25))
    wedge = math_(nt, 'GREATER_THAN', math_(nt, 'ABSOLUTE', sub(nt, fr, 0.5)), 0.25)
    rr = math_(nt, 'DIVIDE', math_(nt, 'SQRT', add(nt, mul(nt, sp.outputs['X'], sp.outputs['X']), mul(nt, sp.outputs['Z'], sp.outputs['Z']))), size)
    ring = math_(nt, 'GREATER_THAN', rr, 0.4)
    ring2 = math_(nt, 'GREATER_THAN', rr, 0.78)
    chk = math_(nt, 'ABSOLUTE', sub(nt, wedge, ring))
    chk = math_(nt, 'ABSOLUTE', sub(nt, chk, mul(nt, ring2, 0.6)))
    f = mul(nt, face, facet)
    col = ramp(nt, f, [(0.0, (*deep, 1)), (0.45, (*color, 1)),
                       (1.0, (*(hi or tuple(min(1, c * 0.7 + 0.32) for c in color)), 1))])
    S(nt, b.inputs['Emission Color'], col)
    st = mul(nt, add(nt, mul(nt, f, 1.25), 0.12), add(nt, mul(nt, chk, 0.62), 0.5))
    S(nt, b.inputs['Emission Strength'], em_socket(nt, st, group, glow))
    b.inputs['Base Color'].default_value = (*[c * 0.5 for c in color], 1)
    b.inputs['Metallic'].default_value = 0.0
    b.inputs['Roughness'].default_value = 0.05
    b.inputs['IOR'].default_value = ior
    b.inputs['Coat Weight'].default_value = coat
    b.inputs['Coat Roughness'].default_value = 0.02
    b.inputs['Coat IOR'].default_value = 2.2
    return m


def mat_molten(glow=6.0, scale=3.0, crust=0.5, group='fire', name='molten'):
    """molten metal / hot coal face: bright flowing core with darker cooling crust patches"""
    m, nt, b, co = new_mat(name)
    n1 = noise(nt, co, scale, 5, 0.6)
    n2 = noise(nt, co, scale * 3.1, 3, 0.6)
    heat = ramp(nt, add(nt, mul(nt, n1, 0.75), mul(nt, n2, 0.25)), [(crust - 0.12, g(0)), (crust + 0.25, g(1))])
    S(nt, b.inputs['Base Color'], mix(nt, heat, (0.03, 0.012, 0.008, 1), (0.6, 0.1, 0.0, 1)))
    S(nt, b.inputs['Emission Color'], ramp(nt, heat, HOT))
    S(nt, b.inputs['Emission Strength'], em_socket(nt, mul(nt, add(nt, mul(nt, heat, 1.0), 0.03), glow), group))
    b.inputs['Roughness'].default_value = 0.5
    bump(nt, b, sub(nt, 1.0, heat), 0.5, 0.04)
    return m


def mat_coal(glow=7.0, group='fire', name='coal'):
    """charcoal lump: matt black on exposed faces, glowing where it faces down / into the pile"""
    m, nt, b, co = new_mat(name)
    n1 = noise(nt, co, 5.0, 6, 0.7)
    geo = node(nt, 'ShaderNodeNewGeometry')
    tc = node(nt, 'ShaderNodeTexCoord')
    sep = node(nt, 'ShaderNodeSeparateXYZ'); S(nt, sep.inputs[0], geo.outputs['Normal'])
    down = ramp(nt, sep.outputs['Z'], [(0.0, g(1)), (0.75, g(0))])     # normal.z <= 0 -> 1
    heat = mul(nt, down, ramp(nt, n1, [(0.3, g(0.25)), (0.7, g(1))]))
    heat = math_(nt, 'MAXIMUM', heat, mul(nt, ramp(nt, n1, [(0.66, g(0)), (0.74, g(1))]), 0.8))
    base = mix(nt, n1, (0.01, 0.01, 0.012, 1), (0.05, 0.045, 0.05, 1))
    S(nt, b.inputs['Base Color'], base)
    b.inputs['Roughness'].default_value = 0.85
    S(nt, b.inputs['Emission Color'], ramp(nt, heat, HOT))
    S(nt, b.inputs['Emission Strength'], em_socket(nt, mul(nt, mul(nt, heat, heat), glow), group))
    bump(nt, b, n1, 0.6, 0.04)
    return m


def mat_emit(color, strength, group=None, name='emit'):
    m, nt, b, co = new_mat(name)
    b.inputs['Emission Color'].default_value = (*color, 1)
    b.inputs['Base Color'].default_value = (0, 0, 0, 1)
    if group:
        S(nt, b.inputs['Emission Strength'], em_socket(nt, strength, group))
    else:
        b.inputs['Emission Strength'].default_value = strength
    return m


def mat_soot(name='soot'):
    """matt fire-blackened backing, so bright lettering has something dark to sit on"""
    m, nt, b, co = new_mat(name)
    n1 = noise(nt, co, 9.0, 5, 0.7)
    S(nt, b.inputs['Base Color'], mix(nt, n1, (0.006, 0.006, 0.008, 1), (0.03, 0.03, 0.036, 1)))
    b.inputs['Roughness'].default_value = 0.8
    bump(nt, b, n1, 0.5, 0.02)
    return m


def mat_leather(name='leather'):
    m, nt, b, co = new_mat(name)
    n1 = noise(nt, co, 14.0, 4, 0.7)
    S(nt, b.inputs['Base Color'], mix(nt, n1, (0.035, 0.016, 0.012, 1), (0.1, 0.04, 0.025, 1)))
    b.inputs['Roughness'].default_value = 0.55
    bump(nt, b, n1, 0.5, 0.02)
    return m


def loop_noise(nt, x, y, z, T, speed, scale, zscale=1.0, detail=3, out='Fac'):
    """noise scrolling upward that loops exactly when T goes 0 -> 1 (crossfade of two phases)"""
    outs = []
    for k in (0.0, 1.0):
        zz = sub(nt, mul(nt, z, zscale), mul(nt, sub(nt, T, k), speed))
        cb = node(nt, 'ShaderNodeCombineXYZ')
        S(nt, cb.inputs[0], x); S(nt, cb.inputs[1], y); S(nt, cb.inputs[2], add(nt, zz, k * 17.3))
        outs.append(noise(nt, cb.outputs[0], scale, detail, 0.55, out))
    if out == 'Fac':
        n = node(nt, 'ShaderNodeMix', data_type='FLOAT')
        S(nt, n.inputs[0], T); S(nt, n.inputs[2], outs[0]); S(nt, n.inputs[3], outs[1])
        return n.outputs[0]
    return mix(nt, T, outs[0], outs[1])


def mat_fire(power=1.0, seed=1, tongues=7, slices=24, spread=0.5, name='fire'):
    """Stylised flame as a stack of view-facing slices through a procedural density field (object space
    of a [-1,1]^3 domain, z = height). Explicit tongues that sway and lick, each with a layered
    red > orange > yellow > white-hot core. Noise-free, fast, and loops exactly as T goes 0 -> 1."""
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != 'OUTPUT_MATERIAL':
            nt.nodes.remove(n)
    out = [n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'][0]
    tc = node(nt, 'ShaderNodeTexCoord')
    sep = node(nt, 'ShaderNodeSeparateXYZ'); S(nt, sep.inputs[0], tc.outputs['Object'])
    x, y, z = sep.outputs
    Tn = node(nt, 'ShaderNodeValue'); Tn.outputs[0].default_value = 0.0; T = Tn.outputs[0]
    Pn = node(nt, 'ShaderNodeValue'); Pn.outputs[0].default_value = power; P = Pn.outputs[0]
    h = add(nt, mul(nt, z, 0.5), 0.5)
    wc = loop_noise(nt, x, y, z, T, 3.0, 2.2, 1.0, 2, 'Color')
    wsep = node(nt, 'ShaderNodeSeparateXYZ'); S(nt, wsep.inputs[0], wc)
    amp = mul(nt, add(nt, h, 0.15), 0.22)
    qx = add(nt, x, mul(nt, sub(nt, wsep.outputs[0], 0.5), amp))
    qy = add(nt, y, mul(nt, sub(nt, wsep.outputs[1], 0.5), amp))
    rnd = random.Random(seed)
    dmax = None
    for i in range(tongues):
        if i == 0:
            cx = cy = 0.0; H = 0.97; w = 0.5; m_i = 1
        else:
            a = 2 * PI * (i + rnd.uniform(-0.3, 0.3)) / (tongues - 1); rr = spread * rnd.uniform(0.6, 1.0)
            cx, cy = rr * math.cos(a), rr * math.sin(a) * 0.8
            H = rnd.uniform(0.5, 0.86); w = rnd.uniform(0.26, 0.36); m_i = rnd.choice((1, 2))
        ph = rnd.uniform(0, 2 * PI); am = rnd.uniform(0.1, 0.2)
        Ht = mul(nt, add(nt, mul(nt, math_(nt, 'SINE', add(nt, mul(nt, T, 2 * PI * m_i), ph)), 0.16), 1.0), H)
        s_ = math_(nt, 'DIVIDE', h, Ht, True)
        r = mul(nt, mul(nt, math_(nt, 'POWER', math_(nt, 'MULTIPLY', s_, 6.0, True), 0.5),
                        math_(nt, 'POWER', sub(nt, 1.0, s_, True), 0.8)), w)
        wave = math_(nt, 'SINE', add(nt, sub(nt, mul(nt, s_, 4.2), mul(nt, T, 2 * PI * m_i)), ph * 1.7))
        sx = add(nt, mul(nt, sub(nt, 1.0, mul(nt, s_, 0.55)), cx), mul(nt, mul(nt, wave, s_), am))
        sy = mul(nt, sub(nt, 1.0, mul(nt, s_, 0.55)), cy)
        dx = sub(nt, qx, sx); dy = sub(nt, qy, sy)
        dist = math_(nt, 'SQRT', add(nt, mul(nt, dx, dx), mul(nt, dy, dy)))
        d = math_(nt, 'DIVIDE', sub(nt, r, dist), add(nt, mul(nt, r, 0.9), 0.03), True)
        d = mul(nt, d, math_(nt, 'LESS_THAN', h, Ht))
        dmax = d if dmax is None else math_(nt, 'MAXIMUM', dmax, d)
    tex = loop_noise(nt, mul(nt, x, 3.0), mul(nt, y, 3.0), z, T, 4.0, 2.4, 0.7, 2)
    temp = mul(nt, dmax, add(nt, mul(nt, tex, 0.5), 0.75), )
    temp = mul(nt, temp, sub(nt, 1.08, mul(nt, h, 0.4)))
    col = ramp(nt, temp, [(0.0, (0.75, 0.02, 0.0)), (0.2, (1.0, 0.1, 0.0)), (0.45, (1.0, 0.3, 0.01)),
                          (0.72, (1.0, 0.62, 0.1)), (1.0, (1.0, 0.92, 0.55))])
    stg = mul(nt, mul(nt, math_(nt, 'POWER', math_(nt, 'MINIMUM', temp, 1.0), 1.35), 85.0 / slices), P)
    em = node(nt, 'ShaderNodeEmission'); S(nt, em.inputs['Color'], col); S(nt, em.inputs['Strength'], stg)
    tr = node(nt, 'ShaderNodeBsdfTransparent')
    S(nt, tr.inputs['Color'], ramp(nt, mul(nt, dmax, P), [(0.0, g(1)), (1.0, g(1 - 4.0 / slices))]))
    ad = node(nt, 'ShaderNodeAddShader'); S(nt, ad.inputs[0], em.outputs[0]); S(nt, ad.inputs[1], tr.outputs[0])
    S(nt, out.inputs['Surface'], ad.outputs[0])
    return m, Tn.outputs[0], Pn.outputs[0]


def fire(loc, radius, height, power=1.0, slices=24, **kw):
    m, T, P = mat_fire(power, slices=slices, **kw)
    bm = bmesh.new()
    for k in range(slices):
        yy = -1 + (k + 0.5) * 2 / slices
        vs = [bm.verts.new(p) for p in ((-1, yy, -1), (1, yy, -1), (1, yy, 1), (-1, yy, 1))]
        bm.faces.new(vs)
    me = bpy.data.meshes.new('firedom'); bm.to_mesh(me); bm.free()
    ob = add_obj('firedom', me, m, smooth=False)
    ob.scale = (radius, radius, height / 2)
    ob.location = (loc[0], loc[1], loc[2] + height / 2)
    ob.visible_shadow = False; ob.visible_diffuse = False; ob.visible_glossy = False
    NOFIT.add(ob.name)
    d = dict(T=T, P=P, ob=ob, power=power, height=height, radius=radius, z0=loc[2])
    FIRE.append(d)
    return d


def fire_set(t=None, power=None, hscale=None, idx=None):
    for i, f in enumerate(FIRE):
        if idx is not None and i != idx:
            continue
        if t is not None:
            f['T'].default_value = t % 1.0
        if power is not None:
            f['P'].default_value = f['power'] * power
        if hscale is not None:
            hh = f['height'] * hscale
            f['ob'].scale.z = hh / 2
            f['ob'].location.z = f['z0'] + hh / 2


# ------------------------------------------------------------------ mesh helpers
def add_obj(name, me, mat=None, smooth=True, parent=None):
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    if mat:
        me.materials.append(mat)
    for p in me.polygons:
        p.use_smooth = smooth
    ob.parent = parent or ROOT
    return ob


def empty(name='grp', parent=None):
    ob = bpy.data.objects.new(name, None); bpy.context.collection.objects.link(ob)
    ob.parent = parent or ROOT
    return ob


def mod_bevel(ob, width, segs=2, angle=35):
    md = ob.modifiers.new('bev', 'BEVEL')
    md.width = width; md.segments = segs; md.limit_method = 'ANGLE'; md.angle_limit = math.radians(angle)
    md.harden_normals = False
    return md


def mod_split(ob, angle=45):
    md = ob.modifiers.new('es', 'EDGE_SPLIT'); md.split_angle = math.radians(angle)


def mod_subsurf(ob, lv=2):
    md = ob.modifiers.new('ss', 'SUBSURF'); md.levels = lv; md.render_levels = lv


def mod_dents(ob, strength=0.03, scale=0.5, seed=0):
    """forge dents: cloud-texture displacement along normals (needs some mesh density)"""
    tx = bpy.data.textures.new('dent%d' % seed, 'CLOUDS'); tx.noise_scale = scale; tx.noise_depth = 2
    md = ob.modifiers.new('dent', 'DISPLACE'); md.texture = tx; md.strength = strength; md.mid_level = 0.5
    md.texture_coords = 'GLOBAL' if False else 'LOCAL'
    return md


def lathe(name, prof, mat, seg=64, closed_profile=False, parent=None):
    bm = bmesh.new()
    rings = []
    for (r, z) in prof:
        if r < 1e-5:
            rings.append([bm.verts.new((0, 0, z))])
        else:
            rings.append([bm.verts.new((r * math.cos(2 * PI * i / seg), r * math.sin(2 * PI * i / seg), z)) for i in range(seg)])
    _skin(bm, rings, closed_profile)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    return add_obj(name, me, mat, parent=parent)


def _skin(bm, rings, closed_profile=False):
    pairs = list(zip(rings[:-1], rings[1:]))
    if closed_profile:
        pairs.append((rings[-1], rings[0]))
    for a, b in pairs:
        seg = max(len(a), len(b))
        for i in range(seg):
            j = (i + 1) % seg
            if len(a) == 1 and len(b) == 1:
                continue
            if len(a) == 1:
                bm.faces.new((a[0], b[i], b[j]))
            elif len(b) == 1:
                bm.faces.new((a[i], b[0], a[j]))
            else:
                bm.faces.new((a[i], b[i], b[j], a[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)


def torus(name, R, r, mat, z=0.0, seg=96, rs=16, parent=None):
    prof = [(R + r * math.cos(2 * PI * k / rs), z + r * math.sin(2 * PI * k / rs)) for k in range(rs)]
    return lathe(name, prof, mat, seg, closed_profile=True, parent=parent)


# ---- 2D outlines (x, z), counter-clockwise, dense
def resample(pts, n):
    P = [Vector((p[0], p[1])) for p in pts]
    L = [0.0]
    for a, b in zip(P, P[1:] + P[:1]):
        L.append(L[-1] + (b - a).length)
    tot = L[-1]; out = []; k = 0
    for i in range(n):
        s = tot * i / n
        while L[k + 1] < s:
            k += 1
        a, b = P[k], P[(k + 1) % len(P)]
        t = (s - L[k]) / max(L[k + 1] - L[k], 1e-9)
        out.append(a.lerp(b, t))
    return out


def smooth_outline(pts, it=3):
    P = [Vector(p) for p in pts]
    for _ in range(it):
        P = [(P[i - 1] + P[i] * 2 + P[(i + 1) % len(P)]) / 4 for i in range(len(P))]
    return P


def outline_poly(corners, n=160, smooth=4):
    return smooth_outline(resample(corners, n), smooth)


def outline_circle(r=1.0, n=160, lobes=0, depth=0.0):
    return [Vector((r * (1 + depth * math.cos(lobes * 2 * PI * i / n)) * math.cos(2 * PI * i / n),
                    r * (1 + depth * math.cos(lobes * 2 * PI * i / n)) * math.sin(2 * PI * i / n))) for i in range(n)]


def outline_ngon(k, r=1.0, rot=0.0, n=160, smooth=4):
    return outline_poly([(r * math.cos(rot + 2 * PI * i / k), r * math.sin(rot + 2 * PI * i / k)) for i in range(k)], n, smooth)


def outline_teardrop(w=1.0, hgt=1.0, n=160, p=1.6):
    pts = []
    for i in range(n):
        t = 2 * PI * i / n
        pts.append((-w * math.sin(t) * math.sin(t / 2) ** p, hgt * math.cos(t)))
    return smooth_outline(resample(pts, n), 1)


def outline_kite(w=0.8, top=0.95, bot=-1.2, n=160):
    R, L = [], []
    K = 40
    for i in range(K + 1):
        t = i / K
        z = top + (bot - top) * t
        hw = w * (1 - t ** 2.3) ** 0.85
        R.append((hw, z)); L.append((-hw, z))
    pts = [(-w * 0.0, top + 0.06)] + R[:-1] + [(0, bot)] + L[:-1][::-1]
    # ccw: go left side down then right side up
    pts = [(0, top + 0.07)] + L[:-1] + [(0, bot)] + R[:-1][::-1]
    return smooth_outline(resample(pts, n), 3)


def _normals2d(P):
    out = []
    n = len(P)
    for i in range(n):
        t = (P[(i + 1) % n] - P[i - 1])
        if t.length < 1e-9:
            out.append(Vector((0, 0))); continue
        t.normalize()
        out.append(Vector((t.y, -t.x)))   # outward for ccw
    return out


def shape_lathe(name, outline, prof, mat, closed=False, parent=None, smooth=True):
    """sweep a profile around an arbitrary 2D outline (in XZ, facing -Y).
    prof: list of (scale, y[, inset]) ; scale 0 -> single centre vertex; inset moves inward along normals."""
    P = [Vector(p) for p in outline]
    N = _normals2d(P)
    c = sum(P, Vector((0, 0))) / len(P)
    bm = bmesh.new(); rings = []
    for pr in prof:
        s, y = pr[0], pr[1]; d = pr[2] if len(pr) > 2 else 0.0
        if s < 1e-6:
            rings.append([bm.verts.new((c.x, y, c.y))])
        else:
            ring = []
            for p, nn in zip(P, N):
                q = c + (p - c) * s - nn * d
                ring.append(bm.verts.new((q.x, y, q.y)))
            rings.append(ring)
    _skin(bm, rings, closed)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    return add_obj(name, me, mat, smooth, parent)


def gem_cut(name, outline, mat, n=8, table=0.55, crown=0.3, pav=0.35, phase=0.5, parent=None, step=False):
    """faceted gem over a convex outline; table faces -Y. Convex hull gives brilliant-style facets."""
    G = resample(outline, n) if len(outline) != n else [Vector(p) for p in outline]
    c = sum(G, Vector((0, 0))) / len(G)
    bm = bmesh.new()
    for i, p in enumerate(G):
        bm.verts.new((p.x, 0, p.y))
        if step:
            q = c + (p - c) * table
        else:
            p2 = G[(i + 1) % n]
            q = c + ((p.lerp(p2, phase)) - c) * table
        bm.verts.new((q.x, -crown, q.y))
        if step:
            q2 = c + (p - c) * (table + (1 - table) * 0.5)
            bm.verts.new((q2.x, -crown * 0.62, q2.y))
    bm.verts.new((c.x, pav, c.y))
    bmesh.ops.convex_hull(bm, input=bm.verts)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = add_obj(name, me, mat, smooth=False, parent=parent)
    return ob


def ico(name, mat, r=1.0, sub=2, jitter=0.0, seed=0, scale=(1, 1, 1), smooth=False, nscale=1.2, parent=None):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r)
    off = Vector((seed * 7.13, seed * 3.7, seed * 1.9))
    for v in bm.verts:
        d = mnoise.noise(v.co * nscale / r + off) * jitter * r
        d += mnoise.noise(v.co * nscale * 2.7 / r + off) * jitter * r * 0.4
        v.co += v.co.normalized() * d
        v.co.x *= scale[0]; v.co.y *= scale[1]; v.co.z *= scale[2]
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    return add_obj(name, me, mat, smooth=smooth, parent=parent)


def tube(name, pts, radii, mat, res=6, parent=None, cyclic=False, kind='POLY'):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'
    sp = cu.splines.new(kind); sp.points.add(len(pts) - 1)
    if not hasattr(radii, '__len__'):
        radii = [radii] * len(pts)
    for p, c, r in zip(sp.points, pts, radii):
        p.co = (*c, 1); p.radius = r
    sp.use_cyclic_u = cyclic
    if kind == 'NURBS':
        sp.use_endpoint_u = True; sp.order_u = 3
        cu.resolution_u = 8
    cu.bevel_depth = 1.0; cu.bevel_resolution = res; cu.use_fill_caps = True
    ob = bpy.data.objects.new(name, cu); bpy.context.collection.objects.link(ob)
    cu.materials.append(mat); ob.parent = parent or ROOT
    return ob


def blade(name, L, width_fn, thick_fn, mat, n=48, ridge=True, fuller=0.0, parent=None):
    """flat blade / feather along +Z in the XZ plane, lens or diamond cross-section.
    fuller>0 cuts a groove of that half-width down the middle (both faces)."""
    bm = bmesh.new(); rings = []
    for i in range(n + 1):
        s = i / n
        w = max(width_fn(s), 1e-4); t = max(thick_fn(s), 1e-4)
        z = L * s
        if fuller > 0:
            fw = min(fuller, w * 0.6)
            sec = [(-w, 0), (-fw, -t), (-fw * 0.55, -t * 0.35), (0, -t * 0.25), (fw * 0.55, -t * 0.35), (fw, -t), (w, 0),
                   (fw, t), (fw * 0.55, t * 0.35), (0, t * 0.25), (-fw * 0.55, t * 0.35), (-fw, t)]
        elif ridge:
            sec = [(-w, 0), (-w * 0.5, -t * 0.55), (0, -t), (w * 0.5, -t * 0.55), (w, 0), (w * 0.5, t * 0.55), (0, t), (-w * 0.5, t * 0.55)]
        else:
            sec = [(-w, 0), (-w * 0.6, -t), (0, -t * 1.15), (w * 0.6, -t), (w, 0), (w * 0.6, t), (0, t * 1.15), (-w * 0.6, t)]
        rings.append([bm.verts.new((x, y, z)) for x, y in sec])
    _skin(bm, rings)
    for ring in (rings[0][::-1], rings[-1]):
        try:
            bm.faces.new(ring)
        except Exception:
            pass
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = add_obj(name, me, mat, True, parent)
    mod_split(ob, 32)
    return ob


def rivets(outline, scale, y, r, mat, count, inset=0.0, phase=0.0, parent=None, squash=0.6):
    P = resample(outline, 720); N = _normals2d(P)
    c = sum(P, Vector((0, 0))) / len(P)
    for k in range(count):
        i = int((k + phase) * 720 / count) % 720
        q = c + (P[i] - c) * scale - N[i] * inset
        rv = ico('rivet', mat, r, 2, smooth=True, parent=parent)
        rv.scale = (1, squash, 1); rv.location = (q.x, y, q.y)


def text_mesh(body, size, extrude, bev, mat, spacing=1.0, parent=None, name='txt'):
    """extruded, bevelled lettering facing -Y, centred on the origin"""
    font = bpy.data.fonts.load(FONT_PATH, check_existing=True)
    cu = bpy.data.curves.new(name, 'FONT')
    cu.body = body; cu.font = font; cu.size = size; cu.extrude = extrude
    cu.bevel_depth = bev; cu.bevel_resolution = 2; cu.offset = -bev * 0.35
    cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.space_character = spacing
    cu.resolution_u = 6
    tmp = bpy.data.objects.new(name + '_c', cu); bpy.context.collection.objects.link(tmp)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg))
    bpy.data.objects.remove(tmp)
    # recentre on bounds and stand it up (XY -> XZ, front to -Y)
    xs = [v.co.x for v in me.vertices]; ys = [v.co.y for v in me.vertices]
    cx = (min(xs) + max(xs)) / 2; cy = (min(ys) + max(ys)) / 2
    for v in me.vertices:
        x, y, z = v.co.x - cx, v.co.y - cy, v.co.z
        v.co = (x, -z, y)
    ob = add_obj(name, me, mat, True, parent)
    mod_split(ob, 30)
    return ob, (max(xs) - min(xs), max(ys) - min(ys))


def place_radial(ob, theta, r, z, tilt=0.0):
    d = Vector((math.cos(theta), math.sin(theta), tilt)).normalized()
    ob.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    ob.location = (r * math.cos(theta), r * math.sin(theta), z)


def sparks(n, box, seed=3, rmin=0.012, rmax=0.03, color=(1.0, 0.3, 0.03), strength=14.0, center=(0, 0)):
    rnd = random.Random(seed)
    m = mat_emit(color, strength, 'spark')
    out = []
    for i in range(n):
        s = ico('spark', m, rnd.uniform(rmin, rmax), 1, smooth=True)
        s.location = (center[0] + rnd.uniform(-box[0], box[0]), center[1] + rnd.uniform(-box[1], box[1]), rnd.uniform(box[2], box[3]))
        s.visible_shadow = False
        NOFIT.add(s.name)
        out.append(s)
    return out


# ------------------------------------------------------------------ scene
def add_light(kind, loc, power, color, size=1.0, target=(0, 0, 0), parent=False, rig=False):
    ld = bpy.data.lights.new(kind, kind); ld.energy = power; ld.color = color
    if kind == 'AREA':
        ld.size = size
    else:
        ld.shadow_soft_size = size
    ob = bpy.data.objects.new('light', ld); bpy.context.collection.objects.link(ob)
    ob.location = loc
    d = Vector(target) - Vector(loc)
    ob.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    if parent:
        ob.parent = ROOT if parent is True else parent
    if rig:
        RIG.append(ob)
    return ob


def fire_light(loc, power, size=0.3, color=(1.0, 0.36, 0.06), parent=True):
    """point light standing in for fire/ember light; registered so passes and animation can scale it"""
    ob = add_light('POINT', loc, power, color, size, parent=parent)
    EM.setdefault('light', []).append((ob.data, power))
    return ob


def set_lights(k):
    for ld, base in EM.get('light', []):
        ld.energy = base * k


def setup(size, samples):
    global ROOT
    bpy.ops.wm.read_factory_settings(use_empty=True)
    EM.clear(); FIRE.clear(); RIG.clear(); NOFIT.clear()
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    c = sc.cycles
    c.device = 'CPU'; c.samples = samples; c.use_adaptive_sampling = True; c.adaptive_threshold = 0.03
    c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'
    c.max_bounces = 5; c.glossy_bounces = 3; c.transmission_bounces = 4; c.transparent_max_bounces = 80
    c.volume_bounces = 0
    c.caustics_reflective = False; c.caustics_refractive = False
    c.sample_clamp_indirect = 6.0
    sc.render.threads_mode = 'FIXED'; sc.render.threads = int(os.environ.get('SYM_THREADS', '4'))
    sc.render.resolution_x = sc.render.resolution_y = size
    sc.render.resolution_percentage = 100
    sc.render.film_transparent = True
    sc.render.image_settings.file_format = 'OPEN_EXR'
    sc.render.image_settings.color_mode = 'RGBA'
    sc.render.image_settings.color_depth = '16'
    sc.view_settings.view_transform = 'Standard'
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
    nt = w.node_tree; bg = nt.nodes['Background']
    tc = node(nt, 'ShaderNodeTexCoord'); sep = node(nt, 'ShaderNodeSeparateXYZ'); S(nt, sep.inputs[0], tc.outputs['Generated'])
    zz = add(nt, mul(nt, sep.outputs['Z'], 0.5), 0.5)
    # ember floor glow below, black horizon, cold moonlit hall above
    col = ramp(nt, zz, [(0.0, (0.6, 0.2, 0.05)), (0.36, (0.05, 0.02, 0.015)), (0.58, (0.02, 0.03, 0.05)), (1.0, (0.42, 0.52, 0.75))])
    S(nt, bg.inputs['Color'], col); bg.inputs['Strength'].default_value = 1.0
    ROOT = bpy.data.objects.new('root', None); bpy.context.collection.objects.link(ROOT)
    return sc


def rig(sc, elev, lens, center, radius, light=0.3):
    """family light rig: neutral-warm key top-left, cold fill right, ember rim from below/behind"""
    cx, cy, cz = center; R = radius
    T = center

    def P(az, el, dist):
        a = math.radians(az); e = math.radians(el)
        return (cx + dist * R * math.sin(a) * math.cos(e), cy - dist * R * math.cos(a) * math.cos(e), cz + dist * R * math.sin(e))
    k = R * R * light
    add_light('AREA', P(-42, 44, 4.2), 1050 * k, (1.0, 0.96, 0.9), 2.0 * R, T, rig=True)      # key
    add_light('AREA', P(58, 12, 4.5), 330 * k, (0.5, 0.66, 1.0), 3.0 * R, T, rig=True)        # cold fill
    add_light('AREA', P(150, 28, 4.0), 1300 * k, (1.0, 0.56, 0.24), 1.6 * R, T, rig=True)      # warm rim R
    add_light('AREA', P(-148, 38, 4.0), 1300 * k, (0.75, 0.82, 1.0), 1.6 * R, T, rig=True)    # cool rim L (moon)
    add_light('AREA', P(0, -68, 3.0), 380 * k, (1.0, 0.36, 0.08), 2.0 * R, T, rig=True)       # ember glow from below
    add_light('AREA', P(6, 78, 4.0), 260 * k, (0.85, 0.9, 1.0), 4.0 * R, T, rig=True)         # soft top
    cd = bpy.data.cameras.new('cam'); cd.lens = lens; cd.sensor_width = 36
    cam = bpy.data.objects.new('cam', cd); bpy.context.collection.objects.link(cam); sc.camera = cam
    cam.location = P(0, elev, 10)
    cam.rotation_euler = (Vector(T) - Vector(cam.location)).to_track_quat('-Z', 'Y').to_euler()
    return cam


def scene_points(sc):
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    co = []
    for ob in sc.objects:
        if ob.type in ('MESH', 'CURVE') and ob.name not in NOFIT:
            eo = ob.evaluated_get(dg)
            me = eo.to_mesh()
            mw = eo.matrix_world
            for v in list(me.vertices)[::2]:
                co.append(mw @ v.co)
            eo.to_mesh_clear()
    return co, dg


def fit(sc, cam, margin=1.12, extra=None):
    co, dg = scene_points(sc)
    if extra:
        co += [Vector(e) for e in extra]
    flat = [c for v in co for c in v]
    loc, _ = cam.camera_fit_coords(dg, flat)
    fwd = cam.matrix_world.to_quaternion() @ Vector((0, 0, -1))
    cen = sum(co, Vector()) / len(co)
    dist = (cen - loc).dot(fwd)
    cam.location = loc - fwd * dist * (margin - 1)


def _render(sc, path):
    tmp = path + '.exr'
    sc.render.filepath = tmp
    bpy.ops.render.render(write_still=True)
    img = bpy.data.images.load(tmp)
    w, h = img.size
    a = np.empty(w * h * 4, np.float32); img.pixels.foreach_get(a)
    bpy.data.images.remove(img)
    os.remove(tmp)
    return a.reshape(h, w, 4)[::-1].copy()


def render_npz(sc, path):
    """render, then store linear premultiplied RGBA float16 as .npz.
    Flames are deterministic slice stacks, so they are rendered as their own cheap layer (few samples,
    everything else held out) and added on top: same picture, a fraction of the time."""
    fires = [f['ob'] for f in FIRE if not f['ob'].hide_render and f['P'].default_value > 1e-4]
    for f in FIRE:
        f['ob'].hide_render = True
    a = _render(sc, path)
    if fires:
        others = [ob for ob in sc.objects if ob.type in ('MESH', 'CURVE') and ob not in fires]
        for ob in fires:
            ob.hide_render = False
        for ob in others:
            ob.is_holdout = True
        c = sc.cycles
        keep = (c.samples, c.use_denoising, c.use_adaptive_sampling)
        c.samples = 3; c.use_denoising = False; c.use_adaptive_sampling = False
        b = _render(sc, path)
        c.samples, c.use_denoising, c.use_adaptive_sampling = keep
        for ob in others:
            ob.is_holdout = False
        a[..., :3] += b[..., :3]
    for f in FIRE:
        f['ob'].hide_render = False
    np.savez_compressed(path, a=a.astype(np.float16))
