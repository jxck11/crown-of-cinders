<script lang="ts">
	import { Text, type TextProps } from 'pixi-svelte';

	import { FONT_FAMILY, COLORS } from '../game/constants';

	type Props = Omit<TextProps, 'style'> & {
		size: number;
		fill?: number;
		glow?: number;
		strokeWidth?: number;
		letterSpacing?: number;
		wordWrapWidth?: number;
	};

	const { size, fill, glow, strokeWidth, letterSpacing, wordWrapWidth, ...textProps }: Props = $props();
</script>

<Text
	{...textProps}
	style={{
		fontFamily: FONT_FAMILY,
		fontWeight: '900',
		fontSize: size,
		align: 'center',
		letterSpacing: letterSpacing ?? 2,
		fill: fill ?? COLORS.gold,
		stroke: { color: COLORS.stroke, width: strokeWidth ?? Math.max(4, size * 0.12), join: 'round' },
		dropShadow: { color: glow ?? COLORS.crimson, alpha: 0.75, blur: size * 0.3, distance: 0 },
		wordWrap: !!wordWrapWidth,
		wordWrapWidth,
	}}
/>
