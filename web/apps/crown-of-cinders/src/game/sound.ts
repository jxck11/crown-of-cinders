import { createSound } from 'utils-sound';

export type MusicName = 'bgm_main' | 'bgm_feature' | 'bgm_bigwin';

export type SoundEffectName =
	| 'sfx_btn'
	| 'sfx_spin'
	| 'sfx_reel_stop'
	| 'sfx_scatter_land'
	| 'sfx_wild_land'
	| 'sfx_win'
	| 'sfx_explode'
	| 'sfx_ember'
	| 'sfx_phoenix'
	| 'sfx_trigger'
	| 'sfx_retrigger'
	| 'sfx_transition'
	| 'sfx_bigwin_start'
	| 'sfx_countup'
	| 'sfx_win_end'
	| 'sfx_anticipation';

export type SoundName = MusicName | SoundEffectName;

const sound = createSound<SoundName>();

export { sound };
