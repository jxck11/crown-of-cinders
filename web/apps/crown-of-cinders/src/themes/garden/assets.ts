// The files the garden style loads. Every picture here is original work drawn in code (see
// /art/garden); the studio marks and the sounds are shared with the other styles.
export default {
	studioLogo: { type: 'sprite', src: new URL('../../assets/sprites/studio_logo.webp', import.meta.url).href, preload: true },
	studioBanner: { type: 'sprite', src: new URL('../../assets/sprites/studio_banner.webp', import.meta.url).href, preload: true },
	studioLockup: { type: 'sprite', src: new URL('../../assets/sprites/studio_lockup.webp', import.meta.url).href, preload: true },
	bgBase: { type: 'sprite', src: new URL('../../assets/sprites/bg_base.webp', import.meta.url).href, preload: true },
	logo: { type: 'sprite', src: new URL('../../assets/sprites/logo.webp', import.meta.url).href, preload: true },
	loadTrack: { type: 'sprite', src: new URL('../../assets/sprites/load_track.webp', import.meta.url).href, preload: true },
	loadFill: { type: 'sprite', src: new URL('../../assets/sprites/load_fill.webp', import.meta.url).href, preload: true },
	bgFeature: { type: 'sprite', src: new URL('../../assets/sprites/bg_feature.webp', import.meta.url).href },
	game: { type: 'sprites', src: new URL('../../assets/sprites/game.json', import.meta.url).href },
	scene: { type: 'sprites', src: new URL('../../assets/sprites/scene.json', import.meta.url).href },
	king: { type: 'sprites', src: new URL('../../assets/sprites/king.json', import.meta.url).href },
	sound: { type: 'audio', src: new URL('../../assets/audio/sounds.json', import.meta.url).href, preload: true },
} as const;
