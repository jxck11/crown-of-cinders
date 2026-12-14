<script lang="ts">
	// STUB (scene worker owns this file). The loading page: studio mark, then the logo and the bar,
	// then "press to continue" (that press also unlocks the browser's audio), then onloaded().
	// Background.svelte is already drawn behind this page. Tests hold the page with
	// globalThis.__HOLD_LOADING__ = 0..1 (progress shown) and skip the splash with __SKIP_SPLASH__.
	import { onMount } from 'svelte';
	import { Container, Graphics, Rectangle, Sprite, Text } from 'pixi-svelte';
	import { FadeContainer } from 'components-pixi';

	import { getContext } from '../../../game/context';
	import Press from '../ui/Press.svelte';
	import { PAL, small } from '../palette';

	type Props = { onloaded: () => void };
	const props: Props = $props();
	const context = getContext();

	const hooks = globalThis as { __HOLD_LOADING__?: number; __SKIP_SPLASH__?: boolean };
	const hold = hooks.__HOLD_LOADING__;
	const SPLASH_MS = hooks.__SKIP_SPLASH__ ? 0 : 2000;
	const MIN_FILL_MS = hooks.__SKIP_SPLASH__ ? 0 : 1200;

	const canvas = $derived(context.stateLayoutDerived.canvasSizes());
	const upright = $derived(canvas.height > canvas.width * 1.1);
	const page = $derived(upright ? { width: 1080, height: 1920 } : { width: 1920, height: 1080 });
	const fit = $derived.by(() => {
		const scale = Math.min(canvas.width / page.width, canvas.height / page.height);
		return { scale, x: (canvas.width - page.width * scale) / 2, y: (canvas.height - page.height * scale) / 2 };
	});
	const bannerScale = $derived(Math.min((canvas.width / 1920) * (upright ? 1.5 : 1), canvas.height / 1080));

	let now = $state(0);
	let from = $state(0);
	let leaving = $state(false);
	onMount(() => {
		let frame = requestAnimationFrame(function loop(time) {
			now = time;
			if (!from && context.stateApp.loadedAssets?.studioBanner) from = time;
			frame = requestAnimationFrame(loop);
		});
		return () => cancelAnimationFrame(frame);
	});
	const splash = $derived(!from || now - from < SPLASH_MS);
	// everything the game draws must be in before the page lets go
	const assetsReady = $derived(context.stateApp.loaded && !!context.stateApp.loadedAssets?.['sym_H1.png'] && !!context.stateApp.loadedAssets?.sceneBed);
	const progress = $derived(
		hold ?? Math.min(assetsReady ? 1 : Math.min(0.95, context.stateApp.loadingProgress / 100), from ? Math.max(0, (now - from - SPLASH_MS) / Math.max(1, MIN_FILL_MS)) : 0),
	);
	const loaded = $derived(assetsReady && hold === undefined && progress >= 1);
	const BAR = { width: 900, height: 64 };
</script>

<FadeContainer show={!leaving} duration={350} oncomplete={() => leaving && props.onloaded()}>
	<Rectangle {...canvas} backgroundColor={PAL.night} alpha={0.55} />
	<Container x={fit.x} y={fit.y} scale={fit.scale}>
		<Sprite key="logo" anchor={0.5} x={page.width / 2} y={page.height * 0.4} width={upright ? 900 : 760} height={upright ? 562 : 475} />
		{#if !loaded}
			<Container x={page.width / 2 - BAR.width / 2} y={page.height * 0.78}>
				<Sprite key="ui_load_track.png" {...BAR} />
				<Container>
					<Graphics
						isMask
						draw={(graphics) => {
							graphics.clear();
							graphics.rect(0, 0, BAR.width * progress, BAR.height).fill(0xffffff);
						}}
					/>
					<Sprite key="ui_load_fill.png" {...BAR} />
				</Container>
			</Container>
		{:else}
			<Text
				anchor={0.5}
				x={page.width / 2}
				y={page.height * 0.78 + BAR.height / 2}
				alpha={0.7 + 0.3 * Math.sin(now / 330)}
				text={context.stateLayoutDerived.layoutType() === 'desktop' ? 'CLICK TO CONTINUE' : 'TAP TO CONTINUE'}
				style={small(40)}
			/>
		{/if}
		<Sprite key="studioLockup" anchor={0.5} x={page.width / 2} y={page.height * 0.93} width={260} height={100} />
	</Container>

	{#if loaded && !leaving}
		<Press hideText onpress={() => (leaving = true)} />
	{/if}
	<FadeContainer show={splash && hold === undefined} duration={300}>
		<Rectangle {...canvas} backgroundColor={0x07080c} />
		{#if context.stateApp.loadedAssets?.studioBanner}
			<Sprite key="studioBanner" anchor={0.5} x={canvas.width / 2} y={canvas.height / 2} width={1920 * bannerScale} height={1080 * bannerScale} />
		{/if}
	</FadeContainer>
</FadeContainer>
