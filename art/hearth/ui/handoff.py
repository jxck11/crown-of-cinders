"""handoff.py: contact sheet and composed bet-bar mock-up from the cut frames.
usage: handoff.py <frames_dir> <static_assets_dir> <handoff_dir>   -> ui-sheet.png, ui-mock.png"""
import sys, os, glob, json
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
F = lambda n: os.path.join(HERE, 'fonts', n)
BONE = (242, 232, 213); DIM = (176, 166, 150); GOLD = (255, 190, 92)
FD, ST = None, None


def fr(n, size=None, w=None, h=None):
    p = os.path.join(FD, n + '.png')
    if not os.path.exists(p):
        im = Image.new('RGBA', (96, 96), (255, 0, 255, 90))
    else:
        im = Image.open(p).convert('RGBA')
    if size:
        k = size / max(im.size); im = im.resize((max(1, round(im.size[0] * k)), max(1, round(im.size[1] * k))), Image.LANCZOS)
    elif w and h:
        im = im.resize((w, h), Image.LANCZOS)
    elif w:
        im = im.resize((w, max(1, round(im.size[1] * w / im.size[0]))), Image.LANCZOS)
    elif h:
        im = im.resize((max(1, round(im.size[0] * h / im.size[1])), h), Image.LANCZOS)
    return im


def put(bg, im, cx, cy):
    bg.alpha_composite(im, (int(round(cx - im.size[0] / 2)), int(round(cy - im.size[1] / 2))))


def slice3(n, w, h, l, r):
    """horizontal 3-slice at display height h, width w (caps keep their proportions)"""
    im = fr(n); k = h / im.size[1]
    L, R = round(l * k), round(r * k)
    a = im.crop((0, 0, l, im.size[1])).resize((L, h), Image.LANCZOS)
    b = im.crop((im.size[0] - r, 0, im.size[0], im.size[1])).resize((R, h), Image.LANCZOS)
    m = im.crop((l, 0, im.size[0] - r, im.size[1])).resize((max(1, w - L - R), h), Image.LANCZOS)
    out = Image.new('RGBA', (w, h), (0, 0, 0, 0)); out.paste(a, (0, 0)); out.paste(m, (L, 0)); out.paste(b, (w - R, 0))
    return out


def font(kind, size):
    if kind == 'val':
        f = ImageFont.truetype(F('GrenzeGotisch.ttf'), size); f.set_variation_by_axes([800]); return f
    if kind == 'lab':
        return ImageFont.truetype(F('AlegreyaSansSC-ExtraBold.ttf'), size)
    return ImageFont.truetype(F('AlegreyaSans-Bold.ttf'), size)


def text(bg, s, kind, size, cx, cy, fill=BONE, anchor='mm', track=0):
    d = ImageDraw.Draw(bg); f = font(kind, size)
    feats = ['ss01', 'lnum', 'tnum'] if kind == 'val' else ['lnum']
    if track:
        ws = [f.getlength(c, features=feats) for c in s]; tot = sum(ws) + track * (len(s) - 1)
        x = cx - tot / 2 if anchor[0] == 'm' else cx
        for c, w in zip(s, ws):
            d.text((x + 1, cy + 2), c, font=f, fill=(0, 0, 0, 200), anchor='l' + anchor[1], features=feats)
            d.text((x, cy), c, font=f, fill=fill, anchor='l' + anchor[1], features=feats); x += w + track
    else:
        d.text((cx + 1, cy + 2), s, font=f, fill=(0, 0, 0, 200), anchor=anchor, features=feats)
        d.text((cx, cy), s, font=f, fill=fill, anchor=anchor, features=feats)


def placeholder(W, H, board):
    """dark stand-in for the scene: cold stone gloom and the 6 x 5 slab bed"""
    bg = Image.new('RGBA', (W, H), (13, 15, 21, 255)); d = ImageDraw.Draw(bg)
    x0, y0, x1, y1 = board
    d.rectangle([x0 - 30, y0 - 30, x1 + 30, y1 + 30], fill=(18, 20, 27, 255))
    cw, ch = (x1 - x0) / 6, (y1 - y0) / 5
    for i in range(6):
        for j in range(5):
            d.rectangle([x0 + i * cw + 4, y0 + j * ch + 4, x0 + (i + 1) * cw - 4, y0 + (j + 1) * ch - 4], fill=(25, 27, 35, 255))
    return bg


