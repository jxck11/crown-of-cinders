<script lang="ts" module>
	import { FillGradient } from 'pixi.js';

	// lettering is cast gold: pale at the top, deep amber at the foot, with a bright seam through the middle
	const GOLD = new FillGradient({
		type: 'linear',
		start: { x: 0, y: 0 },
		end: { x: 0, y: 1 },
		textureSpace: 'local',
		colorStops: [
			{ offset: 0, color: 0xfff8d2 },
			{ offset: 0.38, color: 0xffd34a },
			{ offset: 0.52, color: 0xfff3be },
			{ offset: 0.6, color: 0xffb020 },
			{ offset: 1, color: 0xc96a10 },
		],
	});
</script>

<script lang="ts">
	import { Text, type TextProps } from 'pixi-svelte';

	import { THEME } from '$theme';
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
		fontSize: size * THEME.fontScale,
		align: 'center',
		letterSpacing: letterSpacing ?? 2,
		fill: fill ?? GOLD,
		stroke: { color: COLORS.stroke, width: strokeWidth ?? Math.max(4, size * 0.12), join: 'round' },
		dropShadow: { color: glow ?? COLORS.crimson, alpha: 0.75, blur: size * 0.3, distance: 0 },
		wordWrap: !!wordWrapWidth,
		wordWrapWidth,
	}}
/>
