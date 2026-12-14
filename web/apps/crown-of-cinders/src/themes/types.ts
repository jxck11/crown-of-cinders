// What a theme supplies. Each folder beside this file is one theme; the THEME setting at build time
// (see svelte.config.js) decides which one the name $theme points to.
export type Theme = {
	id: string;
	title: string; // browser tab
	gameName: string;
	fontFamily: string; // titles and numbers drawn on the canvas
	fontScale: number; // evens out faces that run wider or narrower than the first theme's
	// Optional. The font files this theme loads (paths under the served assets folder, e.g.
	// 'fonts/hearth-display.woff2'). Left out, the first theme's Cinzel/Inter set is loaded.
	fonts?: { family: string; file: string; weight?: string }[];
	// Optional. Where the 600x500 board sits in each layout's main area (x, y as a share of the main
	// area, wide = the bet bar runs along the bottom). Left out, the first theme's placing is used.
	boardLayout?: Record<'desktop' | 'landscape' | 'tablet' | 'portrait', { scale: number; x: number; y: number; wide: boolean }>;
	// Optional. true when the theme loads and plays its own audio (its Scene mounts the player);
	// the shared one-sprite player in components/EnableSound.svelte and Sound.svelte is then left out.
	ownAudio?: boolean;
	// Optional. Milliseconds (at normal speed) the round waits after a 'stageCast' of power 1, 2, 3
	// before the cells it was aimed at light. Left out: the Ash King's throw (620, 700, 920).
	castLands?: { 1: number; 2: number; 3: number };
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
