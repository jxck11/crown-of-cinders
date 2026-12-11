import { FONT_FAMILY } from './constants';

// Cinzel (titles) and Inter (interface) are bundled with the game under the SIL Open Font
// License, so no outside request is made. Canvas text must wait for them, otherwise the
// first texts are drawn in a fallback font.
const FONTS = [
	{ family: FONT_FAMILY, src: new URL('../../assets/fonts/Cinzel.woff2', import.meta.url).href, weight: '400 900' },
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
