<script lang="ts" module>
	import type { FeatureName } from '../game/types';

	export type EmitterEventFreeSpinIntro =
		| { type: 'freeSpinIntroShow' }
		| { type: 'freeSpinIntroHide' }
		| { type: 'freeSpinIntroUpdate'; totalFreeSpins: number; feature: FeatureName };
</script>

<script lang="ts">
	import { Tween } from 'svelte/motion';
	import { backOut } from 'svelte/easing';

	import { Container, Sprite } from 'pixi-svelte';
	import { CanvasSizeRectangle, MainContainer } from 'components-layout';
	import { FadeContainer } from 'components-pixi';
	import { waitForResolve } from 'utils-shared/wait';

	import { getContext } from '../game/context';
	import { FEATURE_NAMES } from '../game/constants';
	import PressToContinue from './PressToContinue.svelte';
	import GameText from './GameText.svelte';
	import WinRays from './WinRays.svelte';

	const FEATURE_LINES: Record<FeatureName, string> = {
		rebirth: 'EMBERS STAY LIT FOR THE WHOLE FEATURE\nAND GROW UP TO x256',
		inferno: '6 CELLS START LIT AT x2 TO x5\nA PHOENIX WITHIN THE FIRST 4 SPINS',
		phoenix: '6 CELLS START LIT\nA PHOENIX RISES ON EVERY 3RD SPIN',
	};
	const FEATURE_SYMBOL: Record<FeatureName, string> = { rebirth: 'S.png', inferno: 'S.png', phoenix: 'P.png' };

	const context = getContext();
	const scale = new Tween(0);

	const layout = $derived(context.stateLayoutDerived.mainLayout());
	const fit = $derived(Math.min((layout.width * 0.92) / 1200, (layout.height * 0.7) / 900, 0.72));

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
			await scale.set(0.6, { duration: 0 });
			scale.set(1, { duration: 500, easing: backOut });
			await waitForResolve((resolve) => (oncomplete = resolve));
		},
	});
</script>

<FadeContainer {show} duration={250}>
	<CanvasSizeRectangle backgroundColor={0x07040a} backgroundAlpha={0.7} />
	<MainContainer>
		<Container
			x={layout.width * 0.5}
			y={layout.height * 0.46}
			scale={scale.current * fit}
		>
			<!-- positions are in the panel's own pixels, 1200 x 900 with the origin at its centre -->
			{#if show}
				<WinRays size={1500} pulse={totalFreeSpins} />
			{/if}
			<Sprite key="featurePanel" anchor={0.5} width={1200} height={900} />
			<GameText anchor={0.5} y={-218} size={70} text={FEATURE_NAMES[feature]} letterSpacing={4} />
			<Sprite key={FEATURE_SYMBOL[feature]} anchor={0.5} x={-250} y={-30} width={210} height={210} />
			<GameText anchor={0.5} x={30} y={-50} size={170} fill={0xffffff} text={`${totalFreeSpins}`} />
			<GameText anchor={0.5} y={70} size={50} text="FREE SPINS" letterSpacing={4} />
			<GameText
				anchor={0.5}
				y={186}
				size={28}
				letterSpacing={1}
				fill={0xfff3be}
				text={FEATURE_LINES[feature]}
				wordWrapWidth={900}
			/>
		</Container>
	</MainContainer>
	{#if show}
		<PressToContinue onpress={() => oncomplete()} autoContinueAfter={6000} />
	{/if}
</FadeContainer>
