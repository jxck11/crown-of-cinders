// Text styles and colours of the bet bar. All bar text is LIVE text in the theme's bundled faces
// (Hearth Caps for labels, Hearth Display for values, Hearth Text for sentences): no system font.
export const FONT_CAPS = 'Hearth Caps';
export const FONT_VALUE = 'Hearth Display';
export const FONT_BODY = 'Hearth Text';

export const INK = {
	bone: 0xf2e8d5, // values, icons
	dim: 0xb8ae9c, // labels (over 4.5:1 on the iron plates)
	gold: 0xffbe5c, // active, win above zero
	hot: 0xffd98a,
	ember: 0xff6a1a,
	iron: 0x1b1c22,
	soot: 0x0b0c10,
	dark: 0x2a1206, // text on lit glass
} as const;

export const label = (size: number, fill: number = INK.dim) =>
	({ fontFamily: FONT_CAPS, fontWeight: '800', fontSize: size, fill, letterSpacing: size * 0.07 }) as const;
export const value = (size: number, fill: number = INK.bone) =>
	({ fontFamily: FONT_VALUE, fontWeight: '800', fontSize: size, fill, letterSpacing: size * 0.01, dropShadow: { color: 0x000000, alpha: 0.7, blur: 2, distance: Math.max(1, size * 0.05), angle: Math.PI / 2 } }) as const;
export const body = (size: number, fill: number = INK.bone) =>
	({ fontFamily: FONT_BODY, fontWeight: '700', fontSize: size, fill }) as const;