def readout(bg, cx, cy, w, h, label, value, vcol=BONE, big=False):
    put(bg, slice3('ui_readout', w, h, 72, 72), cx, cy)
    text(bg, label, 'lab', round(h * 0.21), cx, cy - h * 0.235, DIM, track=h * 0.02)
    text(bg, value, 'val', round(h * (0.40 if big else 0.36)), cx, cy + h * 0.14, vcol)


def button(bg, plate, icon, cx, cy, size, label=None, k=0.42):
    put(bg, fr(plate, size), cx, cy)
    if icon:
        put(bg, fr(icon, round(size * k / 0.70)), cx, cy)
    if label:
        text(bg, label, 'lab', max(11, round(size * 0.17)), cx, cy + size * 0.56, DIM, track=1)


def bar(bg, y, h, W):
    t = fr('ui_bar_tile', h=h)
    for x in range(0, W, t.size[0]):
        bg.alpha_composite(t, (x, y))


def desktop():
    W, H = 1920, 1080
    bg = placeholder(W, H, (510, 150, 1410, 900))
    lg = os.path.join(ST, 'sprites', 'logo_wide.webp')
    if os.path.exists(lg):
        im = Image.open(lg).convert('RGBA'); im = im.resize((560, 140), Image.LANCZOS); bg.alpha_composite(im, (20, 10))
    by, bh = 950, 130
    bar(bg, by, bh, W)
    cy = by + 74
    button(bg, 'ui_plate_idle', 'ui_icon_menu', 62, cy, 88)
    button(bg, 'ui_plate_idle', 'ui_icon_sound_on', 152, cy, 88)
    put(bg, fr('ui_divider_v', h=96), 212, cy)
    readout(bg, 362, cy, 270, 96, 'BALANCE', '$1,000.00')
    b = fr('ui_buy_idle', w=272); put(bg, b, 650, cy); text(bg, 'BUY BONUS', 'lab', 23, 650 + 26, cy - 1, (255, 244, 220), track=1.5)
    e = fr('ui_ember_off', w=212); put(bg, e, 900, cy); text(bg, 'EMBER', 'lab', 16, 900 + 24, cy - 10, DIM, track=1); text(bg, 'OFF', 'lab', 18, 900 + 24, cy + 10, BONE, track=1)
    readout(bg, 1140, cy, 250, 96, 'WIN', '$24.60', GOLD, big=True)
    put(bg, fr('ui_step_idle', 78), 1310, cy); put(bg, fr('ui_icon_minus', 40), 1310, cy)
    readout(bg, 1422, cy, 170, 96, 'TOTAL BET', '$1.00')
    put(bg, fr('ui_step_idle', 78), 1534, cy); put(bg, fr('ui_icon_plus', 40), 1534, cy)
    sx, sy = 1752, by + 34
    put(bg, fr('ui_spin_seat', 222), sx, sy)
    put(bg, fr('ui_spin_idle', 194), sx, sy)
    button(bg, 'ui_plate_idle', 'ui_icon_autoplay', 1626, cy - 6, 84, 'AUTO')
    button(bg, 'ui_plate_active', 'ui_icon_turbo_on_lit', 1872, cy - 6, 84, 'TURBO')
    return bg


def phone():
    W, H = 780, 1688            # 390 x 844 at 2x
    bg = placeholder(W, H, (30, 330, 750, 930))
    lg = os.path.join(ST, 'sprites', 'logo.webp')
    if os.path.exists(lg):
        im = Image.open(lg).convert('RGBA'); im = im.resize((448, 280), Image.LANCZOS); bg.alpha_composite(im, (166, 30))
    by = 1200
    t = fr('ui_bar_tile', h=230); low = t.crop((0, 120, t.size[0], 230))
    for x in range(0, W, t.size[0]):
        for yy in range(by + 228, H, 110):
            bg.alpha_composite(low, (x, yy))
        bg.alpha_composite(t, (x, by))
    readout(bg, W / 2, 1090, 420, 120, 'WIN', '$24.60', GOLD, big=True)
    cy = 1340
    put(bg, fr('ui_spin_seat', 276), W / 2, cy); put(bg, fr('ui_spin_idle', 240), W / 2, cy)
    button(bg, 'ui_plate_idle', 'ui_icon_autoplay', 214, cy + 6, 112, 'AUTO')
    button(bg, 'ui_plate_active', 'ui_icon_turbo_on_lit', 566, cy + 6, 112, 'TURBO')
    button(bg, 'ui_plate_idle', 'ui_icon_flame_lit', 78, cy + 6, 112, 'BUY BONUS')
    button(bg, 'ui_plate_idle', 'ui_icon_ember', 702, cy + 6, 112, 'EMBER OFF')
    cy = 1570
    button(bg, 'ui_plate_idle', 'ui_icon_menu', 58, cy, 96)
    readout(bg, 226, cy, 220, 100, 'BALANCE', '$1,000.00')
    put(bg, fr('ui_step_idle', 90), 384, cy); put(bg, fr('ui_icon_minus', 46), 384, cy)
    readout(bg, 498, cy, 146, 100, 'BET', '$1.00')
    put(bg, fr('ui_step_idle', 90), 612, cy); put(bg, fr('ui_icon_plus', 46), 612, cy)
    button(bg, 'ui_plate_idle', 'ui_icon_sound_on', 716, cy, 96)
    return bg


