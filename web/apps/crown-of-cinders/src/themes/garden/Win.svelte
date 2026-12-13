<script lang="ts">
	import { Container, Sprite } from 'pixi-svelte';
	import { FadeContainer, WinCountUpProvider } from 'components-pixi';
	import { waitForResolve, waitForTimeout } from 'utils-shared/wait';
	import { bookEventAmountToCurrencyString } from 'utils-shared/amount';
	import { CanvasSizeRectangle, MainContainer } from 'components-layout';
	import { OnMount } from 'components-shared';

	import { getContext } from '../../game/context';
	import { getWinTiers, type WinTier } from '../../game/utils';
	import PressToContinue from './Press.svelte';
	import Chunky from './Chunky.svelte';
	import Confetti from './Confetti.svelte';
	import KingLayer from './KingLayer.svelte';
	import { PAL, clamp, outBack } from './kit';

	// The win at the end of a round. A plain win is a number in fat letters over the board. A big win
	// dims the garden, the tier name lands with a bounce and is replaced by the next as the count
	// climbs through them, leaves and stars come down, and the Ash King bounces beside it all.
	const context = getContext();

	let show = $state(false);
	let amount = $state(0);
	let tier = $state<WinTier | null>(null);
	let duration = $state(0);
	let run = $state(0);
	let oncomplete = $state(() => {});

	context.eventEmitter.subscribeOnMount({
		winShow: () => (show = true),
		winHide: () => (show = false),
		winUpdate: async (emitterEvent) => {
			amount = emitterEvent.amount;
			tier = emitterEvent.tier;
			duration = emitterEvent.duration;
			run += 1;
			runFrom = performance.now();
			await waitForResolve((resolve) => (oncomplete = resolve));
		},
	});

	const getReached = (countUpAmount: number) => {
		const tiers = getWinTiers();
		return tiers.find((item) => countUpAmount / 100 >= item.min) ?? tiers[tiers.length - 1];
	};
	const TIER_LEVEL: Record<string, number> = { smoulder: 0, blaze: 1, inferno: 2, rebirth: 3, max: 4 };
	const TIER_INK = ['cream', 'gold', 'fire', 'fire', 'fire'] as const;

	// the tier name jumps in again each time the count passes into a new tier
	let now = $state(0);
	$effect(() => {
		if (!show) return;
		let frame = requestAnimationFrame(function loop(time) {
			now = time;
			frame = requestAnimationFrame(loop);
		});
		return () => cancelAnimationFrame(frame);
	});
	let shownAlias = '';
	let since = 0;
	let runFrom = 0; // the amount lands with the banner, a beat after the name
	const amountPop = (time: number) => outBack(clamp((Math.max(time, runFrom) - runFrom - 120) / 380), 2.2);
	const titlePop = (alias: string, time: number) => {
		if (alias !== shownAlias) {
			shownAlias = alias;
			since = performance.now();
		}
		return 0.2 + 0.8 * outBack(clamp((Math.max(time, since) - since) / 520), 2.6);
	};

	const main = $derived(context.stateLayoutDerived.mainLayout());
	const board = $derived(context.stateGameDerived.boardLayout());
	// laid out 900 units wide, and narrow screens shrink it
	const fit = $derived(Math.min(1, (main.width * 0.94) / 900));
</script>

<FadeContainer {show} duration={200}>
	{#key run}
		{#if run > 0}
			<WinCountUpProvider {amount} {duration} oncomplete={() => {}}>
				{#snippet children({ countUpAmount, startCountUp, finishCountUp, countUpCompleted })}
					{@const reached = getReached(countUpAmount)}
					{@const level = TIER_LEVEL[reached.alias] ?? 0}
					{@const pop = tier ? titlePop(reached.alias, now) : 1}
					{#if tier}
						<CanvasSizeRectangle backgroundColor={PAL.deep} backgroundAlpha={0.74} />
						<MainContainer>
							<KingLayer level="front" />
						</MainContainer>
					{/if}
					<OnMount
						onmount={async () => {
							await startCountUp();
							await waitForTimeout(tier ? 1600 : 250);
							oncomplete();
						}}
					/>
					{#if tier}
						<MainContainer>
							<Sprite
								key="g_glow.png"
								anchor={0.5}
								blendMode="add"
								tint={PAL.lava1}
								x={board.x}
								y={board.y}
								alpha={0.5 + 0.08 * level}
								width={1300 * fit}
								height={760 * fit}
							/>
						</MainContainer>
						<Confetti emit={!countUpCompleted} {level} />
					{/if}
					<MainContainer>
						<Container x={board.x} y={board.y} scale={fit}>
							{#if tier}
								<Chunky
									text={reached.text}
									size={112}
									y={-96}
									ink={TIER_INK[level]}
									scale={pop * Math.min(1, 9.5 / reached.text.length) * (1 + 0.015 * Math.sin(now / 260))}
									rotation={-0.03 + 0.08 * (1 - pop) + 0.01 * Math.sin(now / 410)}
									letterSpacing={3}
								/>
								<Chunky
									y={88}
									size={104}
									ink="gold"
									scale={amountPop(now) * (countUpCompleted ? 1.1 : 1 + 0.03 * Math.sin(countUpAmount)) * Math.min(1, 12 / bookEventAmountToCurrencyString(countUpAmount).length)}
									text={bookEventAmountToCurrencyString(countUpAmount)}
								/>
							{:else}
								<Chunky size={78} ink="gold" text={bookEventAmountToCurrencyString(countUpAmount)} />
							{/if}
						</Container>
					</MainContainer>
					{#if tier}
						<PressToContinue onpress={() => (countUpCompleted ? oncomplete() : finishCountUp())} />
					{/if}
				{/snippet}
			</WinCountUpProvider>
		{/if}
	{/key}
</FadeContainer>
