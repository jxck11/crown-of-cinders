"""Mock play session for a listening pass by a person: the rendered cues, mixed the way the game mixes them
(sprite volumes from cues.py, ducking groups, equal-power music crossfades, loops with their fades), so that the
set can be judged in context without running the game.

  idle - bet changes - dead spin - small win - 4-tumble cascade with the ember ladder - anticipation that misses -
  slam stop - anticipation that hits, trigger, wipe, intro jingle - free spins (Inferno then Phoenix layers, phoenix
  rise, retrigger, ember steps to x256) - total-win panel - wipe back to base - big win through all five tiers -
  end tag - base music returns - menu, autoplay, last spin.

usage: python demo.py [out.mp3] [--peaks]   (--peaks lists where the unlimited mix comes within 1 dB of full scale; default $HEARTH_AUDIO_WORK/../handoff/audio-demo.mp3)
"""
import sys, os, subprocess
import numpy as np, soundfile as sf
import cues
from lib import SR, OUT, ROOT, db, limiter, lufs, true_peak_db, to_mono

BAR = 2.4
T_END = 166.0
N = int(T_END * SR)
_C = {}


def cue(name):
    if name not in _C:
        x, sr = sf.read(f'{OUT}/{name}.wav', always_2d=True, dtype='float32')
        _C[name] = x if name in cues.STEREO else to_mono(x)
    return _C[name]


sfx = np.zeros((N, 2), np.float32); mus = np.zeros((N, 2), np.float32)
duck = np.zeros(N, np.float32)          # dB, <= 0
LOG = []


def ramp_duck(t, to_db, attack, hold, release):
    a = int(t * SR); n1 = int(attack * SR); n2 = int(hold * SR); n3 = int(release * SR)
    env = np.concatenate([np.linspace(0, to_db, n1), np.full(n2, to_db), np.linspace(to_db, 0, n3)]).astype(np.float32)
    b = min(N, a + len(env)); duck[a:b] = np.minimum(duck[a:b], env[:b - a])


def play(t, name, gain=1.0, rate=1.0, soft=False):
    """One-shot at t with its sprite volume and the ducking of its group (soft: under win music, as in map.ts)."""
    c = cues.BY[name]; x = cue(name); d = len(x) / SR; k = 0.45 if soft else 1.0
    if rate != 1.0:
        idx = np.arange(0, len(x) - 1, rate); i = idx.astype(int); f = (idx - i)[:, None]; x = x[i] * (1 - f) + x[i + 1] * f
    a = int(t * SR); b = min(N, a + len(x)); sfx[a:b] += x[:b - a] * c['vol'] * gain
    if c['duck'] == 'WIN':
        ramp_duck(t, -3 * k, 0.05, min(d, 1.2), 0.4)
    elif c['duck'] == 'ACCENT':
        ramp_duck(t, -6 * k, 0.08, min(d, 1.5), 0.5)
    elif c['duck'] == 'STING':
        ramp_duck(t, -9 * k, 0.08, max(0.4, d - 0.8), 0.8)
    LOG.append((t, name))


def loop(bus, name, t0, t1, fade_in=0.15, fade_out=0.15, gain=1.0, offset=0.0, equal_power=False, duck_db=None):
    """Looped cue from t0 to t1 (t1 = end of the fade-out)."""
    x = cue(name); n = int((t1 - t0) * SR); o = int(offset * SR) % len(x)
    y = np.take(x, (np.arange(n) + o) % len(x), axis=0) * cues.BY[name]['vol'] * gain
    env = np.ones(n, np.float32); fi = int(fade_in * SR); fo = int(fade_out * SR)
    if fi:
        env[:fi] = np.linspace(0, 1, fi)
    if fo:
        env[-fo:] = np.minimum(env[-fo:], np.linspace(1, 0, fo))
    if equal_power:
        env = np.sin(env * np.pi / 2)
    a = int(t0 * SR); b = min(N, a + n); bus[a:b] += (y * env[:, None])[:b - a]
    if duck_db is not None:
        ramp_duck(t0, duck_db, 0.15, t1 - t0 - 0.15, 0.4)
    LOG.append((t0, name + ' (loop)'))


