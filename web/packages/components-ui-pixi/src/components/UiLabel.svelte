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
</script>

<!-- Stacked: caption over value, centred on x, 100 tall from y = 0 -->
{#if props.stacked}
	{#if props.tiled}
		<UiSprite
			y={-8}
			anchor={{ x: 0.5, y: 0 }}
			key="base_ticker"
			width={Math.max(250, props.value.length * 29 + 70)}
			height={116}
		/>
	{/if}
	<Text anchor={{ x: 0.5, y: 0 }} text={props.label.toUpperCase()} style={labelStyle} y={6} />
	<Text anchor={{ x: 0.5, y: 0 }} text={props.value} style={valueStyle} y={40} />
{:else}
	<Text anchor={{ x: 0, y: 0.5 }} text={props.label.toUpperCase()} style={labelStyle} />
	<Text anchor={{ x: 1, y: 0.5 }} text={props.value} style={valueStyle} x={450} />
{/if}
