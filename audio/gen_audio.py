"""Crown of Cinders music and sound effects, synthesised in code.

Writes one audio sprite (ogg, m4a, mp3) and its howler sprite map (sounds.json).
Usage: python gen_audio.py <output_dir>
"""
import json, os, subprocess, sys
import numpy as np
from scipy import signal

SR = 44100
rng = np.random.default_rng(1000)


def t(d):
    return np.arange(int(SR * d)) / SR


def hz(n):  # midi note to frequency
    return 440.0 * 2 ** ((n - 69) / 12)


def env(n, a=0.005, d=0.1, s=0.6, r=0.1):
    """ADSR over n samples."""
    a_n, d_n, r_n = int(SR * a), int(SR * d), int(SR * r)
    s_n = max(0, n - a_n - d_n - r_n)
    e = np.concatenate([np.linspace(0, 1, a_n, endpoint=False), np.linspace(1, s, d_n, endpoint=False), np.full(s_n, s), np.linspace(s, 0, r_n)])
    return np.pad(e, (0, max(0, n - len(e))))[:n]


def lp(x, f, order=2):
    return signal.sosfilt(signal.butter(order, min(f, SR * 0.45), 'low', fs=SR, output='sos'), x)


def hp(x, f, order=2):
    return signal.sosfilt(signal.butter(order, f, 'high', fs=SR, output='sos'), x)


def bp(x, lo, hi):
    return signal.sosfilt(signal.butter(2, [lo, hi], 'band', fs=SR, output='sos'), x)


def noise(d):
    return rng.standard_normal(int(SR * d))


def saw(f, d, detune=0.0):
    tt = t(d)
    out = np.zeros_like(tt)
    for k in (-detune, 0, detune) if detune else (0,):
        out += signal.sawtooth(2 * np.pi * f * (1 + k) * tt + rng.uniform(0, 6.28))
    return out / (3 if detune else 1)


def sine(f, d, ph=0.0):
    return np.sin(2 * np.pi * f * t(d) + ph)


def sweep(f0, f1, d, kind='sine'):
    tt = t(d)
    f = f0 * (f1 / f0) ** (tt / d)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) if kind == 'sine' else signal.sawtooth(ph)


def pluck(f, d, bright=3000.0):
    n = int(SR * d)
    x = saw(f, d) * np.exp(-t(d) * 7)
    return lp(x, bright) * env(n, 0.002, 0.05, 0.7, 0.05)


def bell(f, d):
    tt = t(d)
    out = sum(a * np.sin(2 * np.pi * f * r * tt) * np.exp(-tt * dec) for r, a, dec in [(1, 1, 3), (2.76, .5, 5), (5.4, .25, 8), (8.9, .12, 12)])
    return out * env(len(tt), 0.001, 0.02, 1, 0.05)


def pad(notes, d, cutoff=1400.0, detune=0.004):
    n = int(SR * d)
    x = sum(saw(hz(m), d, detune) for m in notes) / len(notes)
    return lp(x, cutoff, 4) * env(n, 0.35, 0.3, 0.85, min(0.6, d * 0.3))


def kick(d=0.35, f0=120, f1=42):
    return sweep(f0, f1, d) * np.exp(-t(d) * 11) * 1.2


def taiko(d=0.5, f=70):
    return (sweep(f * 1.8, f, d) * np.exp(-t(d) * 8) + lp(noise(d), 600) * np.exp(-t(d) * 30) * 0.5)


def hat(d=0.06):
    return hp(noise(d), 7000) * np.exp(-t(d) * 60) * 0.35


def whoosh(d, lo=300, hi=5000, up=True):
    n = int(SR * d)
    x = noise(d)
    out = np.zeros(n)
    steps = 24
    for i in range(steps):  # band sweep in slices
        a, b = i * n // steps, (i + 1) * n // steps
        frac = (i + 0.5) / steps
        c = lo * (hi / lo) ** (frac if up else 1 - frac)
        out[a:b] = bp(x, c * 0.6, c * 1.5)[a:b]
    return out * np.sin(np.pi * np.arange(n) / n) ** 1.5


