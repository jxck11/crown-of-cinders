import type { BetType } from 'rgs-requests';

import type { SymbolName, RawSymbol, GameType, Position, EmberCell, FeatureName } from './types';

type BookEventReveal = {
	index: number;
	type: 'reveal';
	board: RawSymbol[][];
	paddingPositions: number[];
	anticipation: number[];
	gameType: GameType;
};

type BookEventWinInfo = {
	index: number;
	type: 'winInfo';
	totalWin: number;
	wins: {
		symbol: SymbolName;
		kind: number;
		win: number;
		positions: Position[];
		meta: { ways: number; multWays: number; winWithoutMult: number };
	}[];
};

type BookEventUpdateTumbleWin = { index: number; type: 'updateTumbleWin'; amount: number };
type BookEventSetTotalWin = { index: number; type: 'setTotalWin'; amount: number };
type BookEventSetWin = { index: number; type: 'setWin'; amount: number; winLevel: number };
type BookEventFinalWin = { index: number; type: 'finalWin'; amount: number };
type BookEventWincap = { index: number; type: 'wincap'; amount: number };

type BookEventFreeSpinTrigger = {
	index: number;
	type: 'freeSpinTrigger';
	totalFs: number;
	positions: Position[];
};

type BookEventFreeSpinRetrigger = {
	index: number;
	type: 'freeSpinRetrigger';
	totalFs: number;
	positions: Position[];
};

type BookEventUpdateFreeSpin = { index: number; type: 'updateFreeSpin'; amount: number; total: number };
type BookEventFreeSpinEnd = { index: number; type: 'freeSpinEnd'; amount: number; winLevel: number };

type BookEventTumbleBoard = {
	index: number;
	type: 'tumbleBoard';
	explodingSymbols: Position[];
	newSymbols: RawSymbol[][];
};

// Crown of Cinders events
type BookEventFeatureStart = {
	index: number;
	type: 'featureStart';
	feature: FeatureName;
	embers: EmberCell[];
};
type BookEventIgniteEmbers = { index: number; type: 'igniteEmbers'; embers: EmberCell[] };
type BookEventUpdateEmbers = { index: number; type: 'updateEmbers'; embers: EmberCell[] };
type BookEventPhoenixRise = {
	index: number;
	type: 'phoenixRise';
	positions: Position[];
	embers: number[][]; // [reel][row], rows top to bottom
};
type BookEventCoolEmbers = { index: number; type: 'coolEmbers' };

// front end only
type BookEventCreateBonusSnapshot = {
	index: number;
	type: 'createBonusSnapshot';
	bookEvents: BookEvent[];
};

export type BookEvent =
	| BookEventReveal
	| BookEventWinInfo
	| BookEventUpdateTumbleWin
	| BookEventSetTotalWin
	| BookEventSetWin
	| BookEventFinalWin
	| BookEventWincap
	| BookEventFreeSpinTrigger
	| BookEventFreeSpinRetrigger
	| BookEventUpdateFreeSpin
	| BookEventFreeSpinEnd
	| BookEventTumbleBoard
	| BookEventFeatureStart
	| BookEventIgniteEmbers
	| BookEventUpdateEmbers
	| BookEventPhoenixRise
	| BookEventCoolEmbers
	| BookEventCreateBonusSnapshot;

export type Bet = BetType<BookEvent>;
export type BookEventOfType<T> = Extract<BookEvent, { type: T }>;
export type BookEventContext = { bookEvents: BookEvent[] };
