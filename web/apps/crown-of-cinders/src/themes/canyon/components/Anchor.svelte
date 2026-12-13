<script lang="ts">
	import * as PIXI from 'pixi.js';

	import { getContextParent } from 'pixi-svelte';

	// An empty container placed wherever this tag sits, handed back so hand-built effects can be
	// hung on it.
	type Props = { onready: (node: PIXI.Container) => void };
	const props: Props = $props();
	const node = new PIXI.Container();
	getContextParent().addToParent(node);
	props.onready(node);
</script>
