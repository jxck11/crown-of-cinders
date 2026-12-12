import type { Theme } from '../types';

// Foxfire Festival: a night festival in the style of a woodblock print, watched over by a fox spirit.
// Art in /art/lantern, static files in /themes/lantern/static, colours in /themes/lantern/palette.js.
// The rules and the math are those of the first theme. What a name stands for:
//   lantern = a lit cell (ember)      Dragon = the doubling wild (Phoenix)      Bell = the scatter (Crown)
//   Lantern Spins = the 3x side bet   Festival / Foxfire / Dragon Parade = the three free spin features
export { default as BackgroundLife } from './BackgroundLife.svelte';

export const THEME: Theme = {
	id: 'lantern',
	title: 'Foxfire Festival',
	gameName: 'FOXFIRE FESTIVAL',
	fontFamily: 'RocknRoll One',
	fontScale: 0.88,
	symbolLabels: {
		H1: 'Fox Mask',
		H2: 'Folding Fan',
		H3: 'Koi',
		H4: 'Daruma',
		L1: 'Cherry Blossom',
		L2: 'Maple Leaf',
		L3: 'Chrysanthemum',
		L4: 'Bellflower',
		L5: 'Great Wave',
		W: 'Wild',
		P: 'Dragon',
		S: 'Bell',
	},
	symbolFxColor: {
		H1: 0xfffdf4,
		H2: 0x3a4c94,
		H3: 0xf58a2e,
		H4: 0xe0432b,
		L1: 0xf4a0b5,
		L2: 0xf58a2e,
		L3: 0xf5b335,
		L4: 0x8a63c9,
		L5: 0x3f78d8,
		W: 0xe0432b,
		P: 0x3e9b6e,
		S: 0xf5b335,
	},
	featureNames: { rebirth: 'FESTIVAL SPINS', inferno: 'FOXFIRE SPINS', phoenix: 'DRAGON PARADE' },
	featureLines: {
		rebirth: 'LANTERNS STAY LIT FOR THE WHOLE FEATURE\nAND GROW UP TO x256',
		inferno: '6 CELLS START LIT AT x2 TO x5\nA DRAGON WITHIN THE FIRST 4 SPINS',
		phoenix: '6 CELLS START LIT\nA DRAGON ARRIVES ON EVERY 3RD SPIN',
	},
	tierText: { max: 'MAX WIN', rebirth: 'NINE TAILS', inferno: 'FOXFIRE', blaze: 'FIREWORKS', smoulder: 'LANTERN GLOW' },
	boostName: 'LANTERN SPINS',
	betModes: ({ social, costs, priced }) => ({
		EMBER: {
			title: 'LANTERN SPINS',
			description: '3 cells lit at x2 on every spin. Free spins about 4 times as often.',
			dialog: `${social ? 'Every spin is played for' : 'Every spin costs'} 3x ${costs}. Three random cells start each spin lit at x2, and free spins trigger about 4 times as often. Lantern Spins stays on until you turn it off.`,
			active: 'LANTERN SPINS IS ACTIVE',
		},
		BONUS: {
			title: 'FESTIVAL SPINS',
			description: '8 to 15 free spins. Lanterns stay lit and grow up to x256.',
			dialog: `${priced('100x')} Starts the free spins with 8 to 15 spins. Lanterns stay lit for the whole feature and can grow up to x256.`,
		},
		INFERNO: {
			title: 'FOXFIRE SPINS',
			description: '6 cells start lit at x2 to x5. A Dragon within the first 4 spins.',
			dialog: `${priced('300x')} Starts the free spins with 6 cells already lit at x2 to x5, and a Dragon is guaranteed on one of the first 4 spins.`,
		},
		PHOENIX: {
			title: 'DRAGON PARADE',
			description: '6 cells start lit. A Dragon on every 3rd spin.',
			dialog: `${priced('1,000x')} Starts the free spins with 6 cells already lit, and a Dragon is guaranteed on every 3rd spin.`,
		},
	}),
	loadingCards: (playWord) => [
		{ title: 'LANTERN MULTIPLIERS', text: 'Every win lights its cells. Lit cells multiply later wins and grow with every hit.' },
		{ title: 'FESTIVAL FREE SPINS', text: '3 or more Bells start free spins where lanterns never go out, up to x256 per cell.' },
		{ title: 'DRAGON PARADE', text: `The Dragon doubles every lantern on the grid. Win up to 50,000 times your ${playWord}!` },
	],
	payTable: {
		bonusName: 'DRAGON',
		bonusText: 'is wild. When it lands it doubles every lit lantern and lights every unlit cell at x2. It appears in free spins only.',
		scatterName: 'BELL',
		scatterText: 'is the scatter. 3, 4, 5 or 6 Bells award 8, 10, 12 or 15 free spins. 5 or more Bells start Foxfire Spins.',
	},
	rules: ({ costs, bet }) => ({
		intro: 'Foxfire Festival is played on 6 reels and 5 rows with 15,625 ways. Matching symbols win on neighbouring reels from the left reel, in any row.',
		tumbles: 'Winning symbols burst away and new symbols fall into the gaps. Tumbles continue until no new win lands.',
		cellsTitle: 'Lanterns',
		cells: 'A cell that takes part in a win becomes a lit lantern at x2. Each further win on a lit lantern adds +1 to it. A way that passes through lit lanterns is multiplied by the sum of those lanterns. In the base game lanterns go up to x20 and go out at the end of the spin.',
		freeSpins: '3, 4, 5 or 6 Bells award 8, 10, 12 or 15 free spins. In free spins lanterns stay lit until the feature ends and can grow up to x256. 2 Bells during free spins add 3 spins and 3 or more add 5 spins.',
		features: [
			['Festival Spins:', 'the standard free spins.'],
			['Foxfire Spins:', 'started by 5 or more Bells. 6 cells start lit at x2 to x5 and a Dragon is guaranteed on one of the first 4 spins.'],
			['Dragon Parade:', '6 cells start lit and a Dragon is guaranteed on every 3rd spin.'],
		],
		bonusTitle: 'Dragon',
		bonus: 'The Dragon is a wild that appears in free spins. When it lands it doubles every lit lantern, up to x256, and lights every unlit cell at x2.',
		ways: [
			['Lantern Spins', `${costs} 3x your ${bet}. 3 random cells start each spin lit at x2 and free spins trigger about 4 times as often.`],
			['Festival Spins', `${costs} 100x your ${bet} and starts the free spins.`],
			['Foxfire Spins', `${costs} 300x your ${bet} and starts Foxfire Spins.`],
			['Dragon Parade', `${costs} 1,000x your ${bet} and starts Dragon Parade.`],
		],
		buyHelp: 'opens the page where you can turn on Lantern Spins or start a feature directly.',
		switchName: 'Lantern Spins switch',
		switchHelp: 'turns Lantern Spins on or off and shows what each spin is played for while it is on. It does not start a spin by itself.',
		symbolWinsIcon: 'crown',
	}),
};
