<script lang="ts">
	import { Text } from 'pixi-svelte';

	import UiSprite from './UiSprite.svelte';
	import { UI_THEME } from '../theme';

	type Props = {
		label: string;
		value: string;
		tiled?: boolean;
		stacked?: boolean;
	};

	const props: Props = $props();

	const labelStyle = {
		fontFamily: 'Inter',
		fontWeight: '700',
		fontSize: 26,
		letterSpacing: 5,
		fill: UI_THEME.caption,
	} as const;

	const valueStyle = {
		fontFamily: 'Inter',
		fontWeight: '800',
		fontSize: 46,
		fill: UI_THEME.text,
	} as const;

	// long amounts (crypto, big balances) shrink to stay inside their slot
	const VALUE_CHAR_WIDTH = 27.5;
	const MAX_VALUE_WIDTH = 290;
	const fitScale = $derived(Math.min(1, MAX_VALUE_WIDTH / (props.value.length * VALUE_CHAR_WIDTH)));
</script>

<!-- Stacked: caption over value, centred on x, 100 tall from y = 0 -->
{#if props.stacked}
	{#if props.tiled}
		<UiSprite
			y={-8}
			anchor={{ x: 0.5, y: 0 }}
			key="base_ticker"
			width={Math.min(340, Math.max(250, props.value.length * 29 + 70))}
			height={116}
		/>
	{/if}
	<Text anchor={{ x: 0.5, y: 0 }} text={props.label.toUpperCase()} style={labelStyle} y={6} />
	<Text
		anchor={{ x: 0.5, y: 0.5 }}
		text={props.value}
		style={valueStyle}
		y={68}
		scale={fitScale}
	/>
{:else}
	<Text anchor={{ x: 0, y: 0.5 }} text={props.label.toUpperCase()} style={labelStyle} />
	<Text anchor={{ x: 1, y: 0.5 }} text={props.value} style={valueStyle} x={450} scale={fitScale} />
{/if}
