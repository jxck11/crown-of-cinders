// The files the hearth theme loads. The full list with sizes, anchors and owners is ./ASSETS.md;
// placeholders for all of them come from scripts/hearth-placeholders.py. Frames of an atlas are
// reached by their own name: loadedAssets['sym_H1.png'], <Sprite key="fx_glow.png" />.
import { assetUrl } from '../../game/assetUrl';

const sprite = (file: string, preload = false) => ({ type: 'sprite', src: assetUrl(`sprites/${file}`), ...(preload ? { preload: true } : {}) }) as const;
const sprites = (file: string, preload = false) => ({ type: 'sprites', src: assetUrl(`sprites/${file}`), ...(preload ? { preload: true } : {}) }) as const;
const audio = (file: string) => ({ type: 'audio', src: assetUrl(`audio/${file}`) }) as const;

export default {
	// 1000x Games marks, shared by every theme
	studioLogo: sprite('studio_logo.webp', true),
	studioBanner: sprite('studio_banner.webp', true),
	studioLockup: sprite('studio_lockup.webp', true),
	// needed by the loading page
	logo: sprite('logo.webp', true),
	bgBase: sprite('bg_base.webp', true),
	bgBasePortrait: sprite('bg_base_portrait.webp', true),
	ui: sprites('ui.json', true), // ui_*
	hud: sprites('hud.json', true), // icon_*, type_med_*, type_mult_* (bet bar icons and readout sets)
	loadingBg: sprite('loading_bg.webp', true),
	loadingBgPortrait: sprite('loading_bg_portrait.webp', true),
	logoGlow: sprite('logo_glow.webp', true),
	// the game
	logoWide: sprite('logo_wide.webp'),
	bgFeature: sprite('bg_feature.webp'),
	bgFeaturePortrait: sprite('bg_feature_portrait.webp'),
	sceneBed: sprite('scene_bed.webp'),
	sceneBedFeature: sprite('scene_bed_feature.webp'),
	symbols: sprites('symbols.json'), // sym_*
	symbolsWin0: sprites('symbols_win_0.json'), // sym_<ID>_win_NN, see art/hearth/symbols/MANIFEST.md
	symbolsWin1: sprites('symbols_win_1.json'),
	symbolsWin2: sprites('symbols_win_2.json'),
	logoWideGlow: sprite('logo_wide_glow.webp'),
	scene: sprites('scene.json'), // scene_*
	fx: sprites('fx.json'), // fx_*
	type: sprites('type.json'), // type_*
	// sound: two Howler sprites, see audio/
	music: audio('music.json'),
	sfx: audio('sfx.json'),
} as const;
