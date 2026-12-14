<script lang="ts">
	import { stateBet, type BetModeData } from 'state-shared';
	import { getContextEventEmitter } from 'utils-event-emitter';
	import { numberToCurrencyString } from 'utils-shared/amount';

	import BonusCard from './BonusCard.svelte';
	import { stateBonus } from '../stateBonus.svelte';
	import type { EmitterEventModal } from '../types';

	type Props = {
		list: BetModeData[];
	};

	const props: Props = $props();
	const { eventEmitter } = getContextEventEmitter<EmitterEventModal>();
</script>

{#each props.list as betModeData}
	{#if betModeData.type !== 'default'}
		{@const cost = stateBet.betAmount * betModeData.costMultiplier}
		{@const disabled = stateBet.betAmount <= 0 || stateBet.balanceAmount < cost}
		<BonusCard image={betModeData.assets?.icon || undefined}>
			{#snippet title()}
				<div class="title">{betModeData.text.title}</div>
			{/snippet}

			{#snippet description()}
				{#if betModeData?.text?.description}
					<div class="description">{betModeData.text.description}</div>
				{/if}
			{/snippet}

			{#snippet price()}
				{@const level = Number(betModeData.assets?.volatility) || 0}
				{#if level > 0}
					<div class="volatility" aria-label="Volatility {level} of 5">
						<span>VOLATILITY</span>
						{#each [1, 2, 3, 4, 5] as step}
							<svg class:lit={step <= level} viewBox="0 0 12 16" width="9" height="12" aria-hidden="true">
								<path d="M6 0.5C7 4 11 6 11 10.2A5 5 0 0 1 1 10.2C1 7.6 2.6 6.6 3.4 4.6C4 6 4.6 6.6 5.2 6.8C5 4.4 5.2 2.4 6 0.5Z" />
							</svg>
						{/each}
					</div>
				{/if}
				<div class="price">
					<span class="multiplier">{betModeData.costMultiplier}x</span>
					<span>{numberToCurrencyString(cost)}</span>
				</div>
			{/snippet}

			{#snippet button()}
				<button
					class="buy"
					class:activate={betModeData.type === 'activate'}
					{disabled}
					onclick={() => {
						stateBonus.selectedBetModeKey = betModeData.mode;
						stateBonus.returnTo = 'buyBonus';
						eventEmitter.broadcast({ type: 'buyBonusConfirm' });
						eventEmitter.broadcast({ type: 'soundPressGeneral' });
					}}
				>
					{betModeData.text.button}
				</button>
			{/snippet}
		</BonusCard>
	{/if}
{/each}

<style lang="scss">
	.volatility {
		display: flex;
		justify-content: center;
		align-items: center;
		gap: 2.4px;
		font-weight: 700;
		font-size: 8.4px;
		letter-spacing: 0.12em;
		color: #cdbfae;

		span {
			margin-right: 4px;
		}

		svg {
			fill: #4a3a40;
		}

		svg.lit {
			fill: #ff9a2e;
			filter: drop-shadow(0 0 2px rgba(255, 90, 31, 0.8));
		}
	}

	.title {
		font-family: 'Cinzel', serif;
		font-weight: 900;
		font-size: 13.76px;
		line-height: 1;
		letter-spacing: 0.04em;
		text-align: center;
		white-space: nowrap;
		color: #ffd56b;
		text-shadow: 0 1px 0 #3a1408, 0 0 10px rgba(255, 90, 31, 0.55);
	}

	.description {
		font-size: 10.56px;
		line-height: 1.25;
		text-align: center;
		color: #e9dccf;
		white-space: pre-line;
	}

	.description:empty {
		display: none;
	}

	.price {
		display: flex;
		justify-content: center;
		align-items: baseline;
		gap: 7.2px;
		font-weight: 800;
		font-size: 16.8px;
		line-height: 1;
		color: #fff;
		white-space: nowrap;
	}

	.multiplier {
		font-size: 10.88px;
		font-weight: 700;
		letter-spacing: 0.06em;
		color: #ffc65a;
		border: 1px solid rgba(255, 198, 90, 0.6);
		border-radius: 999px;
		padding: 1.92px 6.4px;
	}

	.buy {
		font-family: 'Inter', sans-serif;
		font-weight: 800;
		font-size: 15.2px;
		letter-spacing: 0.08em;
		color: #2a1206;
		height: 40px;
		border: 0;
		border-radius: 999px;
		cursor: pointer;
		background: linear-gradient(#ffe7a3 0%, #ffc65a 45%, #e59a26 100%);
		box-shadow:
			0 0 0 2px #8a5412,
			0 4px 0 2px #5a330a,
			inset 0 2px 0 rgba(255, 255, 255, 0.55);
		transition:
			transform 0.08s ease,
			filter 0.15s ease;
	}

	.buy:hover:not(:disabled) {
		filter: brightness(1.08);
	}

	.buy:active:not(:disabled) {
		transform: translateY(3px);
		box-shadow:
			0 0 0 2px #8a5412,
			0 1px 0 2px #5a330a,
			inset 0 2px 0 rgba(255, 255, 255, 0.55);
	}

	.buy.activate {
		color: #fff;
		background: linear-gradient(#ff8a3c 0%, #ff5a1f 50%, #c2330c 100%);
		box-shadow:
			0 0 0 2px #ffc65a,
			0 4px 0 2px #6b1a06,
			inset 0 2px 0 rgba(255, 255, 255, 0.35);
	}

	.buy:disabled {
		cursor: not-allowed;
		filter: grayscale(1) brightness(0.6);
	}
</style>