def lands(t, turbo=False, upto=6, gap=0.13, rr0=0):
    for c in range(upto):
        play(t + gap * c, f'sfx_land_{c + 1}_{(c + rr0) % 3 + 1}', rate=0.97 + 0.06 * ((c * 7 + rr0 * 3) % 10) / 10)
    return t + gap * upto


def spin(t, rr0=0, **kw):
    play(t, 'sfx_ui_spin'); play(t + 0.15, f'sfx_spin_start_{rr0 % 2 + 1}')
    return lands(t + 0.6, rr0=rr0, **kw)


def ticks(t, n=4):
    for i in range(n):
        play(t + 0.07 * i, f'sfx_tumble_tick_{i % 3 + 1}', 0.7 + 0.1 * i)


def tumble(t, k, premium=False, ember=None, collect=False, soft=False):
    """One win + clear + refill: chime for tumble k, counter ticks, ember step, burn, drop. Returns the next start."""
    play(t, f"sfx_win_{'premium' if premium else 'low'}_{min(8, k)}", soft=soft)
    if collect:
        play(t, 'sfx_ember_collect', 0.6)
    ticks(t + 1.0)
    if ember:
        if ember == 1:
            play(t + 1.2, f'sfx_ember_ignite_{k % 2 + 1}')
        play(t + 1.2, f'sfx_ember_step_{ember}', 0.7 if ember == 1 else 1.0)
    play(t + 1.5, f'sfx_burn_{(k - 1) % 4 + 1}')
    play(t + 2.3, f'sfx_tumble_drop_{(k - 1) % 3 + 1}')
    return t + 2.7


# ------------------------------------------------------------------ the session
# ambience: hall tone throughout, hearth crackle in the base game, roar in free spins
loop(sfx, 'amb_hall', 0.0, T_END, 1.5, 3.0)
loop(sfx, 'amb_fire', 0.0, 57.5, 1.5, 0.9)
loop(sfx, 'amb_fire_roar', 56.6, 99.5, 0.9, 0.9)
loop(sfx, 'amb_fire', 98.6, T_END, 0.9, 3.0)

# start: logo motif, base loop comes in under its low bell
play(0.3, 'sfx_logo_sting')
loop(mus, 'bgm_main', 2.9, 53.1, 1.2, 0.2, equal_power=True)                    # until the trigger impact

# bet changes, then a dead spin
for i, k in enumerate((3, 4, 5, 4)):
    play(8.6 + 0.38 * i, 'sfx_ui_press', 0.6); play(8.6 + 0.38 * i, f'sfx_bet_{k}')
spin(11.0, 0)
# small win
t = spin(14.0, 1)
tumble(t + 0.3, 1)
# the 4-tumble cascade: chime climbs a step per tumble, embers light and step up
t = spin(19.5, 2) + 0.3
t = tumble(t, 1, ember=1)
t = tumble(t, 2, ember=2)
t = tumble(t, 3, premium=True, ember=3, collect=True)
t = tumble(t, 4, premium=True, ember=4, collect=True)
play(t + 0.2, 'sfx_round_win_3')
play(34.0, 'amb_wind_gust_1')
# anticipation that misses
play(36.0, 'sfx_ui_spin'); play(36.15, 'sfx_spin_start_1')
for c in range(3):
    play(36.6 + 0.13 * c, f'sfx_land_{c + 1}_{c % 3 + 1}')
play(36.75, 'sfx_scatter_land_1'); play(36.9, 'sfx_scatter_land_2', 0.7)
play(37.0, 'sfx_anticipation_start'); loop(sfx, 'sfx_anticipation', 37.0, 40.75, 0.15, 0.12, duck_db=-6)
for c, tt in ((3, 38.2), (4, 39.4), (5, 40.6)):
    play(tt, f'sfx_land_{c + 1}_2')
