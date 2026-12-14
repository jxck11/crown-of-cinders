<script lang="ts">
	// PAY TABLE of the hearth theme (the shared wording, the rendered symbols, the hearth look).
	// Amounts follow the current bet. Shown inside the shared pay table page (ModalPayTable).
	import { stateBet, stateUrlDerived } from 'state-shared';
	import { numberToCurrencyString } from 'utils-shared/amount';

	import config from '../../../game/config';
	import { assetUrl } from '../../../game/assetUrl';
	import { THEME } from '../index';

	const PAYING = ['H1', 'H2', 'H3', 'H4', 'L1', 'L2', 'L3', 'L4', 'L5'] as const;
	const social = $derived(stateUrlDerived.social());
	const image = (name: string) => assetUrl(`symbols/${name}.webp`);
	// pays are per way, as a multiple of the base bet
	const pays = (name: (typeof PAYING)[number]) =>
		[...config.symbols[name].paytable]
			.map((entry) => Object.entries(entry)[0])
			.map(([count, pay]) => ({ count, amount: numberToCurrencyString(Number(pay) * stateBet.betAmount) }))
			.reverse();
</script>

<div class="hearth-page paytable">
	<h2>{social ? 'SYMBOL WINS' : 'PAY TABLE'}</h2>
	<p class="lead">
		Wins are awarded for 3 or more matching symbols on neighbouring reels, starting from the left reel.
		Amounts are per way at your current {social ? 'play amount' : 'bet'} of <b>{numberToCurrencyString(stateBet.betAmount)}</b>.
	</p>
	<div class="grid">
		{#each PAYING as name}
			<div class="card" class:premium={name.startsWith('H')}>
				<img src={image(name)} alt={THEME.symbolLabels[name]} draggable="false" />
				<div class="rows">
					<div class="name">{THEME.symbolLabels[name]}</div>
					{#each pays(name) as pay}
						<div class="pay"><span class="count">{pay.count}</span><span class="amount">{pay.amount}</span></div>
					{/each}
				</div>
			</div>
		{/each}
	</div>

	<h2>SPECIAL SYMBOLS</h2>
	<div class="special">
		<img src={image('W')} alt="Wild" draggable="false" />
		<p><b>WILD</b> stands in for every paying symbol. It appears on reels 2 to 6.</p>
	</div>
	<div class="special">
		<img src={image('P')} alt={THEME.symbolLabels.P} draggable="false" />
		<p><b>{THEME.payTable.bonusName}</b> {THEME.payTable.bonusText}</p>
	</div>
	<div class="special">
		<img src={image('S')} alt={THEME.symbolLabels.S} draggable="false" />
		<p><b>{THEME.payTable.scatterName}</b> {THEME.payTable.scatterText}</p>
	</div>
</div>

<style lang="scss">
	.grid {
		display: grid;
		grid-template-columns: repeat(auto-fit, minmax(12.5rem, 1fr));
		gap: 0.5rem;
	}
	.card {
		display: flex;
		align-items: center;
		gap: 0.5rem;
		padding: 0.1rem 0.3rem;
		border: 0.9rem solid transparent;
		border-image: var(--h-row) 28 fill / 0.9rem stretch;
		text-align: left;
	}
	.card.premium {
		border-image-source: var(--h-row-active);
	}
	.card img {
		width: 5.4rem;
		height: 5.4rem;
		flex: none;
	}
	.rows {
		flex: 1;
		min-width: 0;
	}
	.name {
		font-family: var(--h-caps);
		font-weight: 800;
		font-size: 0.82rem;
		letter-spacing: 0.06em;
		text-transform: uppercase;
		color: var(--h-dim);
		margin-bottom: 0.15rem;
	}
	.pay {
		display: flex;
		justify-content: space-between;
		gap: 0.5rem;
		font-family: var(--h-display);
		font-weight: 800;
		font-size: 1.08rem;
		line-height: 1.22;
	}
	.count {
		color: var(--h-gold);
		min-width: 1.4em;
	}
	.count::after {
		content: 'x';
		font-size: 0.8em;
		opacity: 0.8;
	}
	.special {
		display: flex;
		align-items: center;
		gap: 0.8rem;
		text-align: left;
		margin: 0.4rem 0;
		padding: 0 0.4rem;
		border: 0.9rem solid transparent;
		border-image: var(--h-row) 28 fill / 0.9rem stretch;
	}
	.special img {
		width: 5rem;
		height: 5rem;
		flex: none;
	}
</style>
