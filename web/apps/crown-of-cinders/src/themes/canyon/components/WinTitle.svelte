<script lang="ts">
	import { onMount, untrack } from 'svelte';
	import { Tween } from 'svelte/motion';
	import { cubicOut, quadIn } from 'svelte/easing';
	import * as PIXI from 'pixi.js';

	import { Container, Sprite } from 'pixi-svelte';

	import { getContext } from '../../../game/context';
	import GameText from '../../../components/GameText.svelte';

	// Coyote Canyon's big win sign. It drops in from above as if on two ropes, bounces once on them
	// and swings to rest. Each time the banner climbs a tier the sign turns over to show the new
	// title, and the turn sets it swinging again.
	type Props = { text: string; alias: string; y: number };

	const props: Props = $props();
	const context = getContext();
	const fall = new Tween(1); // 1 above the screen, 0 in place
	const face = new Tween(1); // height of the sign, 0 while it turns over
	const flash = new Tween(0);

	let shownText = $state(props.text);
	let shownAlias = $state(props.alias);
	let swing = $state(0);
	let kickAt = -10;
	let kick = 0;
	let clock = 0;
	let first = true;
	let token = 0;

	const bounce = (t: number) => {
		// falls, hits the end of the ropes, one small rebound
		if (t < 0.6) return (t / 0.6) ** 2;
		const u = (t - 0.6) / 0.4;
		return 1 - 0.12 * Math.sin(u * Math.PI) * (1 - u);
	};

	$effect(() => {
		const text = props.text;
		const alias = props.alias;
		untrack(async () => {
			const current = ++token;
			context.eventEmitter.broadcast({ type: 'soundOnce', name: 'sfx_bigwin_start', forcePlay: true });
			if (first) {
				first = false;
				shownText = text;
				shownAlias = alias;
				await fall.set(1, { duration: 0 });
				await fall.set(0, { duration: 520, easing: (t) => bounce(t) });
				if (current !== token) return;
				kickAt = clock;
				kick = 0.07;
				return;
			}
			await face.set(0, { duration: 110, easing: quadIn });
			if (current !== token) return;
			shownText = text;
			shownAlias = alias;
			flash.set(1, { duration: 0 }).then(() => flash.set(0, { duration: 480, easing: cubicOut }));
			kickAt = clock;
			kick = 0.11;
			face.set(1, { duration: 200, easing: (t) => 1 + 0.25 * Math.sin(t * Math.PI) * (1 - t) - (1 - t) ** 2 });
		});
	});

	onMount(() => {
		const tick = (ticker: PIXI.Ticker) => {
			clock += Math.min(ticker.deltaMS, 50) / 1000;
			const since = clock - kickAt;
			swing = since < 3 ? kick * Math.sin(since * 8.5) * Math.exp(-since * 2.4) : 0;
		};
		PIXI.Ticker.shared.add(tick);
		return () => {
			PIXI.Ticker.shared.remove(tick);
		};
	});
</script>

<!-- the sign turns about a point above itself, where the ropes are tied -->
<Container y={props.y - 300 - fall.current * 700} rotation={swing}>
	<Container y={300} scale={{ x: 1, y: Math.max(0.02, face.current) }}>
		<!-- plaque art is 1000 x 300 with the dark field in the middle -->
		<Sprite key="win_{shownAlias}.png" anchor={0.5} width={860} height={258} />
		<GameText anchor={0.5} y={24} size={shownText.length > 7 ? 70 : 80} text={shownText} letterSpacing={6} />
		{#if flash.current > 0}
			<Sprite key="win_{shownAlias}.png" anchor={0.5} width={860} height={258} blendMode="add" alpha={flash.current * 0.8} />
		{/if}
	</Container>
</Container>
