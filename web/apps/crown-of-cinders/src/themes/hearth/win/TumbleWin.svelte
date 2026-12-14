<script lang="ts">
	// STUB (win worker owns this file). The tumble-win readout: the running win of this spin, stepping
	// up on every tumble (Stake rule: the payout must update incrementally). Spot: LAYOUTS[..].tumbleWin.
	// Events: tumbleWinAmountShow / Hide / Reset / Update {amount} (book amount: hundredths of the bet).
	import { Container, Sprite, Text } from 'pixi-svelte';
	import { bookEventAmountToCurrencyString } from 'utils-shared/amount';

	import { getContext } from '../../../game/context';
	import { createAnim, EASE, SPRING } from '../anim';
	import { LAYOUTS, type LayoutType } from '../layout';
	import { PAL, display, small } from '../palette';

	const context = getContext();
	const anim = createAnim();
	const spot = $derived(LAYOUTS[context.stateLayoutDerived.layoutType() as LayoutType].tumbleWin);

	let shown = $state(0); // 0 hidden .. 1 shown
	let value = $state(0);
	let punch = $state(1);
	const proxy = { shown: 0, punch: 1 };
	let target = 0;
	const write = () => {
		shown = proxy.shown;
		punch = proxy.punch;
	};

	context.eventEmitter.subscribeOnMount({
		tumbleWinAmountShow: () => anim.to(proxy, { shown: 1, ...SPRING.pop, onUpdate: write }),
		tumbleWinAmountHide: () => anim.to(proxy, { shown: 0, duration: 0.2, ease: EASE.in, onUpdate: write }),
		tumbleWinAmountReset: () => (value = target = 0),
		tumbleWinAmountUpdate: ({ amount }) => {
			anim.countUp({ from: target, to: amount, duration: 0.45, onUpdate: (next) => (value = next) });
			target = amount;
			anim.fromTo(proxy, { punch: 1.25 }, { punch: 1, ...SPRING.punch, onUpdate: write });
		},
	});
</script>

{#if shown > 0.001}
	<Container x={spot.x} y={spot.y} scale={spot.scale * shown} alpha={Math.min(1, shown)}>
		<Sprite key="ui_panel.png" anchor={0.5} width={512} height={256} />
		<Text anchor={0.5} y={-64} text="WIN" style={small(40)} />
		<Text anchor={0.5} y={26} scale={punch * Math.min(1, 10 / bookEventAmountToCurrencyString(value).length)} text={bookEventAmountToCurrencyString(value)} style={display(92, PAL.ember3)} />
	</Container>
{/if}
