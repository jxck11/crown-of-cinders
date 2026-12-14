"""pack.py: pack frames into <=2048x2048 WebP atlas pages (Pixi / TexturePacker JSON hash) and write the BitmapFont XML.
usage: pack.py <frames_dir> <out_sprites_dir>"""
import sys, os, json, glob
from PIL import Image

PAGES = [('ui', lambda n: n.startswith('ui_')),
         ('type', lambda n: n.startswith('type_big_') or n.startswith('type_med_') or n.startswith('type_mult_') or n == 'type_blank'),
         ('type_words', lambda n: n.startswith('type_'))]
SIZE, PAD = 2048, 2


def pack(items):
    """shelf packer: items [(name, w, h)] -> {name: (x, y)}, used height"""
    items = sorted(items, key=lambda t: (-t[2], -t[1], t[0]))
    pos = {}; x = y = 0; sh = 0
    for n, w, h in items:
        if x + w > SIZE:
            x = 0; y += sh + PAD; sh = 0
        pos[n] = (x, y); x += w + PAD; sh = max(sh, h)
    return pos, y + sh


def main(fdir, out):
    os.makedirs(out, exist_ok=True)
    meta = json.load(open(os.path.join(fdir, '_meta.json')))
    names = sorted(os.path.basename(p)[:-4] for p in glob.glob(os.path.join(fdir, '*.png')))
    done = set(); where = {}
    for page, pred in PAGES:
        mine = [n for n in names if n not in done and pred(n)]
        done.update(mine)
        ims = {n: Image.open(os.path.join(fdir, n + '.png')).convert('RGBA') for n in mine}
        pos, used = pack([(n, im.size[0], im.size[1]) for n, im in ims.items()])
        assert used <= SIZE, '%s overflows: %d' % (page, used)
        H = min(SIZE, (used + 3) // 4 * 4)
        sheet = Image.new('RGBA', (SIZE, H), (0, 0, 0, 0))
        frames = {}
        for n, im in ims.items():
            x, y = pos[n]; sheet.paste(im, (x, y)); w, h = im.size
            fr = {"frame": {"x": x, "y": y, "w": w, "h": h}, "rotated": False, "trimmed": False,
                  "spriteSourceSize": {"x": 0, "y": 0, "w": w, "h": h}, "sourceSize": {"w": w, "h": h}}
            sl = meta.get(n, {}).get('slice')
            if sl:
                fr["borders"] = {"left": sl[0], "top": sl[1], "right": sl[2], "bottom": sl[3]}
            frames[n] = fr; where[n] = (page, x, y, w, h)
        sheet.save(os.path.join(out, page + '.webp'), quality=92, method=6, exact=True)
        json.dump({"frames": frames, "meta": {"app": "hearth-ui pack.py", "image": page + ".webp", "format": "RGBA8888", "size": {"w": SIZE, "h": H}, "scale": "1"}},
                  open(os.path.join(out, page + '.json'), 'w'))
        print(page, len(mine), 'frames, height', H, '(%d%% full)' % (100 * sum(im.size[0] * im.size[1] for im in ims.values()) // (SIZE * H)))
    # bitmap fonts
    fonts = meta.get('_fonts', {})
    for fname, info in fonts.items():
        face = 'Hearth' + fname.capitalize()
        rows = []
        for ch, c in info['chars'].items():
            page, x, y, w, h = where[c['frame']]
            rows.append('    <char id="%d" x="%d" y="%d" width="%d" height="%d" xoffset="%d" yoffset="%d" xadvance="%d" page="0" chnl="15"/>' % (ord(ch), x, y, w, h, c['xoffset'], c['yoffset'], round(c['xadvance'])))
        if 'type_blank' in where:
            _, x, y, w, h = where['type_blank']
            rows.append('    <char id="32" x="%d" y="%d" width="1" height="1" xoffset="0" yoffset="0" xadvance="%d" page="0" chnl="15"/>' % (x, y, round(info['space'])))
        xml = ['<?xml version="1.0"?>', '<font>',
               '  <info face="%s" size="%d" bold="0" italic="0" charset="" unicode="1" stretchH="100" smooth="1" aa="1" padding="0,0,0,0" spacing="0,0"/>' % (face, info['size']),
               '  <common lineHeight="%d" base="%d" scaleW="%d" scaleH="%d" pages="1" packed="0"/>' % (info['lineHeight'], info['base'], SIZE, Image.open(os.path.join(out, 'type.webp')).size[1]),
               '  <pages>', '    <page id="0" file="type.webp"/>', '  </pages>', '  <chars count="%d">' % len(rows)] + rows + ['  </chars>', '</font>']
        open(os.path.join(out, 'type_%s.xml' % fname), 'w').write('\n'.join(xml) + '\n')
        print('font', face, len(rows), 'chars')
    json.dump({k: v for k, v in meta.items()}, open(os.path.join(out, 'ui_meta.json'), 'w'), ensure_ascii=False)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
