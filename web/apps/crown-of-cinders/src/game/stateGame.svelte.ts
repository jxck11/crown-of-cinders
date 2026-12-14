import _ from 'lodash';
import { THEME } from '$theme';
import type { Tween } from 'svelte/motion';

import { stateBet } from 'state-shared';
import { createEnhanceBoard, createReelForCascading } from 'utils-slots';
import { createGetWinLevelDataByWinLevelAlias } from 'utils-shared/winLevel';

import type { GameType, RawSymbol, SymbolState, FeatureName, EmberCell } from './types';
import { stateLayoutDerived } from './stateLayout';
import { winLevelMap } from './winLevelMap';
import { eventEmitter } from './eventEmitter';
import {
	SYMBOL_SIZE,
	BOARD_SIZES,
	INITIAL_BOARD,
	BOARD_DIMENSIONS,
	SPIN_OPTIONS_DEFAULT,
	SPIN_OPTIONS_FAST,
	INITIAL_SYMBOL_STATE,
} from './constants';

// special symbols landed in this spin, by name (reset by the reveal event)
const specialsLanded: Record<string, number> = {};
const resetSpecialsLanded = () => Object.keys(specialsLanded).forEach((name) => delete specialsLanded[name]);

const onSymbolLand = ({ rawSymbol }: { rawSymbol: RawSymbol }) => {
	if (rawSymbol.name === 'S' || rawSymbol.name === 'P' || rawSymbol.name === 'W') {
		specialsLanded[rawSymbol.name] = (specialsLanded[rawSymbol.name] ?? 0) + 1;
		eventEmitter.broadcast({ type: 'specialLand', name: rawSymbol.name, count: specialsLanded[rawSymbol.name] });
	}
	if (rawSymbol.name === 'S') {
		eventEmitter.broadcast({ type: 'soundOnce', name: 'sfx_scatter_land', forcePlay: true });
		eventEmitter.broadcast({ type: 'stageScatter' });
	}
	if (rawSymbol.name === 'P') {
		eventEmitter.broadcast({ type: 'soundOnce', name: 'sfx_wild_land', forcePlay: true });
	}
};

const board = _.range(BOARD_DIMENSIONS.x).map((reelIndex) => {
	const reel = createReelForCascading({
		reelIndex,
		symbolHeight: SYMBOL_SIZE,
		initialSymbols: INITIAL_BOARD[reelIndex],
		initialSymbolState: INITIAL_SYMBOL_STATE,
		onReelStopping: () => {
			eventEmitter.broadcast({ type: 'reelStop', reel: reelIndex });
			eventEmitter.broadcast({
				type: 'soundOnce',
				name: 'sfx_reel_stop',
				forcePlay: !stateBet.isTurbo,
			});
		},
		onSymbolLand,
	});

	reel.reelState.spinOptions = () =>
		reel.reelState.spinType === 'fast' ? SPIN_OPTIONS_FAST : SPIN_OPTIONS_DEFAULT;

	return reel;
});

export type Reel = (typeof board)[number];
export type ReelSymbol = Reel['reelState']['symbols'][number];

export type TumbleSymbol = {
	symbolY: Tween<number>;
	rawSymbol: RawSymbol;
	symbolState: SymbolState;
	oncomplete: () => void;
};

const emptyEmbers = () =>
	_.range(BOARD_DIMENSIONS.x).map(() => _.range(BOARD_DIMENSIONS.y).map(() => 0));

export const stateGame = $state({
	board,
	gameType: 'basegame' as GameType,
	feature: null as FeatureName | null,
	tumbleBoardAdding: [] as TumbleSymbol[][],
	tumbleBoardBase: [] as TumbleSymbol[][],
	// ember multiplier of every cell, [reel][row] with rows top to bottom, 0 is unlit
	embers: emptyEmbers(),
	// the board jolts when a large group burns away; offset in board units
	shake: { x: 0, y: 0 },
	// while a win is read out, every symbol that is not part of it goes dark
	winFocus: false,
	// debug panel only: reels to show the anticipation effect on, without a spin
	anticipationPreview: null as number[] | null,
});

