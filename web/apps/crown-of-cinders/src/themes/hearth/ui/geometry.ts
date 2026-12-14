// WHERE EVERY CONTROL OF THE BET BAR SITS, per layout type, in the units of that layout's main area
// (desktop 1422 x 800, landscape 1600 x 900, tablet 1000 x 1000, portrait 800 x 1422; see ../layout.ts).
// The bar is bottom-aligned to the window (the main area is centred), the dock runs the full window width.
// Control order is the same everywhere: Menu, Sound | Balance | Buy, Ember | Win | - Bet + | Auto, SPIN, Turbo.
// Sizes: `size` = frame of a round plate / stepper (its hit area), w/h = a plaque. On phones every hit
// area is at least 44 pt: portrait 104 units (41.5 px at 320 wide is the frame; with the 8% art margin the
// row pitch is 44+), landscape 104 units at 844 x 390.
import type { LayoutType } from '../layout';

type Plate = { x: number; y: number; size: number };
type Plaque = { x: number; y: number; w: number; h: number };
export type BarGeometry = {
	dock: { height: number; tile: number }; // height of the dock strip in units, scale of the 512 x 176 tile
	menu: Plate;
	sound: Plate;
	divider?: { x: number; y: number; h: number };
	balance: Plaque;
	buy: Plaque & { round?: boolean }; // round: a plate with a caption (phones upright)
	ember: Plaque & { round?: boolean };
	win: Plaque & { main?: boolean }; // main: placed in centred main-area coordinates, above the dock
	minus: Plate;
	bet: Plaque;
	plus: Plate;
	auto: Plate;
	spin: { x: number; y: number; size: number }; // size = diameter of the seat ring
	turbo: Plate;
	captions: number; // size of the captions under icon-only buttons, 0 = none
	menuRow: { w: number; h: number }; // one row of the open menu
	hint: boolean; // Space hint (desktop keyboards)
};

const desktop: BarGeometry = {
	dock: { height: 97, tile: 0.55 },
	menu: { x: 38, y: 742, size: 64 },
	sound: { x: 102, y: 742, size: 64 },
	divider: { x: 140, y: 752, h: 78 },
	balance: { x: 238, y: 752, w: 182, h: 68 },
	buy: { x: 428, y: 752, w: 190, h: 64 },
	ember: { x: 601, y: 752, w: 152, h: 62 },
	win: { x: 774, y: 752, w: 182, h: 68 },
	minus: { x: 896, y: 752, size: 58 },
	bet: { x: 993, y: 752, w: 142, h: 68 },
	plus: { x: 1090, y: 752, size: 58 },
	auto: { x: 1158, y: 742, size: 64 },
	spin: { x: 1270, y: 722, size: 164 },
	turbo: { x: 1382, y: 742, size: 64 },
	captions: 15,
	menuRow: { w: 250, h: 58 },
	hint: true,
};

const landscape: BarGeometry = {
	dock: { height: 150, tile: 0.86 },
	menu: { x: 62, y: 828, size: 112 },
	sound: { x: 172, y: 828, size: 112 },
	balance: { x: 372, y: 828, w: 240, h: 104 },
	buy: { x: 168, y: 672, w: 300, h: 100 },
	ember: { x: 168, y: 568, w: 240, h: 98 },
	win: { x: 626, y: 828, w: 240, h: 104 },
	minus: { x: 812, y: 828, size: 108 },
	bet: { x: 962, y: 828, w: 196, h: 104 },
	plus: { x: 1112, y: 828, size: 108 },
	auto: { x: 1226, y: 828, size: 112 },
	spin: { x: 1384, y: 664, size: 276 },
	turbo: { x: 1542, y: 828, size: 112 },
	captions: 0,
	menuRow: { w: 420, h: 104 },
	hint: false,
};

const tablet: BarGeometry = {
	dock: { height: 204, tile: 1 },
	menu: { x: 50, y: 950, size: 88 },
	sound: { x: 134, y: 950, size: 88 },
	balance: { x: 128, y: 850, w: 236, h: 84 },
	buy: { x: 294, y: 950, w: 216, h: 74 },
	ember: { x: 492, y: 950, w: 168, h: 70 },
	win: { x: 372, y: 850, w: 236, h: 84 },
	minus: { x: 530, y: 850, size: 76 },
	bet: { x: 632, y: 850, w: 140, h: 84 },
	plus: { x: 734, y: 850, size: 76 },
	auto: { x: 630, y: 950, size: 88 },
	spin: { x: 880, y: 896, size: 206 },
	turbo: { x: 724, y: 950, size: 88 },
	captions: 0,
	menuRow: { w: 330, h: 80 },
	hint: false,
};

const portrait: BarGeometry = {
	dock: { height: 338, tile: 1 },
	buy: { x: 78, y: 1190, w: 116, h: 116, round: true },
	auto: { x: 226, y: 1190, size: 116 },
	spin: { x: 400, y: 1190, size: 240 },
	turbo: { x: 574, y: 1190, size: 116 },
	ember: { x: 722, y: 1190, w: 116, h: 116, round: true },
	menu: { x: 58, y: 1364, size: 108 },
	balance: { x: 226, y: 1364, w: 222, h: 96 },
	minus: { x: 390, y: 1364, size: 104 },
	bet: { x: 515, y: 1364, w: 150, h: 96 },
	plus: { x: 640, y: 1364, size: 104 },
	sound: { x: 744, y: 1364, size: 108 },
	win: { x: 400, y: 1006, w: 224, h: 88, main: true },
	captions: 23,
	menuRow: { w: 430, h: 112 },
	hint: false,
};

export const GEOMETRY: Record<LayoutType, BarGeometry> = { desktop, landscape, tablet, portrait };
