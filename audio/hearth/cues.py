"""Single source of truth for every cue: sprite, loop flag, default volume, verification class, the moment it
belongs to and its ducking group. build.py, verify.py, demo.py and CUES.md are all generated from this table.

Ducking groups (what the MUSIC bus does while the cue plays; fade down / hold / fade up):
  MUSIC   is music: one music controller, equal-power crossfades, never restarted while playing
  AMB     ambience bus: runs under everything; -6 dB while a STING cue or win music plays
  UI      no ducking, never cut off, not rate-jittered
  SPIN    no ducking; may be rate-jittered +/-3 %; max 3 voices per name, 40 ms minimum spacing
  WIN     music -3 dB  (50 ms down / cue length / 400 ms up)
  ACCENT  music -6 dB  (80 ms down / cue length, max 1.5 s / 500 ms up)
  STING   music -9 dB  (80 ms down / cue length minus 0.8 s / 800 ms up); also ducks AMB -6 dB
  LOOP    looped effect: music -6 dB while it runs (150 ms down / 400 ms up)
"""
# name, sprite, loop, volume, class, duck, moment
C = []


def add(name, sprite, loop, vol, cls, duck, moment):
    C.append(dict(name=name, sprite=sprite, loop=loop, vol=vol, cls=cls, duck=duck, moment=moment))


# ------------------------------------------------------------------ music sprite
add('bgm_main', 'music', True, 0.70, 'music', 'MUSIC', 'Base game music. 40 bars / 96.0 s. Sections: A1 sparse (0-19.2 s), A2 (19.2-38.4), B lift (38.4-57.6), C bridge + build (57.6-76.8), A3 tutti (76.8-96).')
add('bgm_feature', 'music', True, 0.75, 'music', 'MUSIC', 'Free spins music (all tiers). 32 bars / 76.8 s. Start exactly 4.80 s after sfx_feature_intro starts.')
add('bgm_feature_layer_inferno', 'sfx', True, 0.70, 'layer', 'MUSIC', 'Extra layer for the INFERNO and PHOENIX feature tiers: anvil, brake drum, war drums. 2 bars / 4.8 s. Start in the same tick as bgm_feature (or on any multiple of 4.8 s of it). Lives in the SFX sprite so that it can sound together with the music controller; the front end ties its volume to the music slider.')
add('bgm_feature_layer_phoenix', 'sfx', True, 0.65, 'layer', 'MUSIC', 'Extra layer for the PHOENIX feature tier (on top of the inferno layer): high tremolo A pedal, glockenspiel, sleigh bells, wind chimes. 2 bars / 4.8 s. Same start rule.')
for i, (t, d) in enumerate((('smoulder', 'plucked fanfare, light strings'), ('blaze', '+ horns, timpani, bass drum'), ('inferno', '+ trumpets, field drum, violins, war drums'),
                            ('rebirth', '+ full brass in octaves, bells, anvil'), ('max', '+ organ, bell peal, descant, crashes'))):
    add(f'bgm_win_{t}', 'music', True, 0.80, 'music_win', 'MUSIC', f'Big-win music, tier {i + 1} of 5 ({t.upper()}): {d}. 4 bars / 9.6 s loop. Crossfade 300 ms from the previous tier under ' + ('sfx_max_win' if t == 'max' else f'sfx_tier_{t}') + '; end with sfx_bigwin_end.')

# ------------------------------------------------------------------ sfx sprite: ambience
add('amb_hall', 'sfx', True, 0.50, 'amb', 'AMB', 'Loading screen and base game: hall tone (wind in the vaults, distant fire). 19.2 s loop. Starts on the first tap, before music.')
add('amb_fire', 'sfx', True, 0.35, 'amb', 'AMB', 'Base game: hearth crackle bed, close. 7.2 s loop. Raise to 0.5 while embers are lit on the board.')
add('amb_fire_roar', 'sfx', True, 0.40, 'amb', 'AMB', 'Free spins: the hearth roaring. 7.2 s loop. Crossfade from amb_fire during sfx_wipe_in.')
add('amb_stone_fall_1', 'sfx', False, 0.5, 'amb_once', 'AMB', 'Hall life: distant masonry settling. Random every 40-90 s in base game idle, alternate variants.')
add('amb_stone_fall_2', 'sfx', False, 0.5, 'amb_once', 'AMB', 'Hall life: variant 2.')
add('amb_wind_gust_1', 'sfx', False, 0.5, 'amb_once', 'AMB', 'Hall life: wind gust. Random every 25-60 s; pair with the ash-drift burst.')
add('amb_wind_gust_2', 'sfx', False, 0.5, 'amb_once', 'AMB', 'Hall life: variant 2.')

