<script lang="ts">
	import { Popup } from 'components-shared';
	import { numberToCurrencyString } from 'utils-shared/amount';
	import { zIndex } from 'constants-shared/zIndex';
	import { stateBet, stateModal, stateUi, INFINITY_MARK } from 'state-shared';
	import { getContextEventEmitter } from 'utils-event-emitter';

	import BaseContent from './BaseContent.svelte';
	import { stateBonus, stateBonusDerived } from '../stateBonus.svelte';
	import { i18nDerived } from '../i18n/i18nDerived';
	const modalWords = i18nDerived;
	import type { EmitterEventModal } from '../types';

	const { eventEmitter } = getContextEventEmitter<EmitterEventModal>();

	const confirm = () => {
		stateBet.activeBetModeKey = stateBonus.selectedBetModeKey;

		if (stateBonusDerived.selectedBetModeData().type === 'buy') {
			eventEmitter.broadcast({ type: 'bet' });
		}

		if (stateBonusDerived.selectedBetModeData().type === 'activate') {
			stateUi.autoSpinsLossLimitText = INFINITY_MARK;
			stateUi.autoSpinsSingleWinLimitText = INFINITY_MARK;
		}
	};
</script>

{#if stateModal.modal?.name === 'buyBonusConfirm'}
	{@const data = stateBonusDerived.selectedBetModeData()}
	{@const cost = stateBet.betAmount * data.costMultiplier}
	{@const poor = cost <= 0 || cost > stateBet.balanceAmount}
	<Popup zIndex={zIndex.dialog} onclose={() => (stateModal.modal = stateBonus.returnTo ? { name: stateBonus.returnTo } : null)}>
		<BaseContent maxWidth="500px">
			<div class="panel">
				{#if data.assets?.icon}
					<img class="art" src={data.assets.icon} alt="" draggable="false" />
				{/if}
				<div class="title">{data.text.title}</div>
				<div class="dialog">{data.text.dialog}</div>
				<div class="price"><span class="times">{data.costMultiplier}x</span> {numberToCurrencyString(cost)}</div>
				{#if poor}
					<div class="poor" role="alert">{modalWords.insufficientFunds()}</div>
				{/if}
				<button
					class="confirm"
					data-test="confirm-button"
					disabled={poor}
					onclick={() => {
						confirm();
						eventEmitter.broadcast({ type: 'soundPressGeneral' });
						stateModal.modal = null;
					}}
				>
					{i18nDerived.confirm()} <span class="cost">{numberToCurrencyString(cost)}</span>
				</button>
			</div>
		</BaseContent>
	</Popup>
{/if}

<style lang="scss">
	.panel {
		box-sizing: border-box;
		display: flex;
		flex-direction: column;
		align-items: center;
		gap: 12.8px;
		width: min(86vw, 380px);
		padding: 22.4px 22.4px 25.6px;
		border-radius: 16px;
		border: 2px solid #ffc65a;
		background: linear-gradient(#22101f, #0c050b);
		box-shadow:
			0 12px 40px rgba(0, 0, 0, 0.7),
			inset 0 0 0 4px rgba(0, 0, 0, 0.35);
		text-align: center;
	}

	.art {
		width: 150px;
		aspect-ratio: 420 / 370;
		object-fit: cover;
		object-position: top;
		-webkit-mask-image: linear-gradient(#000 70%, transparent 100%);
		mask-image: linear-gradient(#000 70%, transparent 100%);
		user-select: none;
	}

	.title {
		font-family: 'Cinzel', serif;
		font-weight: 900;
		font-size: 24px;
		letter-spacing: 0.05em;
		color: #ffd56b;
		text-shadow: 0 2px 0 #3a1408, 0 0 14px rgba(255, 90, 31, 0.6);
	}

	.dialog {
		font-size: 14.4px;
		line-height: 1.4;
		color: #e9dccf;
	}

	.price {
		font-size: 25.6px;
		font-weight: 800;
		color: #fff;
	}

	.confirm {
		font-family: 'Inter', sans-serif;
		font-weight: 800;
		font-size: 16px;
		letter-spacing: 0.1em;
		color: #2a1206;
		width: 100%;
		height: 48px;
		border: 0;
		border-radius: 999px;
		cursor: pointer;
		background: linear-gradient(#ffe7a3 0%, #ffc65a 45%, #e59a26 100%);
		box-shadow:
			0 0 0 2px #8a5412,
			0 4px 0 2px #5a330a,
			inset 0 2px 0 rgba(255, 255, 255, 0.55);
	}

	.times {
		font-size: 0.6em;
		color: #ffc65a;
	}

	.poor {
		font-size: 12px;
		line-height: 1.3;
		color: #ffb0a0;
	}

	.confirm:disabled {
		cursor: not-allowed;
		filter: grayscale(1) brightness(0.6);
	}

	.confirm:hover:not(:disabled) {
		filter: brightness(1.08);
	}

	.confirm:active {
		transform: translateY(3px);
	}
</style>
