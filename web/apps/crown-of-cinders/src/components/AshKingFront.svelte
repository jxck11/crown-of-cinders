<script lang="ts">
	import { onMount } from 'svelte';
	import * as PIXI from 'pixi.js';

	import { getContextParent } from 'pixi-svelte';

	import { kingStage } from './AshKing.svelte';

	// A layer above the big win overlay. While it exists the Ash King is drawn here, so he roars
	// over the banner in full colour instead of being dimmed behind it.
	const layer = new PIXI.Container();
	getContextParent().addToParent(layer);

	onMount(() => {
		kingStage.front = layer;
		return () => {
			if (kingStage.front === layer) kingStage.front = null;
		};
	});
</script>
