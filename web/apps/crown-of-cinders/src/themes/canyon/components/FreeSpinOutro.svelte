<script lang="ts" module>
	export type EmitterEventFreeSpinOutro =
		| { type: 'freeSpinOutroShow' }
		| { type: 'freeSpinOutroHide' }
		| { type: 'freeSpinOutroCountUp'; amount: number; skipCountUp: boolean };
</script>

<script lang="ts">
	import { Tween } from 'svelte/motion';
	import { backOut } from 'svelte/easing';

	import { Container, Sprite } from 'pixi-svelte';
	import { FadeContainer, WinCountUpProvider } from 'components-pixi';
	import { bookEventAmountToCurrencyString } from 'utils-shared/amount';
	import { waitForResolve } from 'utils-shared/wait';
	import { CanvasSizeRectangle, MainContainer } from 'components-layout';
	import { OnMount } from 'components-shared';

	import { getContext } from '../../../game/context';
	import PressToContinue from '../../../components/PressToContinue.svelte';
	import GameText from '../../../components/GameText.svelte';

	// Coyote Canyon's end of free spins: the heading rides in from the left, "TOTAL WIN" from the
	// right, and the amount springs up from below once both have arrived.
	const context = getContext();
	const head = new Tween(0);
	const label = new Tween(0);
	const total = new Tween(0);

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
			head.set(0, { duration: 0 }).then(() => head.set(1, { duration: 420, easing: backOut }));
			label.set(0, { duration: 0 }).then(() => label.set(1, { delay: 160, duration: 420, easing: backOut }));
			total.set(0, { duration: 0 }).then(() => total.set(1, { delay: 420, duration: 380, easing: backOut }));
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
							{@const reach = context.stateLayoutDerived.mainLayout().width * 0.7}
							<Sprite key="glow.png" anchor={0.5} blendMode="add" alpha={0.5 * Math.min(1, total.current)} width={900} height={520} />
							<GameText
								anchor={0.5}
								x={-(1 - head.current) * reach}
								y={-110}
								alpha={Math.min(1, head.current * 2)}
								size={56}
								text="FREE SPINS COMPLETE"
								wordWrapWidth={700}
							/>
							<GameText anchor={0.5} x={(1 - label.current) * reach} y={0} alpha={Math.min(1, label.current * 2)} size={34} fill={0xfff3be} text="TOTAL WIN" />
							<GameText
								anchor={0.5}
								y={90 + (1 - total.current) * 120}
								alpha={Math.min(1, total.current * 2)}
								scale={{ x: 1, y: 0.6 + 0.4 * total.current }}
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
