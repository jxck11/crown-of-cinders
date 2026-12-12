<script lang="ts">
	import { untrack } from 'svelte';
	import { Tween } from 'svelte/motion';
	import { backOut, cubicOut } from 'svelte/easing';

	import { Container, Sprite } from 'pixi-svelte';

	import { getContext } from '../game/context';
	import GameText from './GameText.svelte';

	type Props = { text: string; alias: string; y: number };

	const props: Props = $props();
	const context = getContext();
	const scale = new Tween(0.5);
	const flash = new Tween(0);

	// the plaque slams in each time the banner climbs to the next tier
	$effect(() => {
		props.text;
		untrack(async () => {
			context.eventEmitter.broadcast({ type: 'soundOnce', name: 'sfx_bigwin_start', forcePlay: true });
			flash.set(1, { duration: 0 }).then(() => flash.set(0, { duration: 520, easing: cubicOut }));
			await scale.set(1.9, { duration: 0 });
			await scale.set(0.94, { duration: 170, easing: cubicOut });
			scale.set(1, { duration: 260, easing: backOut });
		});
	});
</script>

<Container y={props.y} scale={scale.current}>
	<!-- plaque art is 1000 x 300 with the dark field in the middle -->
	<Sprite key="win_{props.alias}.png" anchor={0.5} width={860} height={258} />
	<GameText anchor={0.5} y={24} size={props.text.length > 7 ? 70 : 80} text={props.text} letterSpacing={6} />
	{#if flash.current > 0}
		<Sprite key="win_{props.alias}.png" anchor={0.5} width={860} height={258} blendMode="add" alpha={flash.current} />
		<Sprite key="flare.png" anchor={0.5} blendMode="add" alpha={flash.current} width={900 + 500 * (1 - flash.current)} height={420} />
	{/if}
</Container>
