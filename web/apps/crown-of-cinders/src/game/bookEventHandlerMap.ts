import _ from 'lodash';

import { recordBookEvent, checkIsMultipleRevealEvents, type BookEventHandlerMap } from 'utils-book';
import { stateBet, stateBetDerived } from 'state-shared';
import { waitForTimeout } from 'utils-shared/wait';

import { eventEmitter } from './eventEmitter';
import { playBookEvent, getWinTier } from './utils';
import { winLevelMap, type WinLevel } from './winLevelMap';
import { stateGame, stateGameDerived } from './stateGame.svelte';
import type { BookEvent, BookEventOfType, BookEventContext } from './typesBookEvent';
import type { Position } from './types';
import { CAST_LANDS } from './constants';

const wait = (time: number) => waitForTimeout(time / stateBetDerived.timeScale());

const uniquePositions = (positions: Position[]) =>
	_.uniqBy(positions, (position) => `${position.reel}_${position.row}`);

const animateSymbols = async ({ positions }: { positions: Position[] }) => {
	eventEmitter.broadcast({ type: 'boardShow' });
	await eventEmitter.broadcastAsync({
		type: 'boardWithAnimateSymbols',
		symbolPositions: uniquePositions(positions),
	});
};

const musicForGameType = () =>
	eventEmitter.broadcast({
		type: 'soundMusic',
		name: stateGame.gameType === 'freegame' ? 'bgm_feature' : 'bgm_main',
	});

let winBeforeSpin = 0;
let winsThisSpin = 0;

// How hard the fire is sent at a win ('stageCast'; in the first themes the Ash King throws it): by its size in bets, and harder deep in a run of
// tumbles. Book amounts are in hundredths of the base bet.
const castPower = (amount: number) => {
	const bets = amount / 100;
	if (bets >= 10 || winsThisSpin >= 5) return 3;
	if (bets >= 1 || winsThisSpin >= 3) return 2;
	return 1;
};

// Shows a win. Big wins (by multiplier of the base bet) get a banner, other wins a quick count up.
export const presentWin = async ({ amount, duration }: { amount: number; duration: number }) => {
	const tier = getWinTier(amount);
	eventEmitter.broadcast({ type: 'winShow' });
	if (tier) {
		eventEmitter.broadcast({ type: 'stagePose', name: 'win_big' });
		await eventEmitter.broadcastAsync({ type: 'uiHide' });
		eventEmitter.broadcast({ type: 'soundOnce', name: 'sfx_bigwin_start' });
		eventEmitter.broadcast({ type: 'soundMusic', name: 'bgm_bigwin' });
		eventEmitter.broadcast({ type: 'soundLoop', name: 'sfx_countup' });
	}
	await eventEmitter.broadcastAsync({
		type: 'winUpdate',
		amount,
		tier,
		duration: tier ? tier.duration : duration,
	});
	if (tier) {
		eventEmitter.broadcast({ type: 'soundStop', name: 'sfx_countup' });
		eventEmitter.broadcast({ type: 'soundOnce', name: 'sfx_win_end' });
		musicForGameType();
		eventEmitter.broadcastAsync({ type: 'uiShow' });
	}
	eventEmitter.broadcast({ type: 'winHide' });
};

