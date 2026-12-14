<script lang="ts">
	// Puts a ready-made Pixi display object into the pixi-svelte tree at this point (the owner destroys it).
	import { onDestroy } from 'svelte';
	import type * as PIXI from 'pixi.js';

	import { getContextParent } from 'pixi-svelte';

	type Props = { node: PIXI.Container };
	const props: Props = $props();
	const node = props.node;
	getContextParent().addToParent(node);
	onDestroy(() => node.parent?.removeChild(node));
</script>
