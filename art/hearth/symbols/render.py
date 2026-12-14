"""Render one Hearth symbol with Blender Cycles (CPU + OIDN).

usage: python render.py <ID> <size> <samples> <outdir> [--glow] [--anim N] [--frames 0,5,10] [--still 0|1]
  ID in H1..H4, L1..L5, W, S, P
writes <outdir>/<ID>.npz (linear premultiplied RGBA), <ID>_glow.npz (emission-only pass, same camera)
and <ID>_win_NN.npz for animation frames.
"""
import sys, os, time, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
import lib
import syms


def main():
    a = sys.argv[1:]
    name, size, samples, outdir = a[0], int(a[1]), int(a[2]), a[3]
    opt = a[4:]
    glow = '--glow' in opt
    nanim = int(opt[opt.index('--anim') + 1]) if '--anim' in opt else 0
    only = [int(x) for x in opt[opt.index('--frames') + 1].split(',')] if '--frames' in opt else None
    still = not ('--still' in opt and opt[opt.index('--still') + 1] == '0')
    os.makedirs(outdir, exist_ok=True)
    sc = lib.setup(size, samples)
    t0 = time.time()
    info = syms.BUILD[name]()
    co, _ = lib.scene_points(sc)
    mn = Vector([min(c[i] for c in co) for i in range(3)]); mx = Vector([max(c[i] for c in co) for i in range(3)])
    cen = (mn + mx) / 2; rad = (mx - mn).length / 2
    cam = lib.rig(sc, info.get('elev', 10), info.get('lens', 85), tuple(cen), rad / 1.3, info.get('light', 0.3))
    lib.fit(sc, cam, info.get('margin', 1.12), info.get('extra'))
    if 'shift' in info:
        cam.data.shift_x, cam.data.shift_y = info['shift']
    anim = info.get('anim')
    if anim:
        anim(0.0)
    print('BUILD %s %.1fs' % (name, time.time() - t0)); sys.stdout.flush()
    if still:
        t1 = time.time()
        lib.render_npz(sc, os.path.join(outdir, name + '.npz'))
        print('RENDER %s %.1fs' % (name, time.time() - t1)); sys.stdout.flush()
    if glow:
        for ob in lib.RIG:
            ob.hide_render = True
        bg = sc.world.node_tree.nodes['Background']; old = bg.inputs['Strength'].default_value
        bg.inputs['Strength'].default_value = 0.0
        lib.render_npz(sc, os.path.join(outdir, name + '_glow.npz'))
        bg.inputs['Strength'].default_value = old
        for ob in lib.RIG:
            ob.hide_render = False
    if nanim and anim:
        t1 = time.time()
        for f in range(nanim):
            if only is not None and f not in only:
                continue
            anim(f / nanim)
            lib.render_npz(sc, os.path.join(outdir, '%s_win_%02d.npz' % (name, f)))
        print('ANIM %s %.1fs' % (name, time.time() - t1))


main()
