<script lang="ts">
	import { stateBet, stateConfig } from 'state-shared';
	import { OptionsToggle } from 'components-shared';
	import { getContextEventEmitter } from 'utils-event-emitter';
	import { numberToCurrencyString } from 'utils-shared/amount';

	import type { EmitterEventModal } from '../types';
	import { i18nDerived } from '../i18n/i18nDerived';

	const { eventEmitter } = getContextEventEmitter<EmitterEventModal>();

</script>

<OptionsToggle
	value={stateBet.betAmount}
	options={stateConfig.betAmountOptions}
	onchange={(value) => {
		stateBet.betAmount = value;
		eventEmitter.broadcast({ type: 'soundPressGeneral' });
	}}
>
	{#snippet children({ disabledDown, disabledUp, toggleDown, toggleUp })}
		<div class="toggle-wrap">
			<button class="step" data-test="down-button" disabled={disabledDown} onclick={toggleDown} aria-label="Lower bet">−</button>
			<div class="readout">
				<span class="caption">{i18nDerived.bet()}</span>
				<span class="amount">{numberToCurrencyString(stateBet.betAmount)}</span>
			</div>
			<button class="step" data-test="up-button" disabled={disabledUp} onclick={toggleUp} aria-label="Raise bet">+</button>
		</div>
	{/snippet}
</OptionsToggle>

<style lang="scss">
	.toggle-wrap {
		display: flex;
		flex-direction: row;
		align-items: center;
		gap: 12px;
	}

	.readout {
		display: flex;
		flex-direction: column;
		align-items: center;
		min-width: 120px;
		padding: 5.6px 16px;
		border: 1px solid rgba(255, 198, 90, 0.5);
		border-radius: 999px;
		background: rgba(0, 0, 0, 0.4);
	}

	.caption {
		font-size: 9.6px;
		font-weight: 700;
		letter-spacing: 0.25em;
		color: #ffc65a;
	}

	.amount {
		font-size: 20px;
		font-weight: 800;
		line-height: 1.1;
		color: #fff;
	}

	.step {
		width: 41.6px;
		height: 41.6px;
		border-radius: 50%;
		border: 2px solid #ffc65a;
		background: #160a14;
		color: #ffc65a;
		font-size: 25.6px;
		font-weight: 600;
		line-height: 1;
		cursor: pointer;
		display: inline-flex;
		align-items: center;
		justify-content: center;
		padding: 0 0 2.4px;
	}

	.step:hover:not(:disabled) {
		background: #34182a;
	}

	.step:disabled {
		cursor: not-allowed;
		border-color: #6a5f66;
		color: #6a5f66;
	}
</style>
