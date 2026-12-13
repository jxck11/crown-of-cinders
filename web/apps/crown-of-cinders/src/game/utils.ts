import { stateBet, stateBetDerived } from 'state-shared';
import { createPlayBookUtils } from 'utils-book';
import { createGetEmptyPaddedBoard } from 'utils-slots';

import { SYMBOL_SIZE, REEL_PADDING, BOARD_DIMENSIONS, WIN_TIERS } from './constants';
import { eventEmitter } from './eventEmitter';
import type { Bet, BookEventOfType } from './typesBookEvent';
import type { Position } from './types';
import { bookEventHandlerMap } from './bookEventHandlerMap';

export const { getEmptyBoard } = createGetEmptyPaddedBoard({ reelsDimensions: BOARD_DIMENSIONS });
export const { playBookEvent, playBookEvents } = createPlayBookUtils({ bookEventHandlerMap });
export const playBet = async (bet: Bet) => {
	stateBet.winBookEventAmount = 0;
	await playBookEvents(bet.state);
	eventEmitter.broadcast({ type: 'stopButtonEnable' });
};

// resume bet: these events rebuild the feature state when a round is resumed part way through
const BOOK_EVENT_TYPES_TO_RESERVE_FOR_SNAPSHOT = [
	'freeSpinTrigger',
	'freeSpinRetrigger',
	'updateFreeSpin',
	'setTotalWin',
	'featureStart',
	'igniteEmbers',
	'updateEmbers',
	'phoenixRise',
	'coolEmbers',
];

export const convertTorResumableBet = (betToResume: Bet) => {
	const resumingIndex = Number(betToResume.event);
	const bookEventsBeforeResume = betToResume.state.filter((_, index) => index < resumingIndex);
	const bookEventsAfterResume = betToResume.state.filter((_, index) => index >= resumingIndex);

	const bookEventToCreateSnapshot: BookEventOfType<'createBonusSnapshot'> = {
		index: 0,
		type: 'createBonusSnapshot',
		bookEvents: bookEventsBeforeResume.filter((bookEvent) =>
			BOOK_EVENT_TYPES_TO_RESERVE_FOR_SNAPSHOT.includes(bookEvent.type),
		),
	};

	return { ...betToResume, state: [bookEventToCreateSnapshot, ...bookEventsAfterResume] };
};

export const getSymbolX = (reelIndex: number) => SYMBOL_SIZE * (reelIndex + REEL_PADDING);
export const getSymbolY = (symbolIndexOfBoard: number) => (symbolIndexOfBoard + 0.5) * SYMBOL_SIZE;

// Win banners respect the price of the round. In the base game the tiers are multiples of the bet.
// Ember Spins (3x) scales them by its price. A bought feature is judged against what it cost:
// no banner under 2x the price, then 2x, 5x, 15x and 50x the price. MAX WIN is always 50,000x the bet.
const BOUGHT_TIER_RATIOS: Record<string, number> = { smoulder: 2, blaze: 5, inferno: 15, rebirth: 50 };
export const getWinTiers = () => {
	const cost = stateBetDerived.modeCostMultiplier() || 1;
	if (cost <= 1) return [...WIN_TIERS];
	const max = WIN_TIERS[0];
	return WIN_TIERS.map((tier) => {
		if (tier.alias === 'max') return tier;
		const min = cost >= 50 ? BOUGHT_TIER_RATIOS[tier.alias] * cost : tier.min * cost;
		return { ...tier, min };
	}).filter((tier) => tier.alias === 'max' || tier.min < max.min);
};

// book amounts are in hundredths of the base bet
export const getWinTier = (bookEventAmount: number) => {
	const multiplier = bookEventAmount / 100;
	return getWinTiers().find((tier) => multiplier >= tier.min) ?? null;
};
export type WinTier = NonNullable<ReturnType<typeof getWinTier>>;

export const getEmberTier = (value: number) => {
	if (value >= 50) return 'high' as const;
	if (value >= 10) return 'mid' as const;
	return 'low' as const;
};

// Symbols burn away in a ripple, left to right and top to bottom, not all at once.
// Returns the wait in milliseconds before the symbol at `position` goes.
export const getExplodeDelay = (position: Position, positions: Position[]) => {
	const rank = positions.filter(
		(other) => other.reel < position.reel || (other.reel === position.reel && other.row < position.row),
	).length;
	const step = Math.min(45, 420 / Math.max(1, positions.length));
	return (rank * step) / stateBetDerived.timeScale();
};
