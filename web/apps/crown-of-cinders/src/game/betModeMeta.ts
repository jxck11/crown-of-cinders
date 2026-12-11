import type { BetModeMeta } from 'state-shared';

// Volatility levels (1 to 5 flames) follow the spread of results per unit of price in the published
// tables: Ember Spins 19x its price, Rebirth 3.3x, Inferno 2.4x, Phoenix Rising 2.3x.
// The five ways to play. Keys match the math modes (base, ember, bonus, inferno, phoenix).
const mode = (
	key: string,
	costMultiplier: number,
	type: 'default' | 'activate' | 'buy',
	text: { title: string; description: string; dialog: string; button: string; active?: string },
	icon = '',
	volatility = '',
) => ({
	mode: key,
	costMultiplier,
	type,
	parent: '',
	children: '',
	maxWin: 50000,
	assets: { icon, volatility, button: '', dialogImage: '', dialogVolatility: '' },
	text: {
		title: text.title,
		description: text.description,
		dialog: text.dialog,
		button: text.button,
		betAmountLabel: type === 'activate' ? text.title : '',
		tickerIdle: text.active ?? '',
		tickerSpin: 'GOOD LUCK',
		bannerText: '',
	},
});

export const getBetModeMeta = ({ social }: { social: boolean }): BetModeMeta => {
	const costs = social ? 'your play amount' : 'your bet';
	const priced = (times: string) => (social ? `Played for ${times} ${costs}.` : `Costs ${times} ${costs}.`);
	return {
		BASE: mode('BASE', 1, 'default', { title: '', description: '', dialog: '', button: '' }),
		EMBER: mode('EMBER', 3, 'activate', {
			title: 'EMBER SPINS',
			description: '3 cells lit at x2 on every spin. Free spins about 4 times as often.',
			dialog: `${social ? 'Every spin is played for' : 'Every spin costs'} 3x ${costs}. Three random cells start each spin lit at x2, and free spins trigger about 4 times as often. Ember Spins stays on until you turn it off.`,
			button: 'ACTIVATE',
			active: 'EMBER SPINS IS ACTIVE',
		}, './assets/ui/buy_ember.webp', '5'),
		BONUS: mode('BONUS', 100, 'buy', {
			title: 'REBIRTH SPINS',
			description: '8 to 15 free spins. Embers stay lit and grow up to x256.',
			dialog: `${priced('100x')} Starts the free spins with 8 to 15 spins. Embers stay lit for the whole feature and can grow up to x256.`,
			button: social ? 'PLAY' : 'BUY',
		}, './assets/ui/buy_freespins.webp', '4'),
		INFERNO: mode('INFERNO', 300, 'buy', {
			title: 'INFERNO SPINS',
			description: '6 cells start lit at x2 to x5. A Phoenix within the first 4 spins.',
			dialog: `${priced('300x')} Starts the free spins with 6 cells already lit at x2 to x5, and a Phoenix is guaranteed on one of the first 4 spins.`,
			button: social ? 'PLAY' : 'BUY',
		}, './assets/ui/buy_inferno.webp', '3'),
		PHOENIX: mode('PHOENIX', 1000, 'buy', {
			title: 'PHOENIX RISING',
			description: '6 cells start lit. A Phoenix on every 3rd spin.',
			dialog: `${priced('1,000x')} Starts the free spins with 6 cells already lit, and a Phoenix is guaranteed on every 3rd spin.`,
			button: social ? 'PLAY' : 'BUY',
		}, './assets/ui/buy_phoenix.webp', '3'),
	};
};
