"""make_fonts.py: build the bundled web fonts (woff2) from the OFL sources.
- Hearth Display = Grenze Gotisch (variable wght) with the ss01 roman capitals and lining tabular figures made the defaults
- Hearth Text    = Alegreya Sans Bold / Medium, lining tabular figures by default;  Hearth Caps = Alegreya Sans SC ExtraBold
Renamed because glyph mappings are modified (OFL: modified versions may not use a Reserved Font Name; none is declared, renamed anyway).
usage: PYTHONPATH=<dir with brotli> python3 make_fonts.py <out_fonts_dir>"""
import sys, os, shutil
from fontTools.ttLib import TTFont
from fontTools import subset

HERE = os.path.dirname(os.path.abspath(__file__))
UNI = list(range(0x20, 0x7F)) + list(range(0xA0, 0x180)) + [0x2013, 0x2014, 0x2018, 0x2019, 0x201C, 0x201D, 0x2022, 0x2026, 0x2030, 0x2032, 0x2033, 0x2039, 0x203A,
       0x20A9, 0x20AB, 0x20AC, 0x20A6, 0x20B1, 0x20B9, 0x20BA, 0x20BD, 0x20B4, 0x20BF, 0x00D7, 0x221E, 0x2212, 0x2191, 0x2193, 0x2190, 0x2192, 0x00B7]


def single_subs(f, tag):
    out = {}
    gsub = f['GSUB'].table
    for fr in gsub.FeatureList.FeatureRecord:
        if fr.FeatureTag == tag:
            for li in fr.Feature.LookupListIndex:
                lk = gsub.LookupList.Lookup[li]
                for st in lk.SubTable:
                    if st.LookupType == 7:
                        st = st.ExtSubTable
                    if hasattr(st, 'mapping'):
                        out.update(st.mapping)
    return out


def build(src, dst, family, feats):
    f = TTFont(os.path.join(HERE, 'fonts', src))
    maps = [single_subs(f, t) for t in feats]
    for t in f['cmap'].tables:
        for cp, g in list(t.cmap.items()):
            for m in maps:
                g = m.get(g, g)
            t.cmap[cp] = g
    for rec in f['name'].names:
        if rec.nameID in (1, 4, 16):
            rec.string = family
        elif rec.nameID == 6:
            rec.string = family.replace(' ', '')
        elif rec.nameID == 3:
            rec.string = family + ' (derived from ' + src.split('.')[0] + ', SIL OFL 1.1)'
    opt = subset.Options()
    opt.flavor = 'woff2'; opt.layout_features = ['kern', 'mark', 'mkmk', 'ccmp', 'locl', 'liga']; opt.name_IDs = [0, 1, 2, 3, 4, 6, 13, 14, 16]
    opt.notdef_outline = True; opt.hinting = False; opt.desubroutinize = True
    sub = subset.Subsetter(opt); sub.populate(unicodes=UNI); sub.subset(f)
    f.flavor = 'woff2'; f.save(dst)
    print(dst, os.path.getsize(dst))


if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    build('GrenzeGotisch.ttf', os.path.join(out, 'hearth-display.woff2'), 'Hearth Display', ['ss01', 'lnum', 'tnum'])
    build('AlegreyaSans-Bold.ttf', os.path.join(out, 'hearth-text.woff2'), 'Hearth Text', ['lnum'])
    build('AlegreyaSans-Medium.ttf', os.path.join(out, 'hearth-text-medium.woff2'), 'Hearth Text Medium', ['lnum'])
    build('AlegreyaSansSC-ExtraBold.ttf', os.path.join(out, 'hearth-caps.woff2'), 'Hearth Caps', ['lnum'])
    shutil.copy(os.path.join(HERE, 'fonts', 'GrenzeGotisch-OFL.txt'), os.path.join(out, 'hearth-display-OFL.txt'))
    shutil.copy(os.path.join(HERE, 'fonts', 'AlegreyaSans-OFL.txt'), os.path.join(out, 'hearth-text-OFL.txt'))
    shutil.copy(os.path.join(HERE, 'fonts', 'AlegreyaSansSC-OFL.txt'), os.path.join(out, 'hearth-caps-OFL.txt'))
    open(os.path.join(out, 'FONTS.txt'), 'w').write(
        'Hearth Display = Grenze Gotisch (c) The Grenze Gotisch Project Authors, SIL OFL 1.1 (hearth-display-OFL.txt). Subset; ss01 capitals and lining tabular figures set as defaults.\n'
        'Hearth Text / Hearth Text Medium = Alegreya Sans Bold / Medium (c) The Alegreya Sans Project Authors, SIL OFL 1.1 (hearth-text-OFL.txt). Subset; lining figures as defaults.\n'
        'Hearth Caps = Alegreya Sans SC ExtraBold (c) The Alegreya Sans Project Authors, SIL OFL 1.1 (hearth-caps-OFL.txt). Subset; lining figures as defaults.\n'
        'Sources: github.com/google/fonts ofl/grenzegotisch, ofl/alegreyasans, ofl/alegreyasanssc.\n')
