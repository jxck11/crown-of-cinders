// WHERE EVERYTHING SITS, for each of the four layout types, in the units of that layout's main area
// (src/game/stateLayout.ts): desktop 1422 x 800, landscape 1600 x 900, tablet 1000 x 1000,
// portrait 800 x 1422. The main area is scaled to fit the window and centred; art may run past it.
//
// Which window gets which layout (web/packages/utils-layout): width/height between 0.8 and 1.3 is
// `tablet`; narrower is `portrait`; wider with a short side of 480 px or less is `landscape`
// (phones on their side AND the 800 x 450 / 400 x 225 popouts); wider and larger is `desktop`.
//
// THE BOARD: 6 x 5 cells of 100 units = 600 x 500 units before `scale`, NO frame. It is drawn on the
// hearth bed sprite (scene_bed, 760 x 660 units: the board plus 80 units of surround). The board
// centre is (x, y) as a share of the main area. `wide` = the bet bar runs along the bottom edge.
// Anything inside <BoardContainer> is in board units: cell (reel, row) has its centre at
// (reel * 100 + 50, row * 100 + 50), row 0 at the top. Book positions count the hidden padding row,
// so a book row r is board row r - 1.
export type LayoutType = 'desktop' | 'landscape' | 'tablet' | 'portrait';
export type Spot = { x: number; y: number; scale: number };
export type Area = { x: number; y: number; width: number; height: number };

export const CELL = 100;
export const BOARD_UNITS = { width: 600, height: 500 };
export const BED_UNITS = { width: 760, height: 660 }; // scene_bed.webp is 1520 x 1320 px

export const BOARD: Record<LayoutType, { scale: number; x: number; y: number; wide: boolean }> = {
	desktop: { scale: 1.0, x: 0.5, y: 0.41, wide: true },
	landscape: { scale: 1.1, x: 0.47, y: 0.425, wide: true },
	tablet: { scale: 0.98, x: 0.5, y: 0.48, wide: false },
	portrait: { scale: 1.16, x: 0.5, y: 0.42, wide: false },
};

type Layout = {
	logo: Spot & { wide: boolean }; // wide: the one-line lockup (logo_wide), else the stacked one (logo)
	counter: Spot; // free-spin counter (free spins only)
	tumbleWin: Spot; // running win of the tumbles of this spin
	toggle: Spot & { full: boolean }; // Ember Spins switch (base game only); full = the large panel
	// CHARACTER-FREE SIDE AREAS: nothing interactive or informative lives here; scene art, ambient
	// life and overflow of big effects may use them. Main-area units.
	free: Area[];
	// the strip the bet bar occupies (approximate, the bar worker owns the exact figure): keep clear
	bar: Area;
};

export const LAYOUTS: Record<LayoutType, Layout> = {
	// the board in the middle, the logo and the switch on the left, the readouts on the right
	desktop: {
		logo: { x: 196, y: 150, scale: 0.21, wide: false },
		toggle: { x: 196, y: 430, scale: 0.5, full: true },
		counter: { x: 1226, y: 200, scale: 0.6 },
		tumbleWin: { x: 1226, y: 400, scale: 0.6 },
		free: [
			{ x: 0, y: 0, width: 391, height: 640 },
			{ x: 1031, y: 0, width: 391, height: 640 },
		],
		bar: { x: 0, y: 660, width: 1422, height: 140 },
	},
	// phones on their side and the popouts: the spin buttons take the right edge
	landscape: {
		logo: { x: 204, y: 170, scale: 0.24, wide: false },
		toggle: { x: 204, y: 470, scale: 0.62, full: false },
		counter: { x: 1250, y: 200, scale: 0.6 },
		tumbleWin: { x: 1250, y: 380, scale: 0.6 },
		free: [
			{ x: 0, y: 0, width: 400, height: 700 },
			{ x: 1104, y: 0, width: 496, height: 120 },
		],
		bar: { x: 0, y: 730, width: 1600, height: 170 },
	},
	// nearly square: the logo above the board, the readouts either side of it
	tablet: {
		logo: { x: 500, y: 112, scale: 0.3, wide: true },
		toggle: { x: 104, y: 560, scale: 0.4, full: false },
		counter: { x: 104, y: 400, scale: 0.42 },
		tumbleWin: { x: 896, y: 400, scale: 0.42 },
		free: [
			{ x: 0, y: 0, width: 1000, height: 60 },
			{ x: 0, y: 730, width: 1000, height: 60 },
		],
		bar: { x: 0, y: 790, width: 1000, height: 210 },
	},
	// upright phones: logo above the board, switch (base) or counter (free spins) and the tumble win below it
	portrait: {
		logo: { x: 400, y: 150, scale: 0.42, wide: false },
		// the bar's own WIN label sits in the middle of this row (x 320..480), so these flank it
		toggle: { x: 158, y: 1004, scale: 0.6, full: false },
		counter: { x: 158, y: 1004, scale: 0.52 },
		tumbleWin: { x: 642, y: 1004, scale: 0.52 },
		free: [
			{ x: 0, y: 0, width: 800, height: 30 },
			{ x: 0, y: 300, width: 40, height: 600 },
			{ x: 760, y: 300, width: 40, height: 600 },
		],
		bar: { x: 0, y: 1070, width: 800, height: 352 },
	},
};

// the centre of a cell in board units; row 0 is the top row in view
export const cellCentre = (reel: number, row: number) => ({ x: reel * CELL + CELL / 2, y: row * CELL + CELL / 2 });

// HEAT LEVEL of an ember cell, 0 (cold slab) to 4: which scene_ember_<n> frame it shows
export const emberLevel = (value: number) => (value >= 50 ? 4 : value >= 10 ? 3 : value >= 5 ? 2 : value >= 2 ? 1 : 0);

// The backgrounds are cover-fitted with their hearth mouth on the board centre.
export const BACKGROUND = {
	wide: { key: 'bgBase', feature: 'bgFeature', width: 2048, height: 1152, focus: { x: 0.5, y: 0.47 } },
	tall: { key: 'bgBasePortrait', feature: 'bgFeaturePortrait', width: 1152, height: 2048, focus: { x: 0.5, y: 0.42 } },
} as const;
