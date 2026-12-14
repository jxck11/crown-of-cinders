"""Review sheet of spectrograms, cut back out of the ENCODED sprites (ogg) by the JSON offsets: what the player gets.
Top: the music loops, the five win tiers end to end, loops tiled x2 (the seam is in the middle), the mock session.
Below: the effect families. The cyan line is 300 Hz: a phone speaker reproduces little below it.
usage: python sheet.py [out.png]   (default $HEARTH_AUDIO_WORK/../handoff/audio-spectrograms.png)"""
import sys, os, json
import numpy as np, soundfile as sf
from PIL import Image
import build, spec
from lib import SR, ROOT

out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(ROOT), 'handoff', 'audio-spectrograms.png')
tmp = ROOT + '/out/verify/sheet'; os.makedirs(tmp, exist_ok=True)
S = {}
for base in ('sfx', 'music'):
    js = json.load(open(f'{build.DEST}/{base}.json')); dec = build.decode(f'{build.DEST}/{base}.ogg')
    for name, e in js['sprite'].items():
        S[name] = build.cut(dec, e)


TITLES = []


def w(name, x):
    TITLES.append(name); p = f'{tmp}/row{len(TITLES):02d}.wav'; sf.write(p, x, SR, subtype='PCM_16'); return p


gap = np.zeros((int(0.15 * SR), 2), np.float32)
wide = [w('bgm_main  (40 bars: A1 sparse, A2, B lift, C bridge + build, A3 tutti)', S['bgm_main']), w('bgm_feature  (32 bars)', S['bgm_feature']),
        w('bgm_win_smoulder, blaze, inferno, rebirth, max  (five 4-bar loops, end to end)', np.vstack([S[f'bgm_win_{t}'] for t in ('smoulder', 'blaze', 'inferno', 'rebirth', 'max')])),
        w('bgm_main: last 10 s then first 10 s (loop seam in the middle)', np.vstack([S['bgm_main'][-10 * SR:], S['bgm_main'][:10 * SR]])),
        w('bgm_feature: last 10 s then first 10 s (loop seam in the middle)', np.vstack([S['bgm_feature'][-10 * SR:], S['bgm_feature'][:10 * SR]])),
        w('sfx_anticipation x2, sfx_countup x2, amb_fire x2, amb_fire_roar x2, amb_hall x2 (seams in the middle of each)', np.vstack([np.vstack([S[n], S[n], gap]) for n in ('sfx_anticipation', 'sfx_countup', 'amb_fire', 'amb_fire_roar', 'amb_hall')])),
        w('sfx_land_1..6 (three alternates each), sfx_land_fast, sfx_slam_stop, sfx_tumble_drop_1..3, sfx_spin_start_1..2', np.vstack([np.vstack([S[n], gap]) for n in [f'sfx_land_{c}_{r}' for c in range(1, 7) for r in (1, 2, 3)] + ['sfx_land_fast', 'sfx_slam_stop', 'sfx_tumble_drop_1', 'sfx_tumble_drop_2', 'sfx_tumble_drop_3', 'sfx_spin_start_1', 'sfx_spin_start_2']])),
        w('sfx_ember_step_1..8 (x2 .. x256), sfx_win_low_1..8, sfx_win_premium_1..8', np.vstack([np.vstack([S[f'{f}_{k}'], gap]) for f in ('sfx_ember_step', 'sfx_win_low', 'sfx_win_premium') for k in range(1, 9)])),
        w('sfx_scatter_land_1..4, sfx_anticipation_start / hit / miss, sfx_wild_land, sfx_phoenix_land, sfx_phoenix_rise, sfx_burn_1..4, sfx_ember_ignite_1..2, sfx_ember_collect', np.vstack([np.vstack([S[n], gap]) for n in ['sfx_scatter_land_1', 'sfx_scatter_land_2', 'sfx_scatter_land_3', 'sfx_scatter_land_4', 'sfx_anticipation_start', 'sfx_anticipation_hit', 'sfx_anticipation_miss', 'sfx_wild_land', 'sfx_phoenix_land', 'sfx_phoenix_rise', 'sfx_burn_1', 'sfx_burn_2', 'sfx_burn_3', 'sfx_burn_4', 'sfx_ember_ignite_1', 'sfx_ember_ignite_2', 'sfx_ember_collect']])),
        w('sfx_tier_smoulder, blaze, inferno, rebirth, sfx_max_win, sfx_bigwin_end, sfx_round_win_1..3, sfx_countup_end', np.vstack([np.vstack([S[n], gap]) for n in ['sfx_tier_smoulder', 'sfx_tier_blaze', 'sfx_tier_inferno', 'sfx_tier_rebirth', 'sfx_max_win', 'sfx_bigwin_end', 'sfx_round_win_1', 'sfx_round_win_2', 'sfx_round_win_3', 'sfx_countup_end']])),
        w('sfx_trigger, sfx_wipe_in, sfx_wipe_out, sfx_feature_intro, sfx_retrigger, sfx_feature_end, sfx_total_win, sfx_logo_sting', np.vstack([np.vstack([S[n], gap]) for n in ['sfx_trigger', 'sfx_wipe_in', 'sfx_wipe_out', 'sfx_feature_intro', 'sfx_retrigger', 'sfx_feature_end', 'sfx_total_win', 'sfx_logo_sting']])),
        w('UI: sfx_ui_press, sfx_ui_spin, sfx_bet_1..8, sfx_bet_limit, toggle on/off, modal open/close, buy open/confirm, error, autoplay start/stop, spins tick, tumble ticks; hall: stone falls, wind gusts', np.vstack([np.vstack([S[n], gap]) for n in ['sfx_ui_press', 'sfx_ui_spin'] + [f'sfx_bet_{k}' for k in range(1, 9)] + ['sfx_bet_limit', 'sfx_toggle_on', 'sfx_toggle_off', 'sfx_modal_open', 'sfx_modal_close', 'sfx_buy_open', 'sfx_buy_confirm', 'sfx_error', 'sfx_autoplay_start', 'sfx_autoplay_stop', 'sfx_spins_tick', 'sfx_tumble_tick_1', 'sfx_tumble_tick_2', 'sfx_tumble_tick_3', 'amb_stone_fall_1', 'amb_stone_fall_2', 'amb_wind_gust_1', 'amb_wind_gust_2']]))]
demo = ROOT + '/out/verify/demo_session.wav'
if os.path.exists(demo):
    x, _ = sf.read(demo, always_2d=True, dtype='float32'); wide.append(w('mock play session (handoff/audio-demo.mp3)', x))
spec.sheet(out, wide, cols=1, h=1.9, w=20, titles=TITLES)
im = Image.open(out); print(out, im.size, os.path.getsize(out) // 1024, 'KB')
