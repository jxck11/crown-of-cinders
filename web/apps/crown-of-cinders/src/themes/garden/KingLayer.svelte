<script lang="ts">
	import { onMount } from 'svelte';
	import * as PIXI from 'pixi.js';

	import { getContextParent } from 'pixi-svelte';

	import { kingStage } from './King.svelte';

	// A higher layer the Ash King can use, see King.svelte.
	type Props = { level: 'front' | 'over' };
	const props: Props = $props();
	const level = props.level;

	const layer = new PIXI.Container();
	getContextParent().addToParent(layer);

	onMount(() => {
		kingStage[level] = layer;
		return () => {
			if (kingStage[level] === layer) kingStage[level] = null;
		};
	});
</script>
