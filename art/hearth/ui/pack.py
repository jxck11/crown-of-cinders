"""pack.py: cut the rendered sheets, derive the frames the game expects, pack the atlases and write every delivered file.
usage: pack.py <work_out_dir> <static_assets_dir>
  <work_out_dir>/<sheet>/ (forge bake) + <work_out_dir>/<sheet>.png (rsheet render) for every sheet in SHEETS
Writes  sprites/ui.json|webp  sprites/type.json|webp  sprites/hud.json|webp  (Pixi JSON hash, frames named <name>.png)
        sprites/type_med.xml type_mult.xml (BMFont for the hud page)  sprites/logo.webp logo_wide.webp logo_glow.webp logo_wide_glow.webp
        ui/*.webp (every interface piece as a single image for the HTML layer)  ui/ui_meta.json  ../favicon.png
"""
import sys, os, json, glob, shutil
import numpy as np, cv2
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import post

SHEETS = ['sheet_a', 'sheet_b', 'sheet_c', 'sheet_type', 'sheet_mult', 'sheet_kit', 'sheet_cards', 'sheet_icon', 'w_small',
          'w_type_tier_smoulder', 'w_type_tier_blaze', 'w_type_tier_inferno', 'w_type_tier_rebirth', 'w_type_tier_max',
          'w_type_free_spins', 'w_type_total_win', 'w_type_feature_rebirth', 'w_type_feature_inferno', 'w_type_feature_phoenix',
          'w_type_word_bonus', 'w_type_word_retrigger']
SIZE, PAD = 2048, 2
NUMNAMES = {'x': 'x', '+': 'plus', ',': 'comma', '.': 'dot', '$': 'dollar', '€': 'euro', '£': 'pound', '¥': 'yen', '₹': 'rupee', '₩': 'won',
            '₽': 'ruble', '₺': 'lira', '₱': 'peso', 'K': 'K', 'M': 'M', 'B': 'B'}
FIXED = set('0123456789x+,.')


def rd(p):
    return np.asarray(Image.open(p).convert('RGBA'), np.float32) / 255


def wr(p, a):
    Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8), 'RGBA').save(p)


def resize(a, w, h):
    """premultiplied-alpha resample"""
    pm = a.copy(); pm[..., :3] *= pm[..., 3:]
    it = cv2.INTER_AREA if w < a.shape[1] else cv2.INTER_CUBIC
    o = np.clip(cv2.resize(pm, (w, h), interpolation=it), 0, 1)
    o[..., :3] = np.where(o[..., 3:] > 1e-4, o[..., :3] / np.maximum(o[..., 3:], 1e-4), 0)
    return o


def fit(a, W, H, margin=0):
    """scale to fit W x H, centred on a transparent canvas"""
    al = a[..., 3]; ys, xs = np.where(al > 0.01)
    a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    k = min((W - 2 * margin) / a.shape[1], (H - 2 * margin) / a.shape[0])
    w, h = int(round(a.shape[1] * k)), int(round(a.shape[0] * k))
    r = resize(a, w, h); out = np.zeros((H, W, 4), np.float32)
    x, y = (W - w) // 2, (H - h) // 2; out[y:y + h, x:x + w] = r
    return out


def glow_pass(a, radius=(6, 18, 44), gain=1.5):
    """additive glow sprite for a lockup: the hot (emissive) parts blurred wide, on black-to-transparent"""
    rgb = a[..., :3] * a[..., 3:]
    hot = np.clip((rgb[..., 0] - 0.55) / 0.4, 0, 1) * np.clip((rgb[..., 0] - rgb[..., 2] - 0.25) / 0.4, 0, 1)
    src = rgb * hot[..., None]; acc = np.zeros_like(rgb)
    for r in radius:
        acc += cv2.GaussianBlur(src, (0, 0), r) / len(radius)
    sil = cv2.GaussianBlur(a[..., 3], (0, 0), radius[-1]) * 0.22
    acc = np.clip(acc * gain * np.array([1.0, 0.5, 0.16], np.float32) + sil[..., None] * np.array([1.0, 0.32, 0.06], np.float32), 0, 1)
    al = acc.max(-1)
    return np.dstack([np.where(al[..., None] > 1e-4, acc / np.maximum(al[..., None], 1e-4), 0), al])