def reverb(x, d=1.6, mix=0.25):
    ir = noise(d) * np.exp(-t(d) * (6 / d))
    ir = lp(ir, 5000)
    wet = signal.fftconvolve(x, ir)
    wet /= max(1e-9, np.abs(wet).max())
    out = np.pad(x, (0, len(wet) - len(x)))
    return out * (1 - mix) + wet * mix * np.abs(x).max()


def place(buf, x, at, gain=1.0):
    i = int(SR * at)
    j = min(len(buf), i + len(x))
    if j > i:
        buf[i:j] += x[: j - i] * gain


def norm(x, peak=0.9):
    return x / max(1e-9, np.abs(x).max()) * peak


def fade(x, a=0.004, r=0.02):
    x = x.copy()
    a_n, r_n = int(SR * a), int(SR * r)
    x[:a_n] *= np.linspace(0, 1, a_n)
    x[-r_n:] *= np.linspace(1, 0, r_n)
    return x


def loopable(render, length):
    """Renders past the loop point and folds the tail back onto the start."""
    x = render(length)
    n = int(SR * length)
    out = x[:n].copy()
    tail = x[n:]
    out[: len(tail)] += tail[:n]
    return out


# ---------------------------------------------------------------- sound effects
def sfx_btn():
    return norm(bp(noise(0.05), 1500, 6000) * np.exp(-t(0.05) * 90) + sine(1400, 0.05) * np.exp(-t(0.05) * 70) * 0.6, 0.5)


def sfx_spin():
    return norm(whoosh(0.4, 250, 3500) + sweep(180, 520, 0.4) * np.exp(-t(0.4) * 6) * 0.25, 0.55)


def sfx_reel_stop():
    return norm(sweep(140, 55, 0.14) * np.exp(-t(0.14) * 28) + bp(noise(0.14), 900, 3500) * np.exp(-t(0.14) * 90) * 0.4, 0.6)


def sfx_scatter_land():
    x = np.zeros(int(SR * 0.9))
    for i, m in enumerate((74, 81, 86)):
        place(x, bell(hz(m), 0.8), i * 0.035, 0.6)
    place(x, kick(0.25, 160, 50), 0, 0.6)
    return norm(reverb(x, 0.8, 0.2), 0.8)


def sfx_wild_land():
    x = np.zeros(int(SR * 0.8))
    place(x, whoosh(0.5, 400, 6000), 0, 0.7)
    place(x, bell(hz(79), 0.6), 0.12, 0.5)
    place(x, bell(hz(86), 0.6), 0.2, 0.4)
    return norm(reverb(x, 0.7, 0.2), 0.8)


def sfx_win():
    x = np.zeros(int(SR * 0.6))
    for i, m in enumerate((62, 69, 74, 77)):
        place(x, pluck(hz(m), 0.4, 4500), i * 0.06, 0.7)
        place(x, bell(hz(m + 12), 0.4), i * 0.06, 0.2)
    return norm(reverb(x, 0.6, 0.18), 0.7)


def sfx_explode():
    d = 0.45
    crackle = hp(noise(d), 2500) * (rng.random(int(SR * d)) > 0.985) * 6
    body = lp(noise(d), 1800) * np.exp(-t(d) * 12)
    return norm(body + lp(crackle, 6000) * np.exp(-t(d) * 6) * 0.5 + sweep(200, 60, d) * np.exp(-t(d) * 14) * 0.7, 0.7)


def sfx_ember():
    d = 0.3
    sizzle = hp(noise(d), 4000) * np.exp(-t(d) * 14) * 0.5
    blip = sweep(520, 1560, 0.16) * np.exp(-t(0.16) * 16)
    x = sizzle.copy()
    place(x, blip, 0.0, 0.8)
    place(x, bell(hz(86), 0.25), 0.03, 0.35)
    return norm(x, 0.6)


