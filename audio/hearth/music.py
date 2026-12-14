"""Crown of Cinders "hearth" music. D minor, 100 BPM, 4/4 (bar = 2.4 s). Everything shares key and tempo.

usage: python music.py [cue ...]     (no args = all)
cues: bgm_main bgm_feature bgm_feature_layer_inferno bgm_feature_layer_phoenix
      bgm_win_smoulder bgm_win_blaze bgm_win_inferno bgm_win_rebirth bgm_win_max
Sources: VSCO-2 CE and VCSL (both CC0). No soundfont, no generative model.
"""
import sys, glob, math
import numpy as np
from lib import *

BPM = 100.0; BEAT = 60 / BPM; BAR = 4 * BEAT
TAIL = 7.0
hr = np.random.default_rng(11)


def T(bar, beat=0.0):
    return (bar * 4 + beat) * BEAT


def hum(t, s=0.006):
    return max(0.0, t + hr.normal(0, s))


S = VSCO + '/Strings'; B = VSCO + '/Brass'; W = VSCO + '/Woodwinds'
AE = VCSL + '/Aerophones/Edge-blown Aerophones'
PM = VCSL + '/Membranophones/Struck Membranophones'
PI = VCSL + '/Idiophones/Struck Idiophones'
GI = VSCO + '/VSCO 1 Percussion/drums/other/ethnic/giant'
_I = {}
_DEF = dict(
    cspic=('cello_spic', S + '/Cello Section/spic/*.wav'), csus=('cello_sus', S + '/Cello Section/susvib/*.wav'),
    ctrem=('cello_trem', S + '/Cello Section/trem/*.wav'), cpizz=('cello_pizz', S + '/Cello Section/pizzT/*.wav'),
    vaspic=('viola_spic', S + '/Viola Section/spic/*.wav'), vasus=('viola_sus', S + '/Viola Section/susvib/*.wav'),
    vatrem=('viola_trem', S + '/Viola Section/trem/*.wav'),
    vnsus=('violin_sus', S + '/Violin Section/susVib/*.wav'), vntrem=('violin_trem', S + '/Violin Section/Trem/*.wav'),
    vnspic=('violin_spic', S + '/Violin Section/Spic/*.wav'), vnpizz=('violin_pizz', S + '/Violin Section/Pizz/*.wav'),
    svn=('solo_violin', S + '/Solo Violin/Arco Vib/*.wav'),
    bsus=('bass_sus', S + '/Solo Contrabass/SusVib/*.wav', dict(f_lo=22, f_hi=400)),
    bspic=('bass_spic', S + '/Solo Contrabass/Spic/*.wav', dict(f_lo=22, f_hi=400)),
    horn=('horn_sus', B + '/F Horn/sus/*.wav'), tbn=('tbn_sus', B + '/Tenor Trombone/sus/*.wav'),
    tpt=('tpt_sus', B + '/Trumpet/sus/*.wav'), tptv=('tpt_susvib', B + '/Trumpet/susvib/*.wav'),
    tuba=('tuba_sus', B + '/Tuba/sus/*.wav', dict(f_lo=22, f_hi=500)),
    hornst=('horn_stac', B + '/F Horn/stac/*.wav'), tptst=('tpt_stac', B + '/Trumpet/stac/*.wav'), tbnst=('tbn_stac', B + '/Tenor Trombone/stac/*.wav'),
    oboe=('oboe_vib', W + '/Oboe/Vib/*.wav'),
    trec=('tenor_recorder', AE + '/Baroque Tenor Recorder/SusVib/*.wav'),
    brec=('bass_recorder', AE + '/Baroque Bass Recorder/Sustain/*.wav'),
    orgq=('organ_quiet', AE + '/Pipe Organ/Quiet/*.wav', dict(f_lo=25, f_hi=3000)),
    orgl=('organ_loud', AE + '/Pipe Organ/Loud/*.wav', dict(f_lo=25, f_hi=3000, force_oct=1)),
    dul=('dantranh', VCSL + '/Chordophones/Zithers/Dan Tranh/Normal/*.wav'),
    harp=('folkharp', VCSL + '/Chordophones/Composite Chordophones/Folk Harp/*.wav'),
    psal=('psaltery_bow', VCSL + '/Chordophones/Zithers/Psaltery, Bowed and Plucked/LongBow/*.wav'),
    bell=('tubular', PI + '/Tubular Bells 1/*.wav'),
    chime=('handchimes', PI + '/Hand Chimes/*.wav'),
    glock=('glock', PI + '/Glockenspiel/glock_medium_*.wav', dict(f_lo=300, f_hi=5000)),
    vibb=('vibes_bowed', PI + '/Vibraphone/Bowed/*.wav'),
)


class _Lazy(dict):
    def __missing__(self, k):
        d = _DEF[k]
        self[k] = Inst(d[0], d[1], **(d[2] if len(d) > 2 else {}))
        return self[k]


I = _Lazy()


def G(pat):
    f = sorted(glob.glob(pat)); assert f, pat
    return f


P = dict(  # unpitched kits, each list ordered soft -> loud where the names allow
    fd_hit=G(PM + '/Frame Drum/HDrumL_Hit_v*.wav'), fd_mute=G(PM + '/Frame Drum/HDrumL_HitMuted*.wav'),
    fds_hit=G(PM + '/Frame Drum/HDrumS_Hit_v*.wav'), fds_mute=G(PM + '/Frame Drum/HDrumS_HitMuted*.wav'),
    bd=[PM + '/Bass Drum 2/bassdrum_hit_%s.wav' % d for d in ('mp1', 'mf1', 'f', 'ff')],
    tomm=G(PM + '/Tom 1/Mallet/TomH_HitM_v*.wav'),
    shaker=G(PI + '/Shaker, Small/Mid_ShakerHighFaster_*.wav'),
    tamb=G(PI + '/Tambourine 1/Tamb1_Hit_*.wav'),
    dar=G(PM + '/Darbuka/Darbuka_[23]_hit_*.wav'),
    giant=[GI + '/mallet/EthnicLargeMallet_hit_%s.wav' % d for d in ('pp_1', 'mf_1', 'f_1', 'ff_1', 'ff_2')],
    gstick=[GI + '/sticks/EthnicLargeSticks_hit_%s.wav' % d for d in ('p_1', 'mp_1', 'mf_1', 'mf_2', 'f_1', 'f_2')],
    snare=G(PM + '/Snare Drum, Rope Tension/Low/RopeSnare_low_sn_Main_vl*.wav'),
    anvil=G(PI + '/Anvil/Anvil_Hit*_v*_rr1_Mid.wav'),
    brake=G(PI + '/Brake Drum/BrakeDrum1_Hammer_v*_rr1_Mid.wav'),
    sleigh=G(PI + '/Sleigh Bells/Sleighbells_Hit_rr*_Mid.wav'),
)
GONG = PI + '/Gong 1/gong_%s.wav'
CRASH = PI + '/Clash Cymbals 1/cymbal_crash1_%s.wav'

