// Triggers for every key moment of the game, one at a time, without waiting for luck. Used by the
// debug panel (src/components/DebugPanel.svelte) and by scripts/shoot.mjs through
// globalThis.__DEBUG__. Only loaded in play-money builds (VITE_DEMO): never part of a release.
//   __DEBUG__.list()                       names of all moments
//   await __DEBUG__.run('win')             run one; resolves when the presentation has finished
//   await __DEBUG__.run('tier:blaze')      moments with a choice take it after a colon
//   __DEBUG__.cells = [[0, 0], [1, 2]]     [reel, row] pairs (row 0 = top) that cell moments act on
//   __DEBUG__.round('trigger')             play a real round of that kind (see demo.ts), or a number
//   __DEBUG__.buy('BONUS')                 buy a feature: BONUS | INFERNO | PHOENIX (EMBER = side bet)
import { stateBet } from 'state-shared';
import { waitForTimeout } from 'utils-shared/wait';

import { eventEmitter } from './eventEmitter';
import { stateGame, stateGameDerived } from './stateGame.svelte';
import { stateXstateDerived } from './stateXstate';
import { stateLayout } from './stateLayout';
import { playBookEvent } from './utils';
import { presentWin } from './bookEventHandlerMap';
import { WIN_TIERS, BOARD_DIMENSIONS } from './constants';
import type { BookEvent } from './typesBookEvent';
import type { RawSymbol } from './types';
import type { DemoRoundKind } from './demo';

const NAMES = ['H1', 'H2', 'H3', 'H4', 'L1', 'L2', 'L3', 'L4', 'L5'] as const;
const context = { bookEvents: [] as BookEvent[] };
const play = (bookEvent: Record<string, unknown>) => playBookEvent({ index: 0, ...bookEvent } as BookEvent, context);

