import type { RawSymbol, SymbolState } from './types';

export const SYMBOL_SIZE = 100;
export const REEL_PADDING = 0.5;

export const GAME_NAME = 'CROWN OF CINDERS';
export const GAME_VERSION = '0.1.0';
export const FONT_FAMILY = 'Cinzel';

export const COLORS = {
	gold: 0xffd34a,
	goldPale: 0xfff3be,
	amber: 0xffb020,
	orange: 0xff7a2a,
	crimson: 0xff3d6e,
	dark: 0x120a10,
	stroke: 0x2a0d06,
};

// initial board (padded top and bottom)
export const INITIAL_BOARD: RawSymbol[][] = [
	['L3', 'H2', 'L1', 'L4', 'H4', 'L2', 'L5'],
	['L1', 'L5', 'H1', 'L2', 'L3', 'H3', 'L4'],
	['H4', 'L2', 'L4', 'S', 'L1', 'L5', 'H2'],
	['L5', 'H3', 'L3', 'L1', 'W', 'L4', 'L2'],
	['L2', 'L4', 'H2', 'L5', 'L3', 'H1', 'L1'],
	['H1', 'L1', 'L5', 'H4', 'L2', 'L3', 'H3'],
].map((reel) => reel.map((name) => ({ name }) as RawSymbol));

export const BOARD_DIMENSIONS = { x: INITIAL_BOARD.length, y: INITIAL_BOARD[0].length - 2 };

export const BOARD_SIZES = {
	width: SYMBOL_SIZE * BOARD_DIMENSIONS.x,
	height: SYMBOL_SIZE * BOARD_DIMENSIONS.y,
};

// frame art is drawn around the 600x500 board with this much extra on each side
export const FRAME_SIZES = { width: 708, height: 608 };

// background art is a square that covers the canvas
export const BACKGROUND_SIZE = 2048;

export const INITIAL_SYMBOL_STATE: SymbolState = 'static';

const SPIN_OPTIONS_SHARED = {
	reelFallInDelay: 80,
	reelPaddingMultiplierNormal: 1.25,
	reelPaddingMultiplierAnticipated: 18,
	reelFallOutDelay: 145,
};

export const SPIN_OPTIONS_DEFAULT = {
	...SPIN_OPTIONS_SHARED,
	symbolFallInSpeed: 3.5,
	symbolFallInInterval: 30,
	symbolFallInBounceSpeed: 0.15,
	symbolFallInBounceSizeMulti: 0.5,
	symbolFallOutSpeed: 3.5,
	symbolFallOutInterval: 20,
};

export const SPIN_OPTIONS_FAST = {
	...SPIN_OPTIONS_SHARED,
	symbolFallInSpeed: 7,
	symbolFallInInterval: 0,
	symbolFallInBounceSpeed: 0.3,
	symbolFallInBounceSizeMulti: 0.25,
	symbolFallOutSpeed: 7,
	symbolFallOutInterval: 0,
};

// size of each symbol's art relative to one cell
export const SYMBOL_SIZE_RATIO: Record<RawSymbol['name'], number> = {
	H1: 1.04,
	H2: 1.04,
	H3: 1.04,
	H4: 1.02,
	L1: 0.92,
	L2: 0.92,
	L3: 0.92,
	L4: 0.92,
	L5: 0.92,
	W: 1.06,
	P: 1.14,
	S: 1.12,
};

export const EMBER_CAP = 256;

export const FEATURE_NAMES = {
	rebirth: 'REBIRTH SPINS',
	inferno: 'INFERNO SPINS',
	phoenix: 'PHOENIX RISING',
} as const;

// win banners: multiplier of the base bet needed for each tier
export const WIN_TIERS = [
	{ alias: 'max', text: 'MAX WIN', min: 50000, duration: 14000 },
	{ alias: 'rebirth', text: 'REBIRTH', min: 5000, duration: 12000 },
	{ alias: 'inferno', text: 'INFERNO', min: 500, duration: 9000 },
	{ alias: 'blaze', text: 'BLAZE', min: 100, duration: 7000 },
	{ alias: 'smoulder', text: 'SMOULDER', min: 20, duration: 5000 },
] as const;
