<script lang="ts">
	// STUB (scene worker owns this file). The game logo at its spot of the layout (../layout.ts):
	// the stacked lockup (logo, 1024 x 640) or the one-line lockup (logoWide, 1600 x 400).
	import { Sprite } from 'pixi-svelte';

	import { getContext } from '../../../game/context';
	import { LAYOUTS, type LayoutType } from '../layout';

	const context = getContext();
	const spot = $derived(LAYOUTS[context.stateLayoutDerived.layoutType() as LayoutType].logo);
</script>

{#if spot.wide}
	<Sprite key="logoWide" anchor={0.5} x={spot.x} y={spot.y} width={1600 * spot.scale} height={400 * spot.scale} />
{:else}
	<Sprite key="logo" anchor={0.5} x={spot.x} y={spot.y} width={1024 * spot.scale} height={640 * spot.scale} />
{/if}
