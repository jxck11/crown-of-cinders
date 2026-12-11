<script lang="ts">
	import { untrack } from 'svelte';
	import { Tween } from 'svelte/motion';
	import { backOut } from 'svelte/easing';

	import { getContext } from '../game/context';
	import GameText from './GameText.svelte';

	type Props = { text: string; y: number };

	const props: Props = $props();
	const context = getContext();
	const scale = new Tween(0.5);

	// pops each time the banner climbs to the next tier
	$effect(() => {
		props.text;
		untrack(async () => {
			context.eventEmitter.broadcast({ type: 'soundOnce', name: 'sfx_bigwin_start', forcePlay: true });
			await scale.set(0.5, { duration: 0 });
			scale.set(1, { duration: 420, easing: backOut });
		});
	});
</script>

<GameText
	anchor={0.5}
	y={props.y}
	size={props.text.length > 7 ? 92 : 110}
	scale={scale.current}
	text={props.text}
	letterSpacing={6}
/>