play(40.7, 'sfx_anticipation_miss')
# slam stop, premium landing, small win
play(43.0, 'sfx_ui_spin'); play(43.15, 'sfx_spin_start_2'); play(43.6, 'sfx_land_1_3'); play(43.7, 'sfx_ui_spin', 0.8); play(43.72, 'sfx_slam_stop')
play(43.75, 'sfx_land_premium_1', 0.7)
tumble(44.4, 1)
# anticipation that hits: trigger
play(47.5, 'sfx_ui_spin'); play(47.65, 'sfx_spin_start_1')
for c in range(3):
    play(48.1 + 0.13 * c, f'sfx_land_{c + 1}_{(c + 1) % 3 + 1}')
play(48.2, 'sfx_scatter_land_1'); play(48.36, 'sfx_scatter_land_2', 0.7)
play(48.5, 'sfx_anticipation_start'); loop(sfx, 'sfx_anticipation', 48.5, 51.0, 0.15, 0.12, duck_db=-6)
play(49.7, 'sfx_land_4_1'); play(50.9, 'sfx_land_5_3'); play(50.9, 'sfx_scatter_land_3'); play(50.9, 'sfx_anticipation_hit', 0.8)
play(51.6, 'sfx_trigger')                                                         # impact at 52.9: base music out
play(56.0, 'sfx_wipe_in'); play(56.6, 'sfx_wipe_out')
play(56.5, 'sfx_feature_intro')                                                   # lands on bar 1 of the feature loop
F0 = 56.5 + 2 * BAR
loop(mus, 'bgm_feature', F0, 92.6, 0.0, 0.6, equal_power=True)
loop(sfx, 'bgm_feature_layer_inferno', F0 + 4 * BAR, 92.6, 0.01, 0.6)             # demo: the Inferno layer joins after 4 bars,
loop(sfx, 'bgm_feature_layer_phoenix', F0 + 8 * BAR, 92.6, 0.01, 0.6)             # the Phoenix layer after 8 (in game: by feature tier)
# free spin 1
play(62.6, 'sfx_spins_tick', 0.7); play(62.7, 'sfx_spin_start_2'); t = lands(63.2, rr0=1) + 0.3
t = tumble(t, 1, premium=True, ember=3, collect=True, )
t = tumble(t, 2, premium=True, ember=4, collect=True)
play(t - 0.2, 'sfx_phoenix_land'); play(t + 0.5, 'sfx_phoenix_rise'); play(t + 1.9, 'sfx_ember_step_5'); play(t + 3.0, 'sfx_ember_step_6')
# free spin 2: retrigger
t0 = 74.6
play(t0, 'sfx_spins_tick', 0.7); play(t0 + 0.1, 'sfx_spin_start_1'); lands(t0 + 0.6, rr0=2)
play(t0 + 0.75, 'sfx_scatter_land_1'); play(t0 + 0.95, 'sfx_scatter_land_2', 0.7); play(t0 + 1.15, 'sfx_scatter_land_3', 0.7)     # close together: the later ones at 0.7, as map.ts does
play(t0 + 1.9, 'sfx_wild_land')
play(t0 + 2.6, 'sfx_retrigger')
for i in range(5):
    play(t0 + 4.4 + 0.16 * i, 'sfx_spins_tick', 0.7)
