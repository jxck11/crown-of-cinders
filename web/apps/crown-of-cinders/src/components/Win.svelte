<script lang="ts" module>
	import type { WinTier } from '../game/utils';

	export type EmitterEventWin =
		| { type: 'winShow' }
		| { type: 'winHide' }
		| { type: 'winUpdate'; amount: number; tier: WinTier | null; duration: number };
</script>

<script lang="ts">
	import { Container, Sprite } from 'pixi-svelte';
	import { FadeContainer, WinCountUpProvider } from 'components-pixi';
	import { waitForResolve, waitForTimeout } from 'utils-shared/wait';
	import { bookEventAmountToCurrencyString } from 'utils-shared/amount';
	import { CanvasSizeRectangle, MainContainer } from 'components-layout';
	import { OnMount } from 'components-shared';

	import { getContext } from '../game/context';
	import { getWinTiers } from '../game/utils';
	import PressToContinue from './PressToContinue.svelte';
	import GameText from './GameText.svelte';
	import WinSparks from './WinSparks.svelte';
	import WinTitle from './WinTitle.svelte';
	import WinRays from './WinRays.svelte';
	import AshKingFront from './AshKingFront.svelte';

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
			await waitForResolve((resolve) => (oncomplete = resolve));
		},
	});

	// the banner title climbs through the tiers as the count passes each threshold
	const getReached = (countUpAmount: number) => {
		const tiers = getWinTiers();
		return tiers.find((item) => countUpAmount / 100 >= item.min) ?? tiers[tiers.length - 1];
	};
	const TIER_LEVEL: Record<string, number> = { smoulder: 0, blaze: 1, inferno: 2, rebirth: 3, max: 4 };

	// the banner fits narrow screens: it is laid out 900 units wide
	const fit = $derived(Math.min(1, (context.stateLayoutDerived.mainLayout().width * 0.94) / 900));
</script>

<FadeContainer {show} duration={200}>
	{#key run}
		{#if run > 0}
			<WinCountUpProvider {amount} {duration} oncomplete={() => {}}>
				{#snippet children({ countUpAmount, startCountUp, finishCountUp, countUpCompleted })}
					{@const reached = getReached(countUpAmount)}
					{@const level = TIER_LEVEL[reached.alias] ?? 0}
					{#if tier}
						<CanvasSizeRectangle backgroundColor={0x07040a} backgroundAlpha={0.78} />
						<MainContainer>
							<AshKingFront />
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
							<Container
								x={context.stateGameDerived.boardLayout().x}
								y={context.stateGameDerived.boardLayout().y}
								scale={fit}
							>
								<WinRays size={760} pulse={level} />
							</Container>
						</MainContainer>
						<WinSparks emit={!countUpCompleted} {level} />
					{/if}
					<MainContainer>
						<Container
							x={context.stateGameDerived.boardLayout().x}
							y={context.stateGameDerived.boardLayout().y}
							scale={fit}
						>
							{#if tier}
								<WinTitle text={reached.text} alias={reached.alias} y={-90} />
								<GameText
									anchor={0.5}
									y={95}
									size={96}
									scale={countUpCompleted ? 1.08 : 1 + 0.03 * Math.sin(countUpAmount)}
									text={bookEventAmountToCurrencyString(countUpAmount)}
								/>
							{:else}
								<GameText anchor={0.5} size={72} text={bookEventAmountToCurrencyString(countUpAmount)} />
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
