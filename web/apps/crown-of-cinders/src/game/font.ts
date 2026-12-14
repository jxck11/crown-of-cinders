import { THEME } from '$theme';

import { FONT_FAMILY } from './constants';
import { assetUrl } from './assetUrl';

// Fonts are bundled with the game under the SIL Open Font License, so no outside request is made.
// Canvas text must wait for them, otherwise the first texts are drawn in a fallback font.
// A theme that names its own files (THEME.fonts) loads only those; the first themes share
// Cinzel / RocknRoll One / Titan One for titles and Inter for the interface.
// each path is written out in full so that the bundler can find the file; the theme names the one it uses
const TITLE_FONTS: Record<string, string> = {
	Cinzel: new URL('../../assets/fonts/Cinzel.woff2', import.meta.url).href,
	'RocknRoll One': new URL('../../assets/fonts/RocknRollOne.woff2', import.meta.url).href,
	'Titan One': new URL('../../assets/fonts/TitanOne.woff2', import.meta.url).href,
};
const FONTS = THEME.fonts
	? THEME.fonts.map(({ family, file, weight }) => ({ family, src: assetUrl(file), weight: weight ?? '400' }))
	: [
			{ family: FONT_FAMILY, src: TITLE_FONTS[FONT_FAMILY], weight: '400 900' },
			{ family: 'Inter', src: new URL('../../assets/fonts/Inter.woff2', import.meta.url).href, weight: '400 800' },
		];

export const loadGameFont = async () => {
	await Promise.all(
		FONTS.map(async ({ family, src, weight }) => {
			try {
				const font = new FontFace(family, `url(${src})`, { weight });
				document.fonts.add(await font.load());
			} catch (error) {
				console.error(`Font ${family} failed to load`, error);
			}
		}),
	);
};
