<script lang="ts">
	import { OptionsGrid } from 'components-shared';
	import { getContextLayout } from 'utils-layout';
	import { stateBet, stateConfig } from 'state-shared';
	import { numberToCurrencyString } from 'utils-shared/amount';

	import BaseIcon from './BaseIcon.svelte';
	import BaseButtonContent from './BaseButtonContent.svelte';
	import { i18nDerived } from '../i18n/i18nDerived';

	const props: { onpick?: () => void } = $props();
	const { stateLayoutDerived } = getContextLayout();
	const count = $derived(stateLayoutDerived.layoutType() === 'landscape' ? 15 : 18);
	const options = $derived(
		[
			...stateConfig.betMenuOptions.slice(0, count - 1),
			...stateConfig.betMenuOptions.slice(-1),
		].filter((value, index, array) => array.indexOf(value) === index),
	); //always includes last, and without duplicate

	const isMaxValue = (value: number) => value === options[options.length - 1];
	// amounts follow the currency (no decimals for yen, six for bitcoin); large ones are shortened
	const formatValue = (value: number) => {
		if (Math.abs(value) > 999999) return `${numberToCurrencyString(Math.abs(value) / 1000000)}M`.replace(/^(.*?)( [A-Z]+)M$/, '$1M$2');
		if (Math.abs(value) > 9999) return `${numberToCurrencyString(Math.abs(value) / 1000)}K`.replace(/^(.*?)( [A-Z]+)K$/, '$1K$2');
		return numberToCurrencyString(Math.abs(value));
	};
</script>

<OptionsGrid
	value={stateBet.betAmount}
	{options}
	onchange={(value) => {
		stateBet.betAmount = value;
		props.onpick?.();
	}}
>
	{#snippet option({ option })}
		<BaseIcon
			kind="chip"
			selected={option === stateBet.betAmount}
			width="100%"
			height="2.4rem"
			background={option === stateBet.betAmount
				? 'linear-gradient(180deg, #ffe08a 0%, #f2a93b 55%, #c9781c 100%)'
				: 'linear-gradient(180deg, #2a1420 0%, #150a12 100%)'}
			border={option === stateBet.betAmount ? '1.5px solid #fff1c2' : '1.5px solid rgba(255, 198, 90, 0.38)'}
		/>
		<BaseButtonContent>
			<span
				style="font-size: 1rem; font-weight: 700; color: {option === stateBet.betAmount
					? '#2a1206'
					: '#f6e3bd'};">{isMaxValue(option) ? i18nDerived.max() : formatValue(option)}</span
			>
		</BaseButtonContent>
	{/snippet}
</OptionsGrid>
