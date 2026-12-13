// Where everything of the garden sits, for each of the four screen shapes, in the units of that
// shape's main area (see src/game/stateLayout.ts). The board itself is placed by the game.
export type LayoutType = 'desktop' | 'landscape' | 'tablet' | 'portrait';
export type Spot = { x: number; y: number; scale: number };
// a piece of scenery: frame, x, y, scale, rotation in degrees, and what lives in it
export type Piece = [key: string, x: number, y: number, scale: number, rotation?: number, life?: 'lantern' | 'pool' | 'rill' | 'mushrooms'];

type Layout = {
	king: Spot;
	logo: Spot;
	counter: Spot;
	tumble: Spot;
	toggle: Spot & { full: boolean };
	ground: Piece[]; // lies on the ash, under the board and the king
	canopy: Piece[]; // trees that lean in over the corners, above everything in the garden
};

const DESKTOP_GROUND: Piece[] = [
	['lava_rill.png', 1262, 700, 0.52, -8, 'rill'],
	['rock_b.png', 1386, 262, 0.6],
	['rock_c.png', 1108, 34, 0.6],
	['rock_b.png', 62, 640, 0.7],
	['rock_c.png', 318, 742, 0.55],
	['rock_a.png', 1400, 600, 0.5],
	['lava_pool.png', 1092, 618, 0.3, 0, 'pool'],
	['stone_a.png', 190, 566, 0.92],
	['stone_b.png', 96, 470, 0.8],
	['stone_c.png', 276, 474, 0.8],
	['stone_b.png', 50, 372, 0.7],
	['stone_c.png', 322, 610, 0.7],
	['lantern.png', 330, 322, 0.55, 0, 'lantern'],
	['mushrooms.png', 96, 596, 0.7, 0, 'mushrooms'],
	['mushrooms.png', 1042, 80, 0.6, 0, 'mushrooms'],
	['sprout.png', 356, 690, 0.8],
	['sprout.png', 1052, 548, 0.8],
	['sprout.png', 258, 250, 0.7],
	['pebbles.png', 380, 60, 0.8],
	['pebbles.png', 1046, 300, 0.8],
	['leaves.png', 230, 196, 0.8],
	['leaves.png', 1060, 440, 0.7],
	['leaves.png', 392, 640, 0.6],
	// beyond the main area, for screens wider than 16:9
	['rock_a.png', -150, 420, 0.7],
	['rock_b.png', 1580, 420, 0.8],
	['stone_a.png', -90, 660, 0.8],
	['lantern.png', 1560, 180, 0.5, 0, 'lantern'],
];
const DESKTOP_CANOPY: Piece[] = [
	['canopy_a.png', 40, 40, 0.95],
	['canopy_b.png', 250, -50, 0.8],
	['pine_a.png', -50, 290, 0.7],
	['canopy_b.png', 1440, 700, 0.8],
	['pine_a.png', 1300, 830, 0.55],
	['canopy_a.png', 1480, -80, 0.5],
	['pine_a.png', 430, 850, 0.45],
	['canopy_a.png', -230, 640, 0.8],
	['canopy_b.png', 1680, 330, 0.9],
];
const scaled = (pieces: Piece[], k: number, dx = 0): Piece[] =>
	pieces.map(([key, x, y, scale, rotation, life]) => [key, x * k + dx, y * k, scale * k, rotation, life]);

