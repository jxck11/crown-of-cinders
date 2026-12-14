<script lang="ts">
	// STUB (win worker owns this file). The end-of-round win.
	//   winShow / winHide       the presentation appears / goes
	//   winUpdate (AWAITED)     { amount, tier, duration }: count up to amount over duration (ms).
	//     tier === null   an ordinary win: a short count over the board, then resolve.
	//     tier !== null   THE BIG WIN PAGE: the bet bar is already hidden. The count passes through
	//                     the tiers (smoulder x20, blaze x100, inferno x500, rebirth x5,000, max x50,000
	//                     of the bet; getWinTiers() scales them for bought rounds); each time it reaches
	//                     one, the title changes (type_tier_<alias>.png) and 'winTierReached' is
	//                     broadcast for sound and scene. A press / Space first finishes the count, a
	//                     second press leaves. Resolve after the hold, or on that press.
	// 'winCountComplete' is broadcast when the count lands. Amounts are book amounts (hundredths of the bet).
	import { Container, Sprite, Text } from 'pixi-svelte';
	import { CanvasSizeRectangle, MainContainer } from 'components-layout';
	import { bookEventAmountToCurrencyString } from 'utils-shared/amount';

	import { getContext } from '../../../game/context';
	import { getWinTiers, type WinTier } from '../../../game/utils';
	import Press from '../ui/Press.svelte';
	import { createAnim, EASE, SPRING, speed } from '../anim';
	import { PAL, display } from '../palette';

	const context = getContext();
	const anim = createAnim();
	const LEVEL: Record<string, number> = { smoulder: 0, blaze: 1, inferno: 2, rebirth: 3, max: 4 };

	let show = $state(false);
	let tier = $state<WinTier | null>(null);
	let value = $state(0);
	let alias = $state('smoulder');
	let titlePop = $state(1);
	let counting = $state(false);
	let leave = () => {};
	let finish = () => {};

	const reached = (amount: number) => {
		const tiers = getWinTiers();
		return tiers.find((item) => amount / 100 >= item.min) ?? tiers[tiers.length - 1];
	};
	const setAlias = (next: string) => {
		if (next === alias) return;
		alias = next;
		context.eventEmitter.broadcast({ type: 'winTierReached', alias: next, level: LEVEL[next] ?? 0 });
		const proxy = { scale: 0.4 };
		anim.to(proxy, { scale: 1, ...SPRING.pop, onUpdate: () => (titlePop = proxy.scale) });
		if (tier) anim.shake(context.stateGame.shake, { intensity: 5 + 3 * (LEVEL[next] ?? 0), duration: 0.35 });
	};

	context.eventEmitter.subscribeOnMount({
		winShow: () => (show = true),
		winHide: () => (show = false),
		winUpdate: async (emitterEvent) => {
			tier = emitterEvent.tier;
			value = 0;
			alias = '';
			counting = true;
			if (tier) setAlias(reached(0).alias);
			const count = anim.countUp({
				to: emitterEvent.amount,
				// the duration arrives in ms at normal speed; the timeline applies turbo itself
				duration: emitterEvent.duration / 1000,
				ease: tier ? EASE.inOut : EASE.outSoft,
				onUpdate: (next) => {
					value = next;
					if (tier) setAlias(reached(next).alias);
				},
			});
			finish = count.finish;
			await count.done;
			counting = false;
			if (tier) context.eventEmitter.broadcast({ type: 'winCountComplete' });
			// hold on the final amount; a press ends the hold
			await Promise.race([anim.wait(tier ? 1.8 : 0.25), new Promise<void>((resolve) => (leave = resolve))]);
		},
		stopButtonClick: () => !tier && finish(),
	});

	const main = $derived(context.stateLayoutDerived.mainLayout());
	const board = $derived(context.stateGameDerived.boardLayout());
	const fit = $derived(Math.min(1, (main.width * 0.94) / 1000));
	const amountText = $derived(bookEventAmountToCurrencyString(value));
</script>

{#if show}
	{#if tier}
		<CanvasSizeRectangle backgroundColor={PAL.night} backgroundAlpha={0.72} />
	{/if}
	<MainContainer>
		<Container x={board.x} y={board.y} scale={fit}>
			{#if tier}
				<Sprite key="fx_glow.png" anchor={0.5} blendMode="add" tint={PAL.ember1} alpha={0.5} width={1300} height={760} />
				{#if alias}
					<Sprite key="type_tier_{alias}.png" anchor={0.5} y={-110} width={1000 * titlePop} height={250 * titlePop} />
				{/if}
				<Text anchor={0.5} y={90} scale={Math.min(1, 12 / amountText.length)} text={amountText} style={display(120, PAL.ember3)} />
			{:else}
				<Text anchor={0.5} text={amountText} style={display(78, PAL.ember3)} />
			{/if}
		</Container>
	</MainContainer>
	{#if tier}
		<Press onpress={() => (counting ? finish() : leave())} autoContinueAfter={(tier.duration + 4000) / speed()} />
	{/if}
{/if}