def mock(out):
    d, p = desktop(), phone()
    W = d.size[0] + p.size[0] * 1080 // p.size[1] + 60
    sheet = Image.new('RGBA', (W, 1080 + 60), (40, 42, 50, 255))
    sheet.alpha_composite(d, (20, 30))
    ps = p.resize((p.size[0] * 1080 // p.size[1], 1080), Image.LANCZOS)
    sheet.alpha_composite(ps, (d.size[0] + 40, 30))
    sheet.convert('RGB').save(os.path.join(out, 'ui-mock.png'))
    p.convert('RGB').save(os.path.join(out, 'ui-mock-phone.png'))
    d.convert('RGB').save(os.path.join(out, 'ui-mock-desktop.png'))


def sheet(out):
    W, H = 2400, 3800
    bg = Image.new('RGBA', (W, H), (17, 19, 26, 255))
    cap = lambda s, x, y: text(bg, s, 'txt', 20, x, y, DIM, anchor='lm')
    y = 20
    for n, w in (('logo', 760), ('logo_wide', 1500)):
        p = os.path.join(ST, 'sprites', n + '.webp')
        if os.path.exists(p):
            im = Image.open(p).convert('RGBA'); im = im.resize((w, round(im.size[1] * w / im.size[0])), Image.LANCZOS)
            bg.alpha_composite(im, (20 if n == 'logo' else 840, y + (0 if n == 'logo' else 50)))
    y += 490
    cap('SPIN: idle / hover / pressed / disabled / stop     plates: idle hover pressed disabled active     steppers', 20, y); y += 20
    for i, s in enumerate(('idle', 'hover', 'pressed', 'disabled', 'stop')):
        put(bg, fr('ui_spin_' + s, 250), 145 + i * 250, y + 130)
    for i, s in enumerate(('idle', 'hover', 'pressed', 'disabled', 'active')):
        button(bg, 'ui_plate_' + s, 'ui_icon_turbo_on_lit' if s == 'active' else 'ui_icon_turbo', 1340 + i * 130, y + 70, 120)
    for i, s in enumerate(('idle', 'hover', 'pressed', 'disabled')):
        put(bg, fr('ui_step_' + s, 110), 1340 + i * 130, y + 200); put(bg, fr('ui_icon_plus', 56), 1340 + i * 130, y + 200)
    for i, s in enumerate(('idle', 'hover', 'pressed', 'disabled')):
        put(bg, fr('ui_buy_' + s, w=250), 2060 + (i % 2) * 0 + 0, y + 40 + i * 62) if False else None
    y += 270
    for i, s in enumerate(('idle', 'hover', 'pressed', 'disabled')):
        put(bg, fr('ui_buy_' + s, w=330), 190 + i * 345, y + 55)
    put(bg, fr('ui_ember_off', w=250), 1530, y + 55); put(bg, fr('ui_ember_on', w=250), 1800, y + 55)
    put(bg, fr('ui_readout', w=330), 2150, y + 55)
    y += 120
    icons = sorted(os.path.basename(p)[8:-4] for p in glob.glob(os.path.join(FD, 'ui_icon_*.png')))
    cap('ICONS at 96 / 48 / 24 px', 20, y); y += 16
    per = 24
    for i, n in enumerate(icons):
        cx, cy = 60 + (i % per) * 98, y + 50 + (i // per) * 190
        put(bg, fr('ui_icon_' + n, 96), cx, cy); put(bg, fr('ui_icon_' + n, 48), cx - 20, cy + 80); put(bg, fr('ui_icon_' + n, 24), cx + 26, cy + 80)
    y += 190 * ((len(icons) + per - 1) // per) + 10
    cap('BITMAP SETS: big-win numerals (type_num_*, 128 px cells) / ember multipliers / readout set;  web fonts: Hearth Display, Hearth Text, Hearth Caps', 20, y); y += 14
    x = 20
    for ch in ['dollar'] + list('1234567890') + ['comma', 'dot', 'x', 'plus', 'euro', 'pound', 'K', 'M', 'B']:
        im = fr('type_num_' + ch); bg.alpha_composite(im, (x, y)); x += im.size[0] - 8
    y += 130; x = 20
    for ch in 'x0123456789':
        im = fr('type_mult_%04x' % ord(ch), h=130); bg.alpha_composite(im, (x, y)); x += im.size[0] - 18
    x += 40
    for i, line in enumerate(('BALANCE $1,234.50', 'TOTAL BET €0.20 X25')):
        xx = x
        for ch in line:
            if ch == ' ':
                xx += 24; continue
            im = fr('type_med_%04x' % ord(ch), h=66); bg.alpha_composite(im, (xx, y + i * 62)); xx += im.size[0] - 9
    y += 140
    text(bg, 'Hearth Display 800: Crown of Cinders 0123456789 $€£ x256', 'val', 44, 20, y + 20, BONE, anchor='lm')
    text(bg, 'Hearth Text Bold: Every spin costs 3x the base bet. 0123456789', 'txt', 30, 1300, y + 8, BONE, anchor='lm')
    text(bg, 'HEARTH CAPS: BALANCE  TOTAL BET  WIN  AUTOPLAY', 'lab', 28, 1300, y + 42, DIM, anchor='lm', track=2)
    y += 70
    words = ['type_tier_smoulder', 'type_tier_blaze', 'type_tier_inferno', 'type_tier_rebirth', 'type_tier_max', 'type_free_spins', 'type_total_win',
             'type_feature_rebirth', 'type_feature_inferno', 'type_feature_phoenix']
    for i, n in enumerate(words):
        im = fr(n, w=780); bg.alpha_composite(im, (10 + (i % 3) * 795, y + (i // 3) * 200))
    y += 200 * 4
    x = 20
    for n in ('type_word_bonus', 'type_word_retrigger', 'type_word_press', 'type_word_tap', 'type_word_start'):
        im = fr(n, h=90 if 'word_b' in n or 'retr' in n else 56); bg.alpha_composite(im, (x, y)); x += im.size[0] + 14
    y += 100; x = 20
    for p in sorted(glob.glob(os.path.join(FD, 'type_label_*.png'))):
        im = Image.open(p).convert('RGBA'); im = im.resize((im.size[0] * 40 // im.size[1], 40), Image.LANCZOS)
        if x + im.size[0] > W:
            x = 20; y += 44
        bg.alpha_composite(im, (x, y)); x += im.size[0] + 6
    y += 56
    # panels, toggles, modal kit, cards
    x = 20
    for n, w in (('ui_panel', 300), ('ui_toggle_off', 300), ('ui_toggle_on', 300), ('ui_toggle_small_off', 300), ('ui_toggle_small_on', 300), ('ui_panel_wide', 340)):
        im = fr(n, w=w); bg.alpha_composite(im, (x, y)); x += w + 12
    for i, n in enumerate(('ui_load_track', 'ui_load_fill')):
        bg.alpha_composite(fr(n, w=440), (x, y + i * 40))
    y += 230; x = 20
    for n, w in (('panel', 220), ('header', 330), ('btn_primary_idle', 230), ('btn_primary_hover', 230), ('btn_secondary_idle', 230), ('btn_primary_disabled', 230), ('row', 230), ('row_active', 230),
                 ('chip_idle', 110), ('chip_selected', 110)):
        im = fr(n, w=w); bg.alpha_composite(im, (x, y)); x += w + 8
    x = 260
    for n, w in (('close_idle', 64), ('close_hover', 64), ('slider_track', 240), ('slider_fill', 240), ('slider_thumb', 44), ('checkbox_off', 50), ('checkbox_on', 50), ('toggle_off', 96), ('toggle_on', 96), ('divider', 400), ('app_icon', 110)):
        im = fr(n, w=w); bg.alpha_composite(im, (x, y + 120)); x += w + 10
    y += 240; x = 20
    for n in ('buy_ember', 'buy_freespins', 'buy_inferno', 'buy_phoenix'):
        bg.alpha_composite(fr(n, w=300), (x, y)); x += 310
    y += 410
    bg.crop((0, 0, W, min(H, y))).convert('RGB').save(os.path.join(out, 'ui-sheet.png'))


if __name__ == '__main__':
    FD, ST, out = sys.argv[1:4]
    os.makedirs(out, exist_ok=True)
    which = sys.argv[4] if len(sys.argv) > 4 else 'all'
    if which in ('all', 'mock'): mock(out)
    if which in ('all', 'sheet'): sheet(out)
