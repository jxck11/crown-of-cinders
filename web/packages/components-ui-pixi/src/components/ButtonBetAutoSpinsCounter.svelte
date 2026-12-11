<script lang="ts">
	import { Text, Graphics } from 'pixi-svelte';
	import { stateBet } from 'state-shared';

	import { UI_BASE_SIZE } from '../constants';
	import { UI_THEME } from '../theme';

	const fontSizeMultiplier = $derived.by(() => {
		if (stateBet.autoSpinsCounter === Infinity) return 3;
		if (stateBet.autoSpinsCounter > 99) return 1.5;
		if (stateBet.autoSpinsCounter > 9) return 2;
		return 2.4;
	});
</script>

{#if stateBet.autoSpinsCounter > 0}
	<Graphics
		draw={(g) => {
			g.circle(0, 0, UI_BASE_SIZE * 0.44).fill({ color: UI_THEME.panel });
		}}
	/>
	<Text
		anchor={0.5}
		text={stateBet.autoSpinsCounter === Infinity ? '∞' : stateBet.autoSpinsCounter}
		style={{
			fontFamily: 'Inter',
			fill: UI_THEME.emberHi,
			fontWeight: 'bold',
			fontSize: fontSizeMultiplier * UI_BASE_SIZE * 0.2,
		}}
	/>
{/if}