export const bookEventHandlerMap: BookEventHandlerMap<BookEvent, BookEventContext> = {
	reveal: async (bookEvent: BookEventOfType<'reveal'>, { bookEvents }: BookEventContext) => {
		eventEmitter.broadcast({ type: 'tumbleWinAmountHide' });
		// the win label counts up during the spin: what was won before this spin, plus its tumbles
		winBeforeSpin = stateBet.winBookEventAmount;
		const isBonusGame = checkIsMultipleRevealEvents({ bookEvents });
		if (isBonusGame) {
			eventEmitter.broadcast({ type: 'stopButtonEnable' });
			recordBookEvent({ bookEvent });
		}

		stateGame.gameType = bookEvent.gameType;
		stateGame.winFocus = false;
		winsThisSpin = 0;
		stateGameDerived.resetSpecialsLanded();
		eventEmitter.broadcast({ type: 'stagePose', name: 'spin' });
		await stateGameDerived.enhancedBoard.spin({ revealEvent: bookEvent });
	},
	winInfo: async (bookEvent: BookEventOfType<'winInfo'>) => {
		eventEmitter.broadcast({ type: 'soundOnce', name: 'sfx_win', forcePlay: true });
		eventEmitter.broadcast({
			type: 'winPopShow',
			amount: bookEvent.totalWin,
			wins: bookEvent.wins.map((win) => ({ amount: win.win, positions: uniquePositions(win.positions), mult: win.meta?.ways ? win.meta.multWays / win.meta.ways : 1 })),
		});
		// the Ash King throws fire at the winning cells; it lands as they finish their dance, and the
		// embers light under it
		const positions = _.flatten(bookEvent.wins.map((win) => win.positions));
		winsThisSpin += 1;
		const power = castPower(bookEvent.totalWin);
		eventEmitter.broadcast({ type: 'stageCast', cells: uniquePositions(positions), power, win: true });
		stateGame.winFocus = true;
		await Promise.all([animateSymbols({ positions }), wait(CAST_LANDS[power])]);
	},
	updateTumbleWin: async (bookEvent: BookEventOfType<'updateTumbleWin'>) => {
		if (bookEvent.amount > 0) {
			stateBet.winBookEventAmount = winBeforeSpin + bookEvent.amount;
			eventEmitter.broadcast({ type: 'tumbleWinAmountShow' });
			eventEmitter.broadcast({ type: 'tumbleWinAmountUpdate', amount: bookEvent.amount });
		}
	},
	updateEmbers: async (bookEvent: BookEventOfType<'updateEmbers'>) => {
		eventEmitter.broadcast({ type: 'soundOnce', name: 'sfx_ember', forcePlay: true });
		stateGameDerived.setEmbers(bookEvent.embers);
		await wait(260);
	},
	igniteEmbers: async (bookEvent: BookEventOfType<'igniteEmbers'>) => {
		if (bookEvent.embers.length === 0) return;
		// Ember Spins: the Ash King lights the cells himself; the reels start while his fire is in the air
		eventEmitter.broadcast({ type: 'stageCast', cells: bookEvent.embers, power: 1 });
		wait(CAST_LANDS[1]).then(() => {
			eventEmitter.broadcast({ type: 'soundOnce', name: 'sfx_ember', forcePlay: true });
			stateGameDerived.setEmbers(bookEvent.embers);
		});
	},
	coolEmbers: async () => {
		stateGameDerived.clearEmbers();
	},
	phoenixRise: async (bookEvent: BookEventOfType<'phoenixRise'>) => {
		eventEmitter.broadcast({ type: 'soundOnce', name: 'sfx_phoenix', forcePlay: true });
		eventEmitter.broadcast({ type: 'stagePose', name: 'phoenix' });
		eventEmitter.broadcast({ type: 'phoenixFlash', positions: bookEvent.positions });
		await Promise.all([animateSymbols({ positions: bookEvent.positions }), wait(450)]);
		stateGameDerived.setEmberGrid(bookEvent.embers);
		await wait(450);
	},
	tumbleBoard: async (bookEvent: BookEventOfType<'tumbleBoard'>) => {
		stateGame.winFocus = false;
		eventEmitter.broadcast({ type: 'boardHide' });
		eventEmitter.broadcast({ type: 'tumbleBoardShow' });
		eventEmitter.broadcast({ type: 'tumbleBoardInit', addingBoard: bookEvent.newSymbols });
		eventEmitter.broadcast({ type: 'soundOnce', name: 'sfx_explode', forcePlay: true });
		await eventEmitter.broadcastAsync({
			type: 'tumbleBoardExplode',
			explodingPositions: bookEvent.explodingSymbols,
		});
		eventEmitter.broadcast({ type: 'tumbleBoardRemoveExploded' });
		await eventEmitter.broadcastAsync({ type: 'tumbleBoardSlideDown' });
		eventEmitter.broadcast({
			type: 'boardSettle',
			board: stateGameDerived
				.tumbleBoardCombined()
				.map((tumbleReel) => tumbleReel.map((tumbleSymbol) => tumbleSymbol.rawSymbol)),
		});
		eventEmitter.broadcast({ type: 'tumbleBoardReset' });
		eventEmitter.broadcast({ type: 'tumbleBoardHide' });
		eventEmitter.broadcast({ type: 'boardShow' });
	},
	setWin: async (bookEvent: BookEventOfType<'setWin'>) => {
		stateGame.winFocus = false;
		// inside free spins the banner is kept for the feature total
		const winLevelData = winLevelMap[bookEvent.winLevel as WinLevel];
		if (stateGame.gameType === 'freegame') {
			await wait(Math.min(winLevelData.presentDuration, 600));
			return;
		}
		await presentWin({ amount: bookEvent.amount, duration: winLevelData.presentDuration });
	},
	setTotalWin: async (bookEvent: BookEventOfType<'setTotalWin'>) => {
		stateBet.winBookEventAmount = bookEvent.amount;
	},
	wincap: async () => {
		// the max win is shown by the win banner at the end of the round
	},
	freeSpinTrigger: async (
		bookEvent: BookEventOfType<'freeSpinTrigger'>,
		{ bookEvents }: BookEventContext,
	) => {
		const featureStart = bookEvents.find(
			(event): event is BookEventOfType<'featureStart'> =>
				event.type === 'featureStart' && event.index > bookEvent.index,
		);

		eventEmitter.broadcast({ type: 'soundOnce', name: 'sfx_trigger' });
		eventEmitter.broadcast({ type: 'stagePose', name: 'trigger' });
		await animateSymbols({ positions: bookEvent.positions });
		await eventEmitter.broadcastAsync({ type: 'uiHide' });
		eventEmitter.broadcast({ type: 'soundOnce', name: 'sfx_transition' });
		await eventEmitter.broadcastAsync({ type: 'transition' });
		stateGame.gameType = 'freegame';
		stateGame.feature = featureStart?.feature ?? 'rebirth';
		stateGameDerived.clearEmbers();
		eventEmitter.broadcast({ type: 'tumbleWinAmountHide' });
		eventEmitter.broadcast({ type: 'soundMusic', name: 'bgm_feature' });
		eventEmitter.broadcast({ type: 'freeSpinIntroShow' });
		await eventEmitter.broadcastAsync({
			type: 'freeSpinIntroUpdate',
			totalFreeSpins: bookEvent.totalFs,
			feature: stateGame.feature,
		});
		eventEmitter.broadcast({ type: 'freeSpinIntroHide' });
		eventEmitter.broadcast({ type: 'freeSpinCounterShow' });
		eventEmitter.broadcast({
			type: 'freeSpinCounterUpdate',
			current: 0,
			total: bookEvent.totalFs,
		});
		await eventEmitter.broadcastAsync({ type: 'uiShow' });
		await eventEmitter.broadcastAsync({ type: 'drawerButtonShow' });
		eventEmitter.broadcast({ type: 'drawerFold' });
	},
	featureStart: async (bookEvent: BookEventOfType<'featureStart'>) => {
		stateGame.feature = bookEvent.feature;
		if (bookEvent.embers.length > 0) {
			// the cells that start lit: the Ash King lights them
			eventEmitter.broadcast({ type: 'stageCast', cells: bookEvent.embers, power: 2 });
			await wait(CAST_LANDS[2]);
			eventEmitter.broadcast({ type: 'soundOnce', name: 'sfx_ember', forcePlay: true });
			stateGameDerived.setEmbers(bookEvent.embers);
			await wait(500);
		}
	},
	freeSpinRetrigger: async (bookEvent: BookEventOfType<'freeSpinRetrigger'>) => {
		eventEmitter.broadcast({ type: 'soundOnce', name: 'sfx_retrigger' });
		await animateSymbols({ positions: bookEvent.positions });
		await eventEmitter.broadcastAsync({ type: 'freeSpinRetriggerShow', total: bookEvent.totalFs });
		eventEmitter.broadcast({ type: 'freeSpinCounterUpdate', total: bookEvent.totalFs });
	},
	updateFreeSpin: async (bookEvent: BookEventOfType<'updateFreeSpin'>) => {
		eventEmitter.broadcast({ type: 'freeSpinCounterShow' });
		eventEmitter.broadcast({
			type: 'freeSpinCounterUpdate',
			current: bookEvent.amount + 1,
			total: bookEvent.total,
		});
	},
	freeSpinEnd: async (bookEvent: BookEventOfType<'freeSpinEnd'>) => {
		eventEmitter.broadcast({ type: 'tumbleWinAmountHide' });
		const tier = getWinTier(bookEvent.amount);
		if (tier) {
			await presentWin({ amount: bookEvent.amount, duration: tier.duration });
		}
		await eventEmitter.broadcastAsync({ type: 'uiHide' });
		eventEmitter.broadcast({ type: 'freeSpinOutroShow' });
		eventEmitter.broadcast({ type: 'soundOnce', name: 'sfx_win_end' });
		await eventEmitter.broadcastAsync({
			type: 'freeSpinOutroCountUp',
			amount: bookEvent.amount,
			skipCountUp: !!tier,
		});
		eventEmitter.broadcast({ type: 'freeSpinOutroHide' });
		eventEmitter.broadcast({ type: 'freeSpinCounterHide' });
		eventEmitter.broadcast({ type: 'soundOnce', name: 'sfx_transition' });
		await eventEmitter.broadcastAsync({ type: 'transition' });
		stateGame.gameType = 'basegame';
		stateGame.feature = null;
		stateGameDerived.clearEmbers();
		eventEmitter.broadcast({ type: 'soundMusic', name: 'bgm_main' });
		await eventEmitter.broadcastAsync({ type: 'uiShow' });
		await eventEmitter.broadcastAsync({ type: 'drawerUnfold' });
		eventEmitter.broadcast({ type: 'drawerButtonHide' });
	},
	finalWin: async (bookEvent: BookEventOfType<'finalWin'>) => {
		eventEmitter.broadcast({ type: 'tumbleWinAmountHide' });
		// the round is over: the Ash King turns back from the board
		eventEmitter.broadcast({ type: 'stagePose', name: 'round_end' });
	},
	// front end only: rebuilds the feature state when a round is resumed
	createBonusSnapshot: async (bookEvent: BookEventOfType<'createBonusSnapshot'>) => {
		const { bookEvents } = bookEvent;

		function findLastBookEvent<T>(type: T) {
			return _.findLast(bookEvents, (event) => event.type === type) as
				| BookEventOfType<T>
				| undefined;
		}

		const lastFreeSpinTriggerEvent = findLastBookEvent('freeSpinTrigger' as const);
		const lastFreeSpinRetriggerEvent = findLastBookEvent('freeSpinRetrigger' as const);
		const lastUpdateFreeSpinEvent = findLastBookEvent('updateFreeSpin' as const);
		const lastSetTotalWinEvent = findLastBookEvent('setTotalWin' as const);
		const featureStartEvent = findLastBookEvent('featureStart' as const);

		if (lastFreeSpinTriggerEvent) {
			stateGame.gameType = 'freegame';
			stateGame.feature = featureStartEvent?.feature ?? 'rebirth';
			eventEmitter.broadcast({ type: 'soundMusic', name: 'bgm_feature' });
			eventEmitter.broadcast({ type: 'freeSpinCounterShow' });
			eventEmitter.broadcast({
				type: 'freeSpinCounterUpdate',
				current: 0,
				total: (lastFreeSpinRetriggerEvent ?? lastFreeSpinTriggerEvent).totalFs,
			});
			eventEmitter.broadcast({ type: 'drawerButtonShow' });
			eventEmitter.broadcast({ type: 'drawerFold' });
		}

		// replay the ember changes without animation
		stateGameDerived.clearEmbers();
		bookEvents.forEach((event) => {
			if (event.type === 'coolEmbers') stateGameDerived.clearEmbers();
			if (event.type === 'phoenixRise') stateGameDerived.setEmberGrid(event.embers);
			if (
				event.type === 'featureStart' ||
				event.type === 'igniteEmbers' ||
				event.type === 'updateEmbers'
			) {
				stateGameDerived.setEmbers(event.embers);
			}
		});

		if (lastUpdateFreeSpinEvent) playBookEvent(lastUpdateFreeSpinEvent, { bookEvents });
		if (lastSetTotalWinEvent) playBookEvent(lastSetTotalWinEvent, { bookEvents });
	},
};