// Board position and scale for each layout. The board is 600x500 before scaling.
// Wide layouts keep the board clear of the bottom bar, stacked layouts have room for the title.
const BOARD_LAYOUT_MAP = {
	desktop: { scale: 0.97, x: 0.5, y: 0.405, wide: true },
	landscape: { scale: 1.08, x: 0.47, y: 0.42, wide: true },
	tablet: { scale: 0.98, x: 0.5, y: 0.475, wide: false },
	portrait: { scale: 1.16, x: 0.5, y: 0.42, wide: false },
} as const;

const boardLayout = () => {
	const layout = (THEME.boardLayout ?? BOARD_LAYOUT_MAP)[stateLayoutDerived.layoutType()];
	return {
		x: stateLayoutDerived.mainLayout().width * layout.x,
		y: stateLayoutDerived.mainLayout().height * layout.y,
		scale: layout.scale,
		wide: layout.wide,
		anchor: { x: 0.5, y: 0.5 },
		pivot: { x: BOARD_SIZES.width / 2, y: BOARD_SIZES.height / 2 },
		...BOARD_SIZES,
	};
};

// Where the free spins counter and the tumble win panel sit, in board coordinates.
const panelLayout = () => {
	const type = stateLayoutDerived.layoutType();
	if (type === 'desktop') {
		return {
			// the Ash King owns the left side; the counter sits above the Ember Spins panel and the tumble
			// win below it
			counter: { x: BOARD_SIZES.width + 175, y: BOARD_SIZES.height / 2 - 195, scale: 0.9 },
			tumbleWin: { x: BOARD_SIZES.width + 175, y: BOARD_SIZES.height / 2 + 190, scale: 1 },
		};
	}
	if (type === 'landscape') {
		// the Ash King stands on the left, so both panels go between the board and the spin buttons
		return {
			counter: { x: BOARD_SIZES.width + 156, y: 76, scale: 0.95 },
			tumbleWin: { x: BOARD_SIZES.width + 156, y: 224, scale: 0.95 },
		};
	}
	if (type === 'portrait') {
		// the Ash King stands above the board, so the panels sit in the two top corners beside him
		return {
			counter: { x: 62, y: -128, scale: 0.6 },
			tumbleWin: { x: 538, y: -128, scale: 0.6 },
		};
	}
	// tablet: the Ash King stands above the middle of the board, so the panels go either side of him
	return {
		counter: { x: 80, y: -105, scale: 0.7 },
		tumbleWin: { x: 520, y: -105, scale: 0.7 },
	};
};

const boardRaw = () =>
	board.map((reel) => reel.reelState.symbols.map((reelSymbol) => reelSymbol.rawSymbol));

const tumbleBoardCombined = () =>
	stateGame.tumbleBoardBase.map((tumbleReelBase, reelIndex) => {
		const tumbleReelAdding = stateGame.tumbleBoardAdding[reelIndex] ?? [];
		return [...tumbleReelAdding, ...tumbleReelBase];
	});

// embers: book rows are 1 to 5 because the board has a padding row on top
const setEmbers = (cells: EmberCell[]) => {
	cells.forEach((cell) => {
		if (stateGame.embers[cell.reel]?.[cell.row - 1] !== undefined) {
			stateGame.embers[cell.reel][cell.row - 1] = cell.value;
		}
	});
};
const setEmberGrid = (grid: number[][]) => {
	grid.forEach((reel, reelIndex) =>
		reel.forEach((value, rowIndex) => {
			if (stateGame.embers[reelIndex]?.[rowIndex] !== undefined) {
				stateGame.embers[reelIndex][rowIndex] = value;
			}
		}),
	);
};
const clearEmbers = () => setEmberGrid(emptyEmbers());

const { enhanceBoard } = createEnhanceBoard();
const enhancedBoard = enhanceBoard({ board: stateGame.board });

export const { getWinLevelDataByWinLevelAlias } = createGetWinLevelDataByWinLevelAlias({
	winLevelMap,
});

export const stateGameDerived = {
	onSymbolLand,
	resetSpecialsLanded,
	boardLayout,
	panelLayout,
	boardRaw,
	tumbleBoardCombined,
	enhancedBoard,
	setEmbers,
	setEmberGrid,
	clearEmbers,
	getWinLevelDataByWinLevelAlias,
};
