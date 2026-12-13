import type { BetModeMeta } from 'state-shared';
import { THEME } from '$theme';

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
	const text = THEME.betModes({ social, costs, priced });
	const buy = social ? 'PLAY' : 'BUY';
	return {
		BASE: mode('BASE', 1, 'default', { title: '', description: '', dialog: '', button: '' }),
		EMBER: mode('EMBER', 3, 'activate', { ...text.EMBER, button: 'ACTIVATE' }, './assets/ui/buy_ember.webp', '5'),
		BONUS: mode('BONUS', 100, 'buy', { ...text.BONUS, button: buy }, './assets/ui/buy_freespins.webp', '4'),
		INFERNO: mode('INFERNO', 300, 'buy', { ...text.INFERNO, button: buy }, './assets/ui/buy_inferno.webp', '3'),
		PHOENIX: mode('PHOENIX', 1000, 'buy', { ...text.PHOENIX, button: buy }, './assets/ui/buy_phoenix.webp', '3'),
	};
};
