<script lang="ts">
	import { THEME } from '$theme';
	import { onMount } from 'svelte';
	import { Container, Graphics, Rectangle, Sprite, Text } from 'pixi-svelte';
	import { FadeContainer } from 'components-pixi';
	import { stateUrlDerived } from 'state-shared';

	import { getContext } from '../../game/context';
	import PressToContinue from './Press.svelte';
	import Chunky from './Chunky.svelte';
	import { PAL, clamp, outBack } from './kit';

	// Two steps before the game: the title with a channel of stone that fills with lava while the
	// game loads, then a page that sets out the three features on stones. A press there starts the game.
	type Props = {
		onloaded: () => void;
	};

	const props: Props = $props();
	const context = getContext();

	let leaving = $state(false);
	// tests can keep the loading screen up: globalThis.__HOLD_LOADING__ = 0.62
	const hold = (globalThis as { __HOLD_LOADING__?: number }).__HOLD_LOADING__;

	const canvas = $derived(context.stateLayoutDerived.canvasSizes());
	const upright = $derived(canvas.height > canvas.width * 1.1);
	// everything is laid out on a 1920x1080 page (1080x1920 when upright) that is scaled to fit the screen
	const page = $derived(upright ? { width: 1080, height: 1920 } : { width: 1920, height: 1080 });
	const fit = $derived.by(() => {
		const scale = Math.min(canvas.width / page.width, canvas.height / page.height);
		return {
			scale,
			x: (canvas.width - page.width * scale) / 2,
			y: (canvas.height - page.height * scale) / 2,
		};
	});
	const cover = $derived(Math.max(canvas.width, canvas.height) * 1.02);
	const centre = $derived(page.width / 2);
	// the wordmark sits in the middle 62% of the banner, so an upright screen can zoom in on it
	const bannerScale = $derived(Math.min((canvas.width / 1920) * (upright ? 1.5 : 1), canvas.height / 1080));

	// The publisher banner opens the game, then the loading bar fills. Both stay up long enough to be
	// seen even when everything is already cached.
	const SPLASH_MS = 2200;
	const MIN_FILL_MS = 1800;
	let now = $state(0);
	let splashFrom = $state(0);
	let loadedAt = $state(0);
	onMount(() => {
		let frame = 0;
		const tick = (time: number) => {
			now = time;
			if (!splashFrom && context.stateApp.loadedAssets?.studioBanner) splashFrom = time;
			frame = requestAnimationFrame(tick);
		};
		frame = requestAnimationFrame(tick);
		return () => cancelAnimationFrame(frame);
	});
	const splash = $derived(!splashFrom || now - splashFrom < SPLASH_MS);
	const realProgress = $derived(Math.max(0, Math.min(1, context.stateApp.loadingProgress / 100)));
	const assetsReady = $derived(context.stateApp.loaded && !!context.stateApp.loadedAssets?.['k_head.png'] && !!context.stateApp.loadedAssets?.['bed_day.png']);
	const progress = $derived(
		hold ??
			Math.min(
				assetsReady ? 1 : realProgress,
				splashFrom ? Math.max(0, (now - splashFrom - SPLASH_MS) / MIN_FILL_MS) : 0,
			),
	);
	const loaded = $derived(assetsReady && !hold && progress >= 1);
	$effect(() => {
		if (loaded && !loadedAt) loadedAt = performance.now();
	});

	// Send every texture to the graphics card while the feature page is up, so the first big win
	// does not stall on an upload.
	let warmed = false;
	$effect(() => {
		if (!loaded || warmed) return;
		warmed = true;
		const renderer = context.stateApp.pixiApplication?.renderer as { texture?: { initSource?: (source: unknown) => void } } | undefined;
		const sources = new Set<unknown>();
		Object.values(context.stateApp.loadedAssets ?? {}).forEach((asset) => {
			const source = (asset as { source?: unknown })?.source;
			if (source) sources.add(source);
		});
		sources.forEach((source) => {
			try {
				renderer?.texture?.initSource?.(source);
			} catch {
				// warming up is only an optimisation
			}
		});
	});

	const BAR = { width: 900, height: 120, from: 44, travel: 812 };
	const loading = $derived(
		upright
			? { presents: 470, logo: { y: 880, size: 980 }, bar: 1360, percent: 1470 }
			: { presents: 120, logo: { y: 470, size: 760 }, bar: 880, percent: 985 },
	);

	const playWord = $derived(stateUrlDerived.social() ? 'play' : 'bet');
	const CARDS = $derived(THEME.loadingCards(playWord));
	const intro = $derived.by(() => {
		if (upright) {
			// two stones side by side and the third centred under them
			return {
				logo: { y: 200, size: 540 },
				scale: 0.98,
				cards: [
					{ x: centre - 262, y: 790 },
					{ x: centre + 262, y: 790 },
					{ x: centre, y: 1400 },
				],
				seal: { x: centre + 262, y: 1690, scale: 0.98 },
				volatility: { x: centre - 262, y: 1690, scale: 0.98 },
				continueY: 1890,
			};
		}
		return {
			logo: { y: 142, size: 400 },
			scale: 0.94,
			cards: CARDS.map((_, index) => ({ x: centre + (index - 1) * 520, y: 672 })),
			seal: { x: centre + 560, y: 150, scale: 0.9 },
			volatility: { x: centre - 560, y: 150, scale: 0.9 },
			continueY: 1046,
		};
	});
	// the stones of the feature page land one after another
	const landed = (index: number) => (loadedAt ? outBack(clamp((now - loadedAt - 150 - index * 130) / 420)) : 0);
	const beat = $derived(now / 1000);
