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
		cursor[mode] = (index + 1) % pool.length;
		const book = pool[index];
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
