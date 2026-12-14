"""Shared Blender helpers for the hearth scene art (bpy module, Cycles CPU + OIDN)."""
import math, random, os
import bpy, bmesh
from mathutils import Vector, Matrix, Euler

PI = math.pi


# ------------------------------------------------------------------ scene / render
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    if sc.world is None:
        sc.world = bpy.data.worlds.new('w')
    return sc


def setup_cycles(sc, w, h, samples, transparent=False, look='AgX', threads=4, vol_bounces=0, bounces=4):
    sc.render.engine = 'CYCLES'
    c = sc.cycles
    c.device = 'CPU'
    c.samples = samples
    c.use_adaptive_sampling = True
    c.adaptive_threshold = 0.03
    c.use_denoising = True
    c.denoiser = 'OPENIMAGEDENOISE'
    try:
        c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
    except Exception:
        pass
    c.max_bounces = bounces
    c.diffuse_bounces = min(3, bounces)
    c.glossy_bounces = min(3, bounces)
    c.transmission_bounces = 2
    c.volume_bounces = vol_bounces
    c.caustics_reflective = False
    c.caustics_refractive = False
    c.sample_clamp_indirect = 4.0
    c.sample_clamp_direct = 0.0
    sc.render.threads_mode = 'FIXED'
    sc.render.threads = threads
    sc.render.resolution_x = w
    sc.render.resolution_y = h
    sc.render.resolution_percentage = 100
    sc.render.film_transparent = transparent
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGBA' if transparent else 'RGB'
    sc.render.image_settings.color_depth = '16'
    if look == 'AgX':
        sc.view_settings.view_transform = 'AgX'
        try:
            sc.view_settings.look = 'AgX - Medium High Contrast'
        except Exception:
            pass
    else:
        sc.view_settings.view_transform = 'Standard'
        try:
            sc.view_settings.look = 'None'
        except Exception:
            pass


def render(sc, out):
    sc.render.filepath = out
    bpy.ops.render.render(write_still=True)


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


def mix(nt, fac, a, b, blend='MIX'):
    n = node(nt, 'ShaderNodeMix', data_type='RGBA', blend_type=blend)
    S(nt, n.inputs[0], fac); S(nt, n.inputs[6], a); S(nt, n.inputs[7], b)
    return n.outputs[2]


def math_(nt, op, a, b=None, clamp=False):
    n = node(nt, 'ShaderNodeMath', operation=op, use_clamp=clamp)
    S(nt, n.inputs[0], a)
    if b is not None:
        S(nt, n.inputs[1], b)
    return n.outputs[0]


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


def noise(nt, coord, scale, detail=6, rough=0.55, out='Fac', dist=0.0):
    n = node(nt, 'ShaderNodeTexNoise')
    S(nt, n.inputs['Vector'], coord)
    n.inputs['Scale'].default_value = scale
    n.inputs['Detail'].default_value = detail
    n.inputs['Roughness'].default_value = rough
    n.inputs['Distortion'].default_value = dist
    return n.outputs[out] if out in n.outputs else n.outputs[0]


def voronoi(nt, coord, scale, feature='F1', out='Distance', rand=1.0):
    v = node(nt, 'ShaderNodeTexVoronoi', feature=feature)
    S(nt, v.inputs['Vector'], coord)
    v.inputs['Scale'].default_value = scale
    v.inputs['Randomness'].default_value = rand
    return v.outputs[out]


def vec_scale(nt, v, s):
    n = node(nt, 'ShaderNodeVectorMath', operation='MULTIPLY')
    S(nt, n.inputs[0], v); n.inputs[1].default_value = s
    return n.outputs[0]


def vec_add(nt, a, b):
    n = node(nt, 'ShaderNodeVectorMath', operation='ADD')
    S(nt, n.inputs[0], a); S(nt, n.inputs[1], b)
    return n.outputs[0]


def warped(nt, coord, scale, amt):
    c = noise(nt, coord, scale, 3, out='Color')
    sub = node(nt, 'ShaderNodeVectorMath', operation='SUBTRACT')
    S(nt, sub.inputs[0], c); sub.inputs[1].default_value = (0.5, 0.5, 0.5)
    sc = node(nt, 'ShaderNodeVectorMath', operation='SCALE')
    S(nt, sc.inputs[0], sub.outputs[0]); sc.inputs['Scale'].default_value = amt
    return vec_add(nt, coord, sc.outputs[0])


def new_mat(name, coords='Object'):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes.get('Principled BSDF')
    if b is None:
        b = node(nt, 'ShaderNodeBsdfPrincipled')
        out = nt.nodes.get('Material Output') or node(nt, 'ShaderNodeOutputMaterial')
        nt.links.new(b.outputs[0], out.inputs[0])
    tc = node(nt, 'ShaderNodeTexCoord')
    return m, nt, b, tc.outputs[coords]


