import { SECOND } from 'constants-shared/time';

// Win levels come from the math (standard SDK thresholds). They only set how long a normal
// win is shown. The big win banners are chosen by multiplier, see WIN_TIERS in constants.ts.
const level = (lvl: number, alias: string, type: 'small' | 'medium' | 'big', seconds: number) => ({
	level: lvl,
	alias,
	type,
	presentDuration: seconds * SECOND,
});

export const winLevelMap = {
	1: level(1, 'zero', 'small', 0),
	2: level(2, 'standard', 'small', 0.5),
	3: level(3, 'small', 'small', 0.8),
	4: level(4, 'nice', 'medium', 1.2),
	5: level(5, 'substantial', 'medium', 1.8),
	6: level(6, 'big', 'medium', 2.2),
	7: level(7, 'superwin', 'medium', 2.6),
	8: level(8, 'mega', 'medium', 3),
	9: level(9, 'epic', 'big', 3.5),
	10: level(10, 'max', 'big', 4),
} as const;

export type WinLevelMap = typeof winLevelMap;
export type WinLevel = keyof typeof winLevelMap;
export type WinLevelData = WinLevelMap[WinLevel];
export type WinLevelAlias = WinLevelData['alias'];