# chord: v = pad voicing (4 voices, low->high), c = ostinato cell tones (root, third, fifth), b = bass root
CH = {
    'Dm': dict(v=[50, 57, 62, 65], c=(38, 41, 45), b=38),
    'Dm/F': dict(v=[53, 57, 62, 65], c=(41, 45, 50), b=41),
    'Bb': dict(v=[46, 53, 62, 65], c=(46, 50, 53), b=34),
    'C': dict(v=[48, 55, 60, 64], c=(36, 40, 43), b=36),
    'Gm': dict(v=[43, 50, 58, 62], c=(43, 46, 50), b=31),
    'A': dict(v=[45, 52, 57, 61], c=(45, 49, 52), b=33),
    'Asus': dict(v=[45, 52, 57, 62], c=(45, 50, 52), b=33),
    'F': dict(v=[53, 57, 60, 65], c=(41, 45, 48), b=41),
    'Eb': dict(v=[51, 55, 58, 63], c=(39, 43, 46), b=39),
    'D': dict(v=[50, 57, 62, 66], c=(38, 42, 45), b=38),
    'Dsus': dict(v=[50, 57, 62, 67], c=(38, 43, 45), b=38),
}
PROG_A = ['Dm', 'Dm', 'Bb', 'C', 'Dm', 'Gm', 'Bb', 'A']
PROG_B = ['F', 'C', 'Gm', 'Dm', 'Bb', 'F', 'Gm', 'A']
PROG_C = ['Gm', 'Dm/F', 'Eb', 'A', 'Bb', 'C', 'Dm', 'Asus']
PROG_F = ['Gm', 'A', 'Bb', 'C', 'Dm', 'Eb', 'Asus', 'A']
PROG_W = ['Bb', 'C', 'D', 'D']

THEME = [  # the Crown motif: A D E F | E D A ...
    [(0, 69, 1.5), (1.5, 74, .5), (2, 76, 1), (3, 77, 1)],
    [(0, 76, 1.5), (1.5, 74, .5), (2, 69, 2)],
    [(0, 70, 1.5), (1.5, 74, .5), (2, 77, 1), (3, 79, 1)],
    [(0, 76, 2), (2, 72, 1), (3, 76, 1)],
    [(0, 77, 1.5), (1.5, 79, .5), (2, 81, 1), (3, 77, 1)],
    [(0, 79, 1.5), (1.5, 77, .5), (2, 74, 2)],
    [(0, 70, 1), (1, 74, 1), (2, 77, 1), (3, 74, 1)],
    [(0, 76, 2), (2, 73, 2)],
]
COUNTER = [  # moves where the theme rests; mostly contrary motion
    [(0, 65, 2), (2, 64, 1), (3, 62, 1)],
    [(0, 57, 2), (2, 62, 1), (3, 65, 1)],
    [(0, 65, 2), (2, 62, 1), (3, 58, 1)],
    [(0, 60, 1), (1, 64, 1), (2, 67, 2)],
    [(0, 69, 2), (2, 65, 2)],
    [(0, 70, 1.5), (1.5, 69, .5), (2, 67, 1), (3, 62, 1)],
    [(0, 65, 2), (2, 70, 2)],
    [(0, 69, 1), (1, 67, 1), (2, 64, 2)],
]
THEME_B = [  # relative-major lift
    [(0, 81, 2), (2, 84, 1), (3, 81, 1)],
    [(0, 79, 3), (3, 76, 1)],
    [(0, 82, 1.5), (1.5, 81, .5), (2, 79, 1), (3, 74, 1)],
    [(0, 77, 3), (3, 74, 1)],
    [(0, 74, 1), (1, 77, 1), (2, 82, 2)],
    [(0, 81, 1.5), (1.5, 79, .5), (2, 77, 2)],
    [(0, 79, 1), (1, 82, 1), (2, 81, 1), (3, 79, 1)],
    [(0, 81, 2), (2, 76, 1), (3, 73, 1)],
]
COUNTER_B = [
    [(0, 65, 3), (3, 67, 1)], [(0, 64, 2), (2, 67, 2)], [(0, 62, 2), (2, 58, 2)], [(0, 57, 2), (2, 62, 1), (3, 65, 1)],
    [(0, 65, 2), (2, 62, 2)], [(0, 60, 2), (2, 65, 1), (3, 69, 1)], [(0, 70, 2), (2, 67, 2)], [(0, 64, 2), (2, 69, 2)],
]
THEME_C = [  # bridge: slower, lyrical; Neapolitan colour on bar 3
    [(0, 74, 2), (2, 79, 2)],
    [(0, 77, 3), (3, 76, .5), (3.5, 74, .5)],
    [(0, 75, 2), (2, 79, 1), (3, 82, 1)],
    [(0, 81, 3), (3, 76, 1)],
    [(0, 74, 1.5), (1.5, 77, .5), (2, 82, 2)],
    [(0, 84, 2), (2, 79, 1), (3, 76, 1)],
    [(0, 77, 1), (1, 81, 1), (2, 86, 2)],
    [(0, 81, 2), (2, 79, 1), (3, 76, 1)],
]
CLIMB = [
    [(0, 79, 2), (2, 82, 2)], [(0, 81, 2), (2, 85, 2)], [(0, 82, 2), (2, 86, 2)], [(0, 84, 1.5), (1.5, 86, .5), (2, 88, 2)],
    [(0, 86, 3), (3, 84, 1)], [(0, 87, 2), (2, 82, 2)], [(0, 86, 4)], [(0, 85, 2), (2, 81, 2)],
]
WIN = [  # fanfare form of the motif over bVI - bVII - I(major)
    [(0, 74, 1), (1, 77, .5), (1.5, 77, .5), (2, 82, 2)],
    [(0, 76, 1), (1, 79, .5), (1.5, 79, .5), (2, 84, 2)],
    [(0, 86, 1.5), (1.5, 81, .5), (2, 86, 1), (3, 88, 1)],
    [(0, 90, 2), (2, 86, 2)],
]
WIN_LOW = [  # harmony line a third / sixth below
    [(0, 70, 1), (1, 74, .5), (1.5, 74, .5), (2, 77, 2)],
    [(0, 72, 1), (1, 76, .5), (1.5, 76, .5), (2, 79, 2)],
    [(0, 81, 1.5), (1.5, 78, .5), (2, 81, 1), (3, 85, 1)],
    [(0, 86, 2), (2, 81, 2)],
]
ACCS = [[1.0, .45, .55, .9, .5, .55, .85, .5], [1.0, .45, .55, .9, .5, .85, .55, .8], [1.0, .5, .85, .5, .55, .9, .5, .6]]
CELLS = [[0, 0, 2, 0, 1, 0, 2, 3], [0, 2, 3, 2, 4, 2, 3, 2], [0, 0, 2, 3, 1, 0, 2, 0]]  # indexes into (root, third, fifth, octave, third+12)


