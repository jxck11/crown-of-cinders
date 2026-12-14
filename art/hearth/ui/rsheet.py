"""rsheet.py: render a forge.py sheet folder with Blender Cycles.
usage: <blender-venv-python> rsheet.py <sheet_dir> <out.png> [samples=32] [scale=2] [light=std|hot|cold]
Ortho camera straight down on a displaced height-field mesh; sun lights only (uniform over the sheet,
so every sprite cut from it is lit identically): key top-left, warm rim from below, cool fill right.
"""
import sys, os, json, math, time
import numpy as np
import bpy

d, out = sys.argv[1], sys.argv[2]
samples = int(sys.argv[3]) if len(sys.argv) > 3 else 32
scale = float(sys.argv[4]) if len(sys.argv) > 4 else 2
light = sys.argv[5] if len(sys.argv) > 5 else 'std'
meta = json.load(open(os.path.join(d, 'sheet.json')))
W, H = meta['W'], meta['H']
t0 = time.time()
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'
c = sc.cycles
c.device = 'CPU'; c.samples = samples; c.use_adaptive_sampling = True; c.adaptive_threshold = 0.02
c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'
c.max_bounces = 4; c.glossy_bounces = 3; c.diffuse_bounces = 2; c.transparent_max_bounces = 4
c.filter_width = float(os.environ.get('FILTER', '1.0')); c.caustics_reflective = False; c.caustics_refractive = False; c.sample_clamp_indirect = 6.0
sc.render.threads_mode = 'FIXED'; sc.render.threads = int(os.environ.get('THREADS', '3'))
sc.render.resolution_x = int(W * scale); sc.render.resolution_y = int(H * scale)
sc.render.film_transparent = True
sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'; sc.render.image_settings.color_depth = '16'
sc.view_settings.view_transform = 'Standard'
for lk in ('Medium High Contrast', 'Standard - Medium High Contrast'):
    try:
        sc.view_settings.look = lk; break
    except Exception:
        pass

# ---- mesh
Hg = np.load(os.path.join(d, 'height.npy'))
step = int(os.environ.get('GEOSTEP', '1'))
if step > 1:
    Hg = Hg[::step, ::step]
gh, gw = Hg.shape
xs = (np.arange(gw, dtype=np.float32) + 0.5) * (W / gw)
ys = -(np.arange(gh, dtype=np.float32) + 0.5) * (H / gh)
X, Y = np.meshgrid(xs, ys)
co = np.dstack([X, Y, Hg]).reshape(-1, 3)
idx = np.arange(gw * gh, dtype=np.int32).reshape(gh, gw)
quads = np.dstack([idx[1:, :-1], idx[1:, 1:], idx[:-1, 1:], idx[:-1, :-1]]).reshape(-1, 4)
me = bpy.data.meshes.new('sheet')
me.vertices.add(len(co)); me.vertices.foreach_set('co', co.ravel())
me.loops.add(quads.size); me.loops.foreach_set('vertex_index', quads.ravel())
me.polygons.add(len(quads)); me.polygons.foreach_set('loop_start', np.arange(0, quads.size, 4, dtype=np.int32))
me.polygons.foreach_set('loop_total', np.full(len(quads), 4, dtype=np.int32)) if False else None
uv = me.uv_layers.new(name='uv')
uvs = np.dstack([X / W, 1 + Y / H]).reshape(-1, 2)[quads.ravel()]
uv.data.foreach_set('uv', uvs.ravel())
me.polygons.foreach_set('use_smooth', np.ones(len(quads), dtype=bool))
me.update(); me.validate()
ob = bpy.data.objects.new('sheet', me); bpy.context.collection.objects.link(ob)

# ---- material
m = bpy.data.materials.new('m'); m.use_nodes = True
nt = m.node_tree; b = nt.nodes['Principled BSDF']
def img(name, cs):
    im = bpy.data.images.load(os.path.join(d, name)); im.colorspace_settings.name = cs
    n = nt.nodes.new('ShaderNodeTexImage'); n.image = im; n.extension = 'EXTEND'; n.interpolation = 'Cubic'
    return n
tb = img('base.png', 'sRGB'); tb.image.alpha_mode = 'CHANNEL_PACKED'
tm = img('mr.png', 'Non-Color'); tn = img('nrm.png', 'Non-Color')
nt.links.new(tb.outputs['Color'], b.inputs['Base Color'])
sep = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(tm.outputs['Color'], sep.inputs[0])
nt.links.new(sep.outputs[0], b.inputs['Metallic']); nt.links.new(sep.outputs[1], b.inputs['Roughness'])
nm = nt.nodes.new('ShaderNodeNormalMap'); nm.space = 'OBJECT'; nt.links.new(tn.outputs['Color'], nm.inputs['Color'])
nm.inputs['Strength'].default_value = 1.0
nt.links.new(nm.outputs[0], b.inputs['Normal'])
if meta.get('has_emit'):
    te = img('emit.png', 'sRGB')
    nt.links.new(te.outputs['Color'], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = meta['emit']
nt.links.new(tb.outputs['Alpha'], b.inputs['Alpha'])
me.materials.append(m)

# ---- lights
def sun(az, el, strength, color, angle=8):
    """az: screen direction the light comes FROM (0=top, 90=right, 180=bottom, -90=left); el: elevation above the sheet"""
    ld = bpy.data.lights.new('sun', 'SUN'); ld.energy = strength; ld.color = color; ld.angle = math.radians(angle)
    o = bpy.data.objects.new('sun', ld); bpy.context.collection.objects.link(o)
    a, e = math.radians(az), math.radians(el)
    from mathutils import Vector
    v = Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)))   # toward light
    o.rotation_euler = (-v).to_track_quat('-Z', 'Y').to_euler()
    return o
