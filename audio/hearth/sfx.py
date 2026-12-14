"""Crown of Cinders "hearth" SFX, stingers and ambience. All tonal cues are in D minor (music key), stingers at 100 BPM.
Foley is built from real CC0 recordings (VSCO-2 CE / VCSL): ocean drum, cymbal rolls and scrapes, ratchet, guiro,
claves, cajon, log drum, brick scrape, glass, anvil, brake drum, chain, sleigh bells: cut into grains, re-pitched,
filtered and layered. No noise synthesis: the only generated signals are envelopes, LFOs and the reverb impulse.

usage: python sfx.py [name-prefix ...]    (no args = everything)
"""
import sys, glob, math
import numpy as np
from lib import *
import cues
import music as M
from music import I, T, BEAT, BAR, PI, PM, G

r = np.random.default_rng(21)
MISC = VSCO + '/Miscellania Raw/Misc 1'
VM = VSCO + '/VSCO 1 Percussion/varMetal/various'
OD = VCSL + '/Membranophones/Other Membranophones/Ocean Drum'
IR_S = make_ir(rt60=0.9, predelay=0.006, bright=6500, seed=5)     # stone alcove, for close sounds
IR_L = make_ir(rt60=2.6, predelay=0.022, bright=5600, seed=3)     # the hall
SC = [62, 64, 65, 67, 69, 72, 74, 77]                              # D E F G A C D F: the ladder every tonal cue climbs


def g(pat, i=0):
    f = sorted(glob.glob(pat)); assert f, pat
    return f[i % len(f)]


def nrm(x):
    return x / (np.abs(x).max() + 1e-9)


_S = {}


def src(key):
    """Long source recordings, loaded once, peak-normalised."""
    if key not in _S:
        p = dict(ocean1=OD + '/OceanDrum_Sus_1_Mid.wav', ocean2=OD + '/OceanDrum_Sus_2_Mid.wav', ocean3=OD + '/OceanDrum_Sus_3_Mid.wav',
                 cymroll_mp=PI + '/Suspended Cymbal 1/susCymb1_roll_mp1_nloop.wav', cymroll_f=PI + '/Suspended Cymbal 1/susCymb1_roll_f1_nloop.wav',
                 cymroll_pp=PI + '/Suspended Cymbal 2/susCymb2_roll_pp1_nloop.wav', scrape=PI + '/Suspended Cymbal 1/susCymb1_scrape_1.wav',
                 scrape2=PI + '/Suspended Cymbal 2/susCymb2_scrape_2.wav', bow=PI + '/Suspended Cymbal 1/susCymb1_bow_17.wav',
                 room=MISC + '/ambience1.wav', ratchet_slow=PI + '/Ratchet/Ratchet1_Slow_rr1_Mid.wav', ratchet_slow2=PI + '/Ratchet/Ratchet2_Slow_rr1_Mid.wav',
                 ratchet_fast=PI + '/Ratchet/Ratchet1_Fast_rr1_Mid.wav', chain=MISC + '/chaingrindLoop.wav', chain_grind=MISC + '/chain_grind.wav',
                 brick1=MISC + '/brick_scrape.wav', brick2=MISC + '/brick_scrape2.wav', guiro=PI + '/Guiro/Guiro_Fast_rr1_Mid.wav',
                 guiro_slow=PI + '/Guiro/Guiro_Slow_rr2_Mid.wav', sleigh_shake=PI + '/Sleigh Bells/sleighbell1_shake1.wav',
                 sleigh_shake2=PI + '/Sleigh Bells/sleighbell2_shake1.wav', didg=VCSL + '/Aerophones/Lip Aerophones/Didgeridoo/Didgeridoo1_Sus2_Main.wav',
                 glassw=VCSL + '/Idiophones/Friction Idiophones/Wine Glasses/Sustains/Slow/glass1_D#4_Slow_1_Main.wav',
                 timproll=PM + '/Timpani 1/Roll/Timpani3_Roll_v5_rr1_Sum.wav', btscrape=VM + '/bell_tree_scrape1.wav',
                 btmetal=VM + '/bell_tree_metalscrape1.wav', cabasa=PI + '/Cabasa/Cabasa1_Rub_v2_rr1_Mid.wav')[key]
        _S[key] = nrm(sample(p, trim=False))
    return _S[key]