def bump(nt, bsdf, height, strength=0.5, dist=0.05):
    bp = node(nt, 'ShaderNodeBump')
    bp.inputs['Strength'].default_value = strength
    bp.inputs['Distance'].default_value = dist
    S(nt, bp.inputs['Height'], height)
    S(nt, bsdf.inputs['Normal'], bp.outputs[0])
    return bp


def emission_mat(name, color, strength):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    e = node(nt, 'ShaderNodeEmission')
    e.inputs[0].default_value = (*color, 1)
    e.inputs[1].default_value = strength
    o = node(nt, 'ShaderNodeOutputMaterial')
    nt.links.new(e.outputs[0], o.inputs[0])
    return m


# ------------------------------------------------------------------ mesh helpers
class Builder:
    """Accumulates many primitives into a single mesh (fast) with a per-piece random colour attribute."""

    def __init__(self, name):
        self.name = name
        self.bm = bmesh.new()
        self.col = self.bm.loops.layers.color.new('rnd')

    def _tag(self, faces, v=None):
        v = random.random() if v is None else v
        for f in faces:
            for l in f.loops:
                l[self.col] = (v, v, v, 1)

    def box(self, c, size, rot=(0, 0, 0), rnd=None, jitter=0.0):
        m = Matrix.Translation(c) @ Euler(rot).to_matrix().to_4x4() @ Matrix.Diagonal((size[0], size[1], size[2], 1))
        r = bmesh.ops.create_cube(self.bm, size=1.0, matrix=m)
        if jitter:
            for v in r['verts']:
                v.co += Vector((random.uniform(-jitter, jitter), random.uniform(-jitter, jitter), random.uniform(-jitter, jitter)))
        faces = set()
        for v in r['verts']:
            faces.update(v.link_faces)
        self._tag(faces, rnd)
        return r['verts']

    def cyl(self, c, r1, r2, depth, rot=(0, 0, 0), seg=16, rnd=None):
        m = Matrix.Translation(c) @ Euler(rot).to_matrix().to_4x4()
        r = bmesh.ops.create_cone(self.bm, cap_ends=True, segments=seg, radius1=r1, radius2=r2, depth=depth, matrix=m)
        faces = set()
        for v in r['verts']:
            faces.update(v.link_faces)
        self._tag(faces, rnd)
        return r['verts']

    def ico(self, c, r, sub=2, jitter=0.0, scale=(1, 1, 1), rot=(0, 0, 0), rnd=None):
        m = Matrix.Translation(c) @ Euler(rot).to_matrix().to_4x4() @ Matrix.Diagonal((*scale, 1))
        res = bmesh.ops.create_icosphere(self.bm, subdivisions=sub, radius=r, matrix=m)
        if jitter:
            for v in res['verts']:
                v.co += Vector((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(-1, 1))) * jitter * r
        faces = set()
        for v in res['verts']:
            faces.update(v.link_faces)
        self._tag(faces, rnd)
        return res['verts']

    def prism(self, outline, x0, x1, rnd=None):
        """outline: list of (y, z) points, extruded along x from x0 to x1."""
        v0 = [self.bm.verts.new((x0, y, z)) for y, z in outline]
        v1 = [self.bm.verts.new((x1, y, z)) for y, z in outline]
        faces = [self.bm.faces.new(v0), self.bm.faces.new(list(reversed(v1)))]
        n = len(outline)
        for i in range(n):
            j = (i + 1) % n
            faces.append(self.bm.faces.new((v0[j], v0[i], v1[i], v1[j])))
        self._tag(faces, rnd)

    def finish(self, mat, bevel=0.0, smooth=False, collection=None, seg=2):
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces)
        me = bpy.data.meshes.new(self.name)
        self.bm.to_mesh(me)
        self.bm.free()
        ob = bpy.data.objects.new(self.name, me)
        (collection or bpy.context.scene.collection).objects.link(ob)
        ob.data.materials.append(mat)
        if bevel:
            md = ob.modifiers.new('bev', 'BEVEL')
            md.width = bevel
            md.segments = seg
            md.limit_method = 'ANGLE'
            md.angle_limit = math.radians(40)
        if smooth:
            for p in me.polygons:
                p.use_smooth = True
        return ob


def pointed_arc(a, b, zs, rfac=0.78, n=9):
    """Pointed arch from a to b (1D coordinate), spring height zs. Returns list of (u, z, tangent angle)."""
    s = b - a
    r = rfac * s
    off = r - s / 2
    h = math.sqrt(r * r - off * off)
    amax = math.atan2(h, off)          # angle at apex measured at the arc centre
    pts = []
    for i in range(n + 1):             # left half: centre at (a + r)
        t = amax * i / n
        pts.append((a + r - r * math.cos(t), zs + r * math.sin(t), PI / 2 - t))
    right = [(b - r + r * math.cos(t0), zs + r * math.sin(t0), -(PI / 2 - t0)) for t0 in [amax * i / n for i in range(n + 1)]]
    return pts, list(reversed(right)), zs + h
