<script lang="ts" module>
	export type EmitterEventTransition = { type: 'transition' };
</script>

<script lang="ts">
	import { Tween } from 'svelte/motion';
	import { cubicIn, cubicOut } from 'svelte/easing';

	import { CanvasSizeRectangle } from 'components-layout';

	import { getContext } from '../game/context';

	const context = getContext();
	const cover = new Tween(0);

	// A wash of fire covers the screen. The promise resolves while the screen is covered,
	// so the scene behind can change before it clears.
	context.eventEmitter.subscribeOnMount({
		transition: async () => {
			await cover.set(1, { duration: 380, easing: cubicIn });
			cover.set(0, { duration: 600, easing: cubicOut });
		},
	});
</script>

{#if cover.current > 0}
	<CanvasSizeRectangle backgroundColor={0xff7a2a} backgroundAlpha={cover.current} />
	<CanvasSizeRectangle backgroundColor={0xfff3be} backgroundAlpha={cover.current * cover.current * 0.6} />
{/if}
