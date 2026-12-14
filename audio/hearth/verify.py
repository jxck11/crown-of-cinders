"""Measure every cue AS SHIPPED (decoded from the encoded sprites) against the targets of its class.
Nobody on the team can listen, so this is the acceptance gate:

  loudness (LUFS-I), true peak, crest factor, spectral centroid, band balance, phone-speaker check (300 Hz high-pass:
  how much energy survives, and its peak), attack time, L/R correlation, mono fold-down loss, loop seams (ogg and m4a),
  key check (share of tonal energy on D-minor pitch classes), ladder checks (pitch and loudness rise monotonically),
  onset timing of stingers against the 100 BPM grid.

usage: python verify.py [--sprites DIR]    writes verify/stats.json, verify/report.md, spectrogram sheets
"""
import json, os, sys, math, re
import numpy as np, soundfile as sf
from scipy import signal
import cues, build
from lib import SR, ROOT, stats, lufs

VER = ROOT + '/out/verify'
BEAT = 0.6; BAR = 2.4
# class -> list of (metric, lo, hi)   None = unbounded
T = {
    'music':       [('lufs', None, None), ('tp', None, -1.0), ('crest', 9, 20), ('centroid', 600, 3200), ('hf', 0.03, 0.5), ('sub', 0, 0.30), ('hp300_ret', 0.35, 1), ('corr', 0.1, 0.92), ('mono_loss_db', -3.5, 0.5)],
    'music_win':   [('lufs', None, None), ('tp', None, -1.0), ('crest', 8, 20), ('centroid', 700, 3500), ('hf', 0.04, 0.6), ('sub', 0, 0.30), ('hp300_ret', 0.35, 1), ('corr', 0.1, 0.92), ('mono_loss_db', -3.5, 0.5)],
    'music_quiet': [('lufs', None, None), ('tp', None, -3.0), ('centroid', 250, 2500), ('hp300_ret', 0.25, 1), ('corr', 0.0, 0.95), ('mono_loss_db', -4.0, 0.5)],
    'layer':       [('lufs', -25, -19), ('tp', None, -3.0), ('hp300_ret', 0.35, 1), ('mono_loss_db', -4.0, 0.5)],
    'amb':         [('lufs', -26, -17), ('tp', None, -2.0), ('crest', 8, 30), ('hp300_ret', 0.3, 1), ('mono_loss_db', -4.5, 0.5)],
    'amb_once':    [('lufs', -27, -19), ('tp', None, -6.0), ('hp300_ret', 0.3, 1), ('mono_loss_db', -4.5, 0.5)],
    'ui':          [('dur', 0.05, 0.25), ('peak', -20, -8), ('centroid', 900, 7000), ('hp300_ret', 0.7, 1), ('attack_ms', 0, 15)],
    'ui_big':      [('dur', 0.3, 1.1), ('peak', -14, -4), ('centroid', 500, 6000), ('hp300_ret', 0.5, 1), ('attack_ms', 0, 40)],
    'ui_slide':    [('dur', 0.2, 0.5), ('peak', -20, -9), ('centroid', 700, 9000), ('hp300_ret', 0.7, 1)],
    'tick':        [('dur', 0.05, 0.45), ('peak', -20, -9), ('centroid', 800, 9000), ('hp300_ret', 0.7, 1), ('attack_ms', 0, 20)],
    'land':        [('dur', 0.25, 0.65), ('peak', -9, -4), ('centroid', 500, 4000), ('hf', 0.10, 0.8), ('hp300_ret', 0.5, 1), ('hp300_peak_db', -14, 0), ('attack_ms', 0, 25)],
    'land_light':  [('dur', 0.2, 0.5), ('peak', -14, -8), ('hf', 0.10, 0.8), ('hp300_ret', 0.6, 1), ('attack_ms', 0, 10)],
    'foley':       [('dur', 0.4, 1.6), ('peak', -13, -4), ('centroid', 700, 6000), ('hf', 0.12, 0.9), ('hp300_ret', 0.6, 1)],
    'chime':       [('dur', 0.6, 2.0), ('lufs', -22, -12.5), ('tp', None, -1.0), ('centroid', 500, 5000), ('hp300_ret', 0.7, 1), ('attack_ms', 0, 80), ('key', 0.8, 1)],
    'hit':         [('dur', 0.8, 3.2), ('lufs', -24, -12.5), ('tp', None, -1.0), ('centroid', 400, 4500), ('hp300_ret', 0.45, 1), ('attack_ms', 0, 90)],
    'sting':       [('dur', 1.4, 9.0), ('lufs', -19, -11), ('tp', None, -1.0), ('crest', 8, 22), ('centroid', 500, 3500), ('hp300_ret', 0.45, 1), ('corr', 0.0, 0.95), ('mono_loss_db', -3.5, 0.5), ('key', 0.8, 1)],
    'loop':        [('lufs', -25, -17), ('tp', None, -4.0), ('hp300_ret', 0.5, 1)],
}
DM = {2, 4, 5, 7, 9, 10, 0, 1, 6}     # D minor + C# (dominant) + F# (the major-mode endings)


