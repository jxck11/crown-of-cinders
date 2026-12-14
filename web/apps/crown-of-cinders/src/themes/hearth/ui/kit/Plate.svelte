<script lang="ts">
	// Round secondary button (ui_plate_*) or octagonal stepper (ui_step_*) with one icon of the set,
	// an optional caption under it and an optional lit state for toggles that are ON.
	import type { Snippet } from 'svelte';
	import { Container, Sprite, Text } from 'pixi-svelte';

	import Tap from './Tap.svelte';
	import { INK, label as labelStyle } from './style';

	type Props = {
		x: number;
		y: number;
		size: number; // frame size in units (the disc is about 82% of it)
		art?: 'plate' | 'step';
		icon: string; // ui_icon_<icon>.png
		iconLit?: string;
		active?: boolean;
		disabled?: boolean;
		repeat?: boolean;
		caption?: string;
		captionSize?: number;
		captionFill?: number;
		hideIcon?: boolean;
		onpress: () => void;
		children?: Snippet;
	};
	const props: Props = $props();
	const art = $derived(props.art ?? 'plate');
</script>

<Tap x={props.x} y={props.y} width={props.size} height={props.size} disabled={props.disabled} repeat={props.repeat} onpress={props.onpress}>
	{#snippet children({ hovered, pressed })}
		{@const state = props.disabled ? 'disabled' : pressed ? 'pressed' : props.active && art === 'plate' ? 'active' : hovered ? 'hover' : 'idle'}
		{#if props.active && !props.disabled}
			<Sprite key="fx_glow.png" anchor={0.5} width={props.size * 1.5} height={props.size * 1.5} tint={INK.ember} alpha={0.5} blendMode="add" />
		{/if}
		<Sprite key={`ui_${art}_${state}.png`} anchor={0.5} width={props.size} height={props.size} />
		{#if !props.hideIcon}
			<Sprite
				key={`ui_icon_${props.active && props.iconLit ? props.iconLit : props.icon}.png`}
				anchor={0.5}
				y={pressed ? props.size * 0.015 : 0}
				width={props.size * 0.44}
				height={props.size * 0.44}
				alpha={props.disabled ? 0.35 : 1}
			/>
		{/if}
		{@render props.children?.()}
	{/snippet}
</Tap>
{#if props.caption}
	<Container x={props.x} y={props.y + props.size * 0.5 + (props.captionSize ?? 16) * 0.42}>
		<Text
			anchor={{ x: 0.5, y: 0 }}
			text={props.caption}
			alpha={props.disabled ? 0.5 : 1}
			style={{ ...labelStyle(props.captionSize ?? 16, props.captionFill ?? (props.active ? INK.gold : INK.dim)), align: 'center', lineHeight: (props.captionSize ?? 16) * 1.05 }}
		/>
	</Container>
{/if}
