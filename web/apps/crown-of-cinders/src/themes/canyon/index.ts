import type { Theme } from '../types';

// Coyote Canyon: a cartoon frontier town at high noon, watched over by a coyote outlaw.
// Art in /art/canyon, static files in /themes/canyon/static, colours in /themes/canyon/palette.js.
// The rules and the math are those of the first theme. What a name stands for:
//   star = a lit cell (ember)      Golden Eagle = the doubling wild (Phoenix)      Dynamite = the scatter (Crown)
//   Star Spins = the 3x side bet   Showdown / High Noon / Eagle Bounty = the three free spin features
export { default as BackgroundLife } from './BackgroundLife.svelte';
export const THEME: Theme = {
	id: 'canyon',
	title: 'Coyote Canyon',
	gameName: 'COYOTE CANYON',
	// the reels follow each other more closely and each one's symbols drop in a longer string
	spin: { reelFallInDelay: 58, symbolFallInInterval: 44, reelFallOutDelay: 105, symbolFallOutInterval: 34 },
	fontFamily: 'Lilita One',
	fontScale: 1,
	symbolLabels: {
		H1: 'Coyote',
		H2: 'Strongbox',
		H3: 'Boot',
		H4: 'Money Bag',
		L1: 'Bull Skull',
		L2: 'Horseshoe',
		L3: 'Cactus',
		L4: 'Spade',
		L5: 'Wagon Wheel',
		W: 'Wild',
		P: 'Golden Eagle',
		S: 'Dynamite',
	},
	symbolFxColor: {
		H1: 0xe23b30,
		H2: 0x9a5bd0,
		H3: 0x3d8fe0,
		H4: 0x4fb05a,
		L1: 0xd9603a,
		L2: 0x3d8fe0,
		L3: 0x4fb05a,
		L4: 0x9a5bd0,
		L5: 0x2cb5a6,
		W: 0xffc233,
		P: 0xffc233,
		S: 0xe23b30,
	},
	featureNames: { rebirth: 'SHOWDOWN SPINS', inferno: 'HIGH NOON SPINS', phoenix: 'EAGLE BOUNTY' },
	featureLines: {
		rebirth: 'STARS STAY LIT FOR THE WHOLE FEATURE\nAND GROW UP TO x256',
		inferno: '6 CELLS START LIT AT x2 TO x5\nA GOLDEN EAGLE WITHIN THE FIRST 4 SPINS',
		phoenix: '6 CELLS START LIT\nA GOLDEN EAGLE ARRIVES ON EVERY 3RD SPIN',
	},
	tierText: { max: 'MAX WIN', rebirth: 'MOTHERLODE', inferno: 'GOLD RUSH', blaze: 'BIG SCORE', smoulder: 'GOOD HAUL' },
	boostName: 'STAR SPINS',
	betModes: ({ social, costs, priced }) => ({
		EMBER: {
			title: 'STAR SPINS',
			description: '3 cells lit at x2 on every spin. Free spins about 4 times as often.',
			dialog: `${social ? 'Every spin is played for' : 'Every spin costs'} 3x ${costs}. Three random cells start each spin lit at x2, and free spins trigger about 4 times as often. Star Spins stays on until you turn it off.`,
			active: 'STAR SPINS IS ACTIVE',
		},
		BONUS: {
			title: 'SHOWDOWN SPINS',
			description: '8 to 15 free spins. Stars stay lit and grow up to x256.',
			dialog: `${priced('100x')} Starts the free spins with 8 to 15 spins. Stars stay lit for the whole feature and can grow up to x256.`,
		},
		INFERNO: {
			title: 'HIGH NOON SPINS',
			description: '6 cells start lit at x2 to x5. A Golden Eagle within the first 4 spins.',
			dialog: `${priced('300x')} Starts the free spins with 6 cells already lit at x2 to x5, and a Golden Eagle is guaranteed on one of the first 4 spins.`,
		},
		PHOENIX: {
			title: 'EAGLE BOUNTY',
			description: '6 cells start lit. A Golden Eagle on every 3rd spin.',
			dialog: `${priced('1,000x')} Starts the free spins with 6 cells already lit, and a Golden Eagle is guaranteed on every 3rd spin.`,
		},
	}),
	loadingCards: (playWord) => [
		{ title: 'STAR MULTIPLIERS', text: 'Every win lights its cells. Lit cells multiply later wins and grow with every hit.' },
		{ title: 'SHOWDOWN FREE SPINS', text: '3 or more Dynamite start free spins where stars never go out, up to x256 per cell.' },
		{ title: 'EAGLE BOUNTY', text: `The Golden Eagle doubles every star on the grid. Win up to 50,000 times your ${playWord}!` },
	],
	payTable: {
		bonusName: 'GOLDEN EAGLE',
		bonusText: 'is wild. When it lands it doubles every lit star and lights every unlit cell at x2. It appears in free spins only.',
		scatterName: 'DYNAMITE',
		scatterText: 'is the scatter. 3, 4, 5 or 6 Dynamite award 8, 10, 12 or 15 free spins. 5 or more Dynamite start High Noon Spins.',
	},
	rules: ({ costs, bet }) => ({
		intro: 'Coyote Canyon is played on 6 reels and 5 rows with 15,625 ways. Matching symbols win on neighbouring reels from the left reel, in any row.',
		tumbles: 'Winning symbols burst away and new symbols fall into the gaps. Tumbles continue until no new win lands.',
		cellsTitle: 'Stars',
		cells: 'A cell that takes part in a win becomes a lit star at x2. Each further win on a lit star adds +1 to it. A way that passes through lit stars is multiplied by the sum of those stars. In the base game stars go up to x20 and go out at the end of the spin.',
		freeSpins: '3, 4, 5 or 6 Dynamite award 8, 10, 12 or 15 free spins. In free spins stars stay lit until the feature ends and can grow up to x256. 2 Dynamite during free spins add 3 spins and 3 or more add 5 spins.',
		features: [
			['Showdown Spins:', 'the standard free spins.'],
			['High Noon Spins:', 'started by 5 or more Dynamite. 6 cells start lit at x2 to x5 and a Golden Eagle is guaranteed on one of the first 4 spins.'],
			['Eagle Bounty:', '6 cells start lit and a Golden Eagle is guaranteed on every 3rd spin.'],
		],
		bonusTitle: 'Golden Eagle',
		bonus: 'The Golden Eagle is a wild that appears in free spins. When it lands it doubles every lit star, up to x256, and lights every unlit cell at x2.',
		ways: [
			['Star Spins', `${costs} 3x your ${bet}. 3 random cells start each spin lit at x2 and free spins trigger about 4 times as often.`],
			['Showdown Spins', `${costs} 100x your ${bet} and starts the free spins.`],
			['High Noon Spins', `${costs} 300x your ${bet} and starts High Noon Spins.`],
			['Eagle Bounty', `${costs} 1,000x your ${bet} and starts Eagle Bounty.`],
		],
		buyHelp: 'opens the page where you can turn on Star Spins or start a feature directly.',
		switchName: 'Star Spins switch',
		switchHelp: 'turns Star Spins on or off and shows what each spin is played for while it is on. It does not start a spin by itself.',
		symbolWinsIcon: 'crown',
	}),
};