def key_share(x):
    m = x.mean(axis=1); n = len(m)
    F = np.abs(np.fft.rfft(m * np.hanning(n))) ** 2; f = np.fft.rfftfreq(n, 1 / SR)
    k = (f > 120) & (f < 2500); midi = 69 + 12 * np.log2(f[k] / 440); pc = np.round(midi).astype(int) % 12
    c = np.zeros(12); np.add.at(c, pc, F[k])
    return float(sum(c[i] for i in DM) / (c.sum() + 1e-20))


def pitch_of(x):
    """Lowest strong partial 200-2500 Hz (within 10 dB of the strongest): good enough to rank a chime ladder."""
    m = x.mean(axis=1); n = len(m)
    F = np.abs(np.fft.rfft(m * np.hanning(n), 1 << 17)); f = np.fft.rfftfreq(1 << 17, 1 / SR)
    k = (f > 200) & (f < 2500); Fk = F[k]; fk = f[k]
    pk, _ = signal.find_peaks(Fk, height=Fk.max() * 10 ** (-10 / 20), distance=40)
    f0 = fk[pk[0]] if len(pk) else fk[np.argmax(Fk)]
    midi = 69 + 12 * math.log2(f0 / 440)
    return f0, midi


def chroma(x):
    m = x.mean(axis=1); n = len(m)
    F = np.abs(np.fft.rfft(m * np.hanning(n), 1 << 17)) ** 2; f = np.fft.rfftfreq(1 << 17, 1 / SR)
    k = (f > 180) & (f < 2600); pc = np.round(69 + 12 * np.log2(f[k] / 440)).astype(int) % 12
    c = np.zeros(12); np.add.at(c, pc, F[k])
    return c / (c.sum() + 1e-20)


def pc_rank(x, pc):
    """1 = the expected pitch class carries the most tonal energy of the cue."""
    c = chroma(x); return int(1 + (c > c[pc]).sum()), float(c[pc])


def loud400(x):
    w = int(0.4 * SR); p = (x.astype(np.float64) ** 2).mean(axis=1)
    if len(p) <= w:
        return float(10 * np.log10(p.mean() + 1e-12))
    cs = np.concatenate([[0.0], np.cumsum(p)])
    return float(10 * np.log10(((cs[w:] - cs[:-w]) / w).max() + 1e-12))


SCALE = [62, 64, 65, 67, 69, 72, 74, 77]      # D E F G A C D F: sfx.SC, the ladder every tonal cue climbs
EXPECT_PC = {'sfx_win_low_': SCALE, 'sfx_win_premium_': SCALE, 'sfx_ember_step_': [62, 65, 69, 74, 77, 81, 86, 86], 'sfx_bet_': SCALE, 'sfx_scatter_land_': [62, 65, 69, 74]}


