// WHO PLAYS WHAT: the one place that turns game moments into sound. The audio worker owns this file.
//
// The game logic speaks in the LOGICAL cues of src/game/sound.ts ('soundOnce' sfx_win, 'soundMusic'
// bgm_feature...). LOGICAL below maps each to the real cue(s) of this theme: a variant, a ladder,
// with ducking. EVENTS adds sound to any other emitter event of the game (see ../contract.ts for
// the list): reel stops by column, the nth Brazier, ember steps, win tiers, the bet bar.
// Every handler gets the mixer (web/packages/utils-sound/src/createMixer.ts):
//   mixer.sfx.play(cue, { volume, rate })   mixer.sfx.loop(cue) / stop(cue, { fade })
//   mixer.music.play(cue, { fade })         equal-power crossfade; the old loop keeps its place
//   mixer.music.duck({ to, attack, hold, release })   lowers the music under an effect
//   mixer.variant(base, count)              `${base}_${n}`, never the same twice in a row
//   mixer.ladder(base, n, count)            `${base}_${n}`, held at the top
import { stateBet } from 'state-shared';
import type { Mixer } from 'utils-sound';

import type { EmitterEvent } from '../../../game/eventEmitter';
import { stateGame } from '../../../game/stateGame.svelte';
import type { MusicName, SoundEffectName, SoundName } from '../../../game/sound';
import type { MusicCue, SfxCue } from './names';

export type HearthMixer = Mixer<MusicCue, SfxCue>;
type Handler<T extends EmitterEvent['type']> = (event: Extract<EmitterEvent, { type: T }>, mixer: HearthMixer) => void;
type EventMap = { [T in EmitterEvent['type']]?: Handler<T> };

const dB = (value: number) => 10 ** (value / 20);
// counters that the map keeps for ladders; reset on each spin
const run = { tumbles: 0, embers: 0 };

// MUSIC: logical name -> cue and crossfade time (ms)
export const MUSIC: Record<MusicName, { cue: MusicCue; fade: number }> = {
	bgm_main: { cue: 'bgm_main', fade: 1000 },
	bgm_feature: { cue: 'bgm_feature', fade: 2400 }, // one bar at 100 BPM
	bgm_bigwin: { cue: 'bgm_bigwin', fade: 300 },
};

// ONE-SHOTS: logical name -> what really plays
export const LOGICAL: Record<SoundEffectName, (mixer: HearthMixer) => void> = {
	sfx_btn: (mixer) => mixer.sfx.play(mixer.variant('sfx_btn', 2)),
	sfx_spin: (mixer) => mixer.sfx.play(mixer.variant('sfx_spin_start', 2)),
	sfx_reel_stop: () => {}, // played per column by 'reelStop' below
	sfx_scatter_land: () => {}, // played by 'specialLand' below, as a ladder
	sfx_wild_land: () => {}, // played by 'specialLand' below
	sfx_win: (mixer) => mixer.sfx.play(mixer.ladder('sfx_win', run.tumbles + 1, 4)),
	sfx_explode: (mixer) => {
		run.tumbles += 1;
		mixer.sfx.play(mixer.variant('sfx_tumble_burn', 4));
	},
	sfx_ember: (mixer) => {
		run.embers += 1;
		mixer.music.duck({ to: dB(-2 - Math.min(3, run.embers * 0.4)), attack: 50, hold: 150, release: 400 });
		mixer.sfx.play(mixer.ladder('sfx_ember_step', run.embers, 8));
	},
	sfx_phoenix: (mixer) => {
		mixer.music.duck({ to: dB(-6), attack: 80, hold: 1500, release: 800 });
		mixer.sfx.play('sfx_phoenix');
	},
	sfx_trigger: (mixer) => {
		mixer.music.duck({ to: dB(-9), attack: 80, hold: 3000, release: 1000 });
		mixer.sfx.play('sfx_trigger');
	},
	sfx_retrigger: (mixer) => {
		mixer.music.duck({ to: dB(-6), attack: 80, hold: 1200, release: 600 });
		mixer.sfx.play('sfx_retrigger');
	},
	sfx_transition: (mixer) => mixer.sfx.play(stateGame.gameType === 'freegame' ? 'sfx_transition_out' : 'sfx_transition_in'),
	sfx_bigwin_start: (mixer) => mixer.sfx.play('sfx_bigwin_start'),
	sfx_countup: (mixer) => mixer.sfx.play('sfx_countup'), // normally started as a loop, see Audio.svelte
	sfx_win_end: (mixer) => mixer.sfx.play('sfx_countup_end'),
	sfx_anticipation: (mixer) => mixer.sfx.play('sfx_anticipation'),
};

// LOOPS: logical loop name -> cue, and how far the music drops while it runs
export const LOOPS: Partial<Record<SoundName, { cue: SfxCue; duck?: number; fadeOut?: number }>> = {
	sfx_anticipation: { cue: 'sfx_anticipation', duck: dB(-6), fadeOut: 200 },
	sfx_countup: { cue: 'sfx_countup' },
};

// ANY OTHER MOMENT of the game
export const EVENTS: EventMap = {
	// a new spin: ladders start again
	stagePose: ({ name }) => {
		if (name === 'spin') run.tumbles = run.embers = 0;
	},
	// each column, left to right; turbo plays one combined landing
	reelStop: ({ reel }, mixer) => {
		if (stateBet.isTurbo) {
			if (reel === 0) mixer.sfx.play('sfx_reel_land_fast');
			return;
		}
		mixer.sfx.play(mixer.ladder('sfx_reel_land', reel + 1, 6), { rate: 0.97 + Math.random() * 0.06 });
	},
	// the nth Brazier of this spin rings higher; the music makes room
	specialLand: ({ name, count }, mixer) => {
		if (name === 'S') {
			mixer.music.duck({ to: dB(-3 - Math.min(3, count)), attack: 80, hold: 500, release: 600 });
			mixer.sfx.play(mixer.ladder('sfx_scatter_land', count, 4));
		} else if (name === 'P') mixer.sfx.play(mixer.variant('sfx_wild_land', 2));
	},
	winTierReached: ({ level }, mixer) => {
		if (level >= 4) mixer.sfx.play('sfx_max_win');
		else if (level >= 1) mixer.sfx.play(mixer.ladder('sfx_bigwin_tier', level + 1, 4));
	},
	freeSpinCounterUpdate: (_, mixer) => mixer.sfx.play('sfx_spins_counter', { volume: 0.6 }),
	freeSpinOutroShow: (_, mixer) => mixer.sfx.play('sfx_total_win'),
	// the bet bar
	soundPressGeneral: (_, mixer) => mixer.sfx.play(mixer.variant('sfx_btn', 2)),
	soundPressBet: (_, mixer) => mixer.sfx.play(mixer.variant('sfx_spin_start', 2)),
	soundBetMode: (_, mixer) => mixer.sfx.play('sfx_bet_up'),
	buyBonusConfirm: (_, mixer) => mixer.sfx.play('sfx_bonus_buy_open'),
};
