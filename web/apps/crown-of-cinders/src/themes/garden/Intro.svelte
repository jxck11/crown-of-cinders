<script lang="ts">
	import { Tween } from 'svelte/motion';
	import { backOut } from 'svelte/easing';

	import { Container, Sprite, Text } from 'pixi-svelte';
	import { CanvasSizeRectangle, MainContainer } from 'components-layout';
	import { FadeContainer } from 'components-pixi';
	import { waitForResolve } from 'utils-shared/wait';

	import { getContext } from '../../game/context';
	import { THEME } from '$theme';
	import { FEATURE_NAMES } from '../../game/constants';
	import type { FeatureName } from '../../game/types';
	import PressToContinue from './Press.svelte';
	import Chunky from './Chunky.svelte';
	import { PAL } from './kit';

	// Free spins are won. Night has fallen over the garden (the leaves that crossed the screen hid the
	// change) and the news is set out on a stone among lanterns: the feature, how many spins, what it does.
	const FEATURE_LINES: Record<FeatureName, string> = THEME.featureLines;
	const FEATURE_SYMBOL: Record<FeatureName, string> = { rebirth: 'S.png', inferno: 'S.png', phoenix: 'P.png' };

	const context = getContext();
	const drop = new Tween(0);
	const count = new Tween(0);

	const layout = $derived(context.stateLayoutDerived.mainLayout());
	// laid out 1000 x 760 from its middle
	const fit = $derived(Math.min((layout.width * 0.94) / 1000, (layout.height * 0.72) / 760));

	let show = $state(false);
	let totalFreeSpins = $state(0);
	let feature = $state<FeatureName>('rebirth');
	let oncomplete = $state(() => {});

	context.eventEmitter.subscribeOnMount({
		freeSpinIntroShow: () => (show = true),
		freeSpinIntroHide: () => (show = false),
		freeSpinIntroUpdate: async (emitterEvent) => {
			totalFreeSpins = emitterEvent.totalFreeSpins;
			feature = emitterEvent.feature;
			await drop.set(0, { duration: 0 });
			await count.set(0, { duration: 0 });
			drop.set(1, { duration: 620, easing: backOut });
			// the number of spins counts up as the stone lands
			count.set(emitterEvent.totalFreeSpins, { duration: 700, delay: 350 });
			await waitForResolve((resolve) => (oncomplete = resolve));
		},
	});
</script>

<FadeContainer {show} duration={250}>
	<CanvasSizeRectangle backgroundColor={PAL.deep} backgroundAlpha={0.66} />
	<MainContainer>
		<Container x={layout.width * 0.5} y={layout.height * 0.46 - (1 - drop.current) * 90} scale={fit * (0.7 + 0.3 * drop.current)}>
			<Sprite key="g_glow.png" anchor={0.5} blendMode="add" tint={PAL.lava1} alpha={0.55} width={1500} height={1000} />
			<Sprite key="lantern.png" anchor={0.5} x={-470} y={150} scale={0.62} />
			<Sprite key="lantern.png" anchor={0.5} x={470} y={150} scale={{ x: -0.62, y: 0.62 }} />
			<Sprite key="g_glow.png" anchor={0.5} blendMode="add" tint={PAL.lava2} alpha={0.7} x={-470} y={60} width={330} height={330} />
			<Sprite key="g_glow.png" anchor={0.5} blendMode="add" tint={PAL.lava2} alpha={0.7} x={470} y={60} width={330} height={330} />
			<Sprite key="g_slab.png" anchor={0.5} width={840} height={610} y={14} />
			<Sprite key="mushrooms.png" anchor={0.5} x={-380} y={318} scale={0.8} />
			<Sprite key="sprout.png" anchor={0.5} x={390} y={310} scale={1.1} />
			<Sprite key="leaves.png" anchor={0.5} x={350} y={-250} scale={0.8} />

			<Chunky text={FEATURE_NAMES[feature]} size={92} y={-292} ink="fire" letterSpacing={3} scale={Math.min(1, 13 / FEATURE_NAMES[feature].length)} rotation={-0.02} />
			<Sprite key="g_dish_hot.png" anchor={0.5} x={-230} y={-20} width={300} height={300} />
			<Sprite key={FEATURE_SYMBOL[feature]} anchor={0.5} x={-230} y={-24} width={250} height={250} />
			<Chunky text={`${Math.round(count.current)}`} size={190} x={110} y={-40} ink="gold" />
			<Chunky text="FREE SPINS" size={58} x={110} y={84} ink="cream" letterSpacing={3} />
			<Text
				anchor={0.5}
				y={218}
				text={FEATURE_LINES[feature]}
				style={{
					fontFamily: 'Inter',
					fontWeight: '700',
					fontSize: 27,
					lineHeight: 38,
					align: 'center',
					fill: PAL.cream,
					letterSpacing: 0.5,
					wordWrap: true,
					wordWrapWidth: 700,
				}}
			/>
		</Container>
	</MainContainer>
	{#if show}
		<PressToContinue onpress={() => oncomplete()} autoContinueAfter={6000} />
	{/if}
</FadeContainer>
