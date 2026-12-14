"""Sample-based rendering toolkit for the Crown of Cinders "hearth" audio set.
Samples live outside the repo: set HEARTH_AUDIO_WORK (default /home/user/work/audio); fetch.sh fills it."""
import os, re, json, glob, hashlib, subprocess, math
from fractions import Fraction
import numpy as np, soundfile as sf
from scipy import signal
import pyloudnorm as pyln
from pedalboard import Pedalboard, Compressor, Limiter, HighpassFilter, LowpassFilter, HighShelfFilter, LowShelfFilter, PeakFilter, Gain

SR = 44100
ROOT = os.environ.get('HEARTH_AUDIO_WORK', '/home/user/work/audio')
OUT = ROOT + '/out'
SRC = ROOT + '/src'
VSCO = SRC + '/vsco'
VCSL = SRC + '/vcsl'
CACHE = ROOT + '/cache'
rng = np.random.default_rng(7)
NOTE = {'C': 0, 'C#': 1, 'D': 2, 'D#': 3, 'E': 4, 'F': 5, 'F#': 6, 'G': 7, 'G#': 8, 'A': 9, 'A#': 10, 'B': 11}


def n2m(s):
    m = re.fullmatch(r'([A-Ga-g])([#b]?)(-?\d)', s)
    v = NOTE[m.group(1).upper()] + (1 if m.group(2) == '#' else -1 if m.group(2) == 'b' else 0)
    return v + 12 * (int(m.group(3)) + 1)


def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def db(x):
    return 10 ** (x / 20)


def load(path):
    x, sr = sf.read(path, dtype='float32', always_2d=True)
    if x.shape[1] == 1:
        x = np.repeat(x, 2, axis=1)
    x = x[:, :2]
    if sr != SR:
        fr = Fraction(SR, sr).limit_denominator(1000)
        x = signal.resample_poly(x, fr.numerator, fr.denominator, axis=0)
    return x.astype(np.float32)


def trim_start(x, thr_db=-38, pre=0.003):
    env = np.abs(x).max(axis=1)
    pk = env.max() + 1e-9
    idx = np.argmax(env > pk * db(thr_db))
    return x[max(0, idx - int(pre * SR)):]


