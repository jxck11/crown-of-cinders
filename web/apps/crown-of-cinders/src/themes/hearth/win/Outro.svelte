<script lang="ts">
	// STUB (win worker owns this file). The feature total page at the end of free spins.
	//   freeSpinOutroShow / Hide
	//   freeSpinOutroCountUp (AWAITED) { amount, skipCountUp }: count the feature total (show it at
	//   once when skipCountUp: the big win page has just counted it). First press finishes the count,
	//   the next leaves; resolves by itself 6 s after the count lands.
	import { Container, Sprite, Text } from 'pixi-svelte';
	import { CanvasSizeRectangle, MainContainer } from 'components-layout';
	import { bookEventAmountToCurrencyString } from 'utils-shared/amount';

	import { getContext } from '../../../game/context';
	import Press from '../ui/Press.svelte';
	import { createAnim, SPRING } from '../anim';
	import { PAL, display } from '../palette';

	const context = getContext();
	const anim = createAnim();
	const main = $derived(context.stateLayoutDerived.mainLayout());
	const fit = $derived(Math.min((main.width * 0.94) / 1024, (main.height * 0.7) / 760));

	let show = $state(false);
	let value = $state(0);
	let drop = $state(0);
	let counting = $state(false);
	let finish = () => {};
	let leave = () => {};

	context.eventEmitter.subscribeOnMount({
		freeSpinOutroShow: () => (show = true),
		freeSpinOutroHide: () => (show = false),
		freeSpinOutroCountUp: async ({ amount, skipCountUp }) => {
			const proxy = { drop: 0 };
			anim.to(proxy, { drop: 1, ...SPRING.gentle, onUpdate: () => (drop = proxy.drop) });
			counting = true;
			const count = anim.countUp({ to: amount, duration: skipCountUp ? 0.001 : 2.4, onUpdate: (next) => (value = next) });
			finish = count.finish;
			await count.done;
			counting = false;
			context.eventEmitter.broadcast({ type: 'winCountComplete' });
			await Promise.race([anim.wait(6), new Promise<void>((resolve) => (leave = resolve))]);
		},
	});
	const amountText = $derived(bookEventAmountToCurrencyString(value));
</script>

{#if show}
	<CanvasSizeRectangle backgroundColor={PAL.night} backgroundAlpha={0.6} />
	<MainContainer>
		<Container x={main.width / 2} y={main.height * 0.46 - (1 - drop) * 80} scale={fit * (0.7 + 0.3 * drop)}>
			<Sprite key="ui_panel_wide.png" anchor={0.5} width={1024} height={640} />
			<Sprite key="type_total_win.png" anchor={0.5} y={-150} width={800} height={200} />
			<Text anchor={0.5} y={70} scale={Math.min(1, 11 / amountText.length)} text={amountText} style={display(150, PAL.ember3)} />
		</Container>
	</MainContainer>
	<Press onpress={() => (counting ? finish() : leave())} />
{/if}