def sfx_phoenix():
    x = np.zeros(int(SR * 1.8))
    place(x, whoosh(1.1, 200, 8000), 0, 1.0)
    place(x, sweep(300, 2400, 0.9, 'saw') * env(int(SR * 0.9), 0.3, 0.2, 0.7, 0.3) * 0.25, 0.05)
    for i, m in enumerate((62, 66, 69, 74, 78)):
        place(x, pad([m, m + 12], 1.2, 3200), 0.15 + i * 0.05, 0.3)
    place(x, taiko(0.7, 55), 0.75, 1.0)
    place(x, bell(hz(86), 1.0), 0.78, 0.5)
    return norm(reverb(lp(x, 9000), 1.4, 0.3), 0.9)


def sfx_trigger():
    x = np.zeros(int(SR * 2.0))
    place(x, whoosh(0.8, 200, 6000), 0, 0.6)
    for i, (m, at) in enumerate(((62, 0.0), (65, 0.18), (69, 0.36), (74, 0.54))):
        place(x, pluck(hz(m), 0.5, 5000), at, 0.7)
        place(x, bell(hz(m + 12), 0.7), at, 0.3)
    place(x, pad([50, 62, 65, 69, 74], 1.2, 2600), 0.7, 0.9)
    place(x, taiko(0.7, 50), 0.7, 1.0)
    return norm(reverb(x, 1.4, 0.28), 0.9)


def sfx_retrigger():
    x = np.zeros(int(SR * 1.0))
    for i, m in enumerate((69, 74, 77, 81)):
        place(x, pluck(hz(m), 0.4, 5000), i * 0.08, 0.7)
        place(x, bell(hz(m + 12), 0.5), i * 0.08, 0.3)
    return norm(reverb(x, 0.9, 0.25), 0.8)


def sfx_transition():
    x = whoosh(1.0, 150, 7000) + lp(noise(1.0), 400) * np.sin(np.pi * t(1.0)) * 0.5
    return norm(reverb(x, 0.8, 0.2), 0.75)


def sfx_bigwin_start():
    x = np.zeros(int(SR * 1.6))
    place(x, taiko(0.8, 48), 0, 1.2)
    place(x, pad([50, 57, 62, 66, 69], 1.4, 3000), 0, 0.9)
    place(x, bell(hz(81), 1.2), 0.02, 0.4)
    place(x, hp(noise(0.9), 5000) * np.exp(-t(0.9) * 5) * 0.3, 0)
    return norm(reverb(x, 1.3, 0.3), 0.9)


def sfx_countup():  # loop
    d = 1.0
    x = np.zeros(int(SR * d))
    notes = (86, 90, 93, 98, 93, 90, 86, 81)
    for i in range(16):
        place(x, bell(hz(notes[i % 8]), 0.06) * 0.6, i * d / 16)
        place(x, hat(0.03), i * d / 16, 0.5)
    return norm(x, 0.35)


def sfx_win_end():
    x = np.zeros(int(SR * 1.3))
    place(x, pad([50, 62, 66, 69, 74], 1.1, 3500), 0, 1.0)
    place(x, taiko(0.6, 55), 0, 0.9)
    for i, m in enumerate((74, 78, 81, 86)):
        place(x, bell(hz(m), 0.9), i * 0.03, 0.3)
    return norm(reverb(x, 1.2, 0.3), 0.85)


def sfx_anticipation():  # loop
    d = 2.0
    tt = t(d)
    trem = 0.6 + 0.4 * np.sin(2 * np.pi * 12 * tt)
    x = lp(saw(hz(50), d, 0.006) + saw(hz(57), d, 0.006), 1500)
    x = x * trem + hp(noise(d), 6000) * 0.08 * trem
    return norm(x, 0.4)


