<script lang="ts">
	import { Button, Popup } from 'components-shared';
	import { zIndex } from 'constants-shared/zIndex';
	import { stateModal } from 'state-shared';

	import BaseIcon from './BaseIcon.svelte';
	import BaseTitle from './BaseTitle.svelte';
	import BaseContent from './BaseContent.svelte';
	import BaseScrollable from './BaseScrollable.svelte';
	import BaseButtonWrap from './BaseButtonWrap.svelte';
	import BaseButtonContent from './BaseButtonContent.svelte';
	import BetMenuAmountToggle from './BetMenuAmountToggle.svelte';
	import BetMenuAmountGrid from './BetMenuAmountGrid.svelte';
	import { i18nDerived } from '../i18n/i18nDerived';

	const confirm = () => {
		stateModal.modal = null;
	};
	// a theme's skin may set <html data-bet-menu="instant">: a press on an amount chooses it and closes
	const instant = typeof document !== 'undefined' && document.documentElement.dataset.betMenu === 'instant';
</script>

{#if stateModal.modal?.name === 'betAmountMenu'}
	<Popup zIndex={zIndex.modal} onclose={() => (stateModal.modal = null)}>
		<BaseContent maxWidth="100%">
			<div class="panel">
			<BaseTitle>
				<span class="title">{i18nDerived.betMenu()}</span>
			</BaseTitle>
			<div class="rule"></div>
			<BaseScrollable type="column">
				<span class="hint">{i18nDerived.selectYourBet()}</span>
				<BetMenuAmountToggle />
				<BetMenuAmountGrid onpick={instant ? () => setTimeout(confirm, 220) : undefined} />
			</BaseScrollable>
			{#if !instant}
			<BaseButtonWrap type="full-width">
				<Button data-test="confirm-button" onclick={confirm}>
					<BaseIcon
						kind="primary"
						width="100%"
						height="3rem"
						background="linear-gradient(180deg, #ffe08a 0%, #f2a93b 55%, #c9781c 100%)"
						border="1.5px solid #fff1c2"
					/>
					<BaseButtonContent>
						<span class="confirm">{i18nDerived.confirm()}</span>
					</BaseButtonContent>
				</Button>
			</BaseButtonWrap>
			{/if}
			</div>
		</BaseContent>
	</Popup>
{/if}

<style lang="scss">
	.panel {
		display: flex;
		flex-direction: column;
		align-items: center;
		gap: 0.9rem;
		padding: 1.4rem 1.4rem 1.5rem;
		border-radius: 18px;
		border: 1.5px solid rgba(255, 198, 90, 0.65);
		background:
			radial-gradient(120% 70% at 50% 0%, rgba(255, 122, 42, 0.22), transparent 60%),
			linear-gradient(180deg, #2b1220 0%, #140810 100%);
		box-shadow:
			0 0 0 4px rgba(20, 8, 16, 0.85),
			0 0 0 5px rgba(255, 198, 90, 0.25),
			0 18px 50px rgba(0, 0, 0, 0.6),
			inset 0 1px 0 rgba(255, 230, 170, 0.25);
	}

	.title {
		font-family: 'Cinzel', serif;
		font-weight: 800;
		font-size: 1.45rem;
		letter-spacing: 0.14em;
		background: linear-gradient(180deg, #fff3c4 0%, #ffc65a 50%, #d9822b 100%);
		-webkit-background-clip: text;
		background-clip: text;
		color: transparent;
		filter: drop-shadow(0 2px 0 rgba(0, 0, 0, 0.6));
	}

	.rule {
		width: 70%;
		height: 1px;
		background: linear-gradient(90deg, transparent, rgba(255, 198, 90, 0.8), transparent);
	}

	.hint {
		font-size: 0.72rem;
		font-weight: 700;
		letter-spacing: 0.22em;
		color: #d9b98a;
	}

	.confirm {
		font-family: 'Cinzel', serif;
		font-size: 1.1rem;
		font-weight: 800;
		letter-spacing: 0.16em;
		color: #2a1206;
	}
</style>
