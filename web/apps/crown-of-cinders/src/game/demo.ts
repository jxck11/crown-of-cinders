// Preview mode: stands in for the Stake Engine game server so the game can be played from a plain
// web page. Only installed when the build is made with VITE_DEMO=1. Rounds are real rounds sampled
// from the math output (static/demo/*.json); the balance is play money kept in memory.

// lets the renderer run on hosts whose security policy forbids eval
import 'pixi.js/unsafe-eval';
import { Assets } from 'pixi.js';

// decode images on the page itself, so the packed single-file preview can hand them over from memory
Assets.setPreferences({ preferWorkers: false });

const API = 1_000_000;
const COST: Record<string, number> = { BASE: 1, EMBER: 3, BONUS: 100, INFERNO: 300, PHOENIX: 1000 };
const BET_LEVELS = [0.1, 0.2, 0.4, 0.6, 0.8, 1, 1.2, 1.6, 2, 3, 4, 5, 6, 8, 10, 15, 20, 25, 50, 75, 100];

type DemoBook = { p: number; e: unknown[] };

let balance = 10_000 * API;
let pendingPayout = 0;
const pools: Record<string, Promise<DemoBook[]>> = {};
const cursor: Record<string, number> = {};

const loadPool = (mode: string) => {
	pools[mode] ??= fetch(`demo/${mode}.json`).then((response) => response.json());
	return pools[mode];
};

// Review and debug: the NEXT round can be chosen, whatever mode is played.
//   globalThis.__DEMO_NEXT__ = 'dead' | 'tumble' | 'win30' | 'anticipation' | 'trigger' | 'retrigger' | 'phoenix' | 'maxwin'
//   globalThis.__DEMO_NEXT__ = 137          the round with that number in the pool of the mode played
// A kind picks the first round of the pool that fits (the pool of the mode that is played: buy a
// feature to get its rounds). 'maxwin' is not in the sampled rounds, so it is a winning round whose
// totals are rewritten to the 50,000x cap with a wincap event; play money only.
export type DemoRoundKind = 'dead' | 'tumble' | 'win30' | 'anticipation' | 'trigger' | 'retrigger' | 'phoenix' | 'maxwin';
type AnyEvent = { type: string; [key: string]: any };
const types = (book: DemoBook) => (book.e as AnyEvent[]).map((event) => event.type);
const anticipates = (book: DemoBook) => ((book.e[0] as AnyEvent)?.anticipation ?? []).some((value: number) => value > 0);
const ROUND_KINDS: Record<Exclude<DemoRoundKind, 'maxwin'>, (book: DemoBook) => boolean> = {
	dead: (book) => book.p === 0 && !anticipates(book),
	tumble: (book) => types(book).filter((type) => type === 'tumbleBoard').length >= 2 && !types(book).includes('freeSpinTrigger'),
	win30: (book) => book.p >= 2500 && book.p <= 6000 && !types(book).includes('freeSpinTrigger'),
	anticipation: (book) => anticipates(book) && !types(book).includes('freeSpinTrigger'),
	trigger: (book) => types(book).includes('freeSpinTrigger'),
	retrigger: (book) => types(book).includes('freeSpinRetrigger'),
	phoenix: (book) => types(book).includes('phoenixRise'),
};
const MAX_WIN = 50_000 * 100;
const toMaxWin = (book: DemoBook): DemoBook => {
	const events = (JSON.parse(JSON.stringify(book.e)) as AnyEvent[]).filter((event) => event.type !== 'wincap');
	const last = (type: string) => events.map((event) => event.type).lastIndexOf(type);
	const setWin = events[last('setWin')];
	if (setWin) Object.assign(setWin, { amount: MAX_WIN, winLevel: 10 });
	[events[last('setTotalWin')], events[last('finalWin')], events[last('freeSpinEnd')]].forEach((event) => event && (event.amount = MAX_WIN));
	events.splice(Math.max(0, last('finalWin')), 0, { index: 0, type: 'wincap', amount: MAX_WIN });
	events.forEach((event, index) => (event.index = index));
	return { p: MAX_WIN, e: events };
};
const pickRound = (pool: DemoBook[]): DemoBook | null => {
	const holder = globalThis as { __DEMO_NEXT__?: DemoRoundKind | number | null };
	const next = holder.__DEMO_NEXT__;
	if (next === undefined || next === null) return null;
	holder.__DEMO_NEXT__ = null;
	if (typeof next === 'number') return pool[next % pool.length] ?? null;
	if (next === 'maxwin') return toMaxWin(pool.find(ROUND_KINDS.tumble) ?? pool.find((book) => book.p > 0) ?? pool[0]);
	return pool.find(ROUND_KINDS[next]) ?? null;
};

const settle = () => {
	balance += pendingPayout;
	pendingPayout = 0;
};

const handler = async (url: string, variables: any) => {
	if (url === '/wallet/authenticate') {
		loadPool('BASE');
		return {
			balance: { amount: balance, currency: 'USD' },
			config: {
				minBet: BET_LEVELS[0] * API,
				maxBet: BET_LEVELS[BET_LEVELS.length - 1] * API,
				stepBet: 0.1 * API,
				defaultBetLevel: API,
				betLevels: BET_LEVELS.map((level) => Math.round(level * API)),
				jurisdiction: {
					socialCasino: false,
					disabledFullscreen: false,
					disabledTurbo: false,
					disabledSuperTurbo: false,
					disabledAutoplay: false,
					disabledSlamstop: false,
					disabledSpacebar: false,
					disabledBuyFeature: false,
					displayNetPosition: false,
					displayRTP: false,
					displaySessionTimer: false,
					minimumRoundDuration: 0,
				},
			},
		};
	}

	if (url === '/wallet/play') {
		settle();
		const mode = String(variables.mode || 'BASE').toUpperCase();
		const amount = Number(variables.amount);
		const cost = amount * (COST[mode] ?? 1);
		if (cost > balance) balance += 10_000 * API; // play money tops itself up
		balance -= cost;

		const pool = await loadPool(COST[mode] ? mode : 'BASE');
		// tests can pick the first round: globalThis.__DEMO_START__ = { BASE: 12 }
		const start = (globalThis as { __DEMO_START__?: Record<string, number> }).__DEMO_START__?.[mode];
		const index = cursor[mode] ?? start ?? Math.floor(Math.random() * pool.length);
		// ... or the very next round, by kind or by number (used once, see pickRound)
		const forced = pickRound(pool);
		if (!forced) cursor[mode] = (index + 1) % pool.length;
		const book = forced ?? pool[index];
		pendingPayout = Math.round((book.p / 100) * amount);

		return {
			balance: { amount: balance, currency: 'USD' },
			round: {
				betID: Date.now(),
				amount,
				payout: pendingPayout,
				payoutMultiplier: book.p / 100,
				active: book.p > 0,
				state: book.e,
				mode,
				event: null,
			},
		};
	}

	if (url === '/wallet/end-round') {
		settle();
		return { balance: { amount: balance, currency: 'USD' } };
	}

	if (url === '/bet/event') return { event: variables?.event };

	return {};
};

export const installDemo = () => {
	(globalThis as any).__DEMO_RGS__ = handler;
};