# ------------------------------------------------------------------ UI
add('sfx_ui_press', 'sfx', False, 0.8, 'ui', 'UI', 'Any button press (soundPressGeneral).')
add('sfx_ui_spin', 'sfx', False, 0.9, 'ui_big', 'UI', 'Spin button pressed (soundPressBet): iron clunk. Followed by sfx_spin_start_n when the board clears.')
add('sfx_slam_stop', 'sfx', False, 0.9, 'land', 'SPIN', 'Slam-stop: player stops the spin; replaces the remaining column lands.')
for k in range(8):
    add(f'sfx_bet_{k + 1}', 'sfx', False, 0.8, 'tick', 'UI', f'Bet changed: ladder step {k + 1} of 8 (D minor scale, rising). Index = 1 + floor(7 * betIndex / (betLevels - 1)); play the step of the NEW level for both + and -.')
add('sfx_bet_limit', 'sfx', False, 0.8, 'tick', 'UI', 'Bet + at maximum or - at minimum: dull double tap.')
add('sfx_toggle_on', 'sfx', False, 0.8, 'tick', 'UI', 'Toggle switched on (turbo, sound, Ember Spins): low-high.')
add('sfx_toggle_off', 'sfx', False, 0.8, 'tick', 'UI', 'Toggle switched off: high-low.')
add('sfx_modal_open', 'sfx', False, 0.8, 'ui_slide', 'UI', 'Menu, paytable, rules, settings opens: stone slide up.')
add('sfx_modal_close', 'sfx', False, 0.8, 'ui_slide', 'UI', 'Any modal closes: stone slide down.')
add('sfx_buy_open', 'sfx', False, 0.8, 'ui_big', 'UI', 'Buy-bonus panel opens: low bell and a lick of flame.')
add('sfx_buy_confirm', 'sfx', False, 0.9, 'ui_big', 'WIN', 'Purchase confirmed: hammer on iron, coins, D-A-D. Then the trigger sequence.')
add('sfx_error', 'sfx', False, 0.8, 'tick', 'UI', 'Insufficient balance / blocked action: two dull knocks, falling. Not harsh.')
add('sfx_autoplay_start', 'sfx', False, 0.8, 'tick', 'UI', 'Autoplay started: three ticks rising.')
add('sfx_autoplay_stop', 'sfx', False, 0.8, 'tick', 'UI', 'Autoplay stopped: three ticks falling.')

# ------------------------------------------------------------------ spin cycle
add('sfx_spin_start_1', 'sfx', False, 0.8, 'foley', 'SPIN', 'Board clears / columns start to fall: stone scrape and whoosh. Alternate 1 and 2.')
add('sfx_spin_start_2', 'sfx', False, 0.8, 'foley', 'SPIN', 'Variant 2.')
for c in range(6):
    for rr in range(3):
        add(f'sfx_land_{c + 1}_{rr + 1}', 'sfx', False, 0.85, 'land', 'SPIN', f'Column {c + 1} lands (pitch rises column 1 to 6), round-robin {rr + 1} of 3: never the same alternate twice running.')
add('sfx_land_fast', 'sfx', False, 0.85, 'land', 'SPIN', 'Turbo: all six columns as one rolled landing (use instead of six sfx_land_*).')
for v in range(3):
    add(f'sfx_tumble_drop_{v + 1}', 'sfx', False, 0.8, 'land_light', 'SPIN', f'Tumble refill: lighter, higher landing cluster, variant {v + 1} of 3. One per refill, not per symbol.')
add('sfx_land_premium_1', 'sfx', False, 0.8, 'land', 'SPIN', 'A premium symbol (H1-H4) lands: stone plus a metal ring on D. At most one per column.')
add('sfx_land_premium_2', 'sfx', False, 0.8, 'land', 'SPIN', 'Variant 2 (ring on A).')
for k, d in enumerate(('first scatter: bell on D', 'second scatter: F, bigger flare', 'third scatter: A, voices and gong', 'trigger hit (4th or the triggering scatter): high D, full chord, crash')):
    add(f'sfx_scatter_land_{k + 1}', 'sfx', False, 0.75, 'hit', 'ACCENT', f'Brazier lands, {d}.')
