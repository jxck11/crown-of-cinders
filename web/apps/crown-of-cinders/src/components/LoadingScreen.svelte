<script lang="ts">
	import { onMount } from 'svelte';
	import { Container, Graphics, Rectangle, Sprite, Text } from 'pixi-svelte';
	import { FadeContainer } from 'components-pixi';
	import { stateUrlDerived } from 'state-shared';

	import { getContext } from '../game/context';
	import { COLORS } from '../game/constants';
	import PressToContinue from './PressToContinue.svelte';
	import GameText from './GameText.svelte';

	// Two steps before the game: a loading screen with the logo and a progress bar,
	// then a page that explains the three features. A press on that page starts the game.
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
	const assetsReady = $derived(
		context.stateApp.loaded && !!context.stateApp.loadedAssets?.['intro_embers.png'],
	);
	const progress = $derived(
		hold ??
			Math.min(
				assetsReady ? 1 : realProgress,
				splashFrom ? Math.max(0, (now - splashFrom - SPLASH_MS) / MIN_FILL_MS) : 0,
			),
	);
	const loaded = $derived(assetsReady && !hold && progress >= 1);

	// Send every texture to the graphics card while the feature page is up, so the first big win or
	// Phoenix burst does not stall on an upload.
	let warmed = false;
	$effect(() => {
		if (!loaded || warmed) return;
		warmed = true;
		const renderer = context.stateApp.pixiApplication?.renderer as
			| { texture?: { initSource?: (source: unknown) => void } }
			| undefined;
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
			? { presents: 520, logo: { y: 900, width: 900 }, bar: 1330, percent: 1440 }
			: { presents: 150, logo: { y: 500, width: 800 }, bar: 880, percent: 985 },
	);

	const playWord = $derived(stateUrlDerived.social() ? 'play' : 'bet');
	const CARDS = $derived([
		{
			key: 'intro_embers.png',
			title: 'EMBER MULTIPLIERS',
			text: 'Every win lights its cells. Lit cells multiply later wins and grow with every burn.',
		},
		{
			key: 'intro_rebirth.png',
			title: 'REBIRTH FREE SPINS',
			text: '3 or more Crowns start free spins where embers never cool, up to x256 per cell.',
		},
		{
			key: 'intro_phoenix.png',
			title: 'PHOENIX RISING',
			text: `The Phoenix doubles every ember on the grid. Win up to 50,000 times your ${playWord}!`,
		},
	]);
	const CARD = { width: 520, height: 800 };
	const intro = $derived.by(() => {
		if (upright) {
			// two cards side by side and the third centred under them
			const scale = 0.95;
			return {
				logo: { y: 95, width: 760 },
				volatility: { x: centre, y: 200, scale: 0.58 },
				cardScale: scale,
				bodySize: 36,
				titleSize: 36,
				cards: [
					{ x: centre - 262, y: 260 },
					{ x: centre + 262, y: 260 },
					{ x: centre, y: 1030 },
				],
				seal: { x: centre + 370, y: 1250, scale: 0.8 },
				continueY: 1890,
			};
		}
		const scale = 0.78;
		return {
			logo: { y: 95, width: 700 },
			volatility: { x: centre, y: 212, scale: 0.58 },
			cardScale: scale,
			bodySize: 30,
			titleSize: 36,
			cards: CARDS.map((_, index) => ({ x: centre + (index - 1) * 520, y: 300 })),
			seal: { x: centre + 520 + 190, y: 330, scale: 0.62 },
			continueY: 1050,
		};
	});
</script>

<FadeContainer show={!leaving} duration={350} oncomplete={() => leaving && props.onloaded()}>
	<Rectangle {...canvas} backgroundColor={0x07040a} />
	<Sprite
		key="loadingBg"
		anchor={0.5}
		x={canvas.width / 2}
		y={canvas.height / 2}
		width={cover}
		height={cover}
	/>

	<Container x={fit.x} y={fit.y} scale={fit.scale}>
		{#if !loaded}
			<GameText
				anchor={0.5}
				x={centre}
				y={loading.presents}
				size={upright ? 46 : 42}
				letterSpacing={10}
				strokeWidth={4}
				glow={0x000000}
				text="1000X GAMES PRESENTS"
			/>
			<Sprite
				key="logo"
				anchor={0.5}
				x={centre}
				y={loading.logo.y}
				width={loading.logo.width}
				height={loading.logo.width * (1000 / 1600)}
			/>
			<Container x={centre - BAR.width / 2} y={loading.bar - BAR.height / 2}>
				<Sprite key="loadTrack" width={BAR.width} height={BAR.height} />
				<Container>
					<Graphics
						isMask
						draw={(graphics) => {
							graphics.rect(0, 0, BAR.from + BAR.travel * progress, BAR.height).fill(0xffffff);
						}}
					/>
					<Sprite key="loadFill" width={BAR.width} height={BAR.height} />
				</Container>
				{#if context.stateApp.loadedAssets?.['spark.png']}
					<Sprite
						key="spark.png"
						anchor={0.5}
						blendMode="add"
						x={BAR.from + BAR.travel * progress}
						y={BAR.height / 2}
						width={90}
						height={90}
					/>
				{/if}
			</Container>
			<GameText
				anchor={0.5}
				x={centre}
				y={loading.percent}
				size={36}
				fill={COLORS.goldPale}
				strokeWidth={4}
				glow={0x000000}
				text={`${Math.round(progress * 100)}%`}
			/>
		{:else}
			<Sprite
				key="logoWide"
				anchor={0.5}
				x={centre}
				y={intro.logo.y}
				width={intro.logo.width}
				height={intro.logo.width * (360 / 1800)}
			/>
			<Container x={intro.volatility.x} y={intro.volatility.y} scale={intro.volatility.scale}>
				<Sprite key="intro_volatility.png" anchor={0.5} />
				<GameText
					anchor={0.5}
					x={-128}
					y={2}
					size={27}
					letterSpacing={1}
					fill={COLORS.goldPale}
					strokeWidth={3}
					glow={0x000000}
					text="VOLATILITY"
				/>
			</Container>

			{#each CARDS as card, index}
				<Container x={intro.cards[index].x} y={intro.cards[index].y} scale={intro.cardScale}>
					<Sprite key={card.key} anchor={{ x: 0.5, y: 0 }} />
					<GameText
						anchor={0.5}
						y={473}
						size={intro.titleSize}
						letterSpacing={1}
						strokeWidth={4}
						glow={0x000000}
						text={card.title}
					/>
					<Text
						anchor={{ x: 0.5, y: 0.5 }}
						y={628}
						text={card.text}
						style={{
							fontFamily: 'Inter',
							fontWeight: '500',
							fontSize: intro.bodySize,
							lineHeight: intro.bodySize * 1.35,
							align: 'center',
							fill: 0xf3e9dd,
							wordWrap: true,
							wordWrapWidth: 400,
						}}
					/>
				</Container>
			{/each}

			<Container x={intro.seal.x} y={intro.seal.y} scale={intro.seal.scale}>
				<Sprite key="intro_seal.png" anchor={0.5} />
				<GameText anchor={0.5} y={-14} size={44} strokeWidth={4} glow={0x000000} text="50,000x" />
				<GameText
					anchor={0.5}
					y={32}
					size={22}
					fill={COLORS.goldPale}
					strokeWidth={3}
					glow={0x000000}
					text="MAX WIN"
				/>
			</Container>

			<GameText
				anchor={{ x: 0.5, y: 1 }}
				x={centre}
				y={intro.continueY}
				size={upright ? 44 : 40}
				fill={COLORS.goldPale}
				strokeWidth={4}
				glow={0x000000}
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
