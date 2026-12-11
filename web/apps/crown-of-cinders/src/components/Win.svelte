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
	const getTitle = (countUpAmount: number) => {
		if (!tier) return '';
		const tiers = getWinTiers();
		const reached = tiers.find((item) => countUpAmount / 100 >= item.min);
		return (reached ?? tiers[tiers.length - 1]).text;
	};
</script>

<FadeContainer {show} duration={200}>
	{#key run}
		{#if run > 0}
			<WinCountUpProvider {amount} {duration} oncomplete={() => {}}>
				{#snippet children({ countUpAmount, startCountUp, finishCountUp, countUpCompleted })}
					{@const title = getTitle(countUpAmount)}
					{#if tier}
						<CanvasSizeRectangle backgroundColor={0x07040a} backgroundAlpha={0.72} />
						<WinSparks emit={!countUpCompleted} />
					{/if}
					<OnMount
						onmount={async () => {
							await startCountUp();
							await waitForTimeout(tier ? 1600 : 250);
							oncomplete();
						}}
					/>
					<MainContainer>
						<Container
							x={context.stateGameDerived.boardLayout().x}
							y={context.stateGameDerived.boardLayout().y}
						>
							{#if tier}
								<Sprite key="glow.png" anchor={0.5} blendMode="add" alpha={0.5} width={900} height={520} />
								<WinTitle text={title} y={-80} />
								<GameText
									anchor={0.5}
									y={50}
									size={84}
									fill={0xffffff}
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