add('sfx_wild_land', 'sfx', False, 0.8, 'hit', 'ACCENT', 'Wild lands: molten seal: anvil, low brass stab, sizzle.')
add('sfx_phoenix_land', 'sfx', False, 0.9, 'hit', 'ACCENT', 'Phoenix symbol lands: short cry, chimes, flare.')
add('sfx_phoenix_rise', 'sfx', False, 1.0, 'sting', 'STING', 'Phoenix acts / rises: harp sweep and riser, the hit is 1.25 s in, then the cry.')
add('sfx_anticipation_start', 'sfx', False, 0.9, 'foley', 'ACCENT', 'Anticipation begins (2 scatters, columns still to land): 0.6 s riser, then start the loop.')
add('sfx_anticipation', 'sfx', True, 0.9, 'loop', 'LOOP', 'Anticipation loop, 2 bars / 4.8 s: tremolo, heartbeat that doubles in bar 2. Fade in 150 ms; stop with a 120 ms fade under hit or miss.')
add('sfx_anticipation_hit', 'sfx', False, 0.7, 'hit', 'ACCENT', 'Anticipation resolves with the scatter landing (play with sfx_scatter_land_3 / _4).')
add('sfx_anticipation_miss', 'sfx', False, 0.9, 'foley', 'SPIN', 'Anticipation ends without the scatter: the tension sags. Never a "lose" sound.')

# ------------------------------------------------------------------ wins / tumbles
for k in range(8):
    add(f'sfx_win_low_{k + 1}', 'sfx', False, 0.9, 'chime', 'WIN', f'Win highlight, low symbols (L1-L5), tumble {k + 1} of the cascade (clamp at 8). Rises one scale step per tumble.')
for k in range(8):
    add(f'sfx_win_premium_{k + 1}', 'sfx', False, 0.9, 'chime', 'WIN', f'Win highlight, premium symbols (H1-H4, W, P), tumble {k + 1} (clamp at 8). Arpeggio with bell and horn.')
for v in range(4):
    add(f'sfx_burn_{v + 1}', 'sfx', False, 0.8, 'foley', 'SPIN', f'Winning symbols burn away / shatter, variant {v + 1} of 4 (round-robin).')
add('sfx_ember_ignite_1', 'sfx', False, 0.8, 'foley', 'SPIN', 'A slab becomes an ember (first lights at x2 visual): strike and catch. Alternate 1 and 2; merge within 40 ms.')
add('sfx_ember_ignite_2', 'sfx', False, 0.8, 'foley', 'SPIN', 'Variant 2.')
for k, x in enumerate((2, 4, 8, 16, 32, 64, 128, 256)):
    add(f'sfx_ember_step_{k + 1}', 'sfx', False, 0.9, 'chime', 'WIN' if k < 5 else 'ACCENT', f'Ember multiplier steps up to x{x}: hammer on glowing iron, D minor arpeggio rising' + ('.' if k < 7 else '; the x256 special with harp run, gong and brass.'))
add('sfx_ember_collect', 'sfx', False, 0.9, 'hit', 'WIN', 'Ember multiplier flies into the win amount and lands (hit at 0.32 s).')
for v in range(3):
    add(f'sfx_tumble_tick_{v + 1}', 'sfx', False, 0.7, 'tick', 'UI', f'Tumble-win counter tick, variant {v + 1} of 3; at most one per 60 ms.')
for k, d in enumerate(('under 2x bet (never for a win below the bet: use nothing)', '2x to 5x', '5x up to the first big-win tier')):
    add(f'sfx_round_win_{k + 1}', 'sfx', False, 0.9, 'chime', 'WIN', f'Round total tag, {d}.')