# free spin 3: the ladder to x256
t0 = 81.4
play(t0, 'sfx_spins_tick', 0.7); play(t0 + 0.1, 'sfx_spin_start_2'); t = lands(t0 + 0.6, rr0=0) + 0.3
t = tumble(t, 1, premium=True, ember=7, collect=True)
t = tumble(t, 2, premium=True, ember=8, collect=True)
play(t + 0.3, 'sfx_tumble_drop_1')
# total-win panel: fanfare, count-up, ding; wipe back to the base game
play(92.0, 'sfx_total_win'); loop(sfx, 'sfx_countup', 92.0, 94.4, 0.06, 0.06); play(94.4, 'sfx_countup_end')
play(98.0, 'sfx_wipe_in'); play(98.6, 'sfx_wipe_out')
loop(mus, 'bgm_main', 98.6, 109.3, 1.0, 0.3, equal_power=True)
# base spin into the big win, through all five tiers
t = spin(102.6, 1) + 0.3
t = tumble(t, 1, premium=True, ember=1)
W0 = 109.0
tiers = [('smoulder', W0), ('blaze', W0 + 4.2), ('inferno', W0 + 8.4), ('rebirth', W0 + 13.0), ('max', W0 + 19.0)]
W1 = W0 + 31.0
for i, (nm, tt) in enumerate(tiers):
    nxt = tiers[i + 1][1] if i + 1 < len(tiers) else W1
    loop(mus, f'bgm_win_{nm}', tt, nxt + (0.3 if i + 1 < len(tiers) else 0.25), 0.3, 0.3 if i + 1 < len(tiers) else 0.25, equal_power=True)
    play(tt + (0.1 if i == 0 else 0.22), 'sfx_max_win' if nm == 'max' else f'sfx_tier_{nm}', soft=True)
loop(sfx, 'sfx_countup', W0, W1, 0.06, 0.06); loop(sfx, 'sfx_ember_shower', W0, W1 + 0.5, 0.4, 0.6)
play(W1, 'sfx_bigwin_end')
loop(mus, 'bgm_main', W1 + 2.5, T_END, 1.0, 4.0, offset=109.3 - 98.6, equal_power=True)   # the base loop carries on
# menus, autoplay, last spin, the hall settles
play(146.0, 'sfx_ui_press'); play(146.02, 'sfx_modal_open'); play(147.4, 'sfx_ui_press'); play(147.42, 'sfx_modal_close')
play(148.6, 'sfx_ui_press'); play(148.62, 'sfx_toggle_on'); play(149.8, 'sfx_autoplay_start')
t = spin(151.0, 2)
tumble(t + 0.3, 1)
play(156.5, 'amb_stone_fall_1'); play(159.0, 'sfx_autoplay_stop')

# ------------------------------------------------------------------ mix
mix = sfx + mus * (10 ** (duck / 20))[:, None]
f = int(3.0 * SR); mix[-f:] *= np.linspace(1, 0, f)[:, None]
tp = true_peak_db(mix)
PRE = mix.copy()
mix = limiter(mix, -1.5) if tp > -1.5 else mix
args = [a for a in sys.argv[1:] if not a.startswith('--')]
out = args[0] if args else os.path.join(os.path.dirname(ROOT), 'handoff', 'audio-demo.mp3')
os.makedirs(os.path.dirname(out), exist_ok=True)
wav = ROOT + '/out/verify/demo_session.wav'; os.makedirs(os.path.dirname(wav), exist_ok=True)
sf.write(wav, mix, SR, subtype='PCM_16')
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', wav, '-c:a', 'libmp3lame', '-b:a', '192k', out], check=True)
print(f'{out}: {T_END:.0f} s, {len(LOG)} cue starts, {len(set(n for _, n in LOG))} different cues, LUFS {lufs(mix):.1f}, true peak before limiting {tp:.1f} dBTP, '
      f'after {true_peak_db(mix):.1f}; music ducked {100 * (duck < -0.5).mean():.0f} % of the time, deepest {duck.min():.1f} dB')
if '--peaks' in sys.argv:
    w = int(1.0 * SR); pk = [float(np.abs(PRE[i:i + w]).max()) for i in range(0, N - w, w)]
    print('seconds where the unlimited game mix exceeds -1 dBFS:', [(i, round(20 * np.log10(p), 1)) for i, p in enumerate(pk) if p > 10 ** (-1 / 20)])