const debug = {
	// [reel, row] with row 0 at the top of the board
	cells: [[0, 1], [1, 1], [2, 2], [3, 2]] as [number, number][],
	emberValue: 2,
	// book positions count the hidden top row
	positions: () => debug.cells.map(([reel, row]) => ({ reel, row: row + 1 })),

	moments: {
		// symbols
		land: async () => {
			debug.positions().forEach(({ reel, row }) => (stateGame.board[reel].reelState.symbols[row].symbolState = 'land'));
		},
		win: async () => {
			eventEmitter.broadcast({ type: 'winPopShow', amount: 250, wins: [{ amount: 250, positions: debug.positions() }] });
			eventEmitter.broadcast({ type: 'stageCast', cells: debug.positions(), power: 2, win: true });
			stateGame.winFocus = true;
			eventEmitter.broadcast({ type: 'boardShow' });
			await eventEmitter.broadcastAsync({ type: 'boardWithAnimateSymbols', symbolPositions: debug.positions() });
			await waitForTimeout(500);
			stateGame.winFocus = false;
			debug.positions().forEach(({ reel, row }) => (stateGame.board[reel].reelState.symbols[row].symbolState = 'static'));
		},
		// the chosen cells burn away and new symbols fall in (a whole tumble)
		explosion: async () => {
			const newSymbols = Array.from({ length: BOARD_DIMENSIONS.x }, (_, reel) =>
				debug.cells.filter((cell) => cell[0] === reel).map(() => ({ name: NAMES[Math.floor(Math.random() * NAMES.length)] }) as RawSymbol),
			);
			await play({ type: 'tumbleBoard', explodingSymbols: debug.positions(), newSymbols });
		},
		// embers
		ember: async (value?: string) => {
			const next = Number(value) || debug.emberValue;
			eventEmitter.broadcast({ type: 'stageCast', cells: debug.positions(), power: 1 });
			await play({ type: 'updateEmbers', embers: debug.positions().map((position) => ({ ...position, value: next })) });
		},
		// every lit cell one step up the ladder x2, x3, x5, x10, x20, x50, x128, x256
		emberUp: async () => {
			const ladder = [2, 3, 5, 10, 20, 50, 128, 256];
			const embers = debug.positions().map((position) => {
				const now = stateGame.embers[position.reel][position.row - 1];
				return { ...position, value: ladder.find((value) => value > now) ?? 256 };
			});
			await play({ type: 'updateEmbers', embers });
		},
		emberClear: async () => stateGameDerived.clearEmbers(),
		phoenix: async () => {
			const embers = stateGame.embers.map((reel) => reel.map((value) => (value > 0 ? Math.min(256, value * 2) : 2)));
			await play({ type: 'phoenixRise', positions: debug.positions().slice(0, 1), embers });
		},
		// reels 4 to 6 show the anticipation effect for 3 s
		anticipation: async () => {
			stateGame.anticipationPreview = [3, 4, 5];
			await waitForTimeout(3000);
			stateGame.anticipationPreview = null;
		},
		// wins: 'tier:smoulder' | blaze | inferno | rebirth | max, or a plain small win
		smallWin: async () => presentWin({ amount: 350, duration: 1200 }),
		tier: async (alias = 'smoulder') => {
			const tier = WIN_TIERS.find((item) => item.alias === alias) ?? WIN_TIERS[WIN_TIERS.length - 1];
			await presentWin({ amount: Math.round(tier.min * 100 * (tier.alias === 'max' ? 1 : 1.4)), duration: tier.duration });
		},
		maxWin: async () => debug.moments.tier('max'),
		// free spins
		trigger: async () => play({ type: 'freeSpinTrigger', totalFs: 10, positions: debug.positions().slice(0, 3) }),
		intro: async (feature = 'rebirth') => {
			eventEmitter.broadcast({ type: 'freeSpinIntroShow' });
			await eventEmitter.broadcastAsync({ type: 'freeSpinIntroUpdate', totalFreeSpins: 10, feature: feature as 'rebirth' });
			eventEmitter.broadcast({ type: 'freeSpinIntroHide' });
		},
		retrigger: async () => play({ type: 'freeSpinRetrigger', totalFs: 15, positions: debug.positions().slice(0, 2) }),
		outro: async (amount?: string) => play({ type: 'freeSpinEnd', amount: Number(amount) || 123400, winLevel: 8 }),
		transition: async () => {
			await eventEmitter.broadcastAsync({ type: 'transition' });
		},
		// the world, without the pages
		world: async (type?: string) => {
			stateGame.gameType = (type as 'basegame') ?? (stateGame.gameType === 'freegame' ? 'basegame' : 'freegame');
			eventEmitter.broadcast({ type: 'soundMusic', name: stateGame.gameType === 'freegame' ? 'bgm_feature' : 'bgm_main' });
			eventEmitter.broadcast({ type: stateGame.gameType === 'freegame' ? 'freeSpinCounterShow' : 'freeSpinCounterHide' });
		},
		tumbleWin: async () => {
			eventEmitter.broadcast({ type: 'tumbleWinAmountShow' });
			eventEmitter.broadcast({ type: 'tumbleWinAmountUpdate', amount: 120 });
			await waitForTimeout(700);
			eventEmitter.broadcast({ type: 'tumbleWinAmountUpdate', amount: 560 });
			await waitForTimeout(1500);
			eventEmitter.broadcast({ type: 'tumbleWinAmountHide' });
		},
		scatterLand: async () => {
			eventEmitter.broadcast({ type: 'specialLand', name: 'S', count: 1 });
			eventEmitter.broadcast({ type: 'stageScatter' });
		},
		uiHide: async () => {
			await eventEmitter.broadcastAsync({ type: 'uiHide' });
		},
		uiShow: async () => {
			await eventEmitter.broadcastAsync({ type: 'uiShow' });
		},
		turbo: async () => {
			stateBet.isTurbo = !stateBet.isTurbo;
		},
	} as Record<string, (option?: string) => Promise<unknown>>,

	list: () => Object.keys(debug.moments),
	busy: false,
	run: async (name: string) => {
		const [moment, option] = name.split(':');
		if (!debug.moments[moment]) throw new Error(`No debug moment "${moment}". Known: ${debug.list().join(', ')}`);
		debug.busy = true;
		try {
			await debug.moments[moment](option);
		} finally {
			debug.busy = false;
		}
	},
	// a real round from the sampled math output, by kind or by number
	round: (kind: DemoRoundKind | number) => {
		(globalThis as { __DEMO_NEXT__?: unknown }).__DEMO_NEXT__ = kind;
		eventEmitter.broadcast({ type: 'bet' });
	},
	buy: (mode: 'BONUS' | 'INFERNO' | 'PHOENIX' | 'EMBER', kind?: DemoRoundKind | number) => {
		if (kind !== undefined) (globalThis as { __DEMO_NEXT__?: unknown }).__DEMO_NEXT__ = kind;
		stateBet.activeBetModeKey = mode;
		eventEmitter.broadcast({ type: 'bet' });
	},
	// true while the loading page is up (it leaves on a press once everything is loaded)
	loading: () => stateLayout.showLoadingScreen,
	// true when no round is being played (and no debug moment is running)
	idle: () => stateXstateDerived.isIdle() && !debug.busy,
	state: () => ({ gameType: stateGame.gameType, feature: stateGame.feature, win: stateBet.winBookEventAmount, turbo: stateBet.isTurbo, mode: stateBet.activeBetModeKey }),
};

export type Debug = typeof debug;
export const installDebug = () => {
	(globalThis as { __DEBUG__?: Debug }).__DEBUG__ = debug;
	return debug;
};
