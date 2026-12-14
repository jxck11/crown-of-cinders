import type { Theme } from '../types';
import { BOARD } from './layout';

// The Banked Hearth: the ruined throne hall seen from the foot of its great hearth. The board is the
// hearth bed itself. Art sources in /art/hearth, static files in /themes/hearth/static, the list of
// every file and frame in ./ASSETS.md, the round flow in ./contract.ts.
// The rules and pay table wording is the first theme's, word for word, except for the names of the
// symbols: here the scatter is the Brazier and the Crown is the top-paying symbol.
export const FONT_DISPLAY = 'Hearth Display'; // titles, numbers drawn on the canvas
export const FONT_TEXT = 'Hearth Text'; // small interface text

export const THEME: Theme = {
	id: 'hearth',
	title: 'Crown of Cinders',
	gameName: 'CROWN OF CINDERS',
	fontFamily: FONT_DISPLAY,
	fontScale: 1,
	fonts: [
		{ family: FONT_DISPLAY, file: 'fonts/hearth-display.woff2', weight: '400 900' },
		{ family: FONT_TEXT, file: 'fonts/hearth-text.woff2', weight: '600 900' },
		{ family: FONT_TEXT, file: 'fonts/hearth-text-medium.woff2', weight: '400 500' },
		{ family: 'Hearth Caps', file: 'fonts/hearth-caps.woff2', weight: '400 900' }, // labels of the bet bar and the pages
		// The shared bet bar and the HTML pages still ask for these two names. Until the bar worker's
		// own UI replaces them they are pointed at the theme's faces, so no system font is ever drawn.
		{ family: 'Cinzel', file: 'fonts/hearth-display.woff2', weight: '400 900' },
		{ family: 'Inter', file: 'fonts/hearth-text.woff2', weight: '400 800' },
	],
	boardLayout: BOARD,
	ownAudio: true,
	// 'stageCast': heat runs through the bed to the cells; they light this long after (ms, power 1..3)
	castLands: { 1: 320, 2: 420, 3: 560 },
	symbolLabels: {
		H1: 'Crown of Cinders',
		H2: "King's Sword",
		H3: 'Chalice of Coals',
		H4: 'Signet Ring',
		L1: 'Ruby Badge',
		L2: 'Amber Badge',
		L3: 'Emerald Badge',
		L4: 'Sapphire Badge',
		L5: 'Amethyst Badge',
		W: 'Wild',
		P: 'Phoenix',
		S: 'Brazier',
	},
	symbolFxColor: {
		H1: 0xe0a040,
		H2: 0xc8d0e0,
		H3: 0xff8a3a,
		H4: 0xd8a860,
		L1: 0xe03a50,
		L2: 0xf0a020,
		L3: 0x30b070,
		L4: 0x3a78e0,
		L5: 0x9a5ad0,
		W: 0xffd060,
		P: 0xfff0c0,
		S: 0xff7a2a,
	},
	featureNames: { rebirth: 'REBIRTH SPINS', inferno: 'INFERNO SPINS', phoenix: 'PHOENIX RISING' },
	featureLines: {
		rebirth: 'EMBERS STAY LIT FOR THE WHOLE FEATURE\nAND GROW UP TO x256',
		inferno: '6 CELLS START LIT AT x2 TO x5\nA PHOENIX WITHIN THE FIRST 4 SPINS',
		phoenix: '6 CELLS START LIT\nA PHOENIX RISES ON EVERY 3RD SPIN',
	},
	tierText: { max: 'MAX WIN', rebirth: 'REBIRTH', inferno: 'INFERNO', blaze: 'BLAZE', smoulder: 'SMOULDER' },
	boostName: 'EMBER SPINS',
	betModes: ({ social, costs, priced }) => ({
		EMBER: {
			title: 'EMBER SPINS',
			description: '3 cells lit at x2 on every spin. Free spins about 4 times as often.',
			dialog: `${social ? 'Every spin is played for' : 'Every spin costs'} 3x ${costs}. Three random cells start each spin lit at x2, and free spins trigger about 4 times as often. Ember Spins stays on until you turn it off.`,
			active: 'EMBER SPINS IS ACTIVE',
		},
		BONUS: {
			title: 'REBIRTH SPINS',
			description: '8 to 15 free spins. Embers stay lit and grow up to x256.',
			dialog: `${priced('100x')} Starts the free spins with 8 to 15 spins. Embers stay lit for the whole feature and can grow up to x256.`,
		},
		INFERNO: {
			title: 'INFERNO SPINS',
			description: '6 cells start lit at x2 to x5. A Phoenix within the first 4 spins.',
			dialog: `${priced('300x')} Starts the free spins with 6 cells already lit at x2 to x5, and a Phoenix is guaranteed on one of the first 4 spins.`,
		},
		PHOENIX: {
			title: 'PHOENIX RISING',
			description: '6 cells start lit. A Phoenix on every 3rd spin.',
			dialog: `${priced('1,000x')} Starts the free spins with 6 cells already lit, and a Phoenix is guaranteed on every 3rd spin.`,
		},
	}),
	loadingCards: (playWord) => [
		{ title: 'EMBER MULTIPLIERS', text: 'Every win lights its cells. Lit cells multiply later wins and grow with every burn.' },
		{ title: 'REBIRTH FREE SPINS', text: '3 or more Braziers start free spins where embers never cool, up to x256 per cell.' },
		{ title: 'PHOENIX RISING', text: `The Phoenix doubles every ember on the grid. Win up to 50,000 times your ${playWord}!` },
	],
	payTable: {
		bonusName: 'PHOENIX',
		bonusText: 'is wild. When it lands it doubles every lit ember and lights every unlit cell at x2. It appears in free spins only.',
		scatterName: 'BRAZIER',
		scatterText: 'is the scatter. 3, 4, 5 or 6 Braziers award 8, 10, 12 or 15 free spins. 5 or more Braziers start Inferno Spins.',
	},
	rules: ({ costs, bet }) => ({
		intro: 'Crown of Cinders is played on 6 reels and 5 rows with 15,625 ways. Matching symbols win on neighbouring reels from the left reel, in any row.',
		tumbles: 'Winning symbols burn away and new symbols fall into the gaps. Tumbles continue until no new win lands.',
		cellsTitle: 'Embers',
		cells: 'A cell that takes part in a win becomes a lit ember at x2. Each further win on a lit ember adds +1 to it. A way that passes through lit embers is multiplied by the sum of those embers. In the base game embers go up to x20 and cool at the end of the spin.',
		freeSpins: '3, 4, 5 or 6 Braziers award 8, 10, 12 or 15 free spins. In free spins embers stay lit until the feature ends and can grow up to x256. 2 Braziers during free spins add 3 spins and 3 or more add 5 spins.',
		features: [
			['Rebirth Spins:', 'the standard free spins.'],
			['Inferno Spins:', 'started by 5 or more Braziers. 6 cells start lit at x2 to x5 and a Phoenix is guaranteed on one of the first 4 spins.'],
			['Phoenix Rising:', '6 cells start lit and a Phoenix is guaranteed on every 3rd spin.'],
		],
		bonusTitle: 'Phoenix',
		bonus: 'The Phoenix is a wild that appears in free spins. When it lands it doubles every lit ember, up to x256, and lights every unlit cell at x2.',
		ways: [
			['Ember Spins', `${costs} 3x your ${bet}. 3 random cells start each spin lit at x2 and free spins trigger about 4 times as often.`],
			['Rebirth Spins', `${costs} 100x your ${bet} and starts the free spins.`],
			['Inferno Spins', `${costs} 300x your ${bet} and starts Inferno Spins.`],
			['Phoenix Rising', `${costs} 1,000x your ${bet} and starts Phoenix Rising.`],
		],
		buyHelp: 'opens the page where you can turn on Ember Spins or start a feature directly.',
		switchName: 'Ember Spins switch',
		switchHelp: 'turns Ember Spins on or off and shows what each spin is played for while it is on. It does not start a spin by itself.',
		symbolWinsIcon: 'crown',
	}),
};
