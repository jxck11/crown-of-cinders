// Symbol pictures for the HTML pay table.
// each path is written out in full so that the bundler can find the file
export const SYMBOL_IMAGES = {
	H1: new URL('../../assets/symbols/H1.webp', import.meta.url).href,
	H2: new URL('../../assets/symbols/H2.webp', import.meta.url).href,
	H3: new URL('../../assets/symbols/H3.webp', import.meta.url).href,
	H4: new URL('../../assets/symbols/H4.webp', import.meta.url).href,
	L1: new URL('../../assets/symbols/L1.webp', import.meta.url).href,
	L2: new URL('../../assets/symbols/L2.webp', import.meta.url).href,
	L3: new URL('../../assets/symbols/L3.webp', import.meta.url).href,
	L4: new URL('../../assets/symbols/L4.webp', import.meta.url).href,
	L5: new URL('../../assets/symbols/L5.webp', import.meta.url).href,
	W: new URL('../../assets/symbols/W.webp', import.meta.url).href,
	P: new URL('../../assets/symbols/P.webp', import.meta.url).href,
	S: new URL('../../assets/symbols/S.webp', import.meta.url).href,
} as const;

export const SYMBOL_LABELS = {
	H1: 'Ash King',
	H2: 'Burning Sceptre',
	H3: 'Flame Chalice',
	H4: 'Cinder Ring',
	L1: 'Ruby',
	L2: 'Amber',
	L3: 'Topaz',
	L4: 'Garnet',
	L5: 'Obsidian',
	W: 'Wild',
	P: 'Phoenix',
	S: 'Crown',
} as const;