class Mix:
    def __init__(self, bars, tail=TAIL):
        self.bars = bars; self.L = int(round(bars * BAR * SR)); self.sec = bars * BAR + tail
        self.t = {}

    def tr(self, name):
        if name not in self.t:
            self.t[name] = Track(self.sec)
        return self.t[name]

    def note(self, trk, inst, t, midi, beats, vel, pan=0.0, gain=1.0, attack=0.0, release=0.2, legato=0.0, jit=0.006, **kw):
        x = I[inst].note(midi, beats * BEAT + legato, min(1.0, vel), attack=attack, release=release, **kw)
        self.tr(trk).add(x, hum(t, jit), gain, pan)

    def hit(self, trk, key, t, vel=0.8, idx=None, pan=0.0, gain=1.0, semis=0.0, dur=None, layered=False):
        files = P[key]
        if idx is None:
            idx = int(np.clip(round(vel * (len(files) - 1) + hr.integers(-1, 2)), 0, len(files) - 1)) if layered else int(hr.integers(len(files)))
        self.tr(trk).add(one(files[idx], gain * (0.3 + 0.7 * vel), semis + hr.normal(0, 0.08), dur=dur), hum(t, 0.004), 1.0, pan)

    def line(self, trk, inst, bar0, bars_notes, vel, up=0, pan=0.0, gain=1.0, xf=0.07, attack=0.04, release=0.3, lay=0.0, sep=0.0):
        """Monophonic phrase with legato: touching notes are cross-faded (new note enters past its attack
        transient, old note fades under it) instead of re-articulated. Velocity follows a 2-bar arch."""
        flat = []
        for k, bn in enumerate(bars_notes):
            for (b, n, d) in bn:
                flat.append((k * 4 + b, n + up, d))
        for i, (b, n, d) in enumerate(flat):
            nxt = flat[i + 1] if i + 1 < len(flat) else None
            prv = flat[i - 1] if i else None
            slur_out = nxt is not None and abs(nxt[0] - (b + d)) < 0.05 and not sep
            slur_in = prv is not None and abs(b - (prv[0] + prv[2])) < 0.05 and not sep
            ph = (b % 8) / 8.0
            v = vel * (0.9 + 0.14 * math.sin(math.pi * ph)) * (1.04 if b % 4 == 0 else 1.0) * hr.uniform(0.95, 1.04)
            x = I[inst].note(n, d * BEAT - (sep if not slur_out else 0), min(1.0, v), attack=(xf if slur_in else attack),
                             release=(xf * 1.6 if slur_out else release), offset=(0.05 if slur_in else 0.0))
            self.tr(trk).add(x, max(0.0, T(bar0, b) + lay + hr.normal(0, 0.009)), gain, pan)


def cell_notes(ch, cell=0):
    r, t3, t5 = CH[ch]['c']
    tones = (r, t3, t5, r + 12, t3 + 12)
    return [tones[i] for i in CELLS[cell]]


