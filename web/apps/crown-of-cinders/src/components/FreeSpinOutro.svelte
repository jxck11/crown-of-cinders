<script lang="ts" module>
	export type EmitterEventFreeSpinOutro =
		| { type: 'freeSpinOutroShow' }
		| { type: 'freeSpinOutroHide' }
		| { type: 'freeSpinOutroCountUp'; amount: number; skipCountUp: boolean };
</script>

<script lang="ts">
	import { Container, Sprite } from 'pixi-svelte';
	import { FadeContainer, WinCountUpProvider } from 'components-pixi';
	import { bookEventAmountToCurrencyString } from 'utils-shared/amount';
	import { waitForResolve } from 'utils-shared/wait';
	import { CanvasSizeRectangle, MainContainer } from 'components-layout';
	import { OnMount } from 'components-shared';

	import { getContext } from '../game/context';
	import PressToContinue from './PressToContinue.svelte';
	import GameText from './GameText.svelte';

	const context = getContext();

	let show = $state(false);
	let amount = $state(0);
	let duration = $state(0);
	let run = $state(0);
	let oncomplete = $state(() => {});

	context.eventEmitter.subscribeOnMount({
		freeSpinOutroShow: () => (show = true),
		freeSpinOutroHide: () => (show = false),
		freeSpinOutroCountUp: async (emitterEvent) => {
			amount = emitterEvent.amount;
			duration = emitterEvent.skipCountUp || emitterEvent.amount === 0 ? 0 : 1500;
			run += 1;
			await waitForResolve((resolve) => (oncomplete = resolve));
		},
	});
</script>

<FadeContainer {show} duration={250}>
	{#key run}
		{#if run > 0}
			<WinCountUpProvider {amount} {duration} oncomplete={() => {}}>
				{#snippet children({ countUpAmount, startCountUp, finishCountUp, countUpCompleted })}
					<OnMount onmount={() => startCountUp()} />
					<CanvasSizeRectangle backgroundColor={0x07040a} backgroundAlpha={0.7} />
					<MainContainer>
						<Container
							x={context.stateLayoutDerived.mainLayout().width * 0.5}
							y={context.stateLayoutDerived.mainLayout().height * 0.45}
						>
							<Sprite key="glow.png" anchor={0.5} blendMode="add" alpha={0.5} width={900} height={520} />
							<GameText anchor={0.5} y={-110} size={56} text="FREE SPINS COMPLETE" wordWrapWidth={700} />
							<GameText anchor={0.5} y={0} size={34} fill={0xfff3be} text="TOTAL WIN" />
							<GameText
								anchor={0.5}
								y={90}
								size={96}
								fill={0xffffff}
								text={bookEventAmountToCurrencyString(countUpAmount)}
							/>
						</Container>
					</MainContainer>
					{#if show}
						<PressToContinue
							onpress={() => (countUpCompleted ? oncomplete() : finishCountUp())}
							autoContinueAfter={duration + 5000}
						/>
					{/if}
				{/snippet}
			</WinCountUpProvider>
		{/if}
	{/key}
</FadeContainer>