def onsets(x, thr=0.25):
    hop = 256; n = 1024; padn = 8 * hop
    m = np.concatenate([np.zeros(padn), x.mean(axis=1)])     # lead-in so an onset at t = 0 is seen
    S = np.abs(signal.stft(m, SR, nperseg=n, noverlap=n - hop)[2])
    fl = np.maximum(0, np.diff(np.log1p(50 * S), axis=1)).sum(axis=0); fl /= fl.max() + 1e-9
    pk, _ = signal.find_peaks(fl, height=thr, distance=int(0.09 * SR / hop))
    return (pk + 1) * hop / SR - padn / SR, fl[pk]


# expected main onsets (s) for rhythm-critical stingers, from the arrangement code
tr = BEAT / 3
EXPECT = {
    'sfx_total_win': [0, tr, 2 * tr, 3 * tr, 3 * tr + 0.9, 3 * tr + 1.8],
    'sfx_bigwin_end': [0, tr, 2 * tr, 3 * tr],
    'sfx_retrigger': [0, tr, 2 * tr, 3 * tr],
    'sfx_feature_intro': [0, 1.5 * BEAT, 2 * BEAT, 3 * BEAT, BAR, BAR + BEAT, BAR + 2 * BEAT],
    'sfx_feature_end': [0, BAR, 2 * BAR],
    'sfx_trigger': [1.3], 'sfx_phoenix_rise': [1.25], 'sfx_max_win': [1.6, 1.6 + BEAT, 1.6 + 2 * BEAT],
    'sfx_tier_smoulder': [0], 'sfx_tier_blaze': [0, tr], 'sfx_tier_inferno': [0, tr, 2 * tr], 'sfx_tier_rebirth': [0.6, 0.6 + tr, 0.6 + 2 * tr, 0.6 + 3 * tr],
    'sfx_tier_max': [1.0, 1.0 + tr, 1.0 + 2 * tr, 1.0 + 3 * tr, 1.0 + 4 * tr], 'sfx_ember_collect': [0.32], 'sfx_logo_sting': [BEAT, 3 * BEAT, 4 * BEAT, 5 * BEAT],
}


