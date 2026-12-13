<script lang="ts">
	import type { Snippet } from 'svelte';
	import { Tween } from 'svelte/motion';
	import { backOut, cubicIn } from 'svelte/easing';

	import { Container, Sprite } from 'pixi-svelte';

	// A slab of basalt with moss on its corners, set down with a small bounce and lifted away again.
	// Sizes inside are the slab's own pixels (460 x 280, or 620 x 200 for the wide one), from its middle.
	type Props = { show: boolean; x: number; y: number; scale: number; wide?: boolean; children: Snippet };
	const props: Props = $props();
	const grow = new Tween(0);
	$effect(() => {
		if (props.show) grow.set(1, { duration: 320, easing: backOut });
		else grow.set(0, { duration: 160, easing: cubicIn });
	});
</script>

{#if grow.current > 0.01}
	<Container x={props.x} y={props.y} scale={props.scale * (0.6 + 0.4 * grow.current)} alpha={Math.min(1, grow.current * 1.6)}>
		<Sprite key={props.wide ? 'g_slab_wide.png' : 'g_slab.png'} anchor={0.5} />
		{@render props.children()}
	</Container>
{/if}