add('sfx_countup', 'sfx', True, 0.7, 'loop', 'LOOP', 'Win count-up roll, 1 bar / 2.4 s loop, in tempo. Stop on sfx_countup_end. (LOOP ducking does not apply under bgm_win_*.)')
add('sfx_countup_end', 'sfx', False, 0.9, 'hit', 'WIN', 'Count-up lands or is skipped: the "ding".')
add('sfx_ember_shower', 'sfx', True, 0.6, 'loop', 'LOOP', 'Coin / ember shower while a big-win banner is up. 2 bars / 4.8 s loop.')
for i, t in enumerate(('smoulder', 'blaze', 'inferno', 'rebirth')):      # the fifth tier, MAX WIN, has its own special: sfx_max_win
    txt = {'smoulder': 'SMOULDER', 'blaze': 'BLAZE', 'inferno': 'INFERNO', 'rebirth': 'REBIRTH', 'max': 'MAX WIN'}[t]
    add(f'sfx_tier_{t}', 'sfx', False, 1.0, 'sting', 'STING', f'Win tier title "{txt}" slams in (tier {i + 1} of 5): escalating brass on D. Play at each tier upgrade, with the crossfade to bgm_win_{t}.')
add('sfx_bigwin_end', 'sfx', False, 1.0, 'sting', 'STING', 'Big-win count finished or skipped: D major end tag. Fade bgm_win_* out over 250 ms as it starts; restore the previous music after 2.5 s.')
add('sfx_max_win', 'sfx', False, 1.0, 'sting', 'STING', 'Win tier title "MAX WIN" (tier 5 of 5, the win cap), the one-off special: riser, cry, three hammer blows (1.6 / 2.2 / 2.8 s), organ and peal. Then loop bgm_win_max.')

# ------------------------------------------------------------------ feature
add('sfx_trigger', 'sfx', False, 1.0, 'sting', 'STING', 'Free spins triggered: riser 1.3 s, then the impact. Stop base music on the impact (fade 200 ms).')
add('sfx_wipe_in', 'sfx', False, 0.9, 'foley', 'ACCENT', 'Fire wipe covers the screen (thump at 0.42 s = fully covered; the scene transition covers in 0.45 s).')
add('sfx_wipe_out', 'sfx', False, 0.9, 'foley', 'ACCENT', 'Fire wipe releases to the new scene: 0.6 s after sfx_wipe_in.')
add('sfx_feature_intro', 'sfx', False, 1.0, 'sting', 'STING', 'Free-spins intro card jingle, 2 bars. Start bgm_feature exactly 4.80 s later: its downbeat is the landing. The ring-out overlaps the music.')
add('sfx_spins_tick', 'sfx', False, 0.8, 'tick', 'UI', 'Free-spin counter decrements / spins awarded count in.')
add('sfx_retrigger', 'sfx', False, 1.0, 'sting', 'STING', 'Retrigger / extra spins awarded: D-F-A pickup to a high D.')
add('sfx_feature_end', 'sfx', False, 0.9, 'sting', 'STING', 'Feature ends, before the total-win panel: the fire banks down, cadence to D minor (landing at 4.8 s). Fade bgm_feature out over 600 ms as it starts.')
add('sfx_total_win', 'sfx', False, 1.0, 'sting', 'STING', 'TOTAL WIN panel fanfare: Bb - C - D major. Then sfx_countup / sfx_countup_end, sfx_wipe_out, bgm_main fades in over 1 s.')
add('sfx_logo_sting', 'sfx', False, 0.9, 'sting', 'MUSIC', 'Load complete / tap to start: the motif once, low bell at 3.0 s. Start bgm_main 3.0 s in (or when the wipe into the game ends).')

BY = {c['name']: c for c in C}
MUSIC_TGT = {'bgm_main': -16.0, 'bgm_feature': -15.0, 'bgm_feature_layer_inferno': -21.0, 'bgm_feature_layer_phoenix': -23.0,
             'bgm_win_smoulder': -17.5, 'bgm_win_blaze': -16.5, 'bgm_win_inferno': -15.5, 'bgm_win_rebirth': -14.8, 'bgm_win_max': -14.0}
# cues kept in stereo; everything else is folded to mono (centre) before the sprite is built
STEREO = {c['name'] for c in C if c['cls'] in ('music', 'music_quiet', 'music_win', 'layer', 'sting')} | {'amb_hall'}

if __name__ == '__main__':
    print(len(C), 'cues;', sum(c['sprite'] == 'sfx' for c in C), 'sfx,', sum(c['sprite'] == 'music' for c in C), 'music')