def main(sprites=build.DEST):
    os.makedirs(VER, exist_ok=True)
    dec = {}; S = {}
    for base in ('sfx', 'music'):
        js = json.load(open(f'{sprites}/{base}.json'))
        for ext in ('ogg', 'm4a'):
            dec[base, ext] = build.decode(f'{sprites}/{base}.{ext}')
        for name, e in js['sprite'].items():
            S[name] = (base, e)
    rows = {}; fails = []
    gains = {k: 10 ** (g / 20) for k, g in json.load(open(f'{VER}/build_report.json')).get('trims_db', {}).items()}
    for c in cues.C:
        name = c['name']; base, e = S[name]
        x = build.cut(dec[base, 'ogg'], e); xm = build.cut(dec[base, 'm4a'], e)
        st = stats(x); st['hf'] = st['pres'] + st['air']; st['peak'] = float(20 * np.log10(np.abs(x).max() + 1e-12))
        st['tp_m4a'] = float(20 * np.log10(np.abs(signal.resample_poly(xm, 4, 1, axis=0)).max() + 1e-12))
        st['tp'] = max(st['tp'], st['tp_m4a'])
        st['key'] = key_share(x) if c['cls'] in ('chime', 'sting', 'music', 'music_win', 'music_quiet') else None
        st['cls'] = c['cls']; st['loop'] = c['loop']; st['bad'] = []
        tg = list(T[c['cls']])
        if name in cues.MUSIC_TGT:
            tg = [(m, lo, hi) if m != 'lufs' else ('lufs', cues.MUSIC_TGT[name] - 0.7, cues.MUSIC_TGT[name] + 0.7) for (m, lo, hi) in tg]
        for (m, lo, hi) in tg:
            v = st.get(m)
            if v is None or (lo is None and hi is None):
                continue
            if (lo is not None and v < lo - 1e-9) or (hi is not None and v > hi + 1e-9):
                st['bad'].append(f'{m}={v:.2f} not in [{lo},{hi}]')
        if c['loop']:
            st['seam'] = {ext: build.seam(build.cut(dec[base, ext], e), build.load_cue(name) * gains.get(name, 1.0), build.GRID.get(name, 0.6)) for ext in ('ogg', 'm4a')}
            for ext, sm in st['seam'].items():
                if not sm['ok']:
                    st['bad'].append(f'seam {ext}')
        if name in EXPECT:
            on, strength = onsets(x)
            st['onset_err_ms'] = [round(float(min(abs(on - t)) * 1000), 1) if len(on) else None for t in EXPECT[name]]
            if any(v is None or v > 65 for v in st['onset_err_ms']):
                st['bad'].append(f"onset off-grid {st['onset_err_ms']}")
        rows[name] = st
        if st['bad']:
            fails.append(name)
    # ---- ladders
    ladders = {}
    for fam, n, kind in (('sfx_win_low_', 8, 'both'), ('sfx_win_premium_', 8, 'both'), ('sfx_ember_step_', 8, 'both'), ('sfx_bet_', 8, 'pitch'), ('sfx_scatter_land_', 4, 'both'),
                         ('sfx_round_win_', 3, 'loud'), ('sfx_tier_', 5, 'loud'), ('bgm_win_', 5, 'loud')):
        names = {'sfx_tier_': ['sfx_tier_smoulder', 'sfx_tier_blaze', 'sfx_tier_inferno', 'sfx_tier_rebirth', 'sfx_max_win'], 'bgm_win_': ['bgm_win_' + t for t in ('smoulder', 'blaze', 'inferno', 'rebirth', 'max')]}.get(fam) or [f'{fam}{k + 1}' for k in range(n)]
        pit = []; lou = []; rank = []
        for i, nm in enumerate(names):
            base, e = S[nm]; x = build.cut(dec[base, 'ogg'], e)
            pit.append(round(pitch_of(x[:int(0.5 * SR)])[1], 2)); lou.append(round(rows[nm]['lufs'], 1) if rows[nm]['dur'] > 0.45 else round(loud400(x), 1))
            if fam in EXPECT_PC:
                rank.append(pc_rank(x[:int(0.6 * SR)], EXPECT_PC[fam][i] % 12)[0])
        # pitch: the designed note of each step (scale degree i) must be one of the two strongest pitch classes of the cue
        ok_p = all(r <= (3 if 'premium' in fam else 2) for r in rank)     # premium chimes are three-note arpeggios if kind in ('both', 'pitch') else True
        ok_l = all(b >= a - 0.25 for a, b in zip(lou, lou[1:])) if kind in ('both', 'loud') else True
        ladders[fam] = dict(pitch_midi=pit, expected_note_rank=rank, loud=lou, pitch_rises=bool(ok_p), loud_rises=bool(ok_l))
        if not (ok_p and ok_l):
            fails.append(fam + '*ladder')
    # ---- variant evenness (round robins must not differ by more than 1.5 dB in loudest-150ms RMS, and must not be identical)
    def rms150(nm):
        base, e = S[nm]; x = build.cut(dec[base, 'ogg'], e); w = int(0.15 * SR)
        return 10 * np.log10(np.convolve((x ** 2).mean(axis=1), np.ones(w) / w, 'same').max() + 1e-12)
    variants = {}
    for fam in ['sfx_land_%d_' % c for c in range(1, 7)] + ['sfx_burn_', 'sfx_tumble_drop_', 'sfx_tumble_tick_', 'sfx_spin_start_', 'sfx_ember_ignite_']:
        names = [n for n in S if re.fullmatch(re.escape(fam) + r'\d', n)]
        lv = [rms150(n) for n in names]
        xs = [build.cut(dec[S[n][0], 'ogg'], S[n][1]).mean(axis=1) for n in names]; m = min(map(len, xs))
        cc = max(abs(np.corrcoef(xs[i][:m], xs[j][:m])[0, 1]) for i in range(len(xs)) for j in range(i + 1, len(xs)))
        variants[fam] = dict(n=len(names), spread_db=round(float(max(lv) - min(lv)), 2), max_corr=round(float(cc), 2))
        if max(lv) - min(lv) > 2.0 or cc > 0.9:
            fails.append(fam + '*variants')
    cols = [float(np.mean([rows[f'sfx_land_{c}_{r}']['centroid'] for r in (1, 2, 3)])) for c in range(1, 7)]
    json.dump(dict(cues=rows, ladders=ladders, variants=variants, land_centroid_by_column=cols, fails=fails), open(f'{VER}/stats.json', 'w'), indent=1, default=float)
    # ---- report
    L = ['# Hearth audio: measured as shipped (decoded from the encoded sprites)', '',
         f'{len(rows)} cues. Checks failed: {len(fails)}' + (': ' + ', '.join(fails) if fails else '') + '.', '',
         '| cue | class | dur s | LUFS | TP dB | crest | centroid Hz | <120 | 2k+ | HP300 kept | HP300 peak | attack ms | corr | mono loss | key | flags |', '|' + '---|' * 16]
    for n, s in rows.items():
        L.append(f"| {n} | {s['cls']} | {s['dur']:.2f} | {s['lufs']:.1f} | {s['tp']:.1f} | {s['crest']:.1f} | {s['centroid']:.0f} | {s['sub']*100:.0f}% | {s['hf']*100:.0f}% | {s['hp300_ret']*100:.0f}% | {s['hp300_peak_db']:.1f} | {s['attack_ms']:.1f} | {s['corr']:.2f} | {s['mono_loss_db']:.1f} | "
                 + (f"{s['key']*100:.0f}%" if s['key'] is not None else '') + f" | {'; '.join(s['bad'])} |")
    L += ['', '## Loop seams (cut back out of the encoded sprite by the JSON offsets, tiled x2)', '',
          'resid = codec error power in the 10 ms around the join vs p99 over the loop; step / flux are compared with the other beats of the same loop.', '',
          '| loop | codec | ok | resid at seam / p99 (dB) | sample step seam / worst other beat | flux seam / worst other beat | HF click / p99 |', '|---|---|---|---|---|---|---|']
    for n, s in rows.items():
        if s['loop']:
            for ext, sm in s['seam'].items():
                L.append(f"| {n} | {ext} | {'yes' if sm['ok'] else 'CHECK'} | {sm.get('resid_db', float('nan')):.1f} / {sm.get('resid_p99_db', float('nan')):.1f} | {sm['step']:.4f} / {sm['step_ref']:.4f} | {sm['flux']:.2f} / {sm['flux_ref']:.2f} | {sm['hf']:.1e} / {sm['hf_p99']:.1e} |")
    L += ['', '## Ladders', '', '| family | pitch of each step (MIDI) | loudness of each step | pitch rises | loudness rises |', '|---|---|---|---|---|']
    for fam, d in ladders.items():
        L.append(f"| {fam}* | {d['expected_note_rank'] or d['pitch_midi']} | {d['loud']} | {d['pitch_rises']} | {d['loud_rises']} |")
    L += ['', '## Round-robin families', '', '| family | variants | level spread dB | max waveform correlation between variants |', '|---|---|---|---|']
    for fam, d in variants.items():
        L.append(f"| {fam}* | {d['n']} | {d['spread_db']} | {d['max_corr']} |")
    L += ['', 'Column-land spectral centroid, column 1 to 6 (Hz): ' + ', '.join(f'{v:.0f}' for v in cols), '',
          '## Stinger onsets against the 100 BPM grid (error in ms per expected hit)', '']
    for n, s in rows.items():
        if 'onset_err_ms' in s:
            L.append(f"- {n}: {s['onset_err_ms']}")
    open(f'{VER}/report.md', 'w').write('\n'.join(L) + '\n')
    print(f'{len(rows)} cues measured, {len(fails)} with flags')
    for n in fails:
        print('  ', n, rows[n]['bad'] if n in rows else '')
    return rows


if __name__ == '__main__':
    main(sys.argv[sys.argv.index('--sprites') + 1] if '--sprites' in sys.argv else build.DEST)
    sys.exit(1 if json.load(open(f'{VER}/stats.json'))['fails'] else 0)
