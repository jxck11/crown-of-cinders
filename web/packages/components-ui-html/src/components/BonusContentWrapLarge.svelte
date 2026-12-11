<script lang="ts">
	import type { Snippet } from 'svelte';

	import { getContextLayout } from 'utils-layout';
	import { resizeObserver, type ContentRect } from 'utils-resize-observer';

	import { i18nDerived } from '../i18n/i18nDerived';

	type Props = {
		maxListLength?: number;
		betAmount: Snippet;
		bonusCardsActivate: Snippet;
		bonusCardsBuy: Snippet;
	};

	const props: Props = $props();

	const { stateLayoutDerived } = getContextLayout();

	let contentRect = $state({ width: 0, height: 0, left: 0, top: 0 } as ContentRect);

	// One block for every screen: heading, the cards, the bet stepper. Two columns on upright phones,
	// one row everywhere else, and the whole block is scaled to fit the screen.
	const portrait = $derived(stateLayoutDerived.layoutType() === 'portrait');
	const scale = $derived.by(() => {
		const { width, height } = stateLayoutDerived.canvasSizes();
		if (!contentRect?.width || !contentRect?.height) return 1;
		const fit = Math.min((width - (portrait ? 24 : 110)) / contentRect.width, (height - (portrait ? 120 : 40)) / contentRect.height);
		return Math.max(0.2, Math.min(fit, 1.3));
	});
</script>

<div class="fit" style="transform: translate(-50%, -50%) scale({scale});">
	<div class="block" use:resizeObserver={(value) => (contentRect = value)}>
		<div class="heading">{i18nDerived.buyBonus()}</div>

		<div class="cards" class:portrait>
			{@render props.bonusCardsActivate()}
			{@render props.bonusCardsBuy()}
		</div>

		{@render props.betAmount()}
	</div>
</div>

<style lang="scss">
	.fit {
		position: absolute;
		left: 50%;
		top: 50%;
		transform-origin: center center;
		z-index: 3;
	}

	.block {
		display: flex;
		flex-direction: column;
		align-items: center;
		gap: 14px;
		width: max-content;
		padding: 4px 8px;
	}

	.heading {
		font-family: 'Cinzel', serif;
		font-weight: 900;
		font-size: 30px;
		line-height: 1;
		letter-spacing: 0.08em;
		color: #ffd56b;
		white-space: nowrap;
		text-shadow:
			0 2px 0 #3a1408,
			0 0 18px rgba(255, 90, 31, 0.6);
	}

	.cards {
		display: grid;
		grid-auto-flow: column;
		grid-auto-columns: 210px;
		gap: 16px;

		&.portrait {
			grid-auto-flow: row;
			grid-template-columns: repeat(2, 210px);
		}
	}
</style>
