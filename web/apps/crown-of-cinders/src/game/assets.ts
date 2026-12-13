// Every asset here is original work generated in code (see /art and /audio in the repo).
export default {
	studioLogo: {
		type: 'sprite',
		src: new URL('../../assets/sprites/studio_logo.webp', import.meta.url).href,
		preload: true,
	},
	studioBanner: {
		type: 'sprite',
		src: new URL('../../assets/sprites/studio_banner.webp', import.meta.url).href,
		preload: true,
	},
	studioLockup: {
		type: 'sprite',
		src: new URL('../../assets/sprites/studio_lockup.webp', import.meta.url).href,
		preload: true,
	},
	loadingBg: {
		type: 'sprite',
		src: new URL('../../assets/sprites/loading_bg.webp', import.meta.url).href,
		preload: true,
	},
	logo: {
		type: 'sprite',
		src: new URL('../../assets/sprites/logo.webp', import.meta.url).href,
		preload: true,
	},
	loadTrack: {
		type: 'sprite',
		src: new URL('../../assets/sprites/load_track.webp', import.meta.url).href,
		preload: true,
	},
	loadFill: {
		type: 'sprite',
		src: new URL('../../assets/sprites/load_fill.webp', import.meta.url).href,
		preload: true,
	},
	logoWide: {
		type: 'sprite',
		src: new URL('../../assets/sprites/logo_wide.webp', import.meta.url).href,
	},
	intro: {
		type: 'sprites',
		src: new URL('../../assets/sprites/intro.json', import.meta.url).href,
	},
	bgBase: {
		type: 'sprite',
		src: new URL('../../assets/sprites/bg_base.webp', import.meta.url).href,
		preload: true,
	},
	bgFeature: {
		type: 'sprite',
		src: new URL('../../assets/sprites/bg_feature.webp', import.meta.url).href,
	},
	frameBg: {
		type: 'sprite',
		src: new URL('../../assets/sprites/frame_bg.webp', import.meta.url).href,
	},
	frameEdge: {
		type: 'sprite',
		src: new URL('../../assets/sprites/frame_edge.webp', import.meta.url).href,
	},
	game: {
		type: 'sprites',
		src: new URL('../../assets/sprites/game.json', import.meta.url).href,
	},
	fx: {
		type: 'sprites',
		src: new URL('../../assets/sprites/fx.json', import.meta.url).href,
	},
	fog: {
		type: 'sprite',
		src: new URL('../../assets/sprites/fog.webp', import.meta.url).href,
	},
	winPlates: {
		type: 'sprites',
		src: new URL('../../assets/sprites/ui.json', import.meta.url).href,
	},
	king: {
		type: 'sprites',
		src: new URL('../../assets/sprites/king.json', import.meta.url).href,
	},
	premium: {
		type: 'sprites',
		src: new URL('../../assets/sprites/premium.json', import.meta.url).href,
	},
	featurePanel: {
		type: 'sprite',
		src: new URL('../../assets/sprites/feature_panel.webp', import.meta.url).href,
	},
	logoPlaque: {
		type: 'sprite',
		src: new URL('../../assets/sprites/logo_plaque.webp', import.meta.url).href,
	},
	sound: {
		type: 'audio',
		src: new URL('../../assets/audio/sounds.json', import.meta.url).href,
		preload: true,
	},
} as const;
