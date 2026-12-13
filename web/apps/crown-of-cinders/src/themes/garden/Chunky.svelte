<script lang="ts">
	import { Container, Text } from 'pixi-svelte';

	import { INKS, PAL, type Ink } from './kit';

	// Fat picture-book lettering: a graded fill with a coloured edge, on a deep outline that drops
	// a little below it like a sticker's shadow.
	type Props = {
		text: string;
		size: number;
		x?: number;
		y?: number;
		scale?: number;
		alpha?: number;
		rotation?: number;
		ink?: Ink;
		anchor?: number | { x: number; y: number };
		wordWrapWidth?: number;
		letterSpacing?: number;
		lineHeight?: number;
	};

	const { text, size, x = 0, y = 0, scale = 1, alpha = 1, rotation = 0, ink = 'fire', anchor = 0.5, wordWrapWidth, letterSpacing = 1, lineHeight }: Props = $props();
	const shared = $derived({
		fontFamily: 'Titan One',
		fontSize: size,
		align: 'center' as const,
		letterSpacing,
		lineHeight: lineHeight ?? size * 1.16,
		wordWrap: !!wordWrapWidth,
		wordWrapWidth,
		padding: size * 0.45,
	});
</script>

<Container {x} {y} {scale} {alpha} {rotation}>
	<Text
		{text}
		{anchor}
		y={size * 0.075}
		style={{ ...shared, fill: PAL.deep, stroke: { color: PAL.deep, width: size * 0.34, join: 'round' } }}
	/>
	<Text
		{text}
		{anchor}
		style={{ ...shared, fill: INKS[ink].fill, stroke: { color: INKS[ink].edge, width: size * 0.13, join: 'round' } }}
	/>
</Container>