def detect_f0(x, lo=25, hi=2500):
    """Autocorrelation pitch estimate (Hz) from a steady segment; None if unsure."""
    m = x.mean(axis=1)
    n = len(m)
    a = int(min(n * 0.25, 0.25 * SR)); seg = m[a:a + int(0.37 * SR)]
    if len(seg) < 4096:
        seg = m[:min(n, 16384)]
    seg = seg - seg.mean()
    if np.abs(seg).max() < 1e-5:
        return None
    seg = seg * np.hanning(len(seg))
    f = np.fft.rfft(seg, 1 << int(np.ceil(np.log2(len(seg) * 2))))
    ac = np.fft.irfft(np.abs(f) ** 2)
    ac /= ac[0] + 1e-12
    lo_l, hi_l = int(SR / hi), min(int(SR / lo), len(ac) // 2 - 1)
    seg_ac = ac[lo_l:hi_l]
    if len(seg_ac) < 3:
        return None
    pk = seg_ac.max()
    if pk < 0.3:
        return None
    # first peak that is within 90% of the best (avoids octave-down errors)
    cand = np.where((seg_ac[1:-1] > seg_ac[:-2]) & (seg_ac[1:-1] >= seg_ac[2:]) & (seg_ac[1:-1] > 0.9 * pk))[0]
    if len(cand) == 0:
        return None
    i = cand[0] + 1 + lo_l
    y0, y1, y2 = ac[i - 1], ac[i], ac[i + 1]
    d = 0.5 * (y0 - y2) / (y0 - 2 * y1 + y2 + 1e-12)
    return SR / (i + d)


def pitch_shift(x, semis):
    if abs(semis) < 0.005:
        return x
    ratio = 2 ** (semis / 12)  # play faster by ratio
    n_out = int(len(x) / ratio)
    pos = np.arange(n_out) * ratio
    if ratio > 1.0:  # mild anti-alias when shifting up
        sos = signal.butter(6, min(0.98, 0.92 / ratio), output='sos')
        x = signal.sosfilt(sos, x, axis=0)
    i = np.floor(pos).astype(np.int64); fr = (pos - i).astype(np.float32)[:, None]
    i1 = np.minimum(i + 1, len(x) - 1)
    return (x[i] * (1 - fr) + x[i1] * fr).astype(np.float32)


_smp = {}


def sample(path, trim=True):
    k = (path, trim)
    if k not in _smp:
        x = load(path)
        _smp[k] = trim_start(x) if trim else x
    return _smp[k]


class Inst:
    """Multisampled pitched instrument from a folder of note-named WAVs."""

    def __init__(self, name, pattern, tune=True, f_lo=25, f_hi=2500, norm=True, force_oct=None):
        self.name = name
        files = sorted(glob.glob(pattern))
        assert files, pattern
        cf = f'{CACHE}/{name}.json'
        meta = json.load(open(cf)) if os.path.exists(cf) else {}
        self.zones = {}
        dirty = False
        rows = []
        for p in files:
            stem = os.path.basename(p)[:-4]
            mm = re.search(r'(?:^|_)([A-Ga-g]#?)(-?\d)(?:_|$)', stem)
            if not mm:
                continue
            named = NOTE[mm.group(1).upper()] + 12 * (int(mm.group(2)) + 1)
            if p not in meta or 'epk' not in meta[p]:
                x = sample(p)
                f0 = detect_f0(x, f_lo, f_hi)
                rms = float(np.sqrt((x[:int(SR * 0.6)] ** 2).mean()))
                w = int(0.015 * SR); e2 = np.convolve((x ** 2).mean(axis=1), np.ones(w) / w, 'same')
                meta[p] = {'f0': f0, 'rms': rms, 'peak': float(np.abs(x).max()), 'epk': float(np.sqrt(e2.max()))}
                dirty = True
            f0 = meta[p]['f0']
            det = 69 + 12 * math.log2(f0 / 440) if f0 else None
            rows.append((p, named, det))
        # the libraries name octaves inconsistently with MIDI; take the majority octave offset
        octs = [round((d - n) / 12) for _, n, d in rows if d is not None and abs(d - n - 12 * round((d - n) / 12)) < 0.6]
        maj = max(set(octs), key=octs.count) if (octs and tune) else 0
        if force_oct is not None:
            maj = force_oct
        self.octave_offset = maj
        for p, named, det in rows:
            midi = float(named + 12 * maj)
            if tune and det is not None:
                fine = det - named - 12 * round((det - named) / 12)
                if abs(fine) < 0.45:
                    midi += fine
            self.zones.setdefault(round(midi), []).append((meta[p]['rms'], p, midi, max(meta[p]['epk'] * 3.0, meta[p]['peak'] * 0.5)))
        if dirty:
            json.dump(meta, open(cf, 'w'))
        for k in self.zones:
            self.zones[k].sort()
        self.keys = sorted(self.zones)
        self.t50 = {}
        self.lead = 0.045  # seconds of natural attack kept before the 50% point
        self.norm = norm
        self.rr = 0

    def note(self, midi, dur, vel=0.8, attack=0.0, release=0.15, offset=0.0, detune=0.0):
        """Return stereo array of length dur+release. vel 0..1 selects layer and gain."""
        k = min(self.keys, key=lambda z: abs(z - midi))
        layers = self.zones[k]
        # layers sorted by rms; group distinct loudness, choose by vel, rotate round robins
        li = min(len(layers) - 1, int(vel * len(layers)))
        self.rr += 1
        # round robin among neighbours with similar level
        near = [l for l in layers if abs(20 * np.log10(l[0] / layers[li][0])) < 3.0]
        rms, path, smidi, peak = near[self.rr % len(near)]
        x = sample(path)
        if path not in self.t50:
            e = np.abs(x[:int(1.5 * SR)]).max(axis=1); w = int(0.02 * SR)
            es = np.convolve(e, np.ones(w) / w, 'same')
            self.t50[path] = float(np.argmax(es > 0.5 * es.max())) / SR
        # slow sample attacks make notes speak late: skip into the sample so 50% level lands ~lead after note-on
        skip = max(0.0, self.t50[path] - self.lead) + offset
        if skip > 0.002:
            x = x[int(skip * SR):].copy()
            a = min(len(x), int(0.03 * SR)); x[:a] *= np.linspace(0, 1, a)[:, None]
        x = pitch_shift(x, midi - smidi + detune)
        n = int((dur + release) * SR)
        x = x[:n].copy()
        if self.norm:
            x = x / (peak + 1e-9)
        if len(x) < n:
            r = min(len(x), int(0.03 * SR))
            x[-r:] *= np.linspace(1, 0, r)[:, None]
        else:
            r = int(release * SR)
            x[-r:] *= (np.cos(np.linspace(0, np.pi, r)) * 0.5 + 0.5)[:, None]
        if attack:
            a = min(len(x), int(attack * SR))
            x[:a] *= (np.linspace(0, 1, a) ** 1.5)[:, None]
        return x * (0.25 + 0.75 * vel)


def one(path, gain=1.0, semis=0.0, dur=None, release=0.05, norm=True, trim=True, offset=0.0):
    x = sample(path, trim)
    if offset:
        x = x[int(offset * SR):]
    x = pitch_shift(x, semis)
    if norm:
        x = x / (np.abs(x).max() + 1e-9)
    if dur:
        x = x[:int(dur * SR)].copy()
        r = min(len(x), int(release * SR))
        x[-r:] *= np.linspace(1, 0, r)[:, None]
    return x * gain


class Track:
    def __init__(self, seconds):
        self.b = np.zeros((int(seconds * SR), 2), dtype=np.float32)

    def add(self, x, at, gain=1.0, pan=0.0):
        i = int(round(at * SR))
        if i < 0:
            x = x[-i:]; i = 0
        n = min(len(x), len(self.b) - i)
        if n <= 0:
            return
        l = math.cos((pan + 1) * math.pi / 4) * 1.414; r = math.sin((pan + 1) * math.pi / 4) * 1.414
        if x.ndim == 1:
            x = np.stack([x, x], axis=1)
        self.b[i:i + n, 0] += x[:n, 0] * gain * l
        self.b[i:i + n, 1] += x[:n, 1] * gain * r


def make_ir(rt60=2.6, predelay=0.02, bright=6000, seed=3, length=None, early=True):
    """Synthetic stereo hall impulse response (decorrelated filtered noise + early reflections)."""
    r = np.random.default_rng(seed)
    n = int((length or rt60 * 1.3) * SR)
    t = np.arange(n) / SR
    out = np.zeros((n + int(predelay * SR), 2), dtype=np.float32)
    for ch in range(2):
        noise = r.standard_normal(n)
        # frequency dependent decay: 3 bands
        bands = [(None, 400, rt60 * 1.15), (400, 2500, rt60), (2500, bright, rt60 * 0.55), (bright, None, rt60 * 0.25)]
        y = np.zeros(n)
        for lo, hi, rt in bands:
            if lo is None:
                sos = signal.butter(2, hi, 'low', fs=SR, output='sos')
            elif hi is None:
                sos = signal.butter(2, lo, 'high', fs=SR, output='sos')
            else:
                sos = signal.butter(2, [lo, hi], 'band', fs=SR, output='sos')
            y += signal.sosfilt(sos, noise) * np.exp(-6.908 * t / rt)
        # diffuse build-up
        y *= 1 - np.exp(-t / 0.012)
        if early:
            for k in range(9):
                d = int(r.uniform(0.004, 0.07) * SR)
                y[d] += r.choice([-1, 1]) * 6.0 * 0.75 ** k
        out[int(predelay * SR):, ch] = y
    out /= np.sqrt((out ** 2).sum(axis=0)).max()
    return out


def conv(x, ir):
    return np.stack([signal.fftconvolve(x[:, c], ir[:, c]) for c in range(2)], axis=1).astype(np.float32)


def fx(x, *plugins):
    return Pedalboard(list(plugins))(x.T.astype(np.float32), SR, reset=True).T


def hp(x, f, order=2):
    return signal.sosfilt(signal.butter(order, f, 'high', fs=SR, output='sos'), x, axis=0).astype(np.float32)


def lp(x, f, order=2):
    return signal.sosfilt(signal.butter(order, min(f, SR * 0.45), 'low', fs=SR, output='sos'), x, axis=0).astype(np.float32)


def bp(x, lo, hi, order=2):
    return signal.sosfilt(signal.butter(order, [lo, hi], 'band', fs=SR, output='sos'), x, axis=0).astype(np.float32)


def width(x, w):
    m = (x[:, 0] + x[:, 1]) / 2; s = (x[:, 0] - x[:, 1]) / 2 * w
    return np.stack([m + s, m - s], axis=1)


def mono_below(x, f=120):
    """Keep bass mono for small speakers / phase safety."""
    low = lp(x, f, 4); high = x - low
    lm = low.mean(axis=1, keepdims=True)
    return (high + lm).astype(np.float32)


def env_follow(x, attack=0.005, release=0.18):
    e = np.abs(x).max(axis=1)
    a = math.exp(-1 / (attack * SR)); r = math.exp(-1 / (release * SR))
    # block-wise fast approximation
    hop = 64
    eb = np.maximum.reduceat(e, np.arange(0, len(e), hop))
    out = np.zeros_like(eb); s = 0.0
    ah, rh = a ** hop, r ** hop
    for i, v in enumerate(eb):
        s = ah * s + (1 - ah) * v if v > s else rh * s + (1 - rh) * v
        out[i] = s
    return np.repeat(out, hop)[:len(e)]


def duck(x, key, depth_db=4.0, thr=0.08):
    e = env_follow(key)
    g = 1 - (1 - db(-depth_db)) * np.clip(e / (e.max() + 1e-9) / max(thr, 1e-3) * thr * 3, 0, 1)
    return x * g[:len(x), None]


def limiter(x, ceiling_db=-1.0, look=0.004, release=0.12):
    """Look-ahead brickwall limiter (no make-up gain), operating on 4x-oversampled peak estimate."""
    from scipy.ndimage import minimum_filter1d, uniform_filter1d
    c = db(ceiling_db)
    up = signal.resample_poly(x, 4, 1, axis=0)
    pk = np.abs(up).max(axis=1).reshape(-1, 4).max(axis=1) if len(up) == 4 * len(x) else np.abs(x).max(axis=1)
    g = np.minimum(1.0, c / np.maximum(pk, 1e-9))
    n = max(3, int(look * SR))
    g = minimum_filter1d(g, size=2 * n + 1)
    # release: exponential recovery, computed block-wise
    hop = 32
    gb = np.minimum.reduceat(g, np.arange(0, len(g), hop))
    r = math.exp(-hop / (release * SR)); s = 1.0; ob = np.empty_like(gb)
    for i, v in enumerate(gb):
        s = v if v < s else 1 - (1 - s) * r
        s = min(s, 1.0) if v >= s else v
        ob[i] = s
    g2 = np.minimum(np.repeat(ob, hop)[:len(g)], g)
    g2 = uniform_filter1d(minimum_filter1d(g2, size=n + 1), size=n + 1)
    return (x * g2[:, None]).astype(np.float32)


def lufs(x):
    m = pyln.Meter(SR)
    if len(x) < SR * 0.45:
        x = np.concatenate([x, np.zeros((int(SR * 0.45) - len(x), 2), dtype=x.dtype)])
    return m.integrated_loudness(x.astype(np.float64))


def true_peak_db(x):
    y = signal.resample_poly(x, 4, 1, axis=0)
    return 20 * np.log10(np.abs(y).max() + 1e-12)


def master(x, target_lufs=-16.0, ceiling_db=-1.0, comp=True, hpf=38):
    y = hp(x, hpf, 4)
    y = mono_below(y, 110)
    y = fx(y, LowShelfFilter(cutoff_frequency_hz=90, gain_db=-2.5), PeakFilter(cutoff_frequency_hz=260, gain_db=-1.5, q=0.7), HighShelfFilter(cutoff_frequency_hz=4500, gain_db=3.0))
    if comp:
        y = fx(y, Compressor(threshold_db=-18, ratio=2.0, attack_ms=30, release_ms=250))
    for _ in range(3):
        g = target_lufs - lufs(y)
        y = y * db(g)
        y = limiter(y, ceiling_db - 0.2)
    tp = true_peak_db(y)
    if tp > ceiling_db:
        y = y * db(ceiling_db - tp)
    return y.astype(np.float32)


def sfx_master(x, peak_db=-3.0, target_lufs=None, fade_out=0.02, fade_in=0.001):
    y = hp(x, 35, 2)
    y = mono_below(y, 110)
    # trim trailing silence
    e = np.abs(y).max(axis=1)
    idx = np.where(e > db(-62) * e.max())[0]
    y = y[:idx[-1] + int(0.02 * SR)] if len(idx) else y
    a = max(1, int(fade_in * SR)); r = min(len(y), int(fade_out * SR))
    y[:a] *= np.linspace(0, 1, a)[:, None]; y[-r:] *= np.linspace(1, 0, r)[:, None]
    y = y / (np.abs(y).max() + 1e-9) * db(peak_db + 2)
    y = limiter(y, peak_db, release=0.06)
    if target_lufs is not None and len(y) > SR * 0.45:
        g = min(0, target_lufs - lufs(y)); y = y * db(g)
    tp = true_peak_db(y)
    if tp > peak_db + 0.5:
        y *= db(peak_db + 0.5 - tp)
    y[:a] *= np.linspace(0, 1, a)[:, None]; y[-r:] *= np.linspace(1, 0, r)[:, None]
    return y.astype(np.float32)


def write(name, x, outdir=None):
    outdir = outdir or OUT
    os.makedirs(outdir, exist_ok=True)
    p = f'{outdir}/{name}.wav'
    sf.write(p, x, SR, subtype='PCM_24')
    return p


def noise(n, color=0.0, seed=None):
    r = np.random.default_rng(seed) if seed is not None else rng
    x = r.standard_normal((n, 2)).astype(np.float32)
    return x


def crackle(dur, rate=25, seed=1, lo=1500, hi=9000):
    """Fire crackle: sparse band-limited clicks with random level + pan."""
    r = np.random.default_rng(seed)
    n = int(dur * SR)
    out = np.zeros((n, 2), dtype=np.float32)
    k = r.poisson(rate * dur)
    for _ in range(k):
        i = r.integers(0, n - 400)
        ln = r.integers(20, 300)
        f = r.uniform(lo, hi)
        t = np.arange(ln) / SR
        c = np.sin(2 * np.pi * f * t + r.uniform(0, 6)) * np.exp(-t * r.uniform(200, 1500)) * r.standard_normal(ln)
        a = r.uniform(0.05, 1) ** 2.5
        p = r.uniform(0, 1)
        out[i:i + ln, 0] += c * a * math.sqrt(1 - p); out[i:i + ln, 1] += c * a * math.sqrt(p)
    return out


# ---------------------------------------------------------------- production-phase additions
os.makedirs(CACHE, exist_ok=True)


def sat(x, drive_db=3.0, mix=1.0):
    """Gentle tape-style saturation: pre-emphasised tanh, level-compensated."""
    g = db(drive_db)
    pk = np.percentile(np.abs(x), 99.9) + 1e-9
    y = np.tanh(x / pk * g * 0.7) * pk / (g * 0.7)
    y = y * (np.sqrt((x ** 2).mean()) / (np.sqrt((y ** 2).mean()) + 1e-12))
    return (x * (1 - mix) + y * mix).astype(np.float32)


def chorus(x, voices=3, depth_ms=6.0, base_ms=14.0, seed=0, mix=0.6):
    """Ensemble chorus: modulated delay lines, alternately panned."""
    r = np.random.default_rng(seed); n = len(x); t = np.arange(n) / SR
    out = x * (1 - mix * 0.5)
    for v in range(voices):
        rate = r.uniform(0.15, 0.6); ph = r.uniform(0, 6.28)
        d = (base_ms + v * 5 + depth_ms * np.sin(2 * np.pi * rate * t + ph)) * SR / 1000
        pos = np.clip(np.arange(n) - d, 0, n - 1); i = pos.astype(np.int64); fr = (pos - i)[:, None].astype(np.float32)
        y = x[i] * (1 - fr) + x[np.minimum(i + 1, n - 1)] * fr
        pan = (-1) ** v * 0.6
        y = np.stack([y[:, 0] * (1 - max(0, pan)), y[:, 1] * (1 + min(0, pan))], axis=1)
        out = out + y * (mix / voices)
    return out.astype(np.float32)


VOWELS = {
    'oo': [(340, 0, 5), (820, -9, 7), (2400, -22, 8)],
    'oh': [(450, 0, 5), (820, -5, 7), (2650, -18, 8)],
    'ah': [(700, 0, 5), (1120, -4, 7), (2650, -13, 9), (3300, -18, 9)],
    'eh': [(520, 0, 5), (1750, -8, 8), (2500, -12, 9)],
}


def vowel(x, v='ah', body=0.25):
    """Parallel formant filter bank: turns a rich ensemble sustain into a wordless 'voice' pad."""
    y = np.zeros_like(x)
    for f, gdb, q in VOWELS[v]:
        sos = signal.butter(1, [f / (1 + 0.5 / q), f * (1 + 0.5 / q)], 'band', fs=SR, output='sos')
        y += signal.sosfilt(sos, signal.sosfilt(sos, x, axis=0), axis=0) * db(gdb) * 3.0
    return (y + lp(x, 500, 1) * body).astype(np.float32)


def vowel_morph(x, a='oo', b='ah', rate=0.11, phase=0.0):
    t = np.arange(len(x)) / SR
    m = (0.5 + 0.5 * np.sin(2 * np.pi * rate * t + phase))[:, None].astype(np.float32)
    return vowel(x, a) * (1 - m) + vowel(x, b) * m


def to_mono(x):
    m = x.mean(axis=1, keepdims=True)
    return np.repeat(m, 2, axis=1).astype(np.float32)


def xfade_loop(x, n, xf):
    """Make a sustained texture loop: take n+xf samples, equal-power crossfade the overhang onto the head."""
    assert len(x) >= n + xf
    t = np.linspace(0, np.pi / 2, xf)[:, None]
    y = x[:n].copy()
    y[:xf] = x[:xf] * np.sin(t) + x[n:n + xf] * np.cos(t)
    return y.astype(np.float32)


def grains(sources, dur, rate, seed=0, glen=(0.004, 0.05), pitch=(-12, 12), power=2.5, decay=(60, 900), lo=None, hi=None, pan_w=1.0, dens=None):
    """Granular cloud from real recordings: random short windowed grains, random pitch/level/pan.
    dens: optional array (len = dur*SR) scaling the event probability over time."""
    r = np.random.default_rng(seed); n = int(dur * SR)      # truncation, like every envelope length in sfx.py
    out = np.zeros((n, 2), dtype=np.float32)
    k = r.poisson(rate * dur)
    if dens is not None:
        cdf = np.cumsum(dens[:n]); cdf = cdf / cdf[-1]
    for _ in range(k):
        src = sources[int(r.integers(len(sources)))]
        gl = int(r.uniform(*glen) * SR)
        ratio = 2 ** (r.uniform(*pitch) / 12)
        need = int(gl * ratio) + 2
        if len(src) <= need + 1:
            continue
        # bias grain starts toward the loud, transient part of the source
        s0 = int(r.integers(0, max(1, min(len(src) - need, int(len(src) * 0.6)))))
        seg = src[s0:s0 + need].mean(axis=1)
        pos = np.arange(gl) * ratio; i = pos.astype(np.int64); fr = pos - i
        g = seg[i] * (1 - fr) + seg[np.minimum(i + 1, len(seg) - 1)] * fr
        t = np.arange(gl) / SR
        g = g * np.exp(-t * r.uniform(*decay)) * np.minimum(1, t * SR / 8)
        g = g / (np.abs(g).max() + 1e-9) * r.uniform(0.03, 1) ** power
        at = int(np.searchsorted(cdf, r.uniform()) if dens is not None else r.integers(0, n))
        at = min(at, n - gl - 1)
        if at < 0:
            continue
        p = float(np.clip(0.5 + (r.uniform() - 0.5) * pan_w, 0.0, 1.0))
        out[at:at + gl, 0] += g * math.sqrt(1 - p); out[at:at + gl, 1] += g * math.sqrt(p)
    if lo:
        out = hp(out, lo, 2)
    if hi:
        out = lp(out, hi, 2)
    return out


def sweep_bp(x, f0, f1, q=1.2, curve=1.0):
    """Time-varying band-pass (frame-wise crossfaded biquads) over a real recording: whooshes without synthetic noise."""
    n = len(x); hop = 256; nfr = n // hop + 1
    t = (np.arange(nfr) / max(1, nfr - 1)) ** curve
    fc = f0 * (f1 / f0) ** t
    out = np.zeros_like(x); win = np.hanning(hop * 2)[:, None].astype(np.float32)
    pad = np.vstack([np.zeros((hop, 2), np.float32), x, np.zeros((hop * 2, 2), np.float32)])
    acc = np.zeros_like(pad)
    for k in range(nfr):
        a = k * hop; seg = pad[max(0, a - 2048):a + hop * 2]
        f = float(np.clip(fc[k], 40, SR * 0.45))
        sos = signal.butter(1, [f / (1 + 0.5 / q), min(SR * 0.49, f * (1 + 0.5 / q))], 'band', fs=SR, output='sos')
        y = signal.sosfilt(sos, seg, axis=0)[-(hop * 2):]
        if len(y) == hop * 2:
            acc[a:a + hop * 2] += y * win
    return acc[hop:hop + n].astype(np.float32)


def env_adsr(n, a, d_tau, hold=0.0):
    t = np.arange(n) / SR
    e = np.where(t < a, (t / max(a, 1e-5)) ** 1.5, np.where(t < a + hold, 1.0, np.exp(-(t - a - hold) / max(d_tau, 1e-5))))
    return e.astype(np.float32)[:, None]


def fit(x, n):
    if len(x) >= n:
        return x[:n]
    return np.vstack([x, np.zeros((n - len(x), 2), np.float32)])


def stats(x):
    """Measurement record used by verify.py for every cue."""
    x = x.astype(np.float64); mono = x.mean(axis=1); n = len(x)
    pk = np.abs(x).max() + 1e-12; rms = np.sqrt((x ** 2).mean()) + 1e-12
    f, P = signal.welch(mono, SR, nperseg=min(8192, max(256, n)))
    tot = P.sum() + 1e-20
    band = lambda a, b: float(P[(f >= a) & (f < b)].sum() / tot)
    cent = float((f * P).sum() / tot)
    hp300 = signal.sosfilt(signal.butter(4, 300, 'high', fs=SR, output='sos'), mono)
    ret = float((hp300 ** 2).sum() / ((mono ** 2).sum() + 1e-20))
    # transient: peak / rms of the high-passed signal in its loudest 50 ms, and attack time 10->90% of peak envelope
    e = np.abs(hp300); w = max(1, int(0.002 * SR)); es = np.convolve(e, np.ones(w) / w, 'same'); ip = int(np.argmax(es))
    # attack of the FIRST event: from the onset (5 % of the peak of the 120 ms that follow it) to 60 % of that peak.
    # (10-90 % of the global peak is meaningless for arpeggios, risers and cues whose loudest hit comes later.)
    i0 = int(np.argmax(es > 0.03 * es.max())); first = es[i0:i0 + int(0.12 * SR)]; pk1 = first.max()
    i10 = i0 + int(np.argmax(first > 0.05 * pk1)); i90 = i0 + int(np.argmax(first > 0.6 * pk1))
    side = (x[:, 0] - x[:, 1]) / 2
    mono_loss = 10 * np.log10(((mono ** 2).mean() + 1e-20) / (((x ** 2).mean()) + 1e-20))
    corr = float(np.corrcoef(x[:, 0], x[:, 1])[0, 1]) if x[:, 0].std() > 0 and x[:, 1].std() > 0 else 1.0
    return dict(dur=n / SR, lufs=float(lufs(x.astype(np.float32))), tp=float(true_peak_db(x.astype(np.float32))), crest=float(20 * np.log10(pk / rms)),
                centroid=cent, sub=band(20, 120), low=band(120, 500), mid=band(500, 2000), pres=band(2000, 6000), air=band(6000, 20000),
                hp300_ret=ret, hp300_peak_db=float(20 * np.log10(np.abs(hp300).max() + 1e-12)), attack_ms=float((i90 - i10) / SR * 1000), corr=corr, mono_loss_db=float(mono_loss))