K = float(os.environ.get('KEY', '1'))
if light == 'std':
    sun(-42, 46, 3.2 * K, (1.0, 0.93, 0.82), 14)
    sun(178, 20, 1.6 * K, (1.0, 0.42, 0.12), 20)
    sun(80, 30, 0.55 * K, (0.5, 0.65, 1.0), 30)
elif light == 'hot':
    sun(-42, 46, 3.0 * K, (1.0, 0.9, 0.76), 14)
    sun(178, 18, 3.2 * K, (1.0, 0.36, 0.08), 20)
    sun(80, 30, 0.4 * K, (0.6, 0.65, 1.0), 30)
elif light == 'cold':
    sun(-42, 46, 3.0 * K, (0.86, 0.92, 1.0), 14)
    sun(178, 20, 0.8 * K, (1.0, 0.45, 0.15), 20)
    sun(80, 30, 0.8 * K, (0.5, 0.65, 1.0), 30)

# ---- world: painted soft-boxes for the metal to reflect
eh, ew = 256, 512
v, u = np.mgrid[0:eh, 0:ew].astype(np.float32)
lon = (u + 0.5) / ew * 2 * math.pi - math.pi; lat = (v + 0.5) / eh * math.pi - math.pi / 2     # row 0 = bottom (lat -90)
dx = -np.cos(lat) * np.cos(lon); dy = np.cos(lat) * np.sin(lon); dz = np.sin(lat)
D = np.dstack([dx, dy, dz])
def lobe(az, el, width, col, power=1.0):
    a, e = math.radians(az), math.radians(el)
    L = np.array([math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)], np.float32)
    cosang = np.clip((D * L).sum(-1), -1, 1)
    ang = np.degrees(np.arccos(cosang))
    return (np.exp(-(ang / width) ** 2 * 1.2) * power)[..., None] * np.array(col, np.float32)
E_ = np.zeros((eh, ew, 3), np.float32)
E_ += np.array((0.018, 0.02, 0.028), np.float32)                                 # ambient
E_ += lobe(-45, 50, 30, (1.0, 0.95, 0.86), 3.4)                                  # key soft-box
E_ += lobe(0, 22, 28, (0.75, 0.82, 1.0), 1.0)                                    # top strip, cool
E_ += lobe(40, 30, 22, (0.6, 0.7, 1.0), 0.7)
E_ += lobe(180, 12, 34, (1.0, 0.36, 0.08), 2.4 if light != 'cold' else 1.0)      # ember glow from below
E_ += lobe(-120, 20, 20, (1.0, 0.5, 0.2), 0.8)
E_ += lobe(100, 15, 20, (0.4, 0.5, 0.8), 0.6)
E_ += lobe(0, 90, 26, (0.20, 0.21, 0.24), 1.0)                                   # zenith (what flat faces see)
# horizon bands so domed gold shows the classic dark/bright sweep
band = np.exp(-((np.degrees(lat) - 34) / 5.0) ** 2)[..., None] * np.array((0.9, 0.85, 0.8), np.float32) * 0.5
E_ += band * (np.clip(D[..., 1:2], 0, 1))
if light == 'hot':
    E_ *= np.array((1.1, 0.9, 0.75), np.float32)
ei = bpy.data.images.new('env', ew, eh, alpha=False, float_buffer=True)
ei.pixels.foreach_set(np.dstack([E_, np.ones((eh, ew), np.float32)]).ravel())
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
wn = w.node_tree; bg = wn.nodes['Background']
et = wn.nodes.new('ShaderNodeTexEnvironment'); et.image = ei
wn.links.new(et.outputs[0], bg.inputs['Color']); bg.inputs['Strength'].default_value = float(os.environ.get('ENV', '1'))

# ---- camera
cd = bpy.data.cameras.new('cam'); cd.type = 'ORTHO'; cd.ortho_scale = max(W, H); cd.clip_start = 1; cd.clip_end = 5000
cam = bpy.data.objects.new('cam', cd); bpy.context.collection.objects.link(cam); sc.camera = cam
cam.location = (W / 2, -H / 2, 2000)
sc.render.filepath = out
t1 = time.time()
bpy.ops.render.render(write_still=True)
print('RSHEET %s build %.1fs render %.1fs  %dx%d spp %d' % (d, t1 - t0, time.time() - t1, sc.render.resolution_x, sc.render.resolution_y, samples))