</script>

<FadeContainer show={!leaving} duration={350} oncomplete={() => leaving && props.onloaded()}>
	<Rectangle {...canvas} backgroundColor={PAL.deep} />
	<Sprite key="bgBase" anchor={0.5} x={canvas.width / 2} y={canvas.height / 2} width={cover} height={cover} />
	<Rectangle {...canvas} backgroundColor={PAL.deep} alpha={0.35} />

	<Container x={fit.x} y={fit.y} scale={fit.scale}>
		{#if !loaded}
			<Chunky x={centre} y={loading.presents} size={upright ? 44 : 40} ink="cream" letterSpacing={8} text="1000X GAMES PRESENTS" />
			<Sprite
				key="logo"
				anchor={0.5}
				x={centre}
				y={loading.logo.y + 8 * Math.sin(beat * 1.3)}
				width={loading.logo.size}
				height={loading.logo.size}
			/>
			<Container x={centre - BAR.width / 2} y={loading.bar - BAR.height / 2}>
				<Sprite key="loadTrack" width={BAR.width} height={BAR.height} />
				<Container>
					<Graphics
						isMask
						draw={(graphics) => {
							graphics.clear();
							graphics.rect(0, 0, BAR.from + BAR.travel * progress, BAR.height).fill(0xffffff);
						}}
					/>
					<Sprite key="loadFill" width={BAR.width} height={BAR.height} />
				</Container>
				{#if context.stateApp.loadedAssets?.['g_glow.png']}
					<Sprite key="g_glow.png" anchor={0.5} blendMode="add" tint={PAL.lava3} x={BAR.from + BAR.travel * progress} y={BAR.height / 2} width={130} height={130} />
				{/if}
			</Container>
			<Chunky x={centre} y={loading.percent} size={40} ink="gold" text={`${Math.round(progress * 100)}%`} />
		{:else}
			<Sprite key="logo" anchor={0.5} x={centre} y={intro.logo.y} width={intro.logo.size} height={intro.logo.size} />

			<Container x={intro.volatility.x} y={intro.volatility.y} scale={intro.volatility.scale * landed(0)}>
				<Sprite key="g_slab_wide.png" anchor={0.5} width={470} height={150} />
				<Chunky text="VOLATILITY" size={30} x={-96} ink="cream" />
				{#each [0, 1, 2, 3, 4] as flame}
					<Sprite key="g_flame_{(flame + Math.floor(beat * 10)) % 6}.png" anchor={{ x: 0.5, y: 0.9 }} x={36 + flame * 38} y={34} width={38} height={62 + 4 * Math.sin(beat * 6 + flame)} />
				{/each}
			</Container>
			<Container x={intro.seal.x} y={intro.seal.y} scale={intro.seal.scale * landed(1)}>
				<Sprite key="g_glow.png" anchor={0.5} blendMode="add" tint={PAL.lava1} alpha={0.6} width={520} height={300} />
				<Sprite key="g_slab_wide.png" anchor={0.5} width={470} height={150} />
				<Chunky text="50,000x" size={56} y={-18} ink="gold" rotation={-0.03} />
				<Chunky text="MAX WIN" size={26} y={38} ink="cream" letterSpacing={3} />
			</Container>

			{#each CARDS as card, index}
				{@const land = landed(index + 1)}
				<Container x={intro.cards[index].x} y={intro.cards[index].y + (1 - land) * 60} scale={intro.scale * (0.6 + 0.4 * land)} alpha={Math.min(1, land * 2)}>
					<!-- what the feature looks like, standing above its stone -->
					{#if index === 0}
						{#each [[-130, -250, 2, 'L1'], [0, -290, 5, 'L2'], [130, -250, 3, 'L4']] as [x, y, times, name]}
							<Sprite key="g_glow.png" anchor={0.5} blendMode="add" tint={PAL.lava1} alpha={0.7} x={x as number} y={y as number} width={190} height={190} />
							<Sprite key="g_dish_lit.png" anchor={0.5} x={x as number} y={y as number} width={150} height={150} />
							<Sprite key="{name}.png" anchor={0.5} x={x as number} y={(y as number) + 3 * Math.sin(beat * 2 + (x as number))} width={118} height={118} />
							<Chunky text="x{times}" size={36} x={(x as number) + 36} y={(y as number) + 44} ink="fire" />
						{/each}
					{:else}
						<Sprite key="g_glow.png" anchor={0.5} blendMode="add" tint={index === 1 ? PAL.gold2 : PAL.lava1} alpha={0.75} y={-270} width={420} height={420} />
						<Sprite key="g_dish_hot.png" anchor={0.5} y={-262} width={270} height={270} />
						<Sprite key={index === 1 ? 'S.png' : 'P.png'} anchor={0.5} y={-270 + 6 * Math.sin(beat * 2 + index)} width={250} height={250} />
					{/if}
					<Sprite key="g_slab.png" anchor={0.5} y={30} width={500} height={330} />
					<Chunky text={card.title} size={36} y={-76} ink="fire" scale={Math.min(1, 19 / card.title.length)} />
					<Text
						anchor={{ x: 0.5, y: 0.5 }}
						y={52}
						text={card.text}
						style={{ fontFamily: 'Inter', fontWeight: '600', fontSize: 27, lineHeight: 36, align: 'center', fill: PAL.cream, wordWrap: true, wordWrapWidth: 420 }}
					/>
				</Container>
			{/each}

			<Chunky
				anchor={{ x: 0.5, y: 1 }}
				x={centre}
				y={intro.continueY}
				size={upright ? 44 : 38}
				ink="cream"
				alpha={0.7 + 0.3 * Math.sin(beat * 3)}
				text={context.stateLayoutDerived.layoutType() === 'desktop' ? 'CLICK TO CONTINUE' : 'TAP TO CONTINUE'}
			/>
		{/if}
	</Container>

	{#if loaded && !leaving}
		<PressToContinue hideText onpress={() => (leaving = true)} />
	{/if}
	<FadeContainer show={splash && !hold} duration={300}>
		<Rectangle {...canvas} backgroundColor={0x07080c} />
		{#if context.stateApp.loadedAssets?.studioBanner}
			<Sprite
				key="studioBanner"
				anchor={0.5}
				x={canvas.width / 2}
				y={canvas.height / 2}
				width={1920 * bannerScale}
				height={1080 * bannerScale}
			/>
		{/if}
	</FadeContainer>
</FadeContainer>