export const LAYOUTS: Record<LayoutType, Layout> = {
	desktop: {
		king: { x: 186, y: 566, scale: 0.44 },
		logo: { x: 1226, y: 178, scale: 0.47 },
		counter: { x: 1226, y: 372, scale: 0.6 },
		tumble: { x: 1226, y: 566, scale: 0.56 },
		toggle: { x: 1226, y: 394, scale: 1, full: true },
		ground: DESKTOP_GROUND,
		canopy: DESKTOP_CANOPY,
	},
	// wide phones: the spin buttons take the right edge, so the title moves above the king
	landscape: {
		king: { x: 196, y: 668, scale: 0.47 },
		logo: { x: 200, y: 190, scale: 0.46 },
		counter: { x: 1236, y: 196, scale: 0.6 },
		tumble: { x: 1236, y: 372, scale: 0.6 },
		toggle: { x: 1236, y: 660, scale: 1.05, full: false },
		ground: [
			...scaled(DESKTOP_GROUND, 1.125).filter(([key, x]) => !(key === 'lantern.png' && x < 600)),
			['lantern.png', 392, 420, 0.5, 0, 'lantern'],
		],
		canopy: [
			['canopy_b.png', -30, -40, 0.8],
			['pine_a.png', -60, 400, 0.7],
			['canopy_b.png', 1620, 800, 0.9],
			['pine_a.png', 1440, 940, 0.6],
			['canopy_a.png', 1300, -120, 0.6],
			['pine_a.png', 470, 960, 0.5],
			['canopy_a.png', -260, 720, 0.9],
			['canopy_b.png', 1890, 370, 1],
		],
	},
	// nearly square screens: the king and the title share the strip above the board
	tablet: {
		king: { x: 150, y: 226, scale: 0.34 },
		logo: { x: 560, y: 118, scale: 0.42 },
		counter: { x: 102, y: 400, scale: 0.44 },
		tumble: { x: 898, y: 400, scale: 0.44 },
		toggle: { x: 104, y: 560, scale: 0.8, full: false },
		ground: [
			['stone_a.png', 150, 230, 0.7],
			['stone_b.png', 60, 190, 0.6],
			['stone_c.png', 236, 180, 0.6],
			['rock_b.png', 930, 150, 0.6],
			['rock_c.png', 60, 700, 0.6],
			['lantern.png', 880, 660, 0.5, 0, 'lantern'],
			['lava_pool.png', 110, 820, 0.28, 0, 'pool'],
			['mushrooms.png', 900, 260, 0.6, 0, 'mushrooms'],
			['mushrooms.png', 250, 250, 0.5, 0, 'mushrooms'],
			['sprout.png', 840, 760, 0.8],
			['pebbles.png', 320, 60, 0.8],
			['leaves.png', 760, 90, 0.7],
			['leaves.png', 80, 560, 0.7],
			['rock_a.png', -160, 480, 0.7],
			['rock_b.png', 1170, 520, 0.8],
		],
		canopy: [
			['canopy_b.png', -20, -30, 0.7],
			['canopy_a.png', 1040, 0, 0.7],
			['pine_a.png', 1020, 960, 0.6],
			['pine_a.png', -30, 980, 0.5],
			['canopy_a.png', -280, 700, 0.8],
			['canopy_b.png', 1290, 380, 0.9],
		],
	},
	// upright phones: the king stands top left on his stones, the title is beside him, the panels go under the board
	portrait: {
		king: { x: 172, y: 296, scale: 0.4 },
		logo: { x: 548, y: 170, scale: 0.6 },
		counter: { x: 166, y: 968, scale: 0.5 },
		tumble: { x: 620, y: 968, scale: 0.5 },
		toggle: { x: 162, y: 985, scale: 1.2, full: false },
		ground: [
			['stone_a.png', 172, 300, 0.84],
			['stone_b.png', 70, 240, 0.7],
			['stone_c.png', 280, 250, 0.7],
			['rock_c.png', 742, 300, 0.5],
			['rock_b.png', 40, 1010, 0.6],
			['lantern.png', 330, 200, 0.42, 0, 'lantern'],
			['lava_pool.png', 720, 1100, 0.3, 0, 'pool'],
			['mushrooms.png', 60, 330, 0.6, 0, 'mushrooms'],
			['mushrooms.png', 250, 1078, 0.6, 0, 'mushrooms'],
			['sprout.png', 560, 1092, 0.8],
			['sprout.png', 720, 60, 0.8],
			['pebbles.png', 400, 40, 0.8],
			['leaves.png', 500, 930, 0.7],
			['leaves.png', 90, 900, 0.7],
			['rock_a.png', -140, 660, 0.6],
			['rock_b.png', 960, 620, 0.7],
			['stone_a.png', 400, 1500, 0.9],
			['rock_c.png', 600, -90, 0.7],
		],
		canopy: [
			['canopy_b.png', -30, -40, 0.75],
			['canopy_a.png', 850, 20, 0.5],
			['pine_a.png', 830, 1180, 0.6],
			['pine_a.png', -40, 1220, 0.55],
			['canopy_b.png', 840, 1420, 0.8],
			['canopy_a.png', -40, 1480, 0.7],
			['canopy_a.png', 400, -260, 0.8],
		],
	},
};
