"""Build the Howler sprites for the hearth theme from the rendered cue WAVs.

  sfx.json   + sfx.ogg / sfx.m4a       effects, stingers, ambience (small; load first)
  music.json + music.ogg / music.m4a   music loops and layers
  sounds.json + sounds.ogg / .m4a      both in one sprite, for a single-Howl loader

Format (same as the old static/assets/audio/sounds.json):
  { "src": [...], "sprite": { name: [offsetMs, durationMs, loop?] }, "config": { name: { "volume": 0..1 } } }

Loops get a wrap-around guard band (tail copy before, head copy after) so a decoder offset error only rotates the
loop instead of breaking the seam. After encoding, every file is decoded again and checked: true peak per entry
(<= -1 dBTP) and every loop seam. usage: python build.py [--out DIR]
"""
import json, os, subprocess, sys
import numpy as np, soundfile as sf
from scipy import signal
import cues
from lib import SR, OUT, ROOT, to_mono, true_peak_db, db

GUARD = 0.25
GAP = {'sfx': 0.25, 'music': 0.5}
ENC = {  # chosen from verify/encode_test.txt: the smallest settings that keep the whole set under ~4.5 MB per format
    'sfx': dict(ogg=['-c:a', 'libvorbis', '-q:a', '0.9'], m4a=['-c:a', 'aac', '-b:a', '60k']),
    'music': dict(ogg=['-c:a', 'libvorbis', '-q:a', '1.8'], m4a=['-c:a', 'aac', '-b:a', '92k']),
    'sounds': dict(ogg=['-c:a', 'libvorbis', '-q:a', '1.6'], m4a=['-c:a', 'aac', '-b:a', '78k']),
}
DEST = '/home/user/crown-of-cinders/web/apps/crown-of-cinders/themes/hearth/static/assets/audio'
VER = ROOT + '/out/verify'


def load_cue(name, trim_db=None):
    x, sr = sf.read(f'{OUT}/{name}.wav', always_2d=True, dtype='float32'); assert sr == SR, name
    if name not in cues.STEREO:
        x = to_mono(x)
    return x


def assemble(names, gains):
    parts = []; pos = 0; sprite = {}; config = {}
    for name in names:
        c = cues.BY[name]; x = load_cue(name) * gains.get(name, 1.0)
        gap = int(GAP[c['sprite']] * SR)
        if c['loop']:
            g = int(GUARD * SR); x2 = np.vstack([x[-g:], x, x[:g]]); start = pos + g
        else:
            x2 = x; start = pos
        sprite[name] = [round(start / SR * 1000, 3), round(len(x) / SR * 1000, 3)] + ([True] if c['loop'] else [])
        config[name] = {'volume': c['vol']}
        parts += [x2, np.zeros((gap, 2), np.float32)]; pos += len(x2) + gap
    return np.vstack(parts), sprite, config


def encode(full, base, out_dir):
    wav = f'{VER}/{base}.wav'; sf.write(wav, full, SR, subtype='PCM_16')
    for ext, args in ENC[base].items():
        extra = ['-movflags', '+faststart'] if ext == 'm4a' else []
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', wav] + args + ['-ar', str(SR), '-ac', '2'] + extra + [f'{out_dir}/{base}.{ext}'], check=True)
    os.remove(wav)


def decode(path):
    tmp = f'{VER}/_rt.wav'
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', path, '-ar', str(SR), '-ac', '2', tmp], check=True)
    x, sr = sf.read(tmp, always_2d=True, dtype='float32'); os.remove(tmp)
    return x


def cut(x, entry):
    a = int(round(entry[0] / 1000 * SR)); n = int(round(entry[1] / 1000 * SR))
    return x[a:a + n]


def seam(x, ref=None, grid=0.6):
    """Loop-seam test on a loop cut back out of a decoded sprite. The loop is tiled x2 and the join is compared
    with the rest of the file:
      resid   codec error (decoded minus source, both tiled) in the 10 ms around the join vs its p99 over the file:
              a broken seam (offset error, missing guard band, encoder pre-echo across the cut) shows as a spike
      hf      energy above 8 kHz in 3 ms at the join vs the file's p99 (click detector)
      step / flux  sample step and spectral flux at the join vs the same measure at the other beats of the loop
                   (loops start on a downbeat, so the join is compared with other onsets, not with sustained audio)
    """
    x = x.astype(np.float64); L = len(x); y = np.vstack([x, x])
    w10 = int(0.01 * SR)
    res = dict()
    if ref is not None and len(ref) == L:
        e = (y - np.vstack([ref, ref]).astype(np.float64))
        p = np.convolve((e ** 2).mean(axis=1), np.ones(w10) / w10, 'same')
        res['resid_db'] = float(10 * np.log10(p[L] + 1e-15)); res['resid_p99_db'] = float(10 * np.log10(np.percentile(p[w10:L - w10], 99) + 1e-15))
    d = np.abs(np.diff(y, axis=0)).max(axis=1); n = int(0.02 * SR); w3 = int(0.003 * SR)

    def flux(i):
        a = np.abs(np.fft.rfft(y[i - n:i, 0] * np.hanning(n))); b = np.abs(np.fft.rfft(y[i:i + n, 0] * np.hanning(n)))
        return np.sqrt(((b - a) ** 2).sum()) / (np.sqrt((a ** 2).sum()) + 1e-9)
    pts = [int(round(k * grid * SR)) for k in range(1, int(round(L / SR / grid)))]
    pts = [p for p in pts if n < p < L - n]
    step = float(d[L - w3:L + w3].max()); flx = float(flux(L))
    step_ref = max(float(d[p - w3:p + w3].max()) for p in pts); flux_ref = max(flux(p) for p in pts)
    hpx = signal.sosfilt(signal.butter(4, 8000, 'high', fs=SR, output='sos'), y[:, 0])
    e = np.convolve(hpx ** 2, np.ones(w3), 'same'); hf = float(e[L]); hf99 = float(np.percentile(e[w3:L - w3], 99))
    ok = hf <= hf99 * 1.5 and step <= step_ref * 1.5 and flx <= flux_ref * 1.25
    if 'resid_db' in res:
        ok = ok and res['resid_db'] <= res['resid_p99_db'] + 3.0
    res.update(ok=bool(ok), step=step, step_ref=step_ref, flux=flx, flux_ref=float(flux_ref), hf=hf, hf_p99=hf99)
    return res


