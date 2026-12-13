import type { Theme } from '../types';

// Crown of Cinders, third style: the Ash King's cinder garden seen from above, drawn like a picture
// book. Art in /art/garden, static files in /themes/garden/static, components beside this file
// (parts.ts names the scene and the symbol). The rules, the math and the wording are the first style's.

export const THEME: Theme = {
	id: 'garden',
	title: 'Crown of Cinders',
	gameName: 'CROWN OF CINDERS',
	fontFamily: 'Titan One',
	fontScale: 0.86,
	symbolLabels: {
		H1: 'Ash King',
		H2: 'Burning Sceptre',
		H3: 'Flame Chalice',
		H4: 'Cinder Ring',
		L1: 'Ruby',
		L2: 'Amber',
		L3: 'Topaz',
		L4: 'Garnet',
		L5: 'Obsidian',
		W: 'Wild',
		P: 'Phoenix',
		S: 'Crown',
	},
	symbolFxColor: {
		H1: 0xc9c4d2,
		H2: 0xffc23a,
		H3: 0xffc23a,
		H4: 0xffb020,
		L1: 0xff4d6a,
		L2: 0xff9a2e,
		L3: 0xffd84a,
		L4: 0xe05ab8,
		L5: 0x9a90b4,
		W: 0xffc23a,
		P: 0xff7a2a,
		S: 0xffd34a,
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
		{ title: 'REBIRTH FREE SPINS', text: '3 or more Crowns start free spins where embers never cool, up to x256 per cell.' },
		{ title: 'PHOENIX RISING', text: `The Phoenix doubles every ember on the grid. Win up to 50,000 times your ${playWord}!` },
	],
	payTable: {
		bonusName: 'PHOENIX',
		bonusText: 'is wild. When it lands it doubles every lit ember and lights every unlit cell at x2. It appears in free spins only.',
		scatterName: 'CROWN',
		scatterText: 'is the scatter. 3, 4, 5 or 6 Crowns award 8, 10, 12 or 15 free spins. 5 or more Crowns start Inferno Spins.',
	},
	rules: ({ costs, bet }) => ({
		intro: 'Crown of Cinders is played on 6 reels and 5 rows with 15,625 ways. Matching symbols win on neighbouring reels from the left reel, in any row.',
		tumbles: 'Winning symbols burn away and new symbols fall into the gaps. Tumbles continue until no new win lands.',
		cellsTitle: 'Embers',
		cells: 'A cell that takes part in a win becomes a lit ember at x2. Each further win on a lit ember adds +1 to it. A way that passes through lit embers is multiplied by the sum of those embers. In the base game embers go up to x20 and cool at the end of the spin.',
		freeSpins: '3, 4, 5 or 6 Crowns award 8, 10, 12 or 15 free spins. In free spins embers stay lit until the feature ends and can grow up to x256. 2 Crowns during free spins add 3 spins and 3 or more add 5 spins.',
		features: [
			['Rebirth Spins:', 'the standard free spins.'],
			['Inferno Spins:', 'started by 5 or more Crowns. 6 cells start lit at x2 to x5 and a Phoenix is guaranteed on one of the first 4 spins.'],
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