def ostinato(m, bar, ch, vel, viola=False, bass=False, sixteenth=False, cell=0, acc=0, pizz=False, trk='ost'):
    cn = cell_notes(ch, cell); A = ACCS[acc]
    for e in range(8):
        v = vel * (0.55 + 0.45 * A[e]) * hr.uniform(0.92, 1.05)
        m.note(trk, 'cpizz' if pizz else 'cspic', T(bar, e / 2), cn[e], 0.45, v, pan=0.3, release=0.25 if not pizz else 0.5)
        if viola and A[e] > 0.8:
            m.note(trk, 'vaspic', T(bar, e / 2), cn[e] + 12, 0.45, v * 0.9, pan=0.1, release=0.25)
        if bass and A[e] > 0.8:
            m.note(trk, 'bspic', T(bar, e / 2), cn[e] if cn[e] < 44 else cn[e] - 12, 0.45, v, pan=0.15, release=0.3, gain=1.1)
    if sixteenth:
        tones = [n + 12 for n in CH[ch]['v'][1:]]
        pat = [[2, 0, 1, 0, 2, 0, 1, 0, 2, 0, 1, 0, 2, 1, 0, 1], [0, 1, 2, 1, 0, 1, 2, 1, 0, 1, 2, 1, 2, 1, 0, 1]][bar % 2]
        for s in range(16):
            v = vel * (0.5 + 0.4 * A[s // 2] * (1 if s % 2 == 0 else 0.6)) * hr.uniform(0.9, 1.05)
            m.note('ost16', 'vnspic', T(bar, s / 4), tones[pat[s]], 0.22, v, pan=-0.35, release=0.18, jit=0.004)


def bassline(m, bar, ch, nxt, vel, walk=True, tuba=0.0):
    b = CH[ch]['b']
    m.note('bass', 'bsus', T(bar), b, 3.5 if walk else 4, vel, attack=0.18, release=0.5, legato=0.15, pan=0.15)
    if tuba:
        m.note('bass', 'tuba', T(bar), b if b >= 34 else b + 12, 4, tuba, attack=0.08, release=0.5, legato=0.1, pan=0.1, gain=0.7)
    if walk and nxt:
        nb = CH[nxt]['b']
        if nb != b:
            ap = nb - 1 if (nxt in ('Dm', 'D') and ch in ('A', 'Asus')) else (nb + 2 if nb < b else nb - 2)
            while ap < 29:
                ap += 12
            m.note('bass', 'bspic', T(bar, 3.5), ap, 0.45, vel * 0.9, pan=0.15, release=0.3)


def pad(m, bar, ch, trk, inst, vel, voices=None, pan=0.0, up=0, beats=4.0, at=0.0, attack=0.35, spread=0.0, gain=1.0):
    notes = list(CH[ch]['v'])
    if voices is not None:
        notes = [notes[i] for i in voices]
    for k, n in enumerate(notes):
        pp = pan + spread * (k / max(1, len(notes) - 1) * 2 - 1)
        m.note(trk, inst, T(bar, at), n + up, beats, vel * hr.uniform(0.94, 1.04), pan=pp, attack=attack * hr.uniform(0.85, 1.2), release=0.7, legato=0.25, gain=gain, jit=0.015)


def vox(m, bar, ch, vel, high=False, low=True):
    """The 'voices of the hall' pad: string + trombone + bass-recorder ensemble; the whole stem is chorused and
    vowel-formant filtered at mixdown, so it reads as a wordless choir without any choir sample."""
    if low:
        pad(m, bar, ch, 'vox', 'csus', vel, voices=[0, 1], spread=0.3)
        pad(m, bar, ch, 'vox', 'tbn', vel * 0.8, voices=[1], pan=0.2, attack=0.3)
        pad(m, bar, ch, 'vox', 'brec', vel, voices=[2], pan=-0.2, attack=0.25, gain=0.7)
    pad(m, bar, ch, 'vox', 'vasus', vel, voices=[2, 3], spread=0.3)
    if high:
        pad(m, bar, ch, 'vox', 'vnsus', vel * 0.85, voices=[2, 3], up=12, spread=0.4)


def glow(m, bar, ch, vel, organ=True, psal=True):
    """Quiet organ + bowed psaltery + bowed vibraphone halo."""
    if organ:
        pad(m, bar, ch, 'pad', 'orgq', vel, voices=[0, 1, 2], spread=0.4, attack=0.2)
    if psal:
        pad(m, bar, ch, 'pad', 'psal', vel, voices=[1, 3], up=12, spread=0.5, attack=0.4, gain=0.6)


def frame(m, bar, vel, full=True, small=False, acc=0):
    A = ACCS[acc]
    for e in range(8):
        if A[e] > 0.8:
            m.hit('drums', 'fd_hit', T(bar, e / 2), vel * A[e], pan=-0.15)
        elif full or e == 7:
            m.hit('drums', 'fd_mute', T(bar, e / 2), vel * 0.55 * (0.7 + A[e]), pan=-0.15, gain=0.6)
        if small and e in (2, 5, 7):
            m.hit('drums', 'fds_hit', T(bar, e / 2), vel * 0.6, pan=0.3, gain=0.6)


def war(m, bar, vel, alt=False):
    """Giant-drum war pulse (taiko role) + low bass drum."""
    for b4 in ((0, 1.5, 3, 3.5) if alt else (0, 1.5, 3)):
        m.hit('boom', 'giant', T(bar, b4), vel * (1.0 if b4 == 0 else 0.75), pan=0.1, layered=True)
    m.hit('boom', 'bd', T(bar), vel * 0.9, idx=3 if vel > 0.8 else 2)
    for e in (2, 5, 7):
        m.hit('drums', 'gstick', T(bar, e / 2), vel * 0.7, pan=0.3, gain=0.6, layered=True)


def march(m, bar, vel, roll=False):
    """Rope-tension field drum: backbeat with drags; optional crescendo roll over the bar."""
    if roll:
        n = 24
        for k in range(n):
            m.hit('drums', 'snare', T(bar, k * 4 / n), vel * (0.25 + 0.75 * (k / n) ** 1.3), pan=-0.3, gain=0.55, layered=True)
        return
    for b4, v in ((1, 1.0), (2.5, 0.6), (3, 1.0), (3.75, 0.45)):
        m.hit('drums', 'snare', T(bar, b4), vel * v, pan=-0.3, gain=0.6, layered=True)


def shake(m, bar, vel, sixteenth=False, tamb=False, sleigh=False):
    if sixteenth:
        for s in range(16):
            m.hit('metal', 'shaker', T(bar, s / 4), vel * (0.6 + 0.5 * (s % 4 == 2)), pan=0.4, gain=0.45)
    else:
        for e in range(8):
            m.hit('metal', 'shaker', T(bar, e / 2 + 0.25), vel * (0.7 + 0.4 * (e % 2)), pan=0.4, gain=0.5)
    if tamb:
        for b4 in (1, 3):
            m.hit('metal', 'tamb', T(bar, b4), vel + 0.2, pan=-0.4, gain=0.5)
    if sleigh:
        for b4 in (0.5, 1.5, 2.5, 3.5):
            m.hit('metal', 'sleigh', T(bar, b4), vel, pan=-0.2, gain=0.35)


def anvil(m, bar, beat, vel=0.7, semis=-5):
    m.hit('metal', 'anvil', T(bar, beat), vel, pan=-0.25, gain=0.8, semis=semis, layered=True, dur=1.2)


def harp_arp(m, bar, ch, vel, start=2.0, n=4, up=12, inst='harp', pan=-0.45, trk='pluck', step=0.5, down=False):
    v = CH[ch]['v']
    tones = v[1:] + [v[1] + 12, v[2] + 12, v[3] + 12]
    if down:
        tones = tones[::-1]
    for k in range(n):
        m.note(trk, inst, T(bar, start + k * step), tones[k % len(tones)] + up, 3.0, vel * (0.85 + 0.04 * k) * hr.uniform(0.92, 1.05), pan=pan + 0.05 * k, release=0.6)


def cym_swell(m, t_end, sec='4s', gain=1.0):
    x = one(PI + '/Suspended Cymbal 1/susCymb1_cresc_%s.wav' % sec, gain, trim=False)
    pk = int(np.argmax(np.abs(x).max(axis=1)))
    m.tr('metal').add(x, t_end - pk / SR, 1.0, 0.2)


_TF = {}


def _timp(v):
    if v not in _TF:
        files = G(PM + f'/Timpani 1/Hit/Timpani3_Hit_{v}*.wav')
        _TF[v] = (files, detect_f0(sample(files[0]), 40, 300) or 110.0)
    return _TF[v]


def timp(m, t, midi, vel=0.8, v='v4'):
    files, f0 = _timp(v)
    m.tr('boom').add(one(files[int(hr.integers(len(files)))], vel, midi - (69 + 12 * math.log2(f0 / 440))), hum(t, 0.003), 1.0, 0.25)


def timp_roll(m, t0, beats, midi, vel=0.8, shape=1.5):
    files, f0 = _timp('v3')
    semis = midi - (69 + 12 * math.log2(f0 / 440)); n = int(beats * 6)
    for k in range(n):
        v = vel * (0.25 + 0.75 * (k / n) ** shape)
        m.tr('boom').add(one(files[k % len(files)], v, semis), hum(t0 + k * BEAT / 6, 0.004), 1.0, 0.25)


def crash(m, t, dyn='mf1', gain=0.5):
    m.tr('metal').add(one(CRASH % dyn, gain), t, 1.0, 0.1)


def gong(m, t, dyn='mf', gain=0.5):
    m.tr('metal').add(one(GONG % dyn, gain), t, 1.0, 0.0)


def bars_of(src, a, n=1):
    return [src[(a + k) % len(src)] for k in range(n)]


# =============================================================== BASE GAME, 40 bars = 96.0 s
def build_main():
    m = Mix(40)
    prog = PROG_A + PROG_A + PROG_B + PROG_C + PROG_A
    for bar in range(40):
        ch = prog[bar]; nxt = prog[(bar + 1) % 40]; sec = bar // 8; tb = bar % 8
        acc = 1 if tb in (3, 7) else 0
        if sec == 0:      # ---- A1: the hall at rest. Dulcimer states the theme over a voice pad.
            vox(m, bar, ch, 0.42, low=(bar >= 2))
            glow(m, bar, ch, 0.4, organ=True, psal=(bar >= 4))
            if bar >= 2:
                ostinato(m, bar, ch, 0.42 + 0.02 * bar, pizz=(bar < 4), bass=(bar >= 6), acc=acc)
            if bar >= 4:
                bassline(m, bar, ch, nxt, 0.45, walk=(tb == 7))
                frame(m, bar, 0.42, full=(bar >= 6), acc=acc)
            for (b, n, d) in THEME[tb]:
                m.note('pluck', 'dul', T(bar, b), n, d, 0.74 * hr.uniform(0.92, 1.05), pan=0.35, release=1.2, legato=1.5)
            if bar % 2 == 1:
                harp_arp(m, bar, ch, 0.5, start=2.0 if tb != 7 else 1.0, n=4 if tb != 7 else 6)
            if bar >= 4:
                for e in (1, 3, 5, 7):
                    m.hit('metal', 'shaker', T(bar, e / 2), 0.3, pan=0.4, gain=0.5)
            if bar == 0:
                m.hit('boom', 'bd', T(0), 0.7, idx=1); gong(m, T(0), 'mf', 0.4)
                m.note('metal', 'bell', T(0), 50, 6, 0.7, release=2.0, pan=-0.1, gain=0.7)
            if bar == 7:
                for k, b4 in enumerate((2.5, 3, 3.25, 3.5, 3.75)):
                    m.hit('drums', 'fd_hit', T(7, b4), 0.4 + 0.1 * k, pan=-0.15)
        elif sec == 1:    # ---- A2: recorder sings the theme, viola + horn counter-melody enters, drums settle in.
            vox(m, bar, ch, 0.5)
            glow(m, bar, ch, 0.45)
            ostinato(m, bar, ch, 0.62, viola=(bar >= 12), bass=True, acc=acc)
            bassline(m, bar, ch, nxt, 0.55, walk=(tb % 2 == 1))
            frame(m, bar, 0.58, full=True, small=(bar >= 12), acc=acc)
            shake(m, bar, 0.32)
            m.line('ww', 'trec', bar, [THEME[tb]], 0.8, pan=-0.15, release=0.3)
            for (b, n, d) in THEME[tb]:
                m.note('pluck', 'dul', T(bar, b), n - 12, d, 0.6 * hr.uniform(0.92, 1.05), pan=0.35, release=1.0, legato=1.2, gain=0.8)
            m.line('sus', 'vasus', bar, [COUNTER[tb]], 0.62, pan=0.15, attack=0.08, release=0.35)
            if bar >= 12:
                m.line('brass', 'horn', bar, [COUNTER[tb]], 0.5, up=-12, pan=-0.2, attack=0.08, release=0.35, gain=0.8)
                m.hit('boom', 'bd', T(bar), 0.6, idx=1)
            if bar % 2 == 0:
                harp_arp(m, bar, ch, 0.45, start=0.5, n=3, step=1.0)
            else:
                harp_arp(m, bar, ch, 0.5, start=2.0, n=4, inst='dul', pan=0.4, up=12)
            if bar == 8:
                m.hit('boom', 'bd', T(bar), 0.75, idx=2)
            if bar == 15:
                timp(m, T(15, 2), 45, 0.55); timp(m, T(15, 3), 45, 0.65); timp(m, T(15, 3.5), 45, 0.8)
                cym_swell(m, T(16), '2s', 0.55)
        elif sec == 2:    # ---- B: relative-major lift, horn theme, violins double, full drums, flowing ostinato.
            vox(m, bar, ch, 0.6, high=True)
            glow(m, bar, ch, 0.5)
            ostinato(m, bar, ch, 0.72, viola=True, bass=True, cell=1, acc=acc)
            bassline(m, bar, ch, nxt, 0.65, walk=True)
            pad(m, bar, ch, 'brass', 'tbn', 0.45, voices=[0, 1], pan=0.25, attack=0.12, gain=0.6)
            m.line('brass', 'horn', bar, [THEME_B[tb]], 0.78, up=-12, pan=-0.2, attack=0.05, release=0.35)
            m.line('sus', 'vnsus', bar, [THEME_B[tb]], 0.6, pan=-0.35, attack=0.1, release=0.4, gain=0.8)
            m.line('ww', 'oboe', bar, [COUNTER_B[tb]], 0.6, up=12, pan=0.2, attack=0.05, release=0.3, gain=0.7)
            m.line('sus', 'csus', bar, [COUNTER_B[tb]], 0.6, up=-12, pan=0.35, attack=0.1, release=0.4, gain=0.8)
            if bar % 2 == 0:
                harp_arp(m, bar, ch, 0.55, start=0.0, n=8, step=0.5)
            else:
                harp_arp(m, bar, ch, 0.55, start=0.0, n=6, inst='dul', pan=0.4, up=12, step=0.5, down=True)
            frame(m, bar, 0.72, full=True, small=True, acc=acc)
            m.hit('boom', 'bd', T(bar), 0.75, idx=2)
            m.hit('boom', 'giant', T(bar, 3 if bar % 2 else 2.5), 0.55, layered=True, pan=0.1)
            shake(m, bar, 0.4, tamb=(bar >= 20))
            if bar in (16, 20):
                m.note('metal', 'bell', T(bar), 65 if bar == 16 else 58, 6, 0.85, release=2.0, gain=0.9, pan=-0.1)
            if bar == 16:
                crash(m, T(16), 'mp1', 0.4)
            if bar == 19:
                for k, b4 in enumerate((3, 3.5)):
                    m.hit('drums', 'tomm', T(19, b4), 0.6 + 0.1 * k, pan=0.25, semis=-3)
            if bar == 23:
                march(m, 23, 0.7, roll=True)
                timp(m, T(23), 45, 0.7); timp(m, T(23, 3.5), 45, 0.8)
        elif sec == 3:    # ---- C: breakdown (solo violin + bowed psaltery), then a 4-bar build.
            k = bar - 24
            if k < 4:
                if k == 0:
                    m.hit('boom', 'bd', T(bar), 0.8, idx=2); gong(m, T(bar), 'mf', 0.5)
                vox(m, bar, ch, 0.5, high=True, low=False)
                glow(m, bar, ch, 0.5)
                pad(m, bar, ch, 'sus', 'ctrem', 0.35, voices=[0, 1], pan=0.3)
                bassline(m, bar, ch, nxt, 0.42, walk=False)
                m.line('lead', 'svn', bar, [THEME_C[k]], 0.72, pan=-0.12, attack=0.06, release=0.4, lay=0.012)
                m.line('pad', 'psal', bar, [THEME_C[k]], 0.6, up=0, pan=0.2, attack=0.1, release=0.6, gain=0.7)
                harp_arp(m, bar, ch, 0.5, start=0.0 if k % 2 == 0 else 0.5, n=8 if k % 2 == 0 else 7, step=0.5, down=(k == 3))
                for e in (0, 3, 6):
                    m.hit('drums', 'fd_mute', T(bar, e / 2), 0.42, pan=-0.15, gain=0.6)
                if k >= 2:
                    shake(m, bar, 0.28)
            else:
                u = (k - 4) / 3
                vox(m, bar, ch, 0.5 + 0.2 * u, high=True)
                glow(m, bar, ch, 0.5)
                ostinato(m, bar, ch, 0.5 + 0.3 * u, viola=(k >= 5), bass=True, cell=2, acc=acc)
                bassline(m, bar, ch, nxt, 0.55 + 0.2 * u, walk=True, tuba=0.4 * u)
                pad(m, bar, ch, 'sus', 'vntrem', 0.4 + 0.3 * u, voices=[2, 3], up=12, pan=-0.35, attack=0.15)
                m.line('lead', 'svn', bar, [THEME_C[k]], 0.8, pan=-0.12, attack=0.06, release=0.4, lay=0.012)
                m.line('brass', 'horn', bar, [THEME_C[k]], 0.5 + 0.3 * u, up=-12, pan=-0.2, attack=0.08, release=0.4, gain=0.6 + 0.3 * u)
                m.line('ww', 'trec', bar, [THEME_C[k]], 0.7, pan=-0.15, gain=0.7)
                harp_arp(m, bar, ch, 0.55, start=0.0, n=8, step=0.5)
                frame(m, bar, 0.5 + 0.3 * u, full=True, small=(k >= 6), acc=acc)
                shake(m, bar, 0.3 + 0.1 * u, tamb=(k >= 6))
                if k >= 5:
                    m.hit('boom', 'bd', T(bar), 0.6 + 0.2 * u, idx=2)
                if k == 7:
                    timp_roll(m, T(bar), 4, 45, 0.8); cym_swell(m, T(bar + 1), '4s', 0.75)
                    for (b, n, d) in ((2, 81, 1), (3, 85, 1)):   # resolve sus4 -> leading tone before the tutti
                        m.note('sus', 'vnsus', T(bar, b), n, d, 0.7, pan=-0.35, attack=0.08, release=0.3)
        else:             # ---- A3: tutti. Theme in horn + trumpet + violins against the counter-melody.
            last = (bar == 39)
            vox(m, bar, ch, 0.7, high=True)
            glow(m, bar, ch, 0.55)
            if not last:
                ostinato(m, bar, ch, 0.85, viola=True, bass=True, cell=0 if bar % 2 == 0 else 2, acc=acc)
                bassline(m, bar, ch, nxt, 0.75, walk=True, tuba=0.6)
                m.line('brass', 'horn', bar, [THEME[tb]], 0.88, up=-12, pan=-0.2, attack=0.05, release=0.35)
                m.line('brass', 'tptv', bar, [THEME[tb]], 0.62, pan=0.12, attack=0.04, release=0.3, gain=0.55)
                m.line('sus', 'vnsus', bar, [THEME[tb]], 0.75, pan=-0.35, attack=0.1, release=0.4)
                m.line('brass', 'tbn', bar, [COUNTER[tb]], 0.7, up=-12, pan=0.25, attack=0.05, release=0.35, gain=0.75)
                m.line('sus', 'vasus', bar, [COUNTER[tb]], 0.72, pan=0.15, attack=0.08, release=0.35)
                m.line('ww', 'oboe', bar, [COUNTER[tb]], 0.7, up=12, pan=0.2, gain=0.6)
                for (b, n, d) in THEME[tb]:
                    m.note('pluck', 'dul', T(bar, b), n, d, 0.8, pan=0.35, release=1.2, legato=1.5)
                harp_arp(m, bar, ch, 0.55, start=0.0, n=8, step=0.5, down=(bar % 2 == 1))
                frame(m, bar, 0.82, full=True, small=True, acc=acc)
                m.hit('boom', 'bd', T(bar), 0.85, idx=2)
                m.hit('boom', 'giant', T(bar, 1.5), 0.6, layered=True, pan=0.1)
                m.hit('boom', 'giant', T(bar, 3), 0.7, layered=True, pan=0.1)
                shake(m, bar, 0.45, tamb=True)
                if bar % 2 == 1:
                    anvil(m, bar, 3, 0.6)
                if bar in (32, 36):
                    m.note('metal', 'bell', T(bar), 62, 6, 0.9, release=2.0, pan=-0.1)
                    crash(m, T(bar), 'mf1' if bar == 32 else 'mp2', 0.45)
                    timp(m, T(bar), 38, 0.9)
                if bar == 35:
                    for k, b4 in enumerate((2.5, 3, 3.5)):
                        timp(m, T(35, b4), 45 if k < 2 else 43, 0.6 + 0.1 * k)
                if bar == 38:
                    march(m, 38, 0.6, roll=False)
            else:         # bar 39: the tutti lets go: one last hit, the A chord hangs, a dulcimer pickup leads home.
                m.hit('boom', 'bd', T(bar), 0.85, idx=2); timp(m, T(bar), 45, 0.85); crash(m, T(bar), 'mp1', 0.4)
                m.note('bass', 'bsus', T(bar), 33, 4, 0.6, attack=0.1, release=0.8, pan=0.15)
                pad(m, bar, 'A', 'sus', 'vasus', 0.6, voices=[1, 2, 3], pan=0.15, attack=0.05)
                pad(m, bar, 'A', 'sus', 'csus', 0.6, voices=[0], pan=0.35, attack=0.05)
                pad(m, bar, 'A', 'brass', 'horn', 0.6, voices=[1, 2], pan=-0.2, attack=0.05, gain=0.6)
                for k, b4 in enumerate((1, 2, 3)):
                    timp(m, T(bar, b4), 45, 0.5 - 0.1 * k, 'v3')
                    m.hit('drums', 'fd_mute', T(bar, b4), 0.4 - 0.08 * k, pan=-0.15, gain=0.6)
                for b, n in ((2, 64), (2.5, 69), (3, 73), (3.5, 76)):
                    m.note('pluck', 'dul', T(bar, b), n, 1, 0.6, pan=0.35, release=1.2, legato=1.5)
                    m.note('pluck', 'harp', T(bar, b), n - 12, 1, 0.5, pan=-0.45, release=1.0, legato=1.2)
    tg = dict(ost=-24, ost16=-27, bass=-26, vox=-24.5, pad=-28, sus=-24, pluck=-22.5, brass=-21.5, ww=-23.5, lead=-21.5, drums=-22.5, boom=-23.5, metal=-28)
    return m, tg, dict(tgt=-16.0)


# =============================================================== FREE SPINS, 32 bars = 76.8 s
def build_feature():
    m = Mix(32)
    prog = PROG_A + PROG_B + PROG_A + PROG_F
    for bar in range(32):
        ch = prog[bar]; nxt = prog[(bar + 1) % 32]; sec = bar // 8; tb = bar % 8
        acc = 1 if tb in (3, 7) else 0
        ostinato(m, bar, ch, 0.85, viola=True, bass=True, sixteenth=True, cell=(0, 1, 2, 0)[sec], acc=acc)
        bassline(m, bar, ch, nxt, 0.8, walk=True, tuba=0.7)
        vox(m, bar, ch, 0.75, high=True)
        pad(m, bar, ch, 'sus', 'vntrem', 0.6, up=12, voices=[2, 3], pan=-0.35, attack=0.1)
        pad(m, bar, ch, 'brass', 'tbn', 0.55, voices=[0, 1], pan=0.25, attack=0.1, gain=0.7)
        if sec == 0:
            mel, cnt = THEME[tb], None
        elif sec == 1:
            mel, cnt = THEME_B[tb], COUNTER_B[tb]
        elif sec == 2:
            mel, cnt = THEME[tb], COUNTER[tb]
        else:
            mel, cnt = CLIMB[tb], None
        hi = sec in (2, 3)
        low_mel = [(b, n - 12 if n > 81 else n, d) for (b, n, d) in mel]
        m.line('brass', 'horn', bar, [low_mel], 0.9, up=-12, pan=-0.2, attack=0.04, release=0.3)
        m.line('brass', 'tpt', bar, [low_mel], 0.78, pan=0.1, attack=0.03, release=0.3, gain=0.75)
        m.line('sus', 'vnsus', bar, [mel], 0.78, up=12 if (sec == 2 and max(n for _, n, _ in mel) <= 81) else 0, pan=-0.35, attack=0.08, release=0.35)
        for (b, n, d) in mel:
            m.note('pluck', 'dul', T(bar, b), n, d, 0.85, pan=0.35, release=1.0, legato=1.2)
        if cnt:
            m.line('brass', 'tbn', bar, [cnt], 0.75, up=-12, pan=0.25, attack=0.05, release=0.3, gain=0.8)
            m.line('ww', 'oboe', bar, [cnt], 0.75, up=12, pan=0.2, gain=0.7)
        harp_arp(m, bar, ch, 0.6, start=0.0, n=8, step=0.5, up=12, down=(bar % 2 == 1))
        frame(m, bar, 0.9, full=True, small=True, acc=acc)
        war(m, bar, 0.85 if sec < 3 else 0.92, alt=(tb in (3, 7)))
        if sec in (1, 2, 3):
            march(m, bar, 0.62 + 0.08 * sec)
        shake(m, bar, 0.36, sixteenth=True, tamb=True)
        for s in (1, 3, 5, 7, 9, 11, 13, 15):
            m.hit('drums', 'dar', T(bar, s / 4), 0.35 + 0.15 * (s % 4 == 3), pan=0.45, gain=0.45)
        if hi and bar % 2 == 1:
            anvil(m, bar, 3, 0.7)
        if tb in (0, 4):
            m.note('metal', 'bell', T(bar), 62, 6, 0.95, release=2.0, pan=-0.1)
            m.note('metal', 'bell', T(bar), 50, 6, 0.9, release=2.0, pan=0.1)
            timp(m, T(bar), CH[ch]['b'] if CH[ch]['b'] >= 36 else CH[ch]['b'] + 12, 0.9)
        if tb == 0:
            crash(m, T(bar), 'mf1' if sec else 'mf2', 0.5)
            if sec == 0:
                gong(m, T(0), 'f', 0.55)
        if tb == 3:
            timp(m, T(bar, 2.5), 45, 0.7); timp(m, T(bar, 3), 45, 0.8); timp(m, T(bar, 3.5), 45, 0.9)
        if tb == 7 and sec < 3:
            if sec == 1:
                march(m, bar, 0.8, roll=True)
            else:
                for k, b4 in enumerate((2, 2.5, 3, 3.25, 3.5, 3.75)):
                    m.hit('drums', 'tomm', T(bar, b4), 0.6 + 0.06 * k, pan=0.25, semis=-3 - (k // 2))
            cym_swell(m, T(bar + 1), '2s', 0.6)
        if bar == 31:
            timp_roll(m, T(31), 4, 45, 0.9); cym_swell(m, T(32), '4s', 0.9); march(m, 31, 0.85, roll=True)
    tg = dict(ost=-23, ost16=-26, bass=-25.5, vox=-24, sus=-24, pluck=-23.5, brass=-20.5, ww=-25, drums=-21.5, boom=-22, metal=-25.5)
    return m, tg, dict(tgt=-15.0)


# feature tier layers: 4 bars = 9.6 s, harmony-neutral so they sit on any bar of bgm_feature (start on a 4-bar line)
def build_layer_inferno():
    m = Mix(2)
    for bar in range(2):
        for b4, v in ((1, 0.8), (3, 0.9)):
            anvil(m, bar, b4, v, semis=-7)
            m.hit('metal', 'brake', T(bar, b4), v * 0.8, pan=0.3, gain=0.5, layered=True, dur=0.8)
        for b4 in (0.75, 2.25, 2.75) + ((3.5, 3.75) if bar % 2 else ()):
            m.hit('boom', 'giant', T(bar, b4), 0.6, layered=True, pan=-0.2)
        for s in range(16):
            if s % 4 != 0:
                m.hit('drums', 'gstick', T(bar, s / 4), 0.3 + 0.25 * (s % 4 == 2), pan=-0.35, gain=0.5, layered=True)
    return m, dict(metal=-21.0, boom=-31, drums=-24), dict(tgt=-21.0, comp=False, post_hp=90)


def build_layer_phoenix():
    m = Mix(2)
    for bar in range(2):
        # A pedal: common tone of every chord in the feature progression (5th of Dm, 3rd of F, root of A, #11 of Eb)
        for n, g_ in ((81, 0.9), (93, 0.6)):
            m.note('sus', 'vntrem', T(bar), n, 4, 0.7, pan=-0.3 if n == 81 else 0.3, attack=0.3, release=0.7, legato=0.25, gain=g_)
        m.note('pad', 'psal', T(bar), 81, 4, 0.7, pan=0.2, attack=0.3, release=0.7, legato=0.25, gain=0.7)
        for s in range(16):
            m.hit('metal', 'sleigh', T(bar, s / 4), 0.35 + 0.3 * (s % 4 == 0), pan=0.3, gain=0.4)
        for e, n in enumerate((93, 88, 93, 81, 93, 88, 93, 86) if bar == 0 else (93, 88, 93, 81, 98, 93, 88, 86)):
            m.note('metal', 'glock', T(bar, e / 2), n, 0.5, 0.55, pan=-0.3 + 0.08 * e, release=0.5)
        if bar == 0:
            x = one(PI + '/Mark Trees/Legacy/windchimes_fastAsc1.wav', 0.5, dur=2.2, release=1.0)
            m.tr('metal').add(hp(x, 2500), T(bar, 2), 0.5, 0.35)
    return m, dict(sus=-30, pad=-33, metal=-25.5), dict(tgt=-23.0, comp=False, post_hp=500)


# =============================================================== BIG-WIN MUSIC: five 4-bar loops (9.6 s), one per tier
def build_win(tier):
    m = Mix(4)
    for bar in range(4):
        ch = PROG_W[bar] if not (bar == 3 and tier < 2) else 'D'
        nxt = PROG_W[(bar + 1) % 4]
        # tier 0 SMOULDER: plucked fanfare, light strings, frame drum
        ostinato(m, bar, ch, 0.6 + 0.07 * tier, viola=(tier >= 1), bass=(tier >= 1), sixteenth=(tier >= 2), cell=1 if bar < 2 else 0)
        bassline(m, bar, ch, nxt, 0.55 + 0.07 * tier, walk=(bar < 2), tuba=(0.5 + 0.1 * tier if tier >= 2 else 0))
        glow(m, bar, ch, 0.5)
        vox(m, bar, ch, 0.5 + 0.08 * tier, high=(tier >= 3), low=(tier >= 1))
        for (b, n, d) in WIN[bar]:
            m.note('pluck', 'dul', T(bar, b), n - 12, d, 0.82, pan=0.35, release=1.0, legato=1.2)
            m.note('pluck', 'harp', T(bar, b), n - 12, d, 0.7, pan=-0.45, release=1.0, legato=1.2)
            if tier == 0 or tier >= 3:
                m.note('metal', 'glock', T(bar, b), n if tier == 0 else n + 12, d, 0.6, pan=0.2, release=0.5, gain=0.7)
        frame(m, bar, 0.6 + 0.08 * tier, full=True, small=(tier >= 1), acc=1 if bar == 3 else 0)
        shake(m, bar, 0.32 + 0.03 * tier, sixteenth=(tier >= 2), tamb=(tier >= 1), sleigh=(tier >= 3))
        if tier >= 1:    # BLAZE: horns take the fanfare, timpani and bass drum
            m.line('brass', 'horn', bar, [WIN[bar]], 0.82, up=-12, pan=-0.2, attack=0.04, release=0.3)
            m.hit('boom', 'bd', T(bar), 0.8, idx=2)
            timp(m, T(bar), {'Bb': 46, 'C': 48, 'D': 38, 'Dsus': 38}[ch], 0.85)
            if bar == 3:
                timp(m, T(bar, 3), 45, 0.7); timp(m, T(bar, 3.5), 45, 0.8)
        if tier >= 2:    # INFERNO: trumpets, field drum, violins, cymbals
            m.line('brass', 'tpt', bar, [WIN[bar]], 0.8, up=-12, pan=0.12, attack=0.03, release=0.3, gain=0.8)
            m.line('brass', 'tbn', bar, [WIN_LOW[bar]], 0.75, up=-24, pan=0.25, attack=0.04, release=0.3, gain=0.75)
            m.line('sus', 'vnsus', bar, [WIN[bar]], 0.78, pan=-0.35, attack=0.08, release=0.35)
            march(m, bar, 0.7, roll=(bar == 3))
            war(m, bar, 0.8, alt=(bar == 3))
            if bar in (0, 2):
                crash(m, T(bar), 'mf1' if bar == 0 else 'mf2', 0.45)
        if tier >= 3:    # REBIRTH: full brass in octaves, harmony line, bells, anvil
            m.line('brass', 'tptv', bar, [WIN[bar]], 0.85, pan=0.12, attack=0.03, release=0.3, gain=0.6)
            m.line('brass', 'horn', bar, [WIN_LOW[bar]], 0.85, up=-12, pan=-0.2, attack=0.04, release=0.3, gain=0.8)
            m.line('sus', 'vasus', bar, [WIN_LOW[bar]], 0.75, pan=0.15, attack=0.08, release=0.35)
            pad(m, bar, ch, 'sus', 'vntrem', 0.7, up=12, voices=[2, 3], pan=-0.35, attack=0.1)
            anvil(m, bar, 1, 0.7); anvil(m, bar, 3, 0.8)
            if bar in (0, 2):
                m.note('metal', 'bell', T(bar), 62 if bar == 2 else 58, 6, 0.95, release=2.0, pan=-0.1)
        if tier >= 4:    # MAX: organ, bell peal, descant, crashes every bar
            pad(m, bar, ch, 'pad', 'orgl', 0.8, spread=0.5, attack=0.05, gain=1.6)
            m.note('pad', 'orgl', T(bar), CH[ch]['b'] if CH[ch]['b'] >= 36 else CH[ch]['b'] + 12, 4, 0.8, attack=0.05, release=0.6, legato=0.2, gain=1.6)
            for e, n in enumerate((86, 81, 78, 74, 81, 78, 74, 69) if ch in ('D', 'Dsus') else ((86, 82, 77, 74, 82, 77, 74, 70) if ch == 'Bb' else (88, 84, 79, 76, 84, 79, 76, 72))):
                m.note('metal', 'bell', T(bar, e / 2), n - 12, 2, 0.8, release=1.5, pan=0.3 - 0.08 * e, gain=0.55)
            m.line('sus', 'vnsus', bar, [WIN[bar]], 0.85, up=12, pan=-0.3, attack=0.08, release=0.35, gain=0.7)
            crash(m, T(bar), ('ff2', 'mf1', 'ff3', 'mf2')[bar], 0.5)
            m.hit('boom', 'giant', T(bar, 2), 0.9, layered=True); m.hit('boom', 'giant', T(bar, 2.5), 0.8, layered=True)
        if bar == 3:
            cym_swell(m, T(4), '2s', 0.45 + 0.1 * tier)
    tg = dict(ost=-24.5, ost16=-27, bass=-25.5, vox=-25, pad=-27 if tier < 4 else -23.5, sus=-23.5, pluck=-21.5 if tier < 2 else -23, brass=-20.5, drums=-22.5, boom=-22.5, metal=-26 if tier < 4 else -23.5)
    return m, tg, dict(tgt=[-17.5, -16.5, -15.5, -14.8, -14.0][tier], tilt=[2.0, 1.5, None, None, None][tier])


SENDS = dict(ost=0.22, ost16=0.25, bass=0.08, vox=0.6, pad=0.6, sus=0.4, pluck=0.35, brass=0.45, ww=0.45, lead=0.5, drums=0.2, boom=0.22, metal=0.35)
HPF = dict(ost=60, ost16=180, bass=42, vox=130, pad=150, sus=110, pluck=160, brass=90, ww=200, lead=190, drums=70, boom=40, metal=300)
_IR = {}


def hall():
    if 'h' not in _IR:
        _IR['h'] = make_ir(rt60=2.5, predelay=0.028, bright=5200, seed=3)
    return _IR['h']


def process_stems(m):
    stems = {}
    for k, trk in m.t.items():
        x = hp(trk.b, HPF[k], 2)
        if k == 'vox':
            x = chorus(x, voices=4, depth_ms=5, seed=5, mix=0.7)
            x = vowel_morph(x, 'oo', 'ah', rate=1 / (BAR * 4), phase=-1.2)
            x = width(lp(x, 6500, 2), 1.3)
        if k == 'pad':
            x = width(fx(x, HighShelfFilter(cutoff_frequency_hz=4500, gain_db=-7)), 1.2)
        if k == 'ost':
            x = fx(x, PeakFilter(cutoff_frequency_hz=2800, gain_db=2.5, q=0.8))
        if k == 'brass':
            x = fx(x, PeakFilter(cutoff_frequency_hz=350, gain_db=-2, q=1.0), PeakFilter(cutoff_frequency_hz=2200, gain_db=1.5, q=0.8))
        if k in ('ww', 'lead'):
            x = fx(x, PeakFilter(cutoff_frequency_hz=3200, gain_db=-2, q=1.2), HighShelfFilter(cutoff_frequency_hz=5500, gain_db=-6))
        if k == 'bass':
            x = lp(x, 900, 2)
            x = x + sat(bp(x, 80, 400), 9, 1.0) * 0.25      # upper harmonics so the bass line reads on phone speakers
        if k == 'boom':
            x = hp(x, 40, 4); pk = np.abs(x).max() + 1e-9
            x = (np.tanh(x / pk * 2.2) * pk / 2.2 * 1.6).astype(np.float32)
        if k in ('drums', 'boom'):
            x = fx(x, Compressor(threshold_db=-14, ratio=3, attack_ms=12, release_ms=120))
        stems[k] = x
    return stems


def mixdown(m, targets, name, tgt=-16.0, comp=True, loop=True, ceiling=-1.5, out_len=None, fade=1.5, report=True, post_hp=None, tilt=None):
    L = m.L
    stems = process_stems(m)
    fold = lambda b: (b[:L] + np.pad(b[L:], ((0, max(0, 2 * L - len(b))), (0, 0)))[:L]) if loop else b
    for k in stems:
        stems[k] *= db(targets[k] - lufs(fold(stems[k])))
    key = stems.get('boom', 0) + stems.get('drums', 0)
    out = np.zeros_like(next(iter(stems.values()))); send = np.zeros_like(out)
    for k, x in stems.items():
        if k in ('vox', 'pad', 'sus', 'bass') and not np.isscalar(key):
            x = duck(x, key, 3.0 if k != 'bass' else 2.0); stems[k] = x
        out += x; send += x * SENDS[k]
    wet = conv(hp(send, 260), hall())[:len(out) + int(3 * SR)]
    full = np.zeros((len(wet), 2), dtype=np.float32); full[:len(out)] = out
    full += wet * 0.55
    if post_hp:
        full = hp(full, post_hp, 4)
    if tilt:                         # the two lightest win tiers have no brass or cymbals yet: lift the top so they read on a phone
        full = fx(full, HighShelfFilter(cutoff_frequency_hz=1800, gain_db=tilt), LowShelfFilter(cutoff_frequency_hz=110, gain_db=-tilt))
    if loop:
        body = full[:L].copy(); tail = full[L:]
        while len(tail) > 0:             # fold everything past the loop length back onto the start (may wrap more than once)
            n = min(L, len(tail)); body[:n] += tail[:n]; tail = tail[n:]
        reps = 3 if L > 20 * SR else 5
        y = master_music(np.tile(body, (reps, 1)), tgt, ceiling, comp)
        mid = y[(reps // 2) * L:(reps // 2 + 1) * L]
    else:
        n = int(out_len * SR) if out_len else len(full)
        y = fit(full, n).copy(); f = int(fade * SR); y[-f:] *= (np.cos(np.linspace(0, np.pi, f)) * 0.5 + 0.5)[:, None]
        mid = master_music(y, tgt, ceiling, comp)
    write(name, mid)
    if report:
        print(name, 'len %.3fs' % (len(mid) / SR), 'LUFS %.2f' % lufs(mid), 'TP %.2f' % true_peak_db(mid),
              'stems', {k: round(lufs(fold(v)), 1) for k, v in stems.items()}, flush=True)
    return mid


def master_music(x, tgt, ceiling=-1.5, comp=True):
    y = hp(x, 38, 4)
    y = mono_below(y, 110)
    y = fx(y, LowShelfFilter(cutoff_frequency_hz=90, gain_db=-2.5), PeakFilter(cutoff_frequency_hz=260, gain_db=-1.5, q=0.7),
           PeakFilter(cutoff_frequency_hz=3000, gain_db=-1.0, q=0.9), HighShelfFilter(cutoff_frequency_hz=5000, gain_db=2.5))
    if comp:
        y = fx(y, Compressor(threshold_db=-18, ratio=2.0, attack_ms=30, release_ms=250))
    y = sat(y, 2.0, 0.5)
    for _ in range(3):
        y = y * db(tgt - lufs(y))
        y = limiter(y, ceiling - 0.2)
    tp = true_peak_db(y)
    if tp > ceiling:
        y = y * db(ceiling - tp)
    return y.astype(np.float32)


CUES = dict(
    bgm_main=build_main, bgm_feature=build_feature,
    bgm_feature_layer_inferno=build_layer_inferno, bgm_feature_layer_phoenix=build_layer_phoenix,
    bgm_win_smoulder=lambda: build_win(0), bgm_win_blaze=lambda: build_win(1), bgm_win_inferno=lambda: build_win(2),
    bgm_win_rebirth=lambda: build_win(3), bgm_win_max=lambda: build_win(4),
)

if __name__ == '__main__':
    which = sys.argv[1:] or list(CUES)
    for name in which:
        hr = np.random.default_rng(11 + sum(map(ord, name)))
        m, tg, kw = CUES[name]()
        mixdown(m, tg, name, **kw)
