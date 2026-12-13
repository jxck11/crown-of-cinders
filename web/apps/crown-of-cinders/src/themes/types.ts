// What a theme supplies. Each folder beside this file is one theme; the THEME setting at build time
// (see svelte.config.js) decides which one the name $theme points to.
export type Theme = {
	id: string;
	title: string; // browser tab
	gameName: string;
	fontFamily: string; // titles and numbers drawn on the canvas
	fontScale: number; // evens out faces that run wider or narrower than the first theme's
	// optional: this theme's own timing for the reels dropping in and out at normal speed
	spin?: Partial<Record<'reelFallInDelay' | 'reelFallOutDelay' | 'symbolFallInInterval' | 'symbolFallOutInterval' | 'symbolFallInBounceSpeed' | 'symbolFallInBounceSizeMulti', number>>;
	symbolLabels: Record<'H1' | 'H2' | 'H3' | 'H4' | 'L1' | 'L2' | 'L3' | 'L4' | 'L5' | 'W' | 'P' | 'S', string>;
	symbolFxColor: Record<string, number>; // colour of the pieces a symbol throws off when it wins
	featureNames: { rebirth: string; inferno: string; phoenix: string };
	featureLines: { rebirth: string; inferno: string; phoenix: string };
	tierText: { max: string; rebirth: string; inferno: string; blaze: string; smoulder: string };
	boostName: string; // the 3x side bet
	betModes: (words: { social: boolean; costs: string; priced: (times: string) => string }) => Record<
		'EMBER' | 'BONUS' | 'INFERNO' | 'PHOENIX',
		{ title: string; description: string; dialog: string; active?: string }
	>;
	loadingCards: (playWord: string) => { title: string; text: string }[];
	payTable: { bonusName: string; bonusText: string; scatterName: string; scatterText: string };
	rules: (words: { costs: string; bet: string }) => {
		intro: string;
		tumbles: string;
		cellsTitle: string;
		cells: string;
		freeSpins: string;
		features: [string, string][];
		bonusTitle: string;
		bonus: string;
		ways: [string, string][];
		buyHelp: string;
		switchName: string;
		switchHelp: string;
		symbolWinsIcon: string;
	};
};
