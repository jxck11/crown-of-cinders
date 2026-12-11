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
