// Colours and text styles shared by the hearth components. The world is cold and desaturated;
// FIRE IS THE ONLY SATURATED COLOUR. Art carries the look: these are for tints, live text and washes.
import { FONT_DISPLAY, FONT_TEXT } from './index';

export const PAL = {
	night: 0x0b0d12, // page backdrop, deepest shadow
	soot: 0x15171d,
	stone0: 0x242c38, // cold blue-grey stone, dark to light
	stone1: 0x3a4656,
	stone2: 0x5a6878,
	stone3: 0x93a0b0,
	ash: 0xc8ccd4,
	moon: 0xa8c0e8,
	ember0: 0x8a2a10, // fire, dull to white-hot
	ember1: 0xe8601c,
	ember2: 0xff9a2e,
	ember3: 0xffd070,
	white: 0xfff4d8,
	gold: 0xf0b43c,
} as const;

// tint of an ember cell and its number, by heat level 1..4 (see emberLevel in layout.ts)
export const HEAT = [PAL.stone2, PAL.ember0, PAL.ember1, PAL.ember2, PAL.white] as const;

// live text: display face for titles and numbers, text face for small words
export const display = (size: number, fill: number = PAL.white) =>
	({ fontFamily: FONT_DISPLAY, fontWeight: '700', fontSize: size, fill, stroke: { color: PAL.night, width: Math.max(2, size * 0.09) }, letterSpacing: size * 0.02 }) as const;
export const small = (size: number, fill: number = PAL.ash) =>
	({ fontFamily: FONT_TEXT, fontWeight: '600', fontSize: size, fill, letterSpacing: 0.4 }) as const;
