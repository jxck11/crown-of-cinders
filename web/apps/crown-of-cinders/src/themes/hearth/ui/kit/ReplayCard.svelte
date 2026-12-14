<script lang="ts">
	// REPLAY (?replay=true): one finished round, shown again. No wallet, no bet controls, no way into
	// normal play. This card is the start button: it names the mode, the base bet, the cost multiplier
	// and the amount really spent; PLAY (or Space) starts the saved round. When the round is over the
	// card returns with the cost, the payout multiplier and the win, and PLAY AGAIN.
	import { Container, Sprite, Text } from 'pixi-svelte';
	import { OnHotkey } from 'components-shared';
	import { stateBet, stateBetDerived, stateModal, stateUi, stateUrlDerived } from 'state-shared';
	import { bookEventAmountToCurrencyString, numberToCurrencyString } from 'utils-shared/amount';
	import { i18nDerived } from 'components-ui-pixi';

	import { getContext } from '../../../../game/context';
	import { createAnim, EASE } from '../../anim';
	import { BOARD, type LayoutType } from '../../layout';
	import Slice from './Slice.svelte';
	import Tap from './Tap.svelte';
	import { INK, label, value } from './style';

	const context = getContext();
	const anim = createAnim();
	const layoutType = $derived(context.stateLayoutDerived.layoutType() as LayoutType);
	const main = $derived(context.stateLayoutDerived.mainLayout());
	const spot = $derived({ x: BOARD[layoutType].x * main.width, y: BOARD[layoutType].y * main.height, scale: { desktop: 1, landscape: 1.14, tablet: 1, portrait: 1.3 }[layoutType] });

	let plays = $state(0);
	const idle = $derived(context.stateXstateDerived.isIdle());
	const mode = $derived(stateBetDerived.activeBetMode());
	const times = $derived(mode?.costMultiplier ?? 1);
	const bet = $derived(stateBet.betAmount || 1); // a link without an amount shows 1.00
	const modeName = $derived((mode?.text.title || (stateUrlDerived.social() ? 'BASE PLAY' : 'BASE GAME')).toUpperCase());
	const payout = $derived(Number((stateBet.replayBet as { payoutMultiplier?: number } | null)?.payoutMultiplier ?? 0));
	const play = () => {
		if (!idle || !stateBet.replayBet || stateModal.modal || stateUi.menuOpen) return;
		context.eventEmitter.broadcast({ type: 'soundPressBet' });
		stateBet.betToResume = JSON.parse(JSON.stringify($state.snapshot(stateBet.replayBet)));
		plays += 1;
		context.eventEmitter.broadcast({ type: 'resumeBet' });
	};

	let shown = $state(0);
	const proxy = { shown: 0 };
	$effect(() => {
		anim.to(proxy, { shown: idle ? 1 : 0, delay: idle && plays ? 0.5 : 0, duration: idle ? 0.45 : 0.22, ease: idle ? EASE.pop : EASE.in, onUpdate: () => (shown = proxy.shown) });
	});

	const rows = $derived(
		plays > 0
			? [
					[i18nDerived.realCost(), numberToCurrencyString(bet * times), INK.bone],
					['PAYOUT', `${payout.toLocaleString('en-US', { maximumFractionDigits: 2 })}x`, INK.bone],
					[i18nDerived.win(), bookEventAmountToCurrencyString(stateBet.winBookEventAmount), INK.gold],
				]
			: [
					[stateUrlDerived.social() ? 'PLAY AMOUNT' : 'BASE BET', numberToCurrencyString(bet), INK.bone],
					['COST', `${times}x`, INK.bone],
					[i18nDerived.realCost(), numberToCurrencyString(bet * times), INK.gold],
				],
	);
	const W = 470;
	const H = 400;
</script>

<OnHotkey hotkey="Space" onpress={play} />
{#if shown > 0.01}
	<Container x={spot.x} y={spot.y} scale={spot.scale * (0.86 + 0.14 * shown)} alpha={Math.min(1, shown * 1.4)}>
		<Container eventMode="static">
			<Slice key="ui_panel9.png" slice={[72, 72, 72, 72]} k={0.7} width={W} height={H} />
		</Container>
		<Text anchor={0.5} y={-H / 2 + 48} text={i18nDerived.replay()} style={label(24, INK.dim)} />
		<Text anchor={0.5} y={-H / 2 + 92} text={modeName} style={value(40, INK.gold)} />
		{#each rows as [name, amount, fill], index (index)}
			<Text anchor={{ x: 0, y: 0.5 }} x={-W / 2 + 58} y={-H / 2 + 150 + index * 44} text={String(name).toUpperCase()} style={label(22)} />
			<Text anchor={{ x: 1, y: 0.5 }} x={W / 2 - 58} y={-H / 2 + 150 + index * 44} text={String(amount)} style={value(32, fill as number)} />
		{/each}
		<Tap y={H / 2 - 74} width={300} height={100} squash={0.95} disabled={!idle} onpress={play}>
			{#snippet children({ hovered, pressed })}
				<Sprite key={`ui_buy_${pressed ? 'pressed' : hovered ? 'hover' : 'idle'}.png`} anchor={0.5} width={300} height={100} />
				<Text anchor={0.5} x={(250 / 420 - 0.5) * 300} text={plays > 0 ? i18nDerived.replayPlayAgain() : i18nDerived.replayPlay()} style={{ ...label(plays > 0 ? 24 : 30, 0xfff6e0), dropShadow: { color: 0x5a1400, alpha: 0.9, blur: 1, distance: 2, angle: Math.PI / 2 } }} />
			{/snippet}
		</Tap>
	</Container>
{/if}