GRID = {'sfx_countup': 0.15, 'sfx_anticipation': 0.3, 'sfx_ember_shower': 0.3, 'amb_hall': 0.6, 'amb_fire': 0.3, 'amb_fire_roar': 0.3}


def build(out_dir=DEST):
    os.makedirs(out_dir, exist_ok=True); os.makedirs(VER, exist_ok=True)
    order = {'sfx': [c['name'] for c in cues.C if c['sprite'] == 'sfx'], 'music': [c['name'] for c in cues.C if c['sprite'] == 'music']}
    order['sounds'] = order['sfx'] + order['music']
    gains = {}; report = {}
    for attempt in range(4):
        over = {}
        for base, names in order.items():
            full, sprite, config = assemble(names, gains)
            encode(full, base, out_dir)
            json.dump({'src': [f'./assets/audio/{base}.ogg', f'./assets/audio/{base}.m4a'], 'sprite': sprite, 'config': config}, open(f'{out_dir}/{base}.json', 'w'), indent=1)
            report[base] = dict(entries=len(sprite), seconds=round(len(full) / SR, 1), sizes={e: os.path.getsize(f'{out_dir}/{base}.{e}') for e in ENC[base]}, tp={}, seams={})
            for ext in ENC[base]:
                dec = decode(f'{out_dir}/{base}.{ext}')
                for name in names:
                    if cues.BY[name]['loop']:
                        report[base]['seams'][f'{name}.{ext}'] = seam(cut(dec, sprite[name]), load_cue(name) * gains.get(name, 1.0), GRID.get(name, 0.6))
                    seg = cut(dec, sprite[name]); tp = true_peak_db(seg)
                    report[base]['tp'][f'{name}.{ext}'] = round(float(tp), 2)
                    if tp > -1.0:
                        over[name] = max(over.get(name, -99), tp)
        if not over:
            break
        for name, tp in over.items():      # pull the offending cue down just enough and rebuild
            gains[name] = gains.get(name, 1.0) * db(-1.2 - tp)
        print('post-encode true peak above -1 dBTP, rebuilding with trims:', {k: round(20 * np.log10(v), 2) for k, v in gains.items()}, flush=True)
    report['trims_db'] = {k: round(float(20 * np.log10(v)), 2) for k, v in gains.items()}
    json.dump(report, open(f'{VER}/build_report.json', 'w'), indent=1)
    for base in order:
        r = report[base]; bad = [k for k, v in r['seams'].items() if not v['ok']]
        print(f"{base:7s} {r['entries']:3d} entries {r['seconds']:6.1f} s  " + '  '.join(f"{e} {s / 1e6:.2f} MB" for e, s in r['sizes'].items()) +
              f"  max TP {max(r['tp'].values()):.2f} dBTP  loop seams {len(r['seams']) - len(bad)}/{len(r['seams'])} ok" + (f'  CHECK: {bad}' if bad else ''))
    return report


NAMES_TS = '/home/user/crown-of-cinders/web/apps/crown-of-cinders/src/themes/hearth/audio/names.ts'


def write_names(path=NAMES_TS):
    """The front end's list of cues (type unions, lengths, ducking groups), generated from cues.py so that the sprite
    and the code that plays it cannot disagree."""
    if not os.path.isdir(os.path.dirname(path)):
        return
    mus = [c for c in cues.C if c['sprite'] == 'music']; sfx = [c for c in cues.C if c['sprite'] == 'sfx']
    ms = {c['name']: int(round(sf.info(f"{OUT}/{c['name']}.wav").duration * 1000)) for c in cues.C}
    L = ['// GENERATED by audio/hearth/build.py from audio/hearth/cues.py: do not edit by hand.',
         '// Every cue of the hearth theme\'s two sound sprites (themes/hearth/static/assets/audio/music.json and sfx.json).',
         '// What each cue is for, its length, volume and ducking group: audio/hearth/CUES.md. Who plays it: ./map.ts.',
         'export type MusicCue =', *[f"\t| '{c['name']}'" for c in mus[:-1]], f"\t| '{mus[-1]['name']}';", '',
         'export type SfxCue =', *[f"\t| '{c['name']}'" for c in sfx[:-1]], f"\t| '{sfx[-1]['name']}';", '',
         'export type Cue = MusicCue | SfxCue;', '',
         "export type DuckGroup = 'MUSIC' | 'AMB' | 'UI' | 'SPIN' | 'WIN' | 'ACCENT' | 'STING' | 'LOOP';", '',
         '// length in ms and ducking group of every cue',
         'export const CUES: Record<Cue, { ms: number; duck: DuckGroup; loop: boolean }> = {',
         *[f"\t{c['name']}: {{ ms: {ms[c['name']]}, duck: '{c['duck']}', loop: {'true' if c['loop'] else 'false'} }}," for c in cues.C], '};', '']
    open(path, 'w').write('\n'.join(L))


if __name__ == '__main__':
    out = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else DEST
    build(out)
    if out == DEST:
        write_names()
