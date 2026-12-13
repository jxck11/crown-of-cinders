<script lang="ts">
	import { Container, Sprite } from 'pixi-svelte';
	import { FadeContainer, WinCountUpProvider } from 'components-pixi';
	import { bookEventAmountToCurrencyString } from 'utils-shared/amount';
	import { waitForResolve } from 'utils-shared/wait';
	import { CanvasSizeRectangle, MainContainer } from 'components-layout';
	import { OnMount } from 'components-shared';

	import { getContext } from '../../game/context';
	import PressToContinue from './Press.svelte';
	import Chunky from './Chunky.svelte';
	import Confetti from './Confetti.svelte';
	import { PAL } from './kit';

	// Free spins are over: what the whole feature paid, counted up in fat letters under falling leaves.
	const context = getContext();

	let show = $state(false);
	let amount = $state(0);
	let duration = $state(0);
	let run = $state(0);
	let oncomplete = $state(() => {});

	const layout = $derived(context.stateLayoutDerived.mainLayout());
	const fit = $derived(Math.min(1, (layout.width * 0.94) / 900));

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
					{@const text = bookEventAmountToCurrencyString(countUpAmount)}
					<OnMount onmount={() => startCountUp()} />
					<CanvasSizeRectangle backgroundColor={PAL.deep} backgroundAlpha={0.7} />
					{#if amount > 0}
						<Confetti emit={!countUpCompleted} level={1} />
					{/if}
					<MainContainer>
						<Container x={layout.width * 0.5} y={layout.height * 0.45} scale={fit}>
							<Sprite key="g_glow.png" anchor={0.5} blendMode="add" tint={PAL.lava1} alpha={0.55} width={1200} height={700} />
							<Chunky text="FREE SPINS COMPLETE" size={62} y={-130} ink="fire" wordWrapWidth={760} rotation={-0.02} />
							<Chunky text="TOTAL WIN" size={40} y={-20} ink="cream" letterSpacing={3} />
							<Chunky {text} size={112} y={84} ink="gold" scale={(countUpCompleted ? 1.08 : 1) * Math.min(1, 12 / text.length)} />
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