# ---------------------------------------------------------------- music
def music_main(length):
    """Slow, smouldering throne hall. D minor, 84 BPM, 8 bars."""
    bpm = 84
    beat = 60 / bpm
    bar = beat * 4
    bars = int(round(length / bar))
    x = np.zeros(int(SR * (length + 3)))
    chords = [(38, [62, 65, 69]), (34, [58, 62, 65]), (43, [58, 62, 67]), (45, [61, 64, 69]),
              (38, [62, 65, 69, 72]), (41, [60, 65, 69]), (34, [58, 62, 65, 69]), (45, [57, 61, 64, 67])]
    arp_rng = np.random.default_rng(5)
    for b in range(bars):
        root, ch = chords[b % len(chords)]
        at = b * bar
        place(x, pad(ch, bar * 1.15, 1100), at, 0.5)
        place(x, lp(saw(hz(root), bar, 0.003), 220, 4) * env(int(SR * bar), 0.2, 0.3, 0.8, 0.5), at, 0.55)
        # harp-like arpeggio in eighths with a little air
        notes = ch + [ch[0] + 12, ch[1] + 12]
        for e in range(8):
            if e in (0, 2, 3, 5, 6) or arp_rng.random() < 0.3:
                place(x, pluck(hz(notes[(e * 2 + b) % len(notes)] + 12), 0.9, 2600), at + e * beat / 2, 0.22)
        # heartbeat pulse and far-off drum
        place(x, kick(0.4, 90, 38), at, 0.55)
        place(x, kick(0.4, 90, 38), at + beat * 2.5, 0.35)
        if b % 2 == 1:
            place(x, taiko(0.8, 46), at + beat * 3.5, 0.35)
        for e in range(8):
            place(x, hat(0.04), at + e * beat / 2 + beat / 4, 0.12 if e % 2 else 0.06)
        # slow bell melody every other bar
        if b % 2 == 0:
            mel = [(ch[2] + 12, 0), (ch[1] + 12, 1.5), (ch[2] + 12, 3)]
            for m, off in mel:
                place(x, bell(hz(m), 1.6), at + off * beat, 0.16)
    n = int(SR * (length + 3))
    x[:n] += lp(noise(length + 3), 500)[:n] * 0.012  # hearth rumble
    return reverb(x[: int(SR * (length + 1.2))], 2.0, 0.3)


def music_feature(length):
    """Free spins: driving drums and ostinato. D minor, 126 BPM, 16 bars."""
    bpm = 126
    beat = 60 / bpm
    bar = beat * 4
    bars = int(round(length / bar))
    x = np.zeros(int(SR * (length + 3)))
    chords = [(38, [62, 65, 69]), (38, [62, 65, 69]), (34, [58, 62, 65]), (36, [60, 64, 67]),
              (38, [62, 65, 69]), (41, [60, 65, 69]), (43, [58, 62, 67]), (45, [61, 64, 69])]
    for b in range(bars):
        root, ch = chords[b % len(chords)]
        at = b * bar
        place(x, pad([n for n in ch] + [ch[0] + 12], bar * 1.05, 2400, 0.006), at, 0.42)
        for s in range(16):  # sixteenth-note ostinato
            st = at + s * beat / 4
            note = ch[(s * 3) % 3] + (12 if s % 4 == 2 else 0)
            place(x, pluck(hz(note), 0.16, 3800), st, 0.2 if s % 2 else 0.28)
            if s % 2 == 0:
                place(x, lp(saw(hz(root), beat / 2), 500, 4) * env(int(SR * beat / 2), 0.005, 0.08, 0.5, 0.05), st, 0.5)
            place(x, hat(0.035), st, 0.16 if s % 4 == 2 else 0.07)
        for q in range(4):
            place(x, kick(0.3, 130, 45), at + q * beat, 0.8)
        place(x, taiko(0.5, 60), at + beat * 1.5, 0.45)
        place(x, taiko(0.5, 52), at + beat * 3.5, 0.5)
        place(x, taiko(0.4, 75), at + beat * 3.75, 0.35)
        mel = [(ch[2] + 12, 0, 1.5), (ch[1] + 12, 1.5, 0.5), (ch[2] + 12, 2, 1), (ch[0] + 24, 3, 1)] if b % 2 == 0 else [(ch[1] + 12, 0, 2), (ch[0] + 12, 2, 2)]
        for m, off, dur in mel:
            d = dur * beat
            lead = lp(saw(hz(m), d, 0.005), 2800, 4) * env(int(SR * d), 0.03, 0.1, 0.8, 0.08)
            place(x, lead, at + off * beat, 0.22)
    return reverb(x[: int(SR * (length + 1.0))], 1.4, 0.22)