def seg(key, dur, seed=0, start=None):
    x = src(key); n = int(dur * SR); rr = np.random.default_rng(seed)
    if len(x) <= n:
        return fit(np.tile(x, (int(n / len(x)) + 1, 1)), n).copy()
    a = int(start * SR) if start is not None else int(rr.integers(int(len(x) * 0.1), max(int(len(x) * 0.1) + 1, len(x) - n - int(len(x) * 0.05))))
    y = x[a:a + n].copy(); f = min(n // 4, int(0.02 * SR))
    y[:f] *= np.linspace(0, 1, f)[:, None]; y[-f:] *= np.linspace(1, 0, f)[:, None]
    return nrm(y)


_GR = {}


def gsrc(kind):
    """Grain source sets for the granular fire / stone / ember engines."""
    if kind not in _GR:
        if kind == 'crackle':
            _GR[kind] = [src('ratchet_slow'), src('ratchet_slow2'), sample(g(PI + '/Ratchet/Ratchet1_Crank_rr1*')), sample(g(PI + '/Claves/Claves1_Hit_v2*')),
                         sample(g(PI + '/Slapstick/slapstick_quiet_rr1*')), sample(PI + '/Woodblock/wood_click_pp_rr1.wav'), src('guiro')]
        elif kind == 'pop':
            _GR[kind] = [sample(PI + '/Woodblock/wood_click_f_rr1.wav'), sample(g(PI + '/Slapstick/slapstick_rr1*')), sample(g(PI + '/Claves/Claves2_Hit_v3*')),
                         sample(g(PI + '/Cajon/Cajon_hit1_f_rr1*'))]
        elif kind == 'grit':
            _GR[kind] = [src('brick1'), src('brick2'), src('guiro_slow'), src('chain_grind')]
        elif kind == 'glass':
            _GR[kind] = [sample(MISC + f'/glass_break{k}.wav') for k in ('', '2', '3', '5', '7')]
        elif kind == 'coin':
            _GR[kind] = [sample(g(PI + '/Sleigh Bells/sleighbell2_hit_2*')), sample(g(PI + '/Sleigh Bells/Sleighbells_Hit_rr1*')), sample(g(PI + '/Triangles/Triangle1_HitM_v1_rr2*')),
                         sample(PI + '/Finger Cymbals/Fing_Cymb.wav'), sample(g(PI + '/Bell Tree/Individual/BellTree_Hit_D5*')), sample(g(PI + '/Anvil/Anvil_Hit1_v1*'))]
    return _GR[kind]


def envl(n, a, d):
    t = np.arange(n) / n
    return np.where(t < a, (t / max(a, 1e-6)) ** 2, np.exp(-(t - a) / max(d, 1e-6))).astype(np.float32)[:, None]


def flutter(n, rate=14, depth=0.5, seed=0):
    rr = np.random.default_rng(seed)
    l = lp(rr.standard_normal((n + SR, 1)).astype(np.float32), rate, 2)[SR:]
    return np.clip(1 + depth * l / (np.abs(l).std() * 2 + 1e-9), 0.15, 2.5).astype(np.float32)


def fire(dur, seed=0, bright=3500, body=0.25, crack=40, attack=0.1, pops=2.0):
    """Flame burst from recordings: ocean-drum + cymbal-roll roar under ratchet / clave / guiro crackle grains."""
    n = int(dur * SR)
    roar = lp(seg('ocean2', dur, seed), bright, 2) * 0.8 + lp(seg('ocean1', dur, seed + 1), 700, 2) * 1.5 + lp(seg('ocean3', dur, seed + 2), 350, 2) * 1.5
    roar = nrm(roar * flutter(n, 15, 0.55, seed + 2))
    c = grains(gsrc('crackle'), dur, crack, seed + 3, glen=(0.002, 0.03), pitch=(-16, 3), power=2.6, decay=(150, 1600), lo=700, hi=9000)
    p = grains(gsrc('pop'), dur, pops, seed + 4, glen=(0.02, 0.09), pitch=(-20, -7), power=1.2, decay=(40, 200), hi=3800)
    return (roar * envl(n, attack, body) + nrm(c) * 0.65 * envl(n, 0.04, body * 1.7) + nrm(p) * 0.45 * envl(n, 0.02, body * 1.5)).astype(np.float32)


def whoosh(dur, f0, f1, seed=0, q=1.1, peak=0.65, decay=0.12, key='ocean3', curve=1.0, grit=0.0):
    n = int(dur * SR)
    x = seg(key, dur, seed) + seg('ocean1', dur, seed + 5) * 0.6
    y = nrm(sweep_bp(x, f0, f1, q, curve)) * envl(n, peak, decay)
    if grit:
        y = y + nrm(grains(gsrc('grit'), dur, 60, seed + 9, glen=(0.01, 0.06), pitch=(-8, 6), power=1.8, lo=500, hi=7000)) * grit * envl(n, peak, decay)
    return y.astype(np.float32)


def glide(x, s0, s1, curve=1.0):
    """Continuous pitch glide by variable-rate resampling (used for the phoenix cry and the near-miss sigh)."""
    n = len(x); est = int(n / 2 ** (min(s0, s1) / 12)) + 8
    t = np.linspace(0, 1, est) ** curve
    pos = np.cumsum(2 ** ((s0 + (s1 - s0) * t) / 12)); pos = pos[pos < n - 1]
    i = pos.astype(np.int64); fr = (pos - i)[:, None].astype(np.float32)
    return (x[i] * (1 - fr) + x[i + 1] * fr).astype(np.float32)


def timp(midi, vel=1.0, v='v4'):
    files, f0 = M._timp(v)
    return one(files[int(r.integers(len(files)))], vel, midi - (69 + 12 * math.log2(f0 / 440)))


def anvil(k=0, v=3, semis=0.0, dur=1.2):
    return one(g(PI + f'/Anvil/Anvil_Hit{k % 3 + 1}_v{v}_rr1_Mid.wav'), 1.0, semis, dur=dur, release=dur * 0.5)


def bdrum(dyn='f', semis=0, dur=1.0, lpf=1200):
    return lp(one(PM + f'/Bass Drum 2/bassdrum_hit_{dyn}.wav', 1.0, semis, dur=dur, release=dur * 0.5), lpf)


def giant(dyn='ff_1', semis=0, dur=1.2):
    return one(M.GI + f'/mallet/EthnicLargeMallet_hit_{dyn}.wav', 1.0, semis, dur=dur, release=dur * 0.5)


def vox_chord(notes, dur, vel=0.85, attack=0.06, release=1.2, vow='ah'):
    """Wordless 'voices' chord for stingers: cello/viola/trombone sustains -> chorus -> formant bank."""
    t = Track(dur + release + 0.5)
    for n_ in notes:
        inst = 'csus' if n_ < 58 else ('vasus' if n_ < 70 else 'vnsus')
        t.add(I[inst].note(n_, dur, vel, attack=attack, release=release), 0, 1.0, (n_ - 62) / 30)
        if 45 <= n_ <= 64:
            t.add(I['tbn'].note(n_, dur, vel * 0.8, attack=attack, release=release), 0, 0.5, 0.2)
    return width(vowel(chorus(t.b, 4, 5, seed=3, mix=0.7), vow), 1.3)


class Cue:
    def __init__(self, dur):
        self.dry = Track(dur + 4); self.snd = Track(dur + 4)

    def add(self, x, at=0.0, gain=1.0, pan=0.0, send=0.2):
        self.dry.add(x, at, gain, pan); self.snd.add(x, at, gain * send, pan)

    def out(self, ir=IR_S, wet=0.5):
        w = conv(hp(self.snd.b, 200), ir)[:len(self.dry.b)]
        return self.dry.b + w * wet


def fin(x, dur, peak_db=-6.0, fade_out=0.1, lufs_t=None, mono=True, comp=False, fade_in=0.001):
    y = x[:int(dur * SR)]
    if comp:
        y = fx(y, Compressor(threshold_db=-16, ratio=2.5, attack_ms=20, release_ms=200))
    if mono:
        y = to_mono(y)
    return sfx_master(y, peak_db=peak_db, target_lufs=lufs_t, fade_out=fade_out, fade_in=fade_in)


def bright(x, shelf_db=6.0, f=1800.0, cut=None):
    """Phone-speaker tilt: lift everything above f, optionally high-pass the body. Small speakers reproduce almost
    nothing below 300 Hz, so every effect has to carry its identity above that."""
    y = fx(x, HighShelfFilter(cutoff_frequency_hz=f, gain_db=shelf_db))
    return hp(y, cut, 2) if cut else y


# ====================================================================== UI
def ui_press():
    c = Cue(0.3)
    c.add(lp(one(PI + '/Woodblock/wood_click_pp_rr1.wav', 1.0, -7, dur=0.07, release=0.04), 6000), 0, 0.8, 0, 0.1)
    c.add(one(g(PI + '/Claves/Claves1_Hit_v1*'), 1.0, -12, dur=0.06, release=0.04), 0.001, 0.4, 0, 0.1)
    c.add(hp(one(g(PI + '/Cajon/Cajon_hit1_mp_rr1*'), 1.0, 0, dur=0.08, release=0.05), 150), 0, 0.35, 0, 0.1)
    return fin(c.out(IR_S, 0.15), 0.13, -12, 0.05)


def ui_spin():
    c = Cue(0.8)
    c.add(one(g(PI + '/Brake Drum/BrakeDrum1_YarnM_v3*'), 1.0, -7, dur=0.35, release=0.25), 0, 0.55, 0, 0.2)
    c.add(hp(one(g(PI + '/Cajon/Cajon_hit2_f_rr1*'), 1.0, -2, dur=0.3, release=0.2), 60), 0, 0.8, 0, 0.1)
    c.add(lp(one(PI + '/Woodblock/wood_click_f_rr1.wav', 1.0, -12, dur=0.1, release=0.06), 6000), 0, 0.6, 0, 0.15)
    c.add(one(g(PI + '/Claves/Claves2_Hit_v2*'), 1.0, -14, dur=0.08, release=0.05), 0.002, 0.45, 0, 0.1)
    c.add(whoosh(0.4, 500, 2600, seed=3, peak=0.5, decay=0.2), 0.03, 0.3, 0, 0.3)
    return fin(bright(c.out(IR_S, 0.3), 4, 1500, 90), 0.5, -8, 0.2)


def slam_stop():
    c = Cue(0.9)
    c.add(hp(one(g(PI + '/Cajon/Cajon_hit3_f_rr1*'), 1.0, -3, dur=0.4, release=0.3), 90), 0, 0.55, 0, 0.1)
    c.add(bdrum('mf1', 3, 0.4, 900), 0, 0.22, 0, 0.1)
    for k, t in enumerate((0.0, 0.012, 0.027, 0.04)):
        c.add(one(g(PI + '/Slapstick/slapstick_rr*', k), 1.0, -9 + 2 * k, dur=0.12, release=0.08), t, 0.5 - 0.06 * k, 0, 0.3)
        c.add(one(g(PI + '/Claves/Claves*_Hit_v3*', k), 1.0, -17 + 2 * k, dur=0.1, release=0.06), t + 0.004, 0.4, 0, 0.2)
    c.add(hp(nrm(src('brick2')[:int(0.3 * SR)]) * envl(int(0.3 * SR), 0.05, 0.3), 700), 0.01, 0.7, 0, 0.3)
    c.add(one(g(PI + '/Brake Drum/BrakeDrum1_Hammer_v2*'), 1.0, -9, dur=0.3, release=0.2), 0, 0.35, 0, 0.3)
    return fin(bright(c.out(IR_S, 0.35), 7, 1600, 80), 0.6, -5, 0.25)


def bet_step(k):
    c = Cue(0.4); n_ = SC[k] + 12
    c.add(I['glock'].note(n_ + 12, 0.12, 0.6, release=0.08), 0, 0.35, 0, 0.2)
    c.add(I['chime'].note(n_, 0.12, 0.7, release=0.08), 0, 0.5, 0, 0.2)
    c.add(lp(one(PI + '/Woodblock/wood_click_pp_rr2.wav', 1.0, -4 + k, dur=0.05, release=0.03), 7000), 0, 0.55, 0, 0.1)
    return fin(c.out(IR_S, 0.2), 0.2, -13, 0.1)


def bet_limit():
    c = Cue(0.4)
    for t, s in ((0, -14), (0.085, -14)):
        c.add(one(g(PI + '/Claves/Claves1_Hit_v2*'), 1.0, s, dur=0.07, release=0.04), t, 0.6, 0, 0.1)
        c.add(hp(one(g(PI + '/Slit Drum/LogDrumHi_MedM_v3*'), 1.0, 5, dur=0.09, release=0.06), 120), t, 0.6, 0, 0.1)
    return fin(bright(c.out(IR_S, 0.15), 6, 1200, 250), 0.2, -13, 0.06)


def toggle(on):
    c = Cue(0.4)
    for k, t in enumerate((0, 0.06)):
        s = (0, 5)[k] if on else (5, 0)[k]
        c.add(lp(one(PI + '/Woodblock/wood_click_pp_rr%d.wav' % (k + 1), 1.0, s - 6, dur=0.05, release=0.03), 7000), t, 0.6, 0, 0.1)
        c.add(one(g(PI + '/Triangles/Triangle1_HitM_v1_rr2*'), 1.0, s - 5, dur=0.08, release=0.06), t, 0.3, 0, 0.15)
        c.add(I['chime'].note((74, 81)[k] if on else (81, 74)[k], 0.08, 0.6, release=0.06), t, 0.3, 0, 0.2)
    return fin(c.out(IR_S, 0.2), 0.2, -13, 0.08)


def modal(open_):
    c = Cue(0.6)
    b = nrm(src('brick2')[int(0.02 * SR):int(0.3 * SR)]) * envl(int(0.28 * SR), 0.3, 0.3)
    c.add(nrm(sweep_bp(b, 700, 2600, 1.0) if open_ else sweep_bp(b, 2600, 700, 1.0)), 0, 0.6, 0, 0.3)
    c.add(hp(one(g(PI + '/Cajon/Cajon_hit1_mp_rr1*'), 1.0, 2 if open_ else -3, dur=0.1, release=0.07), 120), 0.0 if open_ else 0.14, 0.5, 0, 0.15)
    c.add(I['chime'].note(74 if open_ else 69, 0.2, 0.5, release=0.12), 0.05 if open_ else 0.0, 0.22, 0, 0.3)
    return fin(bright(c.out(IR_S, 0.3), 4, 1500), 0.32, -13, 0.12)


def buy_open():
    c = Cue(1.0)
    c.add(I['bell'].note(50, 0.7, 0.6, release=0.3), 0, 0.5, 0, 0.3)
    c.add(I['chime'].note(69, 0.5, 0.6, release=0.3), 0.02, 0.3, 0, 0.3)
    c.add(fire(0.6, seed=14, bright=3000, body=0.25, crack=50), 0, 0.5, 0, 0.3)
    c.add(hp(one(g(PI + '/Cajon/Cajon_hit2_f_rr1*'), 1.0, 0, dur=0.2, release=0.15), 70), 0, 0.5, 0, 0.1)
    return fin(c.out(IR_S, 0.35), 0.7, -10, 0.3)


def buy_confirm():
    c = Cue(1.4)
    c.add(anvil(2, 3, -7, 0.9), 0, 0.6, 0, 0.3)
    c.add(bdrum('f', 0, 0.6, 1000), 0, 0.7, 0, 0.1)
    c.add(one(g(PI + '/Brake Drum/BrakeDrum1_Hammer_v3*'), 1.0, -12, dur=0.6, release=0.4), 0, 0.3, 0, 0.3)
    c.add(nrm(grains(gsrc('coin'), 0.45, 45, 31, glen=(0.03, 0.12), pitch=(-3, 9), power=1.2, decay=(15, 60))) * envl(int(0.45 * SR), 0.15, 0.35), 0.03, 0.35, 0, 0.3)
    for k, n_ in enumerate((62, 69, 74)):
        c.add(I['chime'].note(n_ + 12, 0.7, 0.8, release=0.4), 0.05 * k, 0.3, 0, 0.35)
        c.add(I['dul'].note(n_, 0.7, 0.85, release=0.4), 0.05 * k, 0.35, 0, 0.3)
    c.add(fire(0.7, seed=17, bright=4000, body=0.2, crack=60), 0, 0.3, 0, 0.3)
    return fin(c.out(IR_S, 0.45), 1.0, -5, 0.4)


def error():
    c = Cue(0.5)
    for t, s in ((0, 0), (0.11, -1)):
        c.add(hp(one(g(PI + '/Slit Drum/LogDrumLo_MedM_v3*'), 1.0, 9 + s, dur=0.13, release=0.09), 150), t, 0.8, 0, 0.1)
        c.add(one(g(PI + '/Claves/Claves1_Hit_v1*'), 1.0, -19 + s, dur=0.08, release=0.05), t, 0.45, 0, 0.1)
        c.add(I['cpizz'].note(50 + s, 0.12, 0.7, release=0.08), t, 0.5, 0, 0.1)
    return fin(bright(c.out(IR_S, 0.15), 8, 1000, 260), 0.3, -12, 0.1)


def autoplay(start):
    c = Cue(0.6)
    seq = (0, 1, 2) if start else (2, 1, 0)
    for k, q in enumerate(seq):
        c.add(lp(one(PI + '/Woodblock/wood_click_pp_rr1.wav', 1.0, -5 + 3 * q, dur=0.05, release=0.03), 7000), 0.07 * k, 0.55, 0, 0.1)
        c.add(I['chime'].note((69, 74, 81)[q], 0.1 if k < 2 else 0.25, 0.6, release=0.1), 0.07 * k, 0.32, 0, 0.25)
    return fin(bright(c.out(IR_S, 0.25), 3, 1500), 0.4, -13, 0.15)


# ====================================================================== SPIN CYCLE
def spin_start(v):
    c = Cue(1.0)
    b = nrm(src('brick2' if v == 0 else 'brick1')[:int(0.6 * SR)]) * envl(int(0.6 * SR), 0.1, 0.3)
    c.add(lp(pitch_shift(b, -6 - v), 5000), 0.0, 0.6, 0, 0.15)
    c.add(whoosh(0.6, 260 + 60 * v, 3600 - 300 * v, seed=2 + v, q=1.2, peak=0.62, decay=0.13, grit=0.3), 0.02, 0.75, 0, 0.3)
    c.add(lp(one(g(PM + '/Frame Drum/HDrumL_HitMuted_v3*'), 1.0, -7, dur=0.3), 500), 0.0, 0.5, 0, 0.1)
    c.add(nrm(src('cabasa')[:int(0.5 * SR)]), 0.05, 0.12, 0, 0.2)
    return fin(c.out(IR_S, 0.35), 0.8, -7, 0.25)


LAND_SEMI = [-4.0, -2.5, -1.0, 0.5, 2.0, 3.5]


def land(col, rr, light=False):
    """A charcoal slab column hitting the hearth bed: stone body + hard clack + grit tail + a spit of embers."""
    s = LAND_SEMI[col] + (-0.35, 0.0, 0.4)[rr] + (5 if light else 0)
    c = Cue(0.6); w = 0.6 if light else 1.0
    body = [('Cajon/Cajon_hit2_f_rr1', 2), ('Cajon/Cajon_hit3_f_rr1', 0), ('Cajon/Cajon_hit2_f_rr2', 2)][rr]
    c.add(hp(one(g(PI + f'/{body[0]}*'), 1.0, s + body[1], dur=0.24, release=0.17), 95), 0, 0.5 * w, 0, 0.08)
    c.add(hp(one(g(PI + '/Slit Drum/LogDrumLo_MedM_v%d*' % (3 if not light else 2)), 1.0, s + 4, dur=0.2, release=0.14), 110), 0, 0.3 * w, 0, 0.1)
    # clack: the part that survives a phone speaker (1.5-6 kHz)
    cl = [('Claves/Claves1_Hit_v3', -15), ('Claves/Claves2_Hit_v3', -13), ('Claves/Claves1_Hit_v2', -14)][(rr + col) % 3]
    c.add(one(g(PI + f'/{cl[0]}*'), 1.0, s + cl[1], dur=0.09, release=0.06), 0.001, 0.62, 0, 0.2)
    wb = ['wood_click_f_rr1', 'wood_click_f_rr2', 'wood_click_ff', 'wood_click_mp', 'wood_click2_mp', 'wood_click3_vl2'][(col + 2 * rr) % 6]
    c.add(one(PI + f'/Woodblock/{wb}.wav', 1.0, s - 9, dur=0.12, release=0.08), 0.0, 0.6, 0, 0.25)
    c.add(one(g(PI + '/Slapstick/slapstick_quiet_rr*', col + rr), 1.0, s - 4, dur=0.1, release=0.07), 0.003 + 0.002 * rr, 0.45, 0, 0.25)
    br = src('brick2' if (col + rr) % 2 else 'brick1')
    a = int((0.05 + 0.04 * ((col * 3 + rr) % 5)) * SR)
    gt = nrm(pitch_shift(br[a:a + int(0.2 * SR)].copy(), s * 0.5)); gt = gt * envl(len(gt), 0.03, 0.22)
    c.add(hp(gt, 900), 0.006, 0.6, 0, 0.25)
    em = grains(gsrc('crackle'), 0.16, 110, 100 + col * 7 + rr, glen=(0.002, 0.015), pitch=(-8, 6), power=2.0, decay=(300, 1800), lo=1500)
    c.add(nrm(em) * envl(len(em), 0.03, 0.3), 0.01, 0.3, 0, 0.2)
    return fin(bright(c.out(IR_S, 0.3), 8.0, 1700, 75), 0.34 if not light else 0.28, -7 if not light else -11, 0.12)


def land_fast():
    c = Cue(0.8)
    for col in range(6):
        c.add(land(col, col % 3), 0.028 * col, 0.8 - 0.03 * col, 0, 0.0)
    return fin(c.dry.b, 0.55, -6, 0.15)


def tumble_drop(v):
    c = Cue(0.6)
    for k in range(3):
        c.add(land((1 + 2 * k + v) % 6, (k + v) % 3, light=True), (0, 0.045, 0.1)[k] + 0.006 * v, 1.0 - 0.15 * k, 0, 0.0)
    return fin(c.dry.b, 0.4, -11, 0.12)


def land_premium(v):
    c = Cue(0.8)
    c.add(land(2 + v, v), 0, 0.9, 0, 0)
    c.add(hp(anvil(v, 1, (-2, 5)[v], 0.5), 600), 0.004, 0.4, 0, 0.3)
    c.add(I['chime'].note((62, 69)[v] + 12, 0.35, 0.6, release=0.2), 0.004, 0.3, 0, 0.3)
    c.add(one(MISC + '/metal_hit%d.wav' % (5, 3)[v], 1.0, (0, 2)[v], dur=0.35, release=0.25), 0.0, 0.25, 0, 0.3)
    return fin(c.out(IR_S, 0.35), 0.55, -8, 0.25)


def scatter_land(k):
    """Brazier lands: bell + anvil + a flare of real fire. 1,2,3 climb D-F-A; 4 is the trigger hit (high D, full chord)."""
    note = [62, 65, 69, 74][k]
    c = Cue(3.2)
    c.add(anvil(k, 3, -5 + k, 1.2), 0, 0.5 + 0.08 * k, 0, 0.35)
    c.add(I['bell'].note(note, 2.2, 0.9, release=0.5), 0, 0.8, 0, 0.4)
    c.add(I['bell'].note(note - 12, 2.2, 0.8, release=0.5), 0, 0.4, 0, 0.4)
    c.add(I['chime'].note(note + 12, 1.5, 0.85, release=0.5), 0, 0.4, 0, 0.4)
    c.add(bdrum(['mf1', 'f', 'ff', 'ff'][k], 0, 0.9, 900), 0, 0.6 + 0.12 * k, 0, 0.1)
    c.add(fire(0.7 + 0.2 * k, seed=10 + k, bright=3500 + 1000 * k, body=0.22, crack=50 + 15 * k), 0.0, 0.42 + 0.08 * k, 0, 0.3)
    c.add(hp(one(g(PI + '/Bell Tree/Stroke/*', k), 1.0, 2 * k, dur=1.2 + 0.2 * k, release=0.6), 3000), 0.03, 0.2 + 0.06 * k, 0, 0.5)
    c.add(I['dul'].note(note + 12, 1.2, 0.85, release=0.5), 0.0, 0.4, 0, 0.4)
    if k >= 2:
        c.add(vox_chord((45, 57, 64, 69) if k == 2 else (50, 57, 62, 69, 74, 77), 1.2 + 0.4 * (k - 2), release=0.8), 0, 0.5, 0, 0.6)
        c.add(one(PI + '/Gong 1/gong_%s.wav' % ('f' if k == 2 else 'fff'), 1.0, 0, dur=2.4, release=1.3), 0, 0.3 + 0.1 * (k - 2), 0, 0.3)
    if k == 3:
        for j, n_ in enumerate((62, 69, 74, 77, 81, 86)):
            c.add(I['harp'].note(n_, 1.4, 0.9, release=0.6), 0.05 + 0.045 * j, 0.4, 0, 0.45)
            c.add(I['glock'].note(n_ + 12, 1.0, 0.7, release=0.5), 0.05 + 0.045 * j, 0.2, 0, 0.45)
        for n_, inst in ((50, 'hornst'), (57, 'hornst'), (62, 'tptst'), (38, 'tbnst')):
            c.add(I[inst].note(n_, 0.6, 0.95, release=0.35), 0, 0.5, 0, 0.5)
        c.add(timp(38, 1.0), 0, 0.7, 0, 0.3)
        c.add(one(PI + '/Clash Cymbals 1/cymbal_crash1_mf2.wav', 1.0, dur=2.5, release=1.5), 0, 0.35, 0, 0.4)
    return fin(c.out(IR_L, 0.45), [1.8, 2.0, 2.3, 2.8][k], [-5, -4, -3, -2][k], 0.6)


def wild_land():
    c = Cue(1.5)
    c.add(anvil(1, 3, -9, 1.0), 0, 0.7, 0, 0.3)
    c.add(one(MISC + '/metal_hit8.wav', 1.0, -3, dur=0.9, release=0.6), 0, 0.3, 0, 0.3)
    for n_, inst, gn in ((38, 'tbnst', .5), (50, 'hornst', .55), (57, 'hornst', .5), (62, 'tptst', .4)):
        c.add(I[inst].note(n_, 0.35, 0.9, release=0.25), 0, gn, 0, 0.5)
    c.add(bdrum('f', -2, 0.7, 900), 0, 0.7, 0, 0.1)
    c.add(fire(0.6, seed=23, bright=4500, body=0.18, crack=90, pops=5), 0.0, 0.5, 0, 0.3)   # molten sizzle
    for j, n_ in enumerate((74, 81, 86)):
        c.add(I['glock'].note(n_ + 12, 0.6, 0.7, release=0.4), 0.06 + 0.06 * j, 0.22, 0, 0.4)
        c.add(I['chime'].note(n_, 0.6, 0.8, release=0.4), 0.06 + 0.06 * j, 0.3, 0, 0.4)
    return fin(c.out(IR_S, 0.45), 1.0, -4, 0.4)


def phoenix_cry(dur=0.9, seed=0, up=4, down=-5):
    """Designed cry (no animal recording): solo-violin + oboe high notes glide up then tear downward,
    with a cymbal scrape for the rasp."""
    v = I['svn'].note(88, 1.4, 0.95, attack=0.01, release=0.2)
    o = I['oboe'].note(86, 1.4, 0.95, attack=0.01, release=0.2)
    n = min(len(v), len(o)); x = v[:n] * 0.6 + o[:n] * 0.7
    a = glide(x[:int(0.35 * SR)], -3, up, 0.6); b = glide(x[int(0.35 * SR):], up, down, 1.6)
    y = np.vstack([a, b])[:int(dur * SR)]
    trem = (1 + 0.35 * np.sin(2 * np.pi * 23 * np.arange(len(y)) / SR))[:, None]
    y = bp(y * trem, 1100, 6500) * envl(len(y), 0.12, 0.45)
    sc = nrm(bp(seg('scrape', dur, seed, start=0.15), 2000, 7000)) * envl(int(dur * SR), 0.1, 0.3)
    return nrm(y) + sc[:len(y)] * 0.35


def phoenix_land():
    c = Cue(1.6)
    c.add(phoenix_cry(0.75, 1), 0.02, 0.5, 0, 0.5)
    c.add(anvil(0, 2, 2, 0.8), 0, 0.4, 0, 0.3)
    for j, n_ in enumerate((74, 81, 86)):
        c.add(I['chime'].note(n_, 0.9, 0.85, release=0.5), 0.03 * j, 0.4, 0, 0.4)
    c.add(I['bell'].note(62, 1.2, 0.8, release=0.5), 0, 0.5, 0, 0.4)
    c.add(fire(0.7, seed=41, bright=5000, body=0.2, crack=70), 0, 0.45, 0, 0.3)
    c.add(bdrum('f', 2, 0.6, 900), 0, 0.55, 0, 0.1)
    return fin(c.out(IR_L, 0.45), 1.2, -4, 0.5)


def phoenix_rise():
    c = Cue(3.0); hit = 1.25
    c.add(whoosh(hit + 0.1, 300, 5200, seed=44, peak=0.92, decay=0.06, curve=1.6, grit=0.15), 0, 0.6, 0, 0.3)
    c.add(fire(hit + 0.6, seed=45, bright=4500, body=0.5, crack=70, attack=0.6), 0, 0.45, 0, 0.3)
    for j, n_ in enumerate((50, 57, 62, 65, 69, 74, 77, 81, 86)):
        c.add(I['harp'].note(n_, 1.0, 0.75 + 0.02 * j, release=0.5), 0.25 + j * 0.105, 0.4, -0.3 + 0.07 * j, 0.45)
    for n_ in (62, 69, 74):
        c.add(I['vntrem'].note(n_ + 12, hit, 0.8, attack=hit * 0.9, release=0.08), 0, 0.3, -0.3, 0.5)
    c.add(phoenix_cry(1.1, 2, up=5, down=-4), hit - 0.1, 0.6, 0.1, 0.55)
    for n_ in (50, 62, 69, 74, 81):
        c.add(I['bell' if n_ < 70 else 'chime'].note(n_, 1.6, 0.9, release=0.7), hit, 0.4, (n_ - 62) / 40, 0.45)
    for n_, inst in ((50, 'hornst'), (57, 'hornst'), (62, 'tptst'), (69, 'tptst')):
        c.add(I[inst].note(n_, 0.5, 0.95, release=0.3), hit, 0.45, 0, 0.5)
    c.add(giant('ff_1'), hit, 0.7, 0, 0.2)
    c.add(one(PI + '/Mark Trees/Legacy/windchimes_fastAsc1.wav', 1.0, 0, dur=1.6, release=0.9), hit - 0.3, 0.18, 0.3, 0.5)
    c.add(one(PI + '/Clash Cymbals 1/cymbal_crash1_mf1.wav', 1.0, dur=1.8, release=1.2), hit, 0.3, 0.1, 0.4)
    return fin(c.out(IR_L, 0.5), 2.7, -3, 0.8, lufs_t=-14, mono=False, comp=True)


# ====================================================================== ANTICIPATION
def anticipation_loop():
    """2 bars (4.8 s). Tremolo cluster + heartbeat that doubles in bar 2 + a breathing fire bed. Seamless."""
    L = 2 * BAR; n = int(round(L * SR)); xf = int(0.7 * SR)
    bed = Track(L + 1.2)
    for midi, inst, gain, pan in ((38, 'ctrem', 0.8, 0.3), (45, 'ctrem', 0.6, 0.2), (62, 'vntrem', 0.45, -0.3), (63, 'vntrem', 0.32, -0.35), (69, 'vntrem', 0.35, -0.2)):
        for k in range(3):       # overlapping re-bows so no single sample has to last 6 s
            bed.add(I[inst].note(midi, 2.4, 0.8, attack=0.5, release=0.7, offset=0.3), k * 2.0 - 0.3, gain, pan)
    bed.add(nrm(seg('bow', L + 1.1, 3, start=2.0)) * 0.3, 0, 1.0, 0.1)
    bed.add(lp(seg('ocean2', L + 1.1, 4), 2200) * 0.22 * flutter(int((L + 1.1) * SR), 6, 0.4, 5), 0, 1.0)
    loop = xfade_loop(bed.b, n, xf)
    per = Track(L + 3)
    for s in range(32):
        bar2 = s >= 16
        if s % 4 == 0 or (bar2 and s % 2 == 0):
            acc = 1.0 if s % 8 == 0 else 0.7
            per.add(lp(bdrum('mf1', 2, 0.4, 700), 700), s * L / 32, 0.4 * acc, 0)
            per.add(hp(one(g(PM + '/Frame Drum/HDrumL_HitMuted_v*', s), acc, 0, dur=0.2), 140), s * L / 32, 0.8, 0)
            per.add(one(g(PI + '/Claves/Claves1_Hit_v1*'), 1.0, -19, dur=0.06, release=0.04), s * L / 32, 0.25 * acc, 0)
        if s % 4 == 1:           # the off-beat of the heartbeat: lub-DUB
            per.add(one(g(PM + '/Frame Drum/HDrumS_HitMuted_v*', s), 0.6, -2, dur=0.14), s * L / 32 + 0.03, 0.65, 0.15)
        if bar2:
            per.add(one(g(PM + '/Frame Drum/HDrumS_HitMuted_v*', s), 0.35 + 0.03 * (s - 16), 0, dur=0.1), s * L / 32, 0.35, 0.2)
    per.add(nrm(grains(gsrc('crackle'), L, 30, 9, glen=(0.002, 0.02), pitch=(-14, 2), power=2.5, lo=900)) * 0.25, 0)
    dry = per.b
    loop = bright(loop, 4, 1500) * 1.9
    wet = conv(hp(dry + np.pad(loop, ((0, len(dry) - n), (0, 0))) * 0.5, 200), IR_S)[:len(dry)] * 0.4
    p = dry + wet
    for k in range(0, len(p), n):
        sg = p[k:k + n]; loop[:len(sg)] += sg
    y = hp(loop, 40, 2)
    y3 = np.tile(y, (3, 1)); y3 = y3 / np.abs(y3).max() * db(-5)
    y3 = limiter(y3, -6.0); y3 = y3 * db(min(0.0, -21.0 - lufs(y3)))
    return to_mono(y3[n:2 * n])


def anticipation_start():
    c = Cue(1.2); d = 0.6
    cy = one(PI + '/Suspended Cymbal 1/susCymb1_cresc_1.5s.wav', 1.0, trim=False); pk = int(np.argmax(np.abs(cy).max(1)))
    cs = cy[max(0, pk - int(d * SR)):pk + int(0.25 * SR)].copy(); c.add(cs * envl(len(cs), 0.7, 0.12), 0, 0.5, 0, 0.4)
    c.add(whoosh(d, 300, 3500, seed=51, peak=0.9, decay=0.08, curve=1.5), 0, 0.5, 0, 0.3)
    for n_ in (62, 63):
        c.add(I['vntrem'].note(n_, d, 0.8, attack=d * 0.9, release=0.1), 0, 0.4, 0, 0.4)
    for k in range(5):
        c.add(timp(38, 0.35 + 0.12 * k, 'v3'), d - (5 - k) * 0.085, 0.5, 0, 0.3)
    return fin(bright(c.out(IR_S, 0.4), 5, 1500, 120), 0.85, -7, 0.2)


def anticipation_hit():
    c = Cue(2.5)
    c.add(one(PI + '/Clash Cymbals 1/cymbal_crash1_mf1.wav', 1.0, 0, dur=2.2, release=1.0), 0, 0.5, 0.1, 0.4)
    c.add(bdrum('ff', 0, 1.2, 1200), 0, 0.9, 0, 0.15)
    c.add(timp(38), 0, 0.7, 0.2, 0.3)
    for n_, inst, gn, pan in ((38, 'cspic', .8, .3), (50, 'cspic', .7, .3), (57, 'vaspic', .7, .1), (62, 'vnspic', .7, -.3), (69, 'vnspic', .6, -.3), (74, 'vnspic', .6, -.3)):
        c.add(I[inst].note(n_, 0.5, 0.95, release=0.3), 0, gn * 0.6, pan, 0.5)
    for n_, inst in ((50, 'hornst'), (57, 'hornst'), (62, 'tptst'), (38, 'tbnst')):
        c.add(I[inst].note(n_, 0.5, 0.9, release=0.3), 0, 0.45, 0, 0.5)
    c.add(fire(0.9, seed=31, bright=5000, body=0.2), 0, 0.4, 0, 0.3)
    c.add(anvil(2, 3, -5), 0, 0.4, -0.1, 0.35)
    return fin(c.out(IR_L, 0.5), 2.0, -4, 0.6)


def anticipation_miss():
    """Near miss: the tension sags: tremolo cluster glides down a fourth, a soft exhale, one muffled thud. Never a 'lose' jingle."""
    c = Cue(1.6)
    t = Track(1.2)
    for n_ in (62, 63, 69):
        t.add(I['vntrem'].note(n_, 0.9, 0.7, attack=0.01, release=0.3), 0, 0.4, 0)
    t.add(I['ctrem'].note(45, 0.9, 0.7, attack=0.01, release=0.3), 0, 0.5, 0)
    gl = glide(t.b[:int(1.0 * SR)], 0, -6, 0.8)
    c.add(gl * envl(len(gl), 0.02, 0.28), 0, 0.7, 0, 0.5)
    c.add(whoosh(0.5, 2400, 350, seed=57, peak=0.1, decay=0.3), 0, 0.5, 0, 0.3)
    c.add(lp(one(g(PM + '/Frame Drum/HDrumL_HitMuted_v2*'), 1.0, -6, dur=0.3), 600), 0.28, 0.5, 0, 0.2)
    return fin(bright(c.out(IR_S, 0.45), 7, 1500, 150), 0.8, -10, 0.35)


# ====================================================================== WINS / TUMBLES
def win_chime(k, premium):
    """Win highlight for tumble k (0..7): rises one scale step per consecutive tumble. Low wins: dulcimer + hand chime
    dyad. Premium wins: three-note arpeggio with bell, soft horn and glock sparkle."""
    n_ = SC[k] + 12; u = k / 7
    c = Cue(1.8)
    fifth = n_ + 7 if (n_ % 12) not in (4, 9 + 100) else n_ + 7
    if n_ % 12 == 4:          # E -> use the minor sixth so we stay inside D minor (E-B would leave the key)
        fifth = n_ + 5
    if not premium:
        for j, (m_, t) in enumerate(((n_, 0.0), (fifth, 0.055))):
            c.add(I['chime'].note(m_, 0.9, 0.75 + 0.2 * u, release=0.4), t, 0.5, 0, 0.4)
            c.add(I['dul'].note(m_ - 12, 0.9, 0.8, release=0.4), t, 0.5, 0, 0.3)
        c.add(I['glock'].note(n_ + 12, 0.6, 0.55, release=0.4), 0.0, 0.12 + 0.12 * u, 0, 0.4)
        c.add(lp(one(PI + '/Woodblock/wood_click_pp_rr1.wav', 1.0, k - 4, dur=0.04, release=0.03), 8000), 0, 0.25, 0, 0.1)
        dur = 0.8 + 0.1 * u
    else:
        third = n_ + (4 if n_ % 12 in (5, 0, 10) else 3)
        for j, m_ in enumerate((n_, third, fifth, n_ + 12)):
            t = j * 0.06
            c.add(I['chime'].note(m_, 1.1, 0.8 + 0.15 * u, release=0.5), t, 0.45, 0, 0.4)
            c.add(I['harp'].note(m_ - 12, 1.1, 0.85, release=0.5), t, 0.45, 0, 0.35)
            c.add(I['glock'].note(m_ + 12, 0.8, 0.6, release=0.4), t, 0.18 + 0.1 * u, 0, 0.45)
        c.add(I['bell'].note(n_ - 12, 1.3, 0.8, release=0.6), 0, 0.42, 0, 0.4)
        c.add(I['hornst'].note(n_ - 24, 0.4, 0.7, release=0.3), 0, 0.3, 0, 0.5)
        c.add(hp(anvil(k, 1, k - 3, 0.5), 500), 0, 0.2, 0, 0.3)
        c.add(hp(one(g(PI + '/Bell Tree/Stroke/*', k), 1.0, k * 0.5, dur=0.9, release=0.5), 4000), 0.05, 0.1 + 0.06 * u, 0, 0.5)
        dur = 1.15 + 0.15 * u
    if k == 7:                # top of the ladder: added sparkle so it reads as "capped"
        c.add(hp(one(PI + '/Mark Trees/Legacy/windchimes_fastAsc1.wav', 1.0, 0, dur=1.0, release=0.6), 3000), 0.02, 0.14, 0, 0.5)
        dur += 0.15
    return fin(c.out(IR_S, 0.5), dur, -6, 0.4)


def burn(v):
    """Winning slabs burn away: ember shatter (glass + brick grains) inside a real-fire puff."""
    c = Cue(1.3)
    gb = ['glass_break3', 'glass_break2', 'glass_break4', 'glass_break6'][v]
    c.add(lp(one(MISC + f'/{gb}.wav', 1.0, [-9, -7, -11, -8][v]), 6500), 0.0, 0.5, 0, 0.25)
    b = nrm(src('brick2' if v % 2 == 0 else 'brick1')[:int(0.45 * SR)]) * envl(int(0.45 * SR), 0.05, 0.3)
    c.add(lp(pitch_shift(b, -8 + v), 3500), 0.0, 0.45, 0, 0.2)
    c.add(fire(0.8, seed=40 + v, bright=2800 + 400 * v, body=0.2, crack=75, pops=4), 0.0, 0.7, 0, 0.3)
    c.add(whoosh(0.4, 2800, 500, seed=50 + v, peak=0.08, decay=0.25), 0.0, 0.3, 0, 0.3)
    c.add(nrm(grains(gsrc('grit'), 0.5, 90, 60 + v, glen=(0.006, 0.04), pitch=(-6, 8), power=1.8, lo=800, hi=8000)) * envl(int(0.5 * SR), 0.05, 0.3), 0.02, 0.3, 0, 0.3)
    c.add(lp(one(g(PM + '/Frame Drum/HDrumL_HitMuted_v*', v), 1.0, -8, dur=0.3), 400), 0.0, 0.3, 0, 0.1)
    return fin(bright(c.out(IR_S, 0.4), 6, 1500, 110), 0.9, -6, 0.3)


def ember_ignite(v):
    c = Cue(1.0)
    gq = nrm(src('guiro')[int(0.1 * SR):int(0.32 * SR)])
    gq = hp(pitch_shift(gq, 3 + 2 * v), 1200); c.add(gq * envl(len(gq), 0.4, 0.3), 0, 0.45, 0, 0.2)     # the strike
    c.add(whoosh(0.3, 900, 4200, seed=71 + v, peak=0.55, decay=0.15), 0.05, 0.45, 0, 0.3)
    c.add(fire(0.5, seed=73 + v, bright=4200, body=0.22, crack=110, pops=5), 0.08, 0.55, 0, 0.3)
    c.add(I['chime'].note(86 if v == 0 else 81, 0.4, 0.6, release=0.3), 0.09, 0.22, 0, 0.4)
    c.add(hp(one(g(PI + '/Cajon/Cajon_hit1_mp_rr1*'), 1.0, 3, dur=0.1, release=0.07), 200), 0.08, 0.3, 0, 0.1)
    return fin(c.out(IR_S, 0.35), 0.6, -9, 0.25)


EMBER = [62, 65, 69, 74, 77, 81, 86, 86]


def ember_step(k):
    """Multiplier ladder x2..x256: hammer on glowing iron. Climbs the D minor arpeggio; x256 (k=7) is the special."""
    n_ = EMBER[k] + 12; u = k / 7
    c = Cue(2.2)
    c.add(anvil(k, 2 if k < 3 else 3, -6 + 1.5 * k, 0.5 + 0.4 * u), 0.0, 0.42 + 0.2 * u, 0, 0.3)
    c.add(I['chime'].note(n_, 0.9, 0.7 + 0.25 * u, release=0.4), 0.0, 0.55, 0, 0.4)
    c.add(I['dul'].note(n_ - 12, 0.9, 0.85, release=0.4), 0.0, 0.45, 0, 0.35)
    if k >= 2:
        c.add(I['glock'].note(n_ + 12 if n_ + 12 <= 108 else n_, 0.7, 0.6, release=0.4), 0.0, 0.12 + 0.16 * u, 0, 0.45)
    if k >= 4:
        c.add(I['bell'].note(n_ - 24, 1.0, 0.8, release=0.5), 0.0, 0.22 + 0.25 * (u - 0.5), 0, 0.4)
        c.add(bdrum('mf1' if k < 6 else 'f', 2, 0.5, 900), 0, 0.3 + 0.2 * u, 0, 0.1)
    wd = 0.22 + 0.06 * u
    c.add(whoosh(wd, 700 * 2 ** (k / 8), 2500 * 2 ** (k / 6), seed=60 + k, q=1.5, peak=0.7, decay=0.1), 0.0, 0.25 + 0.12 * u, 0, 0.3)
    c.add(fire(0.4 + 0.25 * u, seed=70 + k, bright=3000 + 2500 * u, body=0.25, crack=60 + 80 * u, pops=2 + 4 * u), 0.0, 0.3 + 0.25 * u, 0, 0.3)
    dur = 0.75 + 0.35 * u
    if k == 7:
        for j, m_ in enumerate((74, 77, 81, 86, 89, 93, 98)):
            c.add(I['chime'].note(m_, 1.2, 0.9, release=0.6), 0.04 * j, 0.4, 0, 0.45)
            c.add(I['harp'].note(m_ - 12, 1.2, 0.9, release=0.6), 0.04 * j, 0.35, 0, 0.4)
        c.add(hp(one(g(PI + '/Bell Tree/Stroke/*', 2), 1.0, 3, dur=1.2, release=0.7), 3500), 0.02, 0.22, 0, 0.5)
        c.add(I['bell'].note(50, 1.6, 0.95, release=0.8), 0, 0.5, 0, 0.4)
        c.add(one(PI + '/Gong 1/gong_mf.wav', 1.0, 0, dur=1.6, release=1.0), 0, 0.3, 0, 0.3)
        for n2, inst in ((50, 'hornst'), (57, 'hornst'), (62, 'tptst')):
            c.add(I[inst].note(n2, 0.4, 0.9, release=0.3), 0, 0.35, 0, 0.5)
        dur = 1.7
    return fin(c.out(IR_S if k < 7 else IR_L, 0.45), dur, -7 + 4 * u, 0.35)


def ember_collect():
    c = Cue(1.6); hit = 0.32
    c.add(whoosh(hit + 0.05, 500, 4800, seed=81, peak=0.9, decay=0.06, curve=1.4), 0, 0.5, 0, 0.3)
    c.add(nrm(grains(gsrc('coin'), hit, 60, 82, glen=(0.02, 0.07), pitch=(0, 12), power=1.4, decay=(30, 120))) * envl(int(hit * SR), 0.8, 0.2), 0, 0.2, 0, 0.3)
    c.add(anvil(0, 3, -3, 0.8), hit, 0.55, 0, 0.3)
    c.add(bdrum('f', 0, 0.6, 1000), hit, 0.6, 0, 0.1)
    for n_ in (62, 69, 74, 81):
        c.add(I['chime' if n_ > 70 else 'bell'].note(n_, 0.9, 0.9, release=0.5), hit, 0.4, 0, 0.4)
    c.add(I['dul'].note(74, 0.8, 0.9, release=0.4), hit, 0.4, 0, 0.35)
    c.add(fire(0.5, seed=83, bright=4500, body=0.2, crack=80), hit, 0.35, 0, 0.3)
    return fin(c.out(IR_S, 0.45), 1.15, -5, 0.4)


def tumble_tick(v):
    c = Cue(0.3)
    c.add(I['glock'].note((86, 89, 93)[v], 0.07, 0.5, release=0.05), 0, 0.4, 0, 0.1)
    c.add(one(g(PI + '/Claves/Claves%d_Hit_v1*' % (1 + v % 2)), 1.0, (-5, -3, -7)[v], dur=0.04, release=0.03), 0, 0.5, 0, 0.1)
    c.add(one(g(PI + '/Triangles/Triangle1_HitM_v1_rr*', v), 1.0, 0, dur=0.06, release=0.05), 0, 0.2, 0, 0.1)
    return fin(c.out(IR_S, 0.1), 0.09, -14, 0.04)


def round_win(k):
    """End-of-round tag for totals below the big-win tiers: 3 / 5 / 7-note flourish landing on D."""
    seqs = [(69, 74, 77), (62, 65, 69, 74, 77), (62, 65, 69, 74, 77, 81, 86)]
    c = Cue(2.6); st = 0.075
    for j, n_ in enumerate(seqs[k]):
        last = j == len(seqs[k]) - 1
        c.add(I['dul'].note(n_, 1.0 if last else 0.4, 0.8 + 0.03 * j, release=0.5), j * st, 0.5, 0, 0.35)
        c.add(I['harp'].note(n_ - 12, 1.0 if last else 0.4, 0.8, release=0.5), j * st, 0.45, 0, 0.35)
        if last or k == 2:
            c.add(I['chime'].note(n_ + 12, 1.0, 0.8, release=0.5), j * st, 0.4, 0, 0.4)
    t_end = (len(seqs[k]) - 1) * st
    if k >= 1:
        c.add(I['bell'].note(62, 1.4, 0.8, release=0.6), t_end, 0.4, 0, 0.4)
        c.add(hp(anvil(1, 2, 0, 0.6), 400), t_end, 0.25, 0, 0.3)
    if k == 2:
        for n_, inst in ((50, 'hornst'), (57, 'hornst'), (62, 'tptst')):
            c.add(I[inst].note(n_, 0.45, 0.85, release=0.3), t_end, 0.4, 0, 0.5)
        c.add(bdrum('f', 0, 0.7, 1000), t_end, 0.5, 0, 0.1)
        c.add(hp(one(g(PI + '/Bell Tree/Stroke/*', 1), 1.0, 0, dur=1.0, release=0.6), 3500), t_end, 0.15, 0, 0.5)
    return fin(c.out(IR_S, 0.5), [0.9, 1.3, 1.9][k], [-8, -6, -4][k], 0.5)


# ====================================================================== COUNT-UP / CELEBRATION
def countup_loop():
    """1 bar (2.4 s) roll-up in tempo: sixteenth-note dulcimer / glock arpeggio that never resolves + coin shimmer."""
    L = BAR; n = int(round(L * SR)); per = Track(L + 2.5)
    pat = [74, 81, 86, 81, 77, 81, 86, 89, 74, 81, 86, 81, 77, 84, 89, 93]
    for s, n_ in enumerate(pat):
        acc = 1.0 if s % 4 == 0 else 0.7
        per.add(I['dul'].note(n_, 0.2, 0.75 * acc, release=0.2), s * L / 16, 0.5, 0)
        per.add(I['glock'].note(n_ + 12, 0.15, 0.55 * acc, release=0.15), s * L / 16, 0.3, 0)
        per.add(one(g(PI + '/Triangles/Triangle1_HitM_v1_rr*', s), 0.5 * acc, 0, dur=0.07, release=0.05), s * L / 16, 0.25, 0)
    sh = nrm(grains(gsrc('coin'), L, 28, 91, glen=(0.03, 0.1), pitch=(0, 12), power=1.6, decay=(20, 80)))
    per.add(sh * 0.25, 0)
    p = per.b + conv(hp(per.b, 300), IR_S)[:len(per.b)] * 0.3
    loop = np.zeros((n, 2), np.float32)
    for k in range(0, len(p), n):
        sg = p[k:k + n]; loop[:len(sg)] += sg
    y3 = np.tile(hp(loop, 200, 2), (3, 1)); y3 = y3 / np.abs(y3).max() * db(-9)
    return to_mono(limiter(y3, -8.0)[n:2 * n])


def countup_end():
    c = Cue(2.4)
    for n_, inst, gn in ((62, 'bell', .6), (74, 'chime', .5), (81, 'chime', .4), (86, 'chime', .4), (98, 'glock', .25), (62, 'dul', .5), (74, 'dul', .45)):
        c.add(I[inst].note(n_, 1.4, 0.9, release=0.6), 0, gn, 0, 0.4)
    c.add(anvil(0, 3, 2, 0.9), 0, 0.45, 0, 0.3)
    c.add(bdrum('f', 0, 0.6, 1000), 0, 0.5, 0, 0.1)
    c.add(one(g(PI + '/Triangles/Triangle1_Hit_v2_rr1*'), 1.0, 0, dur=1.2, release=0.8), 0, 0.2, 0, 0.3)
    c.add(nrm(grains(gsrc('coin'), 0.5, 40, 95, glen=(0.03, 0.1), pitch=(0, 12), power=1.3, decay=(15, 60))) * envl(int(0.5 * SR), 0.02, 0.4), 0, 0.2, 0, 0.3)
    return fin(c.out(IR_S, 0.5), 1.5, -5, 0.6)


def ember_shower():
    """2 bars (4.8 s) loop: coins and embers raining on iron: sleigh-bell / triangle / anvil grains over crackle."""
    L = 2 * BAR; n = int(round(L * SR)); ext = n + int(1.5 * SR)
    a = nrm(grains(gsrc('coin'), L, 55, 101, glen=(0.04, 0.16), pitch=(-5, 12), power=1.5, decay=(12, 60), pan_w=1.6))
    b = nrm(grains(gsrc('glass'), L, 25, 102, glen=(0.01, 0.05), pitch=(-4, 8), power=2.2, decay=(60, 400), lo=2500, pan_w=1.4)) * 0.35
    cgr = nrm(grains(gsrc('crackle'), L, 50, 103, glen=(0.002, 0.02), pitch=(-12, 4), power=2.4, lo=900)) * 0.4
    sh = nrm(seg('sleigh_shake2', L + 1.0, 7))
    shl = xfade_loop(fit(sh, n + int(0.6 * SR)), n, int(0.6 * SR)) * 0.2
    p = a + b + cgr
    wet = conv(hp(p, 400), IR_S) * 0.3
    full = np.zeros((len(wet), 2), np.float32); full[:n] = p; full += wet
    loop = full[:n].copy(); tail = full[n:]; loop[:len(tail)] += tail[:n]
    loop += shl
    y3 = np.tile(hp(loop, 250, 2), (3, 1)); y3 = y3 / np.abs(y3).max() * db(-8)
    return to_mono(limiter(y3, -7.0)[n:2 * n])


def fanfare(c, t0, chords, vel=0.95, final_dur=2.3):
    """Brass chord sequence helper: chords = [(dt, dur, tpt, horn, tbn, tuba)], last one rings."""
    for i, (dt, dur, tp, hn, tb, tu) in enumerate(chords):
        last = i == len(chords) - 1; rel = 1.2 if last else 0.25; t = t0 + dt
        for n_ in tp:
            c.add(I['tpt'].note(n_, dur, vel, attack=0.01, release=rel), t, 0.55, 0.15, 0.5)
        for n_ in hn:
            c.add(I['horn'].note(n_, dur, vel, attack=0.02, release=rel), t, 0.6, -0.25, 0.55)
        for n_ in tb:
            c.add(I['tbn'].note(n_, dur, vel, attack=0.02, release=rel), t, 0.55, 0.3, 0.5)
        if tu:
            c.add(I['tuba'].note(tu, dur, vel, attack=0.02, release=rel), t, 0.5, 0.1, 0.3)


def tier(k):
    """Win-tier title stingers, escalating: SMOULDER, BLAZE, INFERNO, REBIRTH, MAX WIN.
    Open fifths on D (no third) so each sits over any bar of the Bb-C-D win loops."""
    c = Cue(6.0); tr = BEAT / 3
    pick = [(0,), (0, 1), (0, 1, 2), (0, 1, 2, 3), (0, 1, 2, 3, 4)][k]
    notes = [62, 69, 74, 81, 86]
    t0 = 0.0
    if k >= 3:                # riser into the hit for the top tiers
        t0 = 0.6 if k == 3 else 1.0
        c.add(whoosh(t0 + 0.05, 250, 5000, seed=110 + k, peak=0.93, decay=0.05, curve=1.6), 0, 0.45, 0, 0.3)
        for j in range(int(t0 / 0.075)):
            c.add(timp(38, 0.3 + 0.6 * j / (t0 / 0.075), 'v3'), j * 0.075, 0.5, 0.2, 0.3)
        cy = one(PI + '/Suspended Cymbal 1/susCymb1_cresc_1.5s.wav', 1.0, trim=False); pk = np.argmax(np.abs(cy).max(1)) / SR
        c.add(cy, t0 - pk, 0.4, 0.1, 0.4)
    # rising pickup notes (triplet eighths), one more per tier, landing on the hit
    npk = len(pick) - 1
    for j in range(npk):
        t = t0 + j * tr
        c.add(I['tptst'].note(notes[j], tr * 0.8, 0.85, release=0.1), t, 0.55, 0.15, 0.5)
        c.add(I['hornst'].note(notes[j] - 12, tr * 0.8, 0.85, release=0.1), t, 0.6, -0.25, 0.5)
        c.add(timp(38 if j % 2 == 0 else 45, 0.6 + 0.1 * j, 'v3'), t, 0.55, 0.2, 0.3)
        c.add(I['dul'].note(notes[j] + 12, 0.3, 0.9, release=0.3), t, 0.35, 0.3, 0.4)
    th = t0 + npk * tr
    top = notes[len(pick) - 1]
    ring = 0.9 + 0.35 * k
    hn = [50, 57, 62] if k >= 1 else [62]
    c.add(I['hornst' if k == 0 else 'horn'].note(62, 0.5 if k == 0 else ring, 0.9, attack=0.02, release=0.3 if k == 0 else 1.0), th, 0.6, -0.25, 0.55)
    if k >= 1:
        for n_ in hn[:-1]:
            c.add(I['horn'].note(n_, ring, 0.92, attack=0.02, release=1.0), th, 0.55, -0.25, 0.55)
        c.add(I['tbn'].note(50, ring, 0.9, attack=0.02, release=1.0), th, 0.5, 0.3, 0.5)
        c.add(I['tbn'].note(38, ring, 0.9, attack=0.02, release=1.0), th, 0.45, 0.3, 0.5)
        c.add(timp(38, 1.0), th, 0.8, 0.2, 0.3)
    if k >= 2:
        for n_ in (69, 74) + ((81,) if k >= 3 else ()):
            c.add(I['tpt'].note(n_, ring, 0.95, attack=0.01, release=1.0), th, 0.5, 0.15, 0.5)
        c.add(I['tuba'].note(38, ring, 0.9, attack=0.02, release=0.9), th, 0.5, 0.1, 0.3)
        c.add(one(PI + '/Clash Cymbals 1/cymbal_crash1_%s.wav' % ('mf1', 'mf2', 'ff2', 'ff3', 'ff2')[k], 1.0, dur=2.5 + 0.3 * k, release=1.5), th, 0.4 + 0.05 * k, 0.1, 0.4)
        c.add(giant('ff_1' if k < 4 else 'ff_2'), th, 0.6 + 0.08 * k, 0, 0.2)
    if k >= 3:
        c.add(vox_chord((50, 57, 62, 69, 74), ring + 0.3, release=1.2), th, 0.55, 0, 0.7)
        c.add(one(PI + '/Gong 1/gong_%s.wav' % ('f' if k == 3 else 'fff'), 1.0, 0, dur=3.2, release=2.0), th, 0.45, 0, 0.35)
        for n_ in (66, 74, 81):           # the major third arrives only at the top: the Crown's picardy
            c.add(I['vntrem'].note(n_, ring, 0.8, attack=0.05, release=1.0), th, 0.25, -0.35, 0.5)
    c.add(anvil(k, 3, -5 + k, 1.0 + 0.2 * k), th, 0.5 + 0.05 * k, -0.1, 0.35)
    c.add(bdrum('f' if k < 2 else 'ff', 0, 1.0 + 0.2 * k, 1300), th, 0.7 + 0.06 * k, 0, 0.15)
    c.add(I['bell'].note(62, 1.6 + 0.4 * k, 0.9, release=0.9), th, 0.5, 0, 0.4)
    c.add(I['chime'].note(top + 12 if top < 86 else top, 1.2 + 0.3 * k, 0.9, release=0.7), th, 0.4, 0.2, 0.4)
    c.add(I['dul'].note(top, 1.2, 0.95, release=0.6), th, 0.4, 0.3, 0.4)
    c.add(fire(0.8 + 0.3 * k, seed=120 + k, bright=4000 + 400 * k, body=0.25, crack=60 + 15 * k), th, 0.32 + 0.05 * k, 0, 0.3)
    if k == 4:                # MAX: bell peal + organ under the chord + harp sweep
        for j, n_ in enumerate((86, 81, 78, 74, 69, 74, 78, 81, 86)):
            c.add(I['bell'].note(n_ - 12, 1.5, 0.9, release=0.9), th + 0.12 * j, 0.4, 0.3 - 0.07 * j, 0.45)
        for n_ in (38, 50, 57, 62, 66, 69):
            c.add(I['orgl'].note(n_, ring + 0.6, 0.9, attack=0.03, release=1.2), th, 0.5, (n_ - 55) / 40, 0.5)
        for j, n_ in enumerate((50, 57, 62, 66, 69, 74, 78, 81, 86, 90)):
            c.add(I['harp'].note(n_, 1.4, 0.9, release=0.7), th + 0.03 + 0.04 * j, 0.35, -0.4 + 0.08 * j, 0.45)
        c.add(one(PI + '/Mark Trees/Legacy/windchimes_asc1.wav', 1.0, 0, dur=3.0, release=1.5), th, 0.16, 0.3, 0.5)
    dur = th + [1.5, 2.0, 2.6, 3.2, 3.9][k]
    y = c.out(IR_L, 0.5)
    return fin(y, dur, [-4, -3.5, -3, -2.5, -2][k], [0.6, 0.8, 1.0, 1.3, 1.6][k], lufs_t=[-16.5, -15.2, -14, -13, -12][k], mono=False, comp=True)


def bigwin_end():
    """Clean end tag for any bgm_win_* loop: D major tutti, bells ring out."""
    c = Cue(5.5); tr = BEAT / 3
    for j in range(3):
        c.add(I['tptst'].note(74, tr * 0.8, 0.85 + 0.05 * j, release=0.1), j * tr, 0.6, 0.15, 0.5)
        c.add(I['hornst'].note(62, tr * 0.8, 0.85, release=0.1), j * tr, 0.6, -0.25, 0.5)
        c.add(I['tbnst'].note(50, tr * 0.8, 0.85, release=0.1), j * tr, 0.5, 0.3, 0.5)
        c.add(timp(45, 0.6 + 0.15 * j, 'v3'), j * tr, 0.6, 0.2, 0.3)
    th = 3 * tr
    fanfare(c, th, [(0, 2.4, (81, 78, 74), (69, 66, 62), (57, 50), 38)], 1.0)
    c.add(timp(38, 1.0), th, 0.8, 0.2, 0.3); c.add(bdrum('ff', 0, 1.5, 1500), th, 0.7, 0, 0.15); c.add(giant('ff_2'), th, 0.6, 0, 0.2)
    c.add(one(PI + '/Clash Cymbals 1/cymbal_crash1_ff2.wav', 1.0), th, 0.5, 0.1, 0.4)
    c.add(vox_chord((50, 57, 62, 66, 69, 74), 2.3, release=1.2), th, 0.5, 0, 0.7)
    for n_ in (50, 62, 74):
        c.add(I['bell'].note(n_, 3.0, 0.95, release=1.2), th, 0.45, 0, 0.4)
    for j, n_ in enumerate((62, 66, 69, 74, 78, 81, 86)):
        c.add(I['harp'].note(n_, 1.5, 0.9, release=0.7), th + 0.04 * j, 0.35, -0.3 + 0.1 * j, 0.45)
    c.add(anvil(2, 3, -5, 1.2), th, 0.45, -0.1, 0.35)
    c.add(fire(1.4, seed=131, bright=4500, body=0.3), th, 0.3, 0, 0.3)
    return fin(c.out(IR_L, 0.5), 4.2, -2.5, 1.4, lufs_t=-12.5, mono=False, comp=True)


def max_win():
    """The one-off max-win special: riser, phoenix cry, three hammer blows, then the D major chord with full organ and peal."""
    c = Cue(9.0); hit = 1.6
    c.add(whoosh(hit + 0.05, 180, 6000, seed=141, peak=0.95, decay=0.04, curve=1.8, grit=0.2), 0, 0.5, 0, 0.3)
    rg = one(PI + '/Gong 1/gong_fff.wav', 1.0, 0, dur=hit + 0.1)[::-1].copy(); rg *= (np.linspace(0, 1, len(rg)) ** 2)[:, None]
    c.add(rg, 0, 0.5, 0, 0.3)
    for j in range(int(hit / 0.07)):
        c.add(timp(38, 0.25 + 0.7 * j / (hit / 0.07), 'v3'), j * 0.07, 0.5, 0.2, 0.3)
    for n_ in (62, 69, 74, 75):
        c.add(I['vntrem'].note(n_ + 12, hit, 0.85, attack=hit * 0.9, release=0.05), 0, 0.3, -0.3, 0.5)
    c.add(phoenix_cry(1.2, 3, up=5, down=-6), hit - 0.75, 0.5, 0.1, 0.55)
    blows = [(hit, 46, (77, 70), (65, 62, 58), (53, 46), 34), (hit + BEAT, 48, (79, 72), (67, 64, 60), (55, 48), 36)]
    for t, tm, tp, hn, tb, tu in blows:
        fanfare(c, t, [(0, BEAT * 0.9, tp, hn, tb, tu)], 0.95)
        c.add(timp(tm, 1.0), t, 0.8, 0.2, 0.3); c.add(giant('ff_1'), t, 0.7, 0, 0.2); c.add(anvil(1, 3, -7, 0.8), t, 0.5, -0.1, 0.35)
        c.add(bdrum('ff', 0, 1.0, 1400), t, 0.7, 0, 0.15)
    th = hit + 2 * BEAT
    fanfare(c, th, [(0, 3.4, (86, 81, 78, 74), (69, 66, 62), (57, 50), 38)], 1.0)
    for n_ in (26 + 12, 50, 57, 62, 66, 69, 74):
        c.add(I['orgl'].note(n_, 3.6, 0.95, attack=0.03, release=1.4), th, 0.55, (n_ - 55) / 40, 0.5)
    c.add(vox_chord((50, 57, 62, 66, 69, 74, 78), 3.4, release=1.4), th, 0.6, 0, 0.7)
    c.add(timp(38, 1.0), th, 0.9, 0.2, 0.3); c.add(giant('ff_2'), th, 0.8, 0, 0.2); c.add(bdrum('ff', -2, 2.0, 1500), th, 0.8, 0, 0.15)
    c.add(one(PI + '/Gong 1/gong_fff.wav', 1.0, 0, dur=4.5, release=2.5), th, 0.55, 0, 0.35)
    c.add(one(PI + '/Clash Cymbals 1/cymbal_crash1_ff3.wav', 1.0), th, 0.5, 0.1, 0.4)
    c.add(anvil(2, 3, -5, 1.4), th, 0.5, -0.1, 0.35)
    for j, n_ in enumerate((86, 81, 78, 74, 69, 66, 62, 66, 69, 74, 78, 81, 86, 90)):
        c.add(I['bell'].note(n_ - 12, 1.6, 0.9, release=1.0), th + 0.15 * j, 0.42, 0.35 * math.sin(j), 0.45)
        c.add(I['chime'].note(n_, 1.2, 0.85, release=0.7), th + 0.15 * j, 0.25, -0.35 * math.sin(j), 0.45)
    for j, n_ in enumerate((38, 50, 57, 62, 66, 69, 74, 78, 81, 86, 90, 93)):
        c.add(I['harp'].note(n_, 1.6, 0.9, release=0.8), th + 0.03 + 0.035 * j, 0.35, -0.5 + 0.09 * j, 0.45)
    c.add(one(PI + '/Mark Trees/Legacy/windchimes_slowAsc1.wav', 1.0, 0, dur=4.0, release=2.0), th, 0.16, 0.3, 0.5)
    c.add(fire(2.6, seed=143, bright=5000, body=0.35, crack=80), th, 0.35, 0, 0.3)
    return fin(c.out(IR_L, 0.55), th + 4.4, -2, 1.8, lufs_t=-11.5, mono=False, comp=True)


# ====================================================================== FEATURE
def trigger():
    c = Cue(6.5); hit = 1.3
    cy = one(PI + '/Suspended Cymbal 1/susCymb1_cresc_1.5s.wav', 1.0, trim=False); pk = np.argmax(np.abs(cy).max(1)) / SR
    c.add(cy, hit - pk, 0.5, 0.1, 0.4)
    rg = one(PI + '/Gong 1/gong_fff.wav', 1.0, 0, dur=hit + 0.1)[::-1].copy(); rg *= (np.linspace(0, 1, len(rg)) ** 2)[:, None]
    c.add(rg, 0.0, 0.5, 0, 0.3)
    c.add(whoosh(hit, 200, 6000, seed=90, peak=0.93, decay=0.05, curve=1.7, grit=0.2), 0.0, 0.45, 0, 0.3)
    for n_ in (50, 57, 62, 63):
        c.add(I['vntrem'].note(n_ + 12, hit, 0.8, attack=hit * 0.9, release=0.05), 0.0, 0.3, -0.3, 0.5)
    for k in range(8):
        c.add(timp(38, 0.3 + 0.09 * k, 'v3'), hit - (8 - k) * 0.075, 0.55, 0.2, 0.3)
    c.add(one(PI + '/Gong 1/gong_fff.wav', 1.0, 0, dur=4.2, release=2.5), hit, 0.7, 0, 0.35)
    c.add(bdrum('ff', -2, 2.0, 1500), hit, 1.0, 0, 0.15); c.add(giant('ff_2'), hit, 0.8, 0, 0.2)
    c.add(timp(38, 1.0), hit, 0.8, 0.2, 0.3)
    c.add(anvil(2, 3, -7, 1.5), hit, 0.4, -0.1, 0.4)
    for n_, gn in ((38, .5), (45, .5), (50, .55), (57, .5), (62, .45)):
        c.add(I['horn'].note(n_, 2.6, 0.95, attack=0.02, release=1.2), hit, gn * 0.6, -0.2, 0.55)
        c.add(I['tbn'].note(n_ if n_ < 58 else n_ - 12, 2.6, 0.9, attack=0.02, release=1.2), hit, gn * 0.4, 0.25, 0.5)
    for n_ in (62, 69, 74):
        c.add(I['tpt'].note(n_, 2.4, 0.9, attack=0.02, release=1.1), hit, 0.3, 0.15, 0.5)
    c.add(I['tuba'].note(38, 2.6, 0.9, attack=0.02, release=1.0), hit, 0.45, 0.1, 0.3)
    c.add(vox_chord((50, 57, 62, 65, 69, 74), 2.8, release=1.3), hit, 0.6, 0, 0.7)
    for k, n_ in enumerate((62, 69, 74, 77, 81, 86)):       # the Crown motif's rising fourth, flung upward
        c.add(I['dul'].note(n_ + 12, 1.5, 0.9, release=0.6), hit + 0.12 + 0.085 * k, 0.4, 0.3, 0.45)
        c.add(I['harp'].note(n_, 1.5, 0.9, release=0.6), hit + 0.12 + 0.085 * k, 0.4, -0.3, 0.45)
    c.add(I['bell'].note(62, 3.5, 0.95, release=1.2), hit, 0.5, 0, 0.4)
    c.add(I['bell'].note(50, 3.5, 0.95, release=1.2), hit, 0.45, 0, 0.4)
    c.add(fire(2.4, seed=95, bright=5000, body=0.32, crack=80, pops=4), hit, 0.5, 0, 0.3)
    return fin(c.out(IR_L, 0.55), 5.6, -2, 1.5, lufs_t=-12, mono=False, comp=True)


def wipe(inward):
    """Fire wipe across the screen. in: swells to a thump as the screen is covered. out: releases and falls away."""
    c = Cue(2.2)
    if inward:
        d = 0.45                  # scene/Transition.svelte covers the screen in 0.45 s
        c.add(whoosh(d, 220, 5200, seed=151, peak=0.9, decay=0.06, curve=1.5, grit=0.2), 0, 0.7, 0, 0.3)
        c.add(fire(d + 0.5, seed=152, bright=4500, body=0.5, crack=90, attack=0.45, pops=5), 0, 0.7, 0, 0.3)
        c.add(bdrum('f', -2, 0.8, 900), d - 0.03, 0.7, 0, 0.15)
        c.add(giant('f_1'), d - 0.03, 0.5, 0, 0.2)
        c.add(one(g(PI + '/Claves/Claves1_Hit_v3*'), 1.0, -17, dur=0.1, release=0.06), d - 0.03, 0.35, 0, 0.3)
        dur = 1.1
    else:
        d = 0.9
        c.add(whoosh(d, 5000, 260, seed=153, peak=0.12, decay=0.3, grit=0.15), 0, 0.7, 0, 0.3)
        c.add(fire(d, seed=154, bright=4200, body=0.28, crack=80, attack=0.05, pops=4), 0, 0.6, 0, 0.3)
        c.add(bdrum('mf1', 0, 0.6, 800), 0, 0.5, 0, 0.15)
        c.add(hp(one(g(PI + '/Bell Tree/Stroke/*', 3), 1.0, 0, dur=0.9, release=0.6), 3500), 0.05, 0.12, 0, 0.5)
        dur = 1.2
    return fin(bright(c.out(IR_L, 0.4), 5, 1500, 80), dur, -6.5, 0.4)


def feature_intro():
    """2-bar jingle over the free-spins intro card. Start bgm_feature exactly 4.80 s (2 bars) after this cue starts:
    the pickup lands on its bar 1. The ring-out after 4.8 s is meant to overlap the music."""
    c = Cue(7.5)
    # bar 1: drums announce; bar 2: brass climbs A - Bb - C# (V of D minor) while the roll swells
    for b4, v in ((0, 1.0), (0.75, .6), (1.5, .8), (2, .7), (2.5, .8), (3, .9), (3.5, .7)):
        c.add(giant('ff_1' if v > 0.85 else 'f_1'), T(0, b4), 0.75 * v, 0, 0.2)
        c.add(one(M.P['fd_hit'][int(b4 * 2) % len(M.P['fd_hit'])], v, -2), T(0, b4), 0.5, -0.15, 0.2)
    c.add(timp(38, 1.0), 0, 0.8, 0.2, 0.3)
    for n_, gn in ((50, .5), (57, .5), (62, .5)):
        c.add(I['horn'].note(n_, 4 * BEAT, 0.85, attack=0.03, release=0.3), 0, gn, -0.2, 0.55)
    for (b, n_, d) in ((0, 69, 1.5), (1.5, 74, .5), (2, 76, 1), (3, 77, 1)):       # the motif, once, on trumpet + dulcimer
        c.add(I['tpt'].note(n_, d * BEAT, 0.85, attack=0.02, release=0.2), T(0, b), 0.5, 0.15, 0.5)
        c.add(I['dul'].note(n_, d * BEAT, 0.9, release=0.6), T(0, b), 0.4, 0.3, 0.4)
    ch2 = [(0, 1 * BEAT, (81, 76), (69, 64, 61), (57, 45), 33), (1 * BEAT, 1 * BEAT, (82, 77), (70, 65, 62), (58, 46), 34), (2 * BEAT, 2 * BEAT, (85, 79), (73, 69, 64), (57, 45), 33)]
    for (dt, dur, tp, hn, tb, tu) in ch2:
        fanfare(c, T(1) + dt, [(0, dur * 0.95, tp, hn, tb, tu)], 0.95)
    for k in range(24):
        c.add(one(M.P['snare'][min(len(M.P['snare']) - 1, int(k / 24 * len(M.P['snare'])))], 0.25 + 0.75 * (k / 24) ** 1.3, 0), T(1, k * 4 / 24), 0.5, -0.3, 0.25)
    for j in range(24):
        c.add(timp(45, 0.25 + 0.7 * (j / 24) ** 1.5, 'v3'), T(1, j / 6), 0.5, 0.2, 0.3)
    cy = one(PI + '/Suspended Cymbal 1/susCymb1_cresc_2s.wav', 1.0, trim=False); pk = np.argmax(np.abs(cy).max(1)) / SR
    c.add(cy, T(2) - pk, 0.6, 0.1, 0.4)
    c.add(whoosh(BAR, 250, 5000, seed=161, peak=0.96, decay=0.04, curve=1.8), T(1), 0.35, 0, 0.3)
    for j, n_ in enumerate((57, 61, 64, 69, 73, 76, 81, 85)):
        c.add(I['harp'].note(n_, 0.8, 0.85, release=0.5), T(1, 3) + j * 0.07, 0.35, -0.4 + 0.1 * j, 0.45)
    return fin(c.out(IR_L, 0.5), 6.0, -2.5, 1.2, lufs_t=-13, mono=False, comp=True)


def spins_tick():
    c = Cue(0.5)
    c.add(hp(anvil(0, 1, 7, 0.2), 700), 0, 0.5, 0, 0.25)
    c.add(I['chime'].note(86, 0.15, 0.7, release=0.1), 0, 0.4, 0, 0.3)
    c.add(lp(one(PI + '/Woodblock/wood_click_mp.wav', 1.0, -5, dur=0.05, release=0.03), 7000), 0, 0.5, 0, 0.1)
    return fin(c.out(IR_S, 0.25), 0.25, -11, 0.12)


def retrigger():
    c = Cue(3.0); tr = BEAT / 3
    for j, n_ in enumerate((62, 65, 69)):
        t = j * tr
        c.add(I['tptst'].note(n_ + 12, tr * 0.8, 0.9, release=0.1), t, 0.55, 0.15, 0.5)
        c.add(I['hornst'].note(n_, tr * 0.8, 0.9, release=0.1), t, 0.6, -0.25, 0.5)
        c.add(I['bell'].note(n_, 0.8, 0.85, release=0.5), t, 0.4, 0, 0.4)
        c.add(I['dul'].note(n_ + 12, 0.5, 0.9, release=0.4), t, 0.4, 0.3, 0.4)
        c.add(anvil(j, 2, -3 + 2 * j, 0.4), t, 0.3, -0.1, 0.3)
    th = 3 * tr
    fanfare(c, th, [(0, 0.9, (86, 81), (69, 62), (57, 50), 38)], 0.95)
    c.add(timp(38, 1.0), th, 0.7, 0.2, 0.3); c.add(bdrum('f', 0, 0.8, 1200), th, 0.6, 0, 0.15)
    c.add(I['bell'].note(74, 1.5, 0.95, release=0.8), th, 0.5, 0, 0.4)
    c.add(I['chime'].note(86, 1.2, 0.9, release=0.7), th, 0.4, 0.2, 0.4)
    c.add(one(PI + '/Clash Cymbals 1/cymbal_crash1_mp1.wav', 1.0, dur=1.6, release=1.0), th, 0.35, 0.1, 0.4)
    c.add(fire(0.8, seed=171, bright=4500, body=0.22, crack=70), th, 0.4, 0, 0.3)
    return fin(c.out(IR_L, 0.45), 2.1, -3, 0.8, lufs_t=-14, mono=False, comp=True)


def feature_end():
    """Free spins over: the fire banks down. Motif tail falls Bb - A - D on horn and bowed psaltery over a plagal close."""
    c = Cue(8.0)
    seq = [(0, 'Gm', (0, 82, 1.5), (1.5, 81, .5), (2, 79, 2)), (1, 'A', (0, 81, 2), (2, 76, 1), (3, 73, 1)), (2, 'Dm', (0, 74, 4))]
    for bar, ch, *notes in seq:
        v = M.CH[ch]['v']; last = bar == 2
        for k, n_ in enumerate(v):
            c.add(I['vasus' if k >= 2 else 'csus'].note(n_, 4 * BEAT if not last else 3.2, 0.6, attack=0.25, release=0.8 if not last else 1.6), T(bar), 0.4, (k - 1.5) / 3, 0.5)
        c.add(I['bsus'].note(M.CH[ch]['b'], 4 * BEAT if not last else 3.2, 0.6, attack=0.2, release=0.8 if not last else 1.5), T(bar), 0.5, 0.1, 0.15)
        for (b, n_, d) in notes:
            c.add(I['horn'].note(n_ - 12, d * BEAT if not last else 3.0, 0.7, attack=0.05, release=0.3 if not last else 1.4), T(bar, b), 0.5, -0.2, 0.55)
            c.add(I['psal'].note(n_, d * BEAT if not last else 3.0, 0.7, attack=0.1, release=0.5 if not last else 1.4), T(bar, b), 0.3, 0.2, 0.55)
            c.add(I['dul'].note(n_, d * BEAT, 0.75, release=0.8), T(bar, b), 0.35, 0.3, 0.4)
    c.add(timp(43, 0.6, 'v3'), 0, 0.5, 0.2, 0.3); c.add(timp(45, 0.6, 'v3'), T(1), 0.5, 0.2, 0.3); c.add(timp(38, 0.8), T(2), 0.6, 0.2, 0.3)
    c.add(I['bell'].note(50, 3.5, 0.85, release=1.5), T(2), 0.5, 0, 0.4)
    c.add(one(PI + '/Gong 1/gong_mf.wav', 1.0, 0, dur=3.5, release=2.0), T(2), 0.35, 0, 0.35)
    c.add(fire(2.0, seed=181, bright=2500, body=0.45, crack=40, attack=0.02), T(2), 0.25, 0, 0.3)
    for j, n_ in enumerate((50, 57, 62, 65, 69, 74)):
        c.add(I['harp'].note(n_, 1.8, 0.75, release=0.9), T(2) + 0.06 * j, 0.35, -0.3 + 0.1 * j, 0.45)
    return fin(c.out(IR_L, 0.55), 2 * BAR + 2.8, -4, 1.6, lufs_t=-16, mono=False)


def total_win():
    """TOTAL WIN panel fanfare: Bb - C - D major with timpani, voices and bells."""
    c = Cue(6.0); tr = BEAT / 3
    for k in range(3):
        c.add(I['tptst'].note(74, tr * 0.8, 0.85 + 0.05 * k, release=0.1), k * tr, 0.6, 0.15, 0.5)
        c.add(I['hornst'].note(62, tr * 0.8, 0.85, release=0.1), k * tr, 0.6, -0.25, 0.5)
        c.add(I['tbnst'].note(50, tr * 0.8, 0.85, release=0.1), k * tr, 0.5, 0.3, 0.5)
        c.add(timp(38, 0.6 + 0.15 * k, 'v3'), k * tr, 0.6, 0.2, 0.3)
    t0 = 3 * tr
    fanfare(c, t0, [(0, 0.85, (77, 70), (65, 62, 58), (53, 46), 34), (0.9, 0.85, (79, 72), (67, 64, 60), (55, 48), 36), (1.8, 2.3, (81, 78, 74), (69, 66, 62), (57, 50), 38)], 0.95)
    for t, m_ in ((t0, 46), (t0 + 0.9, 48), (t0 + 1.8, 38)):
        c.add(timp(m_, 1.0), t, 0.8, 0.2, 0.3)
        c.add(bdrum('ff', 0, 1.5, 1500), t, 0.7, 0, 0.15)
    for k in range(10):
        c.add(timp(45, 0.4 + 0.06 * k, 'v3'), t0 + 1.8 - (10 - k) * 0.07, 0.5, 0.2, 0.3)
    c.add(one(PI + '/Clash Cymbals 1/cymbal_crash1_ff2.wav', 1.0), t0 + 1.8, 0.5, 0.1, 0.4)
    c.add(one(PI + '/Clash Cymbals 1/cymbal_crash1_mf2.wav', 1.0), t0, 0.35, -0.1, 0.4)
    c.add(vox_chord((50, 57, 62, 66, 69, 74), 2.3, release=1.2), t0 + 1.8, 0.55, 0, 0.7)
    for n_ in (62, 74):
        c.add(I['bell'].note(n_, 3.0, 0.95, release=1.0), t0 + 1.8, 0.45, 0, 0.4)
    for n_, inst in ((38, 'cspic'), (50, 'cspic'), (62, 'vnspic'), (66, 'vnspic'), (74, 'vnspic')):
        c.add(I[inst].note(n_, 0.5, 0.95, release=0.3), t0 + 1.8, 0.35, 0, 0.5)
    for n_ in (66, 74, 81):
        c.add(I['vntrem'].note(n_, 2.3, 0.8, attack=0.05, release=1.0), t0 + 1.8, 0.25, -0.35, 0.5)
    c.add(hp(one(PI + '/Mark Trees/Legacy/windchimes_fastAsc1.wav', 1.0, 0, dur=3.0, release=1.5), 2500), t0 + 1.8, 0.16, 0.3, 0.5)
    c.add(fire(1.6, seed=80, bright=5000, body=0.3), t0 + 1.8, 0.3, 0, 0.3)
    return fin(c.out(IR_L, 0.5), 5.4, -2, 1.3, lufs_t=-12.5, mono=False, comp=True)


def logo_sting():
    """Load complete / tap to start: a breath of the hall, the motif once on dulcimer, a low bell."""
    c = Cue(8.0)
    for n_, inst, gn in ((38, 'csus', .5), (45, 'csus', .4), (50, 'vasus', .4), (57, 'vasus', .35)):
        c.add(I[inst].note(n_, 4.4, 0.5, attack=1.2, release=1.6), 0, gn, (n_ - 48) / 30, 0.6)
    c.add(vox_chord((50, 57, 62), 4.0, vel=0.6, attack=1.0, release=1.6, vow='oo'), 0.2, 0.4, 0, 0.7)
    for (b, n_, d) in ((1, 69, 1.5), (2.5, 74, .5), (3, 76, 1), (4, 77, 1), (5, 74, 3)):
        c.add(I['dul'].note(n_, d * BEAT, 0.8, release=1.2), T(0, b), 0.5, 0.25, 0.5)
        c.add(I['harp'].note(n_ - 12, d * BEAT, 0.7, release=1.2), T(0, b), 0.4, -0.3, 0.5)
    c.add(I['bell'].note(50, 3.5, 0.85, release=1.5), T(0, 5), 0.55, 0, 0.45)
    c.add(I['chime'].note(86, 2.0, 0.7, release=1.0), T(0, 5), 0.3, 0.2, 0.5)
    c.add(one(PI + '/Gong 1/gong_mf.wav', 1.0, 0, dur=3.5, release=2.0), T(0, 5), 0.3, 0, 0.35)
    c.add(bdrum('mf1', 0, 1.0, 900), T(0, 5), 0.5, 0, 0.15)
    c.add(fire(3.0, seed=191, bright=2600, body=0.5, crack=35, attack=0.3), 0, 0.3, 0, 0.3)
    return fin(bright(c.out(IR_L, 0.6), 2.5, 1500), 6.2, -5, 2.0, lufs_t=-18, mono=False, fade_in=0.05)


# ====================================================================== AMBIENCE
def amb_hall():
    """24 s loop: the ruined hall at night: wind through the vaults (ocean drum and bowed cymbal through slow
    wandering band-passes), a hollow moan (wine glass + didgeridoo, pitched down), far-off hearth crackle, room rumble."""
    L = 8 * BAR; n = int(round(L * SR)); xf = int(3.0 * SR); ext = n + xf
    d = ext / SR
    rr = np.random.default_rng(201)
    def wander(f_lo, f_hi, rate, seed):
        l = lp(np.random.default_rng(seed).standard_normal((ext + SR * 4, 1)).astype(np.float32), rate, 2)[SR * 4:, 0]
        l = (l - l.min()) / (l.max() - l.min() + 1e-9)
        return f_lo * (f_hi / f_lo) ** l
    def moving_bp(x, fc, q=1.0):
        hop = 512; out = np.zeros_like(x); win = np.hanning(hop * 2)[:, None].astype(np.float32)
        pad = np.vstack([np.zeros((hop, 2), np.float32), x, np.zeros((hop * 2, 2), np.float32)]); acc = np.zeros_like(pad)
        for k in range(len(x) // hop + 1):
            a = k * hop; f = float(fc[min(len(fc) - 1, a)])
            sos = signal.butter(1, [f / (1 + 0.5 / q), f * (1 + 0.5 / q)], 'band', fs=SR, output='sos')
            y = signal.sosfilt(sos, pad[max(0, a - 4096):a + hop * 2], axis=0)[-(hop * 2):]
            if len(y) == hop * 2:
                acc[a:a + hop * 2] += y * win
        return acc[hop:hop + len(x)]
    w1 = nrm(moving_bp(seg('ocean1', d, 1), wander(260, 900, 0.12, 2), 1.3)) * (0.5 + 0.5 * flutter(ext, 0.25, 0.8, 3))
    w2 = nrm(moving_bp(seg('ocean3', d, 4) + seg('bow', d, 5, start=2.0) * 0.4, wander(700, 2400, 0.2, 6), 1.6)) * (0.3 + 0.7 * flutter(ext, 0.18, 0.9, 7))
    moan = nrm(lp(pitch_shift(seg('glassw', d * 1.6, 8, start=3.0), -7)[:ext], 900) * 0.15 + lp(pitch_shift(seg('didg', d * 2.1, 9, start=1.0), -12)[:ext], 400) * 0.8) * (0.4 + 0.6 * flutter(ext, 0.1, 0.9, 10))
    room = nrm(lp(seg('room', min(d, 16.0), 11, start=1.0), 220))
    room = fit(np.vstack([room, room[::-1]]), ext)
    bed = w1 * 0.8 + width(w2, 1.4) * 0.35 + moan * 0.18 + room * 0.5
    loop = xfade_loop(bed, n, xf)
    dens = (0.4 + 0.6 * flutter(n, 0.3, 0.9, 12))[:, 0]
    cr = grains(gsrc('crackle'), L, 9, 13, glen=(0.002, 0.03), pitch=(-18, -2), power=2.8, decay=(150, 1200), lo=500, hi=5500, pan_w=1.2, dens=dens)
    pp = grains(gsrc('pop'), L, 0.5, 14, glen=(0.03, 0.09), pitch=(-22, -10), power=1.5, decay=(40, 160), hi=2500, pan_w=0.8)
    far = nrm(cr) * 0.3 + nrm(pp) * 0.25
    wet = conv(far, IR_L) * 0.9                       # distant: mostly reverb
    full = np.zeros((max(len(wet), n), 2), np.float32); full[:n] += far * 0.35; full[:len(wet)] += wet
    loop += (full[:n] + np.pad(full[n:], ((0, max(0, 2 * n - len(full))), (0, 0)))[:n]) * 0.6
    y = lp(hp(loop, 45, 2), 5500, 2); y = mono_below(y, 110)
    y3 = np.tile(y, (3, 1)); y3 = y3 * db(-24 - lufs(y3)); y3 = limiter(y3, -6.0)
    return y3[n:2 * n]


def amb_fire(roar=False):
    """Hearth bed loop (3 bars = 7.2 s): close crackle over a low flame body. roar=True is the free-spins blaze."""
    L = 3 * BAR; n = int(round(L * SR)); xf = int(1.5 * SR); ext = n + xf; d = ext / SR + 0.01
    sg = lambda key, dd, seed, start=None: fit(seg(key, dd, seed, start), ext)
    body = lp(sg('ocean2', d, 21), 1800 if not roar else 3200, 2) * 0.7 + lp(sg('ocean1', d, 22), 600, 2) * 1.6 + lp(sg('ocean3', d, 23), 300, 2) * 1.6 + lp(sg('room', min(d, 15.0), 20, 1.0), 200) * 0.25
    if roar:
        body = body + lp(sg('ocean1', d, 24), 1500, 2) * 0.6 + bp(sg('ocean3', d, 25), 800, 3500) * 0.35
    body = nrm(body * flutter(ext, 9 if not roar else 13, 0.5 if not roar else 0.65, 26) * (0.7 + 0.3 * flutter(ext, 0.4, 0.8, 27)))
    loop = xfade_loop(body, n, xf) * (0.4 if not roar else 0.75)
    dens = (0.35 + 0.65 * flutter(n, 0.5, 0.9, 28))[:, 0]
    cr = grains(gsrc('crackle'), L, 45 if not roar else 80, 29, glen=(0.002, 0.035), pitch=(-16, 3), power=2.7, decay=(150, 1600), lo=600, hi=9000, pan_w=1.5, dens=dens)
    pp = grains(gsrc('pop'), L, 1.6 if not roar else 3.0, 30, glen=(0.02, 0.09), pitch=(-20, -7), power=1.4, decay=(40, 200), hi=3800, pan_w=1.0)
    gl = grains(gsrc('glass'), L, 3, 31, glen=(0.004, 0.02), pitch=(-2, 10), power=2.5, decay=(200, 900), lo=3000, pan_w=1.4)   # ember tinkle
    p = fit(nrm(cr) * 0.55 + nrm(pp) * 0.4 + nrm(gl) * 0.08, n)
    wet = conv(hp(p, 400), IR_S) * 0.25
    full = np.zeros((len(wet), 2), np.float32); full[:n] = p; full += wet
    loop += full[:n]; loop[:len(full) - n] += full[n:]
    y = to_mono(lp(hp(loop, 50, 2), 8000, 2))
    y3 = np.tile(y, (3, 1)); y3 = y3 * db((-22 if not roar else -19) - lufs(y3)); y3 = limiter(y3, -4.0)
    return y3[n:2 * n]


def stone_fall(v):
    """Distant masonry settling somewhere in the hall."""
    c = Cue(4.0); rr = np.random.default_rng(210 + v)
    ts = np.sort(rr.uniform(0, 0.9, 5 + 2 * v)) ** 1.3
    for k, t in enumerate(ts):
        s = rr.uniform(-10, -2)
        c.add(hp(one(g(PI + '/Cajon/Cajon_hit%d_f_rr1*' % (2 + k % 2)), 1.0, s, dur=0.3, release=0.2), 110), t, 0.3 * rr.uniform(0.3, 1), rr.uniform(-0.6, 0.6), 1.0)
        c.add(one(g(PI + '/Claves/Claves%d_Hit_v2*' % (1 + k % 2)), 1.0, s - 12, dur=0.08, release=0.05), t + 0.003, 0.9 * rr.uniform(0.4, 1), rr.uniform(-0.6, 0.6), 1.0)
        c.add(one(PI + '/Woodblock/wood_click_f_rr%d.wav' % (1 + k % 2), 1.0, s - 6, dur=0.1, release=0.07), t + 0.012, 0.7 * rr.uniform(0.4, 1), rr.uniform(-0.6, 0.6), 1.0)
    b = nrm(src('brick1' if v else 'brick2')); c.add(hp(lp(pitch_shift(b, -7), 3500), 400), 0.1, 0.8, -0.3 if v else 0.3, 1.0)
    gr = nrm(grains(gsrc('grit'), 1.4, 40, 215 + v, glen=(0.01, 0.06), pitch=(-12, 0), power=2.0, hi=4000)); c.add(hp(gr * envl(len(gr), 0.1, 0.4), 500), 0.15, 0.7, 0, 1.0)
    c.add(lp(bdrum('mp1', -5, 0.8, 300), 300), float(ts[0]), 0.18, 0, 0.6)
    y = c.dry.b * 0.25 + conv(c.snd.b, IR_L)[:len(c.dry.b)] * 1.0       # far away: reverb-dominant, highs rolled off
    return fin(hp(lp(y, 4500), 150), 3.0, -12, 1.2, fade_in=0.01)


def wind_gust(v):
    d = 3.6 + 0.6 * v
    x = seg('ocean1', d, 220 + v) + seg('ocean3', d, 222 + v) * 0.6 + seg('bow', d, 224 + v, start=3.0) * 0.25
    n = len(x); t = np.arange(n) / n
    fc0, fc1 = (300, 1400) if v == 0 else (450, 2000)
    up = sweep_bp(x[:n // 2], fc0, fc1, 1.4, 0.8); dn = sweep_bp(x[n // 2:], fc1, fc0 * 0.8, 1.4, 1.2)
    y = np.vstack([up, dn]); e = (np.sin(np.pi * np.arange(len(y)) / len(y)) ** 2)[:, None] * flutter(len(y), 3, 0.3, 226 + v)
    y = nrm(y * e)
    moan = lp(pitch_shift(seg('glassw', d * 1.5, 227 + v, start=4.0), -5 - 2 * v)[:len(y)], 1100)
    y[:len(moan)] += nrm(moan) * 0.06 * e[:len(moan)]
    y = y + conv(y, IR_L)[:len(y)] * 0.3
    return fin(y, d, -12, 0.3, fade_in=0.2)


# ====================================================================== registry
JOBS = [('sfx_ui_press', ui_press), ('sfx_ui_spin', ui_spin), ('sfx_slam_stop', slam_stop), ('sfx_bet_limit', bet_limit),
        ('sfx_toggle_on', lambda: toggle(True)), ('sfx_toggle_off', lambda: toggle(False)),
        ('sfx_modal_open', lambda: modal(True)), ('sfx_modal_close', lambda: modal(False)),
        ('sfx_buy_open', buy_open), ('sfx_buy_confirm', buy_confirm), ('sfx_error', error),
        ('sfx_autoplay_start', lambda: autoplay(True)), ('sfx_autoplay_stop', lambda: autoplay(False)),
        ('sfx_land_fast', land_fast), ('sfx_wild_land', wild_land), ('sfx_phoenix_land', phoenix_land), ('sfx_phoenix_rise', phoenix_rise),
        ('sfx_anticipation', anticipation_loop), ('sfx_anticipation_start', anticipation_start), ('sfx_anticipation_hit', anticipation_hit),
        ('sfx_anticipation_miss', anticipation_miss), ('sfx_ember_collect', ember_collect),
        ('sfx_countup', countup_loop), ('sfx_countup_end', countup_end), ('sfx_ember_shower', ember_shower), ('sfx_bigwin_end', bigwin_end),
        ('sfx_max_win', max_win), ('sfx_trigger', trigger), ('sfx_wipe_in', lambda: wipe(True)), ('sfx_wipe_out', lambda: wipe(False)),
        ('sfx_feature_intro', feature_intro), ('sfx_spins_tick', spins_tick), ('sfx_retrigger', retrigger), ('sfx_feature_end', feature_end),
        ('sfx_total_win', total_win), ('sfx_logo_sting', logo_sting),
        ('amb_hall', amb_hall), ('amb_fire', lambda: amb_fire(False)), ('amb_fire_roar', lambda: amb_fire(True))]
JOBS += [(f'sfx_bet_{k + 1}', lambda k=k: bet_step(k)) for k in range(8)]
JOBS += [(f'sfx_spin_start_{v + 1}', lambda v=v: spin_start(v)) for v in range(2)]
JOBS += [(f'sfx_land_{c + 1}_{rr + 1}', lambda c=c, rr=rr: land(c, rr)) for c in range(6) for rr in range(3)]
JOBS += [(f'sfx_tumble_drop_{v + 1}', lambda v=v: tumble_drop(v)) for v in range(3)]
JOBS += [(f'sfx_land_premium_{v + 1}', lambda v=v: land_premium(v)) for v in range(2)]
JOBS += [(f'sfx_scatter_land_{k + 1}', lambda k=k: scatter_land(k)) for k in range(4)]
JOBS += [(f'sfx_win_low_{k + 1}', lambda k=k: win_chime(k, False)) for k in range(8)]
JOBS += [(f'sfx_win_premium_{k + 1}', lambda k=k: win_chime(k, True)) for k in range(8)]
JOBS += [(f'sfx_burn_{v + 1}', lambda v=v: burn(v)) for v in range(4)]
JOBS += [(f'sfx_ember_ignite_{v + 1}', lambda v=v: ember_ignite(v)) for v in range(2)]
JOBS += [(f'sfx_ember_step_{k + 1}', lambda k=k: ember_step(k)) for k in range(8)]
JOBS += [(f'sfx_tumble_tick_{v + 1}', lambda v=v: tumble_tick(v)) for v in range(3)]
JOBS += [(f'sfx_round_win_{k + 1}', lambda k=k: round_win(k)) for k in range(3)]
JOBS += [(f'sfx_tier_{nm}', lambda k=k: tier(k)) for k, nm in enumerate(('smoulder', 'blaze', 'inferno', 'rebirth'))]
JOBS += [(f'amb_stone_fall_{v + 1}', lambda v=v: stone_fall(v)) for v in range(2)]
JOBS += [(f'amb_wind_gust_{v + 1}', lambda v=v: wind_gust(v)) for v in range(2)]


def match(res, prefix, targets, cap_db=-2.5, short=False):
    """Loudness-match a family so variants are even and ladders rise monotonically. short=True uses RMS of the loudest 150 ms."""
    import re
    names = [k for k in res if re.fullmatch(re.escape(prefix) + r'\d+(_\d+)?', k)]
    names.sort(key=lambda s: [int(t) for t in s.replace(prefix, '').split('_')])
    def lv(y):
        if not short:
            return lufs(y)
        e = np.convolve((y ** 2).mean(axis=1), np.ones(int(0.15 * SR)) / int(0.15 * SR), 'same')
        return 10 * np.log10(e.max() + 1e-12)
    for nm, tg in zip(names, targets if hasattr(targets, '__len__') else [targets] * len(names)):
        y = res[nm]
        for _ in range(3):
            y = limiter(y * db(tg - lv(y)), cap_db, release=0.05)
        res[nm] = y


if __name__ == '__main__':
    sel = sys.argv[1:]
    jobs = [(n_, f) for n_, f in JOBS if not sel or any(n_.startswith(s) for s in sel)]
    res = {}
    for name, fn in jobs:
        r = np.random.default_rng(21 + sum(map(ord, name)))
        try:
            res[name] = fn()
        except Exception as ex:
            import traceback; traceback.print_exc(); print('FAILED', name, ex, flush=True)
        print('.', end='', flush=True)
    print()
    for name in res:                 # fold first, so that families are matched as they are shipped (most effects are mono in the sprite)
        if name not in cues.STEREO:
            res[name] = to_mono(res[name])
    if True:
        match(res, 'sfx_land_', -21.5, -6, short=True)
        match(res, 'sfx_spin_start_', -19.0, -6, short=True)
        match(res, 'sfx_land_premium_', -18.0, -6, short=True)
        match(res, 'sfx_tumble_drop_', -22.0, -10, short=True)
        match(res, 'sfx_burn_', -21.0, -5)
        match(res, 'sfx_scatter_land_', [-19.5, -18, -16.5, -13.5], -2)
        match(res, 'sfx_ember_step_', list(np.linspace(-19.5, -14.5, 7)) + [-13.5], -2.5)
        match(res, 'sfx_win_low_', list(np.linspace(-20.5, -18.0, 8)), -5)
        match(res, 'sfx_win_premium_', list(np.linspace(-18.5, -16.0, 8)), -4)
        match(res, 'sfx_bet_', -25.0, -12, short=True)
        match(res, 'sfx_tumble_tick_', -25.0, -13, short=True)
    for name, y in res.items():
        write(name, y)
        e = np.abs(y).max(axis=1)
        print(f"{name:26s} {len(y)/SR:5.2f}s peak {20*np.log10(e.max()+1e-9):5.1f} dBFS start {e[0]:.4f} end {e[-1]:.4f}" + (f"  LUFS {lufs(y):.1f}" if len(y) > SR * 0.45 else ''))
