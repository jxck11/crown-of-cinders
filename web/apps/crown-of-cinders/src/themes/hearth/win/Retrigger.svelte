<script lang="ts">
	// STUB (win worker owns this file). Extra free spins were awarded.
	//   freeSpinRetriggerShow (AWAITED) { total }: show the added spins and the new total over the
	//   board, resolve when the player has seen it (the counter is updated right after).
	import { Container, Sprite, Text } from 'pixi-svelte';
	import { MainContainer } from 'components-layout';

	import { getContext } from '../../../game/context';
	import { createAnim, EASE, SPRING } from '../anim';
	import { PAL, display } from '../palette';

	const context = getContext();
	const anim = createAnim();
	const board = $derived(context.stateGameDerived.boardLayout());

	let pop = $state(0);
	let added = $state(0);
	let known = 0;

	context.eventEmitter.subscribeOnMount({
		freeSpinCounterUpdate: (emitterEvent) => {
			if (emitterEvent.total !== undefined) known = emitterEvent.total;
		},
		freeSpinRetriggerShow: async ({ total }) => {
			added = Math.max(0, total - known);
			const proxy = { pop: 0 };
			const write = () => (pop = proxy.pop);
			const tl = anim.timeline();
			tl.to(proxy, { pop: 1, ...SPRING.pop, onUpdate: write }).to(proxy, { pop: 0, duration: 0.25, ease: EASE.in, onUpdate: write }, '+=1.1');
			await anim.play(tl);
			pop = 0;
		},
		stopButtonClick: () => anim.skip(),
	});
</script>

{#if pop > 0.001}
	<MainContainer>
		<Container x={board.x} y={board.y} scale={pop}>
			<Sprite key="ui_panel.png" anchor={0.5} width={640} height={320} />
			<Text anchor={0.5} y={-50} text={`+${added}`} style={display(120, PAL.ember3)} />
			<Sprite key="type_free_spins.png" anchor={0.5} y={70} width={440} height={110} />
		</Container>
	</MainContainer>
{/if}