class MaxRects:
    def __init__(s, w, h):
        s.free = [(0, 0, w, h)]

    def put(s, w, h):
        best = None
        for (fx, fy, fw, fh) in s.free:
            if w <= fw and h <= fh:
                score = (fy + h, fx)                    # bottom-left
                if best is None or score < best[0]:
                    best = (score, fx, fy)
        if best is None:
            return None
        _, x, y = best
        new = []
        for (fx, fy, fw, fh) in s.free:
            if x >= fx + fw or x + w <= fx or y >= fy + fh or y + h <= fy:
                new.append((fx, fy, fw, fh)); continue
            if x > fx: new.append((fx, fy, x - fx, fh))
            if x + w < fx + fw: new.append((x + w, fy, fx + fw - x - w, fh))
            if y > fy: new.append((fx, fy, fw, y - fy))
            if y + h < fy + fh: new.append((fx, y + h, fw, fy + fh - y - h))
        s.free = [r for i, r in enumerate(new) if not any(j != i and o[0] <= r[0] and o[1] <= r[1] and o[0] + o[2] >= r[0] + r[2] and o[1] + o[3] >= r[1] + r[3] and (o != r or j < i) for j, o in enumerate(new))]
        return x, y


def pack_page(page, names, fdir, out, meta):
    ims = {n: Image.open(os.path.join(fdir, n + '.png')).convert('RGBA') for n in names}
    order = sorted(names, key=lambda n: (-ims[n].size[1], -ims[n].size[0], n))
    mr = MaxRects(SIZE + PAD, SIZE + PAD); pos = {}
    for n in order:
        w, h = ims[n].size
        p = mr.put(w + PAD, h + PAD)
        assert p, '%s: page overflow at %s' % (page, n)
        pos[n] = p
    used = max(pos[n][1] + ims[n].size[1] for n in names)
    H = min(SIZE, (used + 3) // 4 * 4)
    sheet = Image.new('RGBA', (SIZE, H), (0, 0, 0, 0)); frames = {}; where = {}
    for n in sorted(names):
        x, y = pos[n]; w, h = ims[n].size; sheet.paste(ims[n], (x, y))
        fr = {"frame": {"x": x, "y": y, "w": w, "h": h}, "rotated": False, "trimmed": False,
              "spriteSourceSize": {"x": 0, "y": 0, "w": w, "h": h}, "sourceSize": {"w": w, "h": h}, "anchor": {"x": 0.5, "y": 0.5}}
        sl = meta.get(n, {}).get('slice')
        if sl:
            fr["borders"] = {"left": sl[0], "top": sl[1], "right": sl[2], "bottom": sl[3]}
        frames[n + '.png'] = fr; where[n] = (x, y, w, h)
    sheet.save(os.path.join(out, page + '.webp'), quality=93, method=4, exact=True)
    json.dump({"frames": frames, "meta": {"app": "hearth-ui pack.py", "version": "1.0", "image": page + ".webp", "format": "RGBA8888", "size": {"w": SIZE, "h": H}, "scale": "1"}},
              open(os.path.join(out, page + '.json'), 'w'))
    print('%-5s %3d frames, %dx%d, %d%% full' % (page, len(names), SIZE, H, 100 * sum(i.size[0] * i.size[1] for i in ims.values()) // (SIZE * H)))
    return where, H


def main(work, static):
    fdir = os.path.join(work, '..', 'frames'); shutil.rmtree(fdir, ignore_errors=True); os.makedirs(fdir)
    missing = []
    for s in SHEETS:
        d, r = os.path.join(work, s), os.path.join(work, s + '.png')
        if os.path.exists(r) and os.path.exists(os.path.join(d, 'sheet.json')):
            post.run(d, r, fdir)
        else:
            missing.append(s)
    meta = json.load(open(os.path.join(fdir, '_meta.json')))
    fonts = meta.pop('_fonts', {})
    P = lambda n: os.path.join(fdir, n + '.png')
    have = lambda: sorted(os.path.basename(p)[:-4] for p in glob.glob(os.path.join(fdir, '*.png')))

    # ---- derived frames ----------------------------------------------------------------------------
    # win-tier / feature words: authored 1200 x 300, delivered 1000 x 250
    for n in have():
        if n.startswith('type_tier_') or n.startswith('type_feature_') or n in ('type_free_spins', 'type_total_win'):
            a = resize(rd(P(n)), 1000, 250)
            yy, xx = np.mgrid[0:250, 0:1000].astype(np.float32)       # rays that reach the frame edge fade out instead of being cut
            win = np.clip(np.minimum(np.minimum(xx, 999 - xx) / 40.0, np.minimum(yy, 249 - yy) / 22.0), 0, 1)
            a[..., 3] *= win * win * (3 - 2 * win); wr(P(n), a)
    # large plaque: authored 896 x 560, delivered 1024 x 640
    if os.path.exists(P('ui_panel_wide')):
        wr(P('ui_panel_wide'), resize(rd(P('ui_panel_wide')), 1024, 640))
    # the seat is a disc: clear what the neighbouring bar tile left in its cell
    if os.path.exists(P('ui_spin_seat')):
        a = rd(P('ui_spin_seat')); h, w = a.shape[:2]; yy, xx = np.mgrid[0:h, 0:w]
        a[..., 3] *= np.clip((w * 0.497 - np.hypot(xx - w / 2 + 0.5, yy - h / 2 + 0.5)) / 3.0, 0, 1); wr(P('ui_spin_seat'), a)
    # big molten-gold numerals: 128 px cells; digits and x + , . centred in fixed 96 px cells
    big = fonts.pop('big', None)
    if big:
        for ch, c in big['chars'].items():
            a = rd(P(c['frame'])); os.remove(P(c['frame']))
            k = 128.0 / a.shape[0]
            a = resize(a, max(1, int(round(a.shape[1] * k))), 128)
            nm = 'type_num_' + NUMNAMES.get(ch, ch)
            if ch in FIXED:
                cell = np.zeros((128, 96, 4), np.float32)
                if a.shape[1] > 96:
                    x0 = (a.shape[1] - 96) // 2; a = a[:, x0:x0 + 96]
                x = (96 - a.shape[1]) // 2; cell[:, x:x + a.shape[1]] = a; a = cell
            wr(P(nm), a)
            meta[nm] = dict(w=a.shape[1], h=128, use='big-win numeral', fixed=ch in FIXED)
            meta.pop(c['frame'], None)
    blank = np.zeros((2, 2, 4), np.float32); wr(P('type_blank'), blank)

    names = [n for n in have()]
    ui_single = [n for n in names if not n.startswith('type_')]
    for n in ui_single:                         # modal kit / cards / app icon are cut without a prefix: singles only
        pass
    pages = {
        'ui': [n for n in names if n.startswith('ui_') and not n.startswith('ui_icon_')],
        'type': [n for n in names if n.startswith('type_') and not n.startswith('type_med_') and not n.startswith('type_mult_') and n != 'type_blank'],
        'hud': [n for n in names if n.startswith('ui_icon_') or n.startswith('type_med_') or n.startswith('type_mult_') or n == 'type_blank'],
    }
    sp = os.path.join(static, 'sprites'); os.makedirs(sp, exist_ok=True)
    where = {}
    for page, ns in pages.items():
        if ns:
            w, H = pack_page(page, ns, fdir, sp, meta); where.update({n: (page, H) + v for n, v in w.items()})
    # ---- bitmap fonts (BMFont xml) for the hud page
    for fname, info in fonts.items():
        rows = []
        for ch, c in info['chars'].items():
            if c['frame'] not in where:
                continue
            page, H, x, y, w, h = where[c['frame']]
            rows.append('    <char id="%d" x="%d" y="%d" width="%d" height="%d" xoffset="%d" yoffset="%d" xadvance="%d" page="0" chnl="15"/>' % (ord(ch), x, y, w, h, c['xoffset'], c['yoffset'], round(c['xadvance'])))
        if not rows:
            continue
        _, H, x, y, w, h = where['type_blank']
        rows.append('    <char id="32" x="%d" y="%d" width="1" height="1" xoffset="0" yoffset="0" xadvance="%d" page="0" chnl="15"/>' % (x, y, round(info['space'])))
        xml = ['<?xml version="1.0"?>', '<font>',
               '  <info face="Hearth%s" size="%d" bold="0" italic="0" charset="" unicode="1" stretchH="100" smooth="1" aa="1" padding="0,0,0,0" spacing="0,0"/>' % (fname.capitalize(), info['size']),
               '  <common lineHeight="%d" base="%d" scaleW="%d" scaleH="%d" pages="1" packed="0"/>' % (info['lineHeight'], info['base'], SIZE, H),
               '  <pages>', '    <page id="0" file="hud.webp"/>', '  </pages>', '  <chars count="%d">' % len(rows)] + rows + ['  </chars>', '</font>']
        open(os.path.join(sp, 'type_%s.xml' % fname), 'w').write('\n'.join(xml) + '\n')
        meta['_font_' + fname] = dict(size=info['size'], lineHeight=info['lineHeight'], base=info['base'], pad=info['pad'], chars=''.join(info['chars']))
    # ---- singles for the HTML layer
    ui = os.path.join(static, 'ui'); os.makedirs(ui, exist_ok=True)
    for n in ui_single:
        im = Image.open(P(n)).convert('RGBA')
        if n.startswith('buy_'):
            dst = n
        elif n == 'app_icon':
            im.resize((256, 256), Image.LANCZOS).save(os.path.join(static, '..', 'favicon.png'))
            im.resize((512, 512), Image.LANCZOS).save(os.path.join(ui, 'app_icon.webp'), quality=92, method=4)
            continue
        elif n.startswith('ui_'):
            dst = n[3:]
        else:
            dst = 'modal_' + n
        im.save(os.path.join(ui, dst + '.webp'), quality=92, method=4, exact=True)
    for n in names:
        if n.startswith('type_label_') or n.startswith('type_word_'):
            Image.open(P(n)).save(os.path.join(ui, n[5:] + '.webp'), quality=92, method=4, exact=True)
    # ---- logos
    for kind, (W, H) in (('stacked', (1024, 640)), ('wide', (1600, 400))):
        r = os.path.join(work, 'logo_%s.png' % kind)
        if not os.path.exists(r):
            missing.append('logo_' + kind); continue
        a = post.load(r); a = post.glow(a, 0.9, a.shape[1] / 1600.0)
        a = fit(a, W, H, 6)
        base = 'logo' if kind == 'stacked' else 'logo_wide'
        Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8), 'RGBA').save(os.path.join(sp, base + '.webp'), quality=93, method=4, exact=True)
        g = glow_pass(a)
        Image.fromarray((np.clip(g, 0, 1) * 255 + 0.5).astype(np.uint8), 'RGBA').save(os.path.join(sp, base + '_glow.webp'), quality=88, method=4, exact=True)
    shutil.copy(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'static', 'hearth-ui.css'), os.path.join(ui, 'hearth-ui.css'))
    json.dump(meta, open(os.path.join(ui, 'ui_meta.json'), 'w'), ensure_ascii=False, indent=0)
    json.dump(dict(meta=meta, where=where), open(os.path.join(fdir, '_packed.json'), 'w'), ensure_ascii=False)
    print('missing renders:', missing)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
