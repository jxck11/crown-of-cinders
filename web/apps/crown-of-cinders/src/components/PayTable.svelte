<script lang="ts">
	import { stateBet, stateUrlDerived } from 'state-shared';
	import { numberToCurrencyString } from 'utils-shared/amount';

	import config from '../game/config';
	import { SYMBOL_IMAGES, SYMBOL_LABELS } from '../game/symbolImages';

	const PAYING = ['H1', 'H2', 'H3', 'H4', 'L1', 'L2', 'L3', 'L4', 'L5'] as const;
	const social = $derived(stateUrlDerived.social());

	// pays are per way, as a multiple of the base bet
	const pays = (name: (typeof PAYING)[number]) =>
		[...config.symbols[name].paytable]
			.map((entry) => Object.entries(entry)[0])
			.map(([count, pay]) => ({ count, amount: numberToCurrencyString(Number(pay) * stateBet.betAmount) }))
			.reverse();
</script>

<div class="paytable">
	<h2>SYMBOL WINS</h2>
	<p>
		Wins are awarded for 3 or more matching symbols on neighbouring reels, starting from the left reel.
		Amounts are per way at your current {social ? 'play amount' : 'bet'}.
	</p>
	<div class="grid">
		{#each PAYING as name}
			<div class="card">
				<img src={SYMBOL_IMAGES[name]} alt={SYMBOL_LABELS[name]} />
				<div class="rows">
					{#each pays(name) as pay}
						<div><span class="count">{pay.count}</span> {pay.amount}</div>
					{/each}
				</div>
			</div>
		{/each}
	</div>

	<h2>SPECIAL SYMBOLS</h2>
	<div class="special">
		<img src={SYMBOL_IMAGES.W} alt="Wild" />
		<p><b>WILD</b> stands in for every paying symbol. It appears on reels 2 to 6.</p>
	</div>
	<div class="special">
		<img src={SYMBOL_IMAGES.P} alt="Phoenix" />
		<p>
			<b>PHOENIX</b> is wild. When it lands it doubles every lit ember and lights every unlit cell at
			x2. It appears in free spins only.
		</p>
	</div>
	<div class="special">
		<img src={SYMBOL_IMAGES.S} alt="Crown" />
		<p>
			<b>CROWN</b> is the scatter. 3, 4, 5 or 6 Crowns award 8, 10, 12 or 15 free spins. 5 or more
			Crowns start Inferno Spins.
		</p>
	</div>
</div>

<style lang="scss">
	.paytable {
		max-height: 82vh;
		overflow-y: auto;
		padding: 0 0.75rem;
		box-sizing: border-box;
		max-width: 760px;
		text-align: center;
		font-size: 0.95rem;
		line-height: 1.4;
	}
	h2 {
		margin: 1rem 0 0.5rem;
		color: #ffd34a;
		letter-spacing: 0.12em;
		font-family: 'Cinzel', serif;
	}
	.grid {
		display: grid;
		grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
		gap: 0.6rem;
	}
	.card {
		display: flex;
		align-items: center;
		gap: 0.5rem;
		padding: 0.5rem;
		border-radius: 10px;
		background: rgba(0, 0, 0, 0.5);
		border: 1px solid rgba(255, 176, 32, 0.25);
		text-align: left;
	}
	img {
		width: 64px;
		height: 64px;
		flex: none;
	}
	.count {
		display: inline-block;
		min-width: 1.2em;
		color: #ffb020;
		font-weight: 700;
	}
	.special {
		display: flex;
		align-items: center;
		gap: 0.75rem;
		text-align: left;
		margin: 0.4rem 0;
	}
	p {
		margin: 0.4rem 0;
	}
</style>
