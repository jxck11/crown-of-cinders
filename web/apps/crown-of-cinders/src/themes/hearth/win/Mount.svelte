<script lang="ts">
	// Puts a hand-built Pixi object into the pixi-svelte tree at this place. The object lives as long
	// as the component that made it; its children are destroyed with it.
	import { onDestroy } from 'svelte';
	import type * as PIXI from 'pixi.js';

	import { getContextParent } from 'pixi-svelte';

	type Props = { object: PIXI.Container };
	const props: Props = $props();
	const object = props.object;
	getContextParent().addToParent(object);
	onDestroy(() => object.removeChildren().forEach((child) => child.destroy({ children: true })));
</script>
