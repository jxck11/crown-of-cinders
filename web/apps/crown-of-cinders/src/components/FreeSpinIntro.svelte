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

	const FEATURE_LINES: Record<FeatureName, string> = {
		rebirth: 'EMBERS STAY LIT AND GROW UP TO x256',
		inferno: '6 EMBERS START LIT AND A PHOENIX IS GUARANTEED',
		phoenix: '6 EMBERS START LIT AND A PHOENIX RISES EVERY 3RD SPIN',
	};

	const context = getContext();
	const scale = new Tween(0);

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
			x={context.stateLayoutDerived.mainLayout().width * 0.5}
			y={context.stateLayoutDerived.mainLayout().height * 0.45}
			scale={scale.current}
		>
			<Sprite key="glow.png" anchor={0.5} blendMode="add" alpha={0.55} width={900} height={560} />
			<GameText anchor={0.5} y={-170} size={62} text={FEATURE_NAMES[feature]} letterSpacing={5} />
			<GameText anchor={0.5} y={-20} size={170} fill={0xffffff} text={`${totalFreeSpins}`} />
			<GameText anchor={0.5} y={110} size={48} text="FREE SPINS" letterSpacing={5} />
			<GameText
				anchor={0.5}
				y={190}
				size={24}
				fill={0xfff3be}
				text={FEATURE_LINES[feature]}
				wordWrapWidth={680}
			/>
		</Container>
	</MainContainer>
	{#if show}
		<PressToContinue onpress={() => oncomplete()} autoContinueAfter={6000} />
	{/if}
</FadeContainer>