def music_bigwin(length):
    """Big win: bright D major fanfare loop. 132 BPM, 4 bars."""
    bpm = 132
    beat = 60 / bpm
    bar = beat * 4
    bars = int(round(length / bar))
    x = np.zeros(int(SR * (length + 3)))
    chords = [(38, [62, 66, 69]), (43, [62, 67, 71]), (45, [61, 64, 69]), (38, [62, 66, 69, 74])]
    for b in range(bars):
        root, ch = chords[b % len(chords)]
        at = b * bar
        place(x, pad(ch + [ch[0] + 12], bar * 1.05, 3200, 0.006), at, 0.5)
        for s in range(16):
            st = at + s * beat / 4
            place(x, bell(hz(ch[s % len(ch)] + 12 + (12 if s % 8 >= 4 else 0)), 0.3), st, 0.14)
            place(x, hat(0.03), st, 0.12)
            if s % 2 == 0:
                place(x, lp(saw(hz(root), beat / 2), 600, 4) * env(int(SR * beat / 2), 0.005, 0.08, 0.5, 0.05), st, 0.5)
        for q in range(4):
            place(x, kick(0.3, 130, 45), at + q * beat, 0.8)
            place(x, taiko(0.3, 80), at + q * beat + beat / 2, 0.3)
    return reverb(x[: int(SR * (length + 1.0))], 1.3, 0.22)


def main(out_dir):
    os.makedirs(out_dir, exist_ok=True)
    beat_main, beat_feat, beat_win = 60 / 84, 60 / 126, 60 / 132
    tracks = [
        ('bgm_main', norm(loopable(music_main, beat_main * 4 * 16), 0.62), True),
        ('bgm_feature', norm(loopable(music_feature, beat_feat * 4 * 16), 0.66), True),
        ('bgm_bigwin', norm(loopable(music_bigwin, beat_win * 4 * 4), 0.66), True),
        ('sfx_countup', sfx_countup(), True),
        ('sfx_anticipation', sfx_anticipation(), True),
    ]
    for name in ['sfx_btn', 'sfx_spin', 'sfx_reel_stop', 'sfx_scatter_land', 'sfx_wild_land', 'sfx_win', 'sfx_explode', 'sfx_ember',
                 'sfx_phoenix', 'sfx_trigger', 'sfx_retrigger', 'sfx_transition', 'sfx_bigwin_start', 'sfx_win_end']:
        tracks.append((name, fade(globals()[name]()), False))

    sprite, config, parts, pos = {}, {}, [], 0
    for name, x, loop in tracks:
        x = np.clip(x, -1, 1)
        sprite[name] = [round(pos / SR * 1000, 3), round(len(x) / SR * 1000, 3)] + ([True] if loop else [])
        config[name] = {'volume': 1}
        gap = int(SR * 1.0) + (-(pos + len(x)) % SR)  # one second of silence, aligned to a whole second
        parts += [x, np.zeros(gap)]
        pos += len(x) + gap
    mono = np.concatenate(parts)
    pcm = (np.stack([mono, mono], axis=1) * 32767).astype('<i2').tobytes()
    raw = os.path.join(out_dir, 'sounds.raw')
    open(raw, 'wb').write(pcm)
    base = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 's16le', '-ar', str(SR), '-ac', '2', '-i', raw]
    subprocess.run(base + ['-c:a', 'libvorbis', '-q:a', '6', os.path.join(out_dir, 'sounds.ogg')], check=True)
    subprocess.run(base + ['-c:a', 'aac', '-b:a', '192k', os.path.join(out_dir, 'sounds.m4a')], check=True)
    subprocess.run(base + ['-c:a', 'libmp3lame', '-b:a', '192k', os.path.join(out_dir, 'sounds.mp3')], check=True)
    os.remove(raw)
    json.dump({'src': ['./assets/audio/sounds.ogg', './assets/audio/sounds.m4a', './assets/audio/sounds.mp3'], 'sprite': sprite, 'config': config},
              open(os.path.join(out_dir, 'sounds.json'), 'w'), indent=1)
    print('audio written', round(pos / SR, 1), 'seconds', {k: v[1] for k, v in sprite.items()})


if __name__ == '__main__':
    main(sys.argv[1])
