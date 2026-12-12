<script lang="ts">
	import { onMount } from 'svelte';
	import * as PIXI from 'pixi.js';

	import { getContextParent } from 'pixi-svelte';

	import { kingStage } from './AshKing.svelte';

	// A higher layer the Ash King can be drawn on. 'over' sits above the board, so on wide screens
	// his sceptre can reach across the frame. 'front' sits above the dark overlay of the big win
	// banner, so he roars over it in full colour instead of being dimmed behind it.
	type Props = { level?: 'front' | 'over' };
	const props: Props = $props();
	const level = props.level ?? 'front';

	const layer = new PIXI.Container();
	getContextParent().addToParent(layer);

	onMount(() => {
		kingStage[level] = layer;
		return () => {
			if (kingStage[level] === layer) kingStage[level] = null;
		};
	});
</script>
