<script lang="ts">
	// Readout plaque (ui_readout, 3-slice): a caps label over the engraved line and the value under it.
	// The value shrinks to fit before it would ever clip (long currencies, big balances).
	// onpress makes it a button (the bet readout opens the bet menu).
	import { Container, Text } from 'pixi-svelte';

	import Slice from './Slice.svelte';
	import Tap from './Tap.svelte';
	import { INK, label as labelStyle, value as valueStyle } from './style';

	type Props = {
		x: number;
		y: number;
		width: number;
		height: number;
		label: string;
		value: string;
		fill?: number;
		punch?: number; // scale of the value (pulse on change)
		disabled?: boolean;
		onpress?: () => void;
	};
	const props: Props = $props();
	const k = $derived(props.height / 128);
	const labelSize = $derived(props.height * 0.235);
	const valueSize = $derived(props.height * 0.4);
	const inner = $derived(props.width - 50 * k * 2);
	let valueWidth = $state(1);
	let labelWidth = $state(1);
	const fit = $derived(Math.min(1, inner / valueWidth));
	const labelFit = $derived(Math.min(1, (inner - 8 * k) / labelWidth));
</script>

{#snippet face(pressed: boolean, hovered: boolean)}
	<Slice key="ui_readout.png" width={props.width} height={props.height} slice={[72, 0, 72, 0]} {k} tint={pressed ? 0xc8c8c8 : hovered ? 0xfff0d8 : 0xffffff} />
	<Container y={(33 - 64) * k} scale={labelFit}>
		<Text anchor={0.5} text={props.label.toUpperCase()} style={labelStyle(labelSize)} onresize={(sizes) => (labelWidth = sizes.width || 1)} />
	</Container>
	<Container y={(84 - 64) * k} scale={(props.punch ?? 1) * fit}>
		<Text anchor={0.5} text={props.value} style={valueStyle(valueSize, props.fill ?? INK.bone)} onresize={(sizes) => (valueWidth = sizes.width || 1)} />
	</Container>
{/snippet}

{#if props.onpress}
	<Tap x={props.x} y={props.y} width={props.width} height={props.height} disabled={props.disabled} squash={0.96} onpress={props.onpress}>
		{#snippet children({ hovered, pressed })}
			{@render face(pressed, hovered)}
		{/snippet}
	</Tap>
{:else}
	<Container x={props.x} y={props.y}>
		{@render face(false, false)}
	</Container>
{/if}
