<script lang="ts">
	// STUB (win worker owns this file). The free-spin counter, at LAYOUTS[..].counter (free spins only).
	//   freeSpinCounterShow / Hide, freeSpinCounterUpdate { current?, total? }
	import { Container, Sprite, Text } from 'pixi-svelte';

	import { getContext } from '../../../game/context';
	import { createAnim, EASE, SPRING } from '../anim';
	import { LAYOUTS, type LayoutType } from '../layout';
	import { PAL, display } from '../palette';

	const context = getContext();
	const anim = createAnim();
	const spot = $derived(LAYOUTS[context.stateLayoutDerived.layoutType() as LayoutType].counter);

	let shown = $state(0);
	let punch = $state(1);
	let current = $state(0);
	let total = $state(0);
	const proxy = { shown: 0, punch: 1 };
	const write = () => {
		shown = proxy.shown;
		punch = proxy.punch;
	};

	context.eventEmitter.subscribeOnMount({
		freeSpinCounterShow: () => proxy.shown < 1 && anim.to(proxy, { shown: 1, ...SPRING.pop, onUpdate: write }),
		freeSpinCounterHide: () => anim.to(proxy, { shown: 0, duration: 0.2, ease: EASE.in, onUpdate: write }),
		freeSpinCounterUpdate: (emitterEvent) => {
			if (emitterEvent.current !== undefined) current = emitterEvent.current;
			if (emitterEvent.total !== undefined) total = emitterEvent.total;
			anim.fromTo(proxy, { punch: 1.2 }, { punch: 1, ...SPRING.punch, onUpdate: write });
		},
	});
</script>

{#if shown > 0.001}
	<Container x={spot.x} y={spot.y} scale={spot.scale * shown}>
		<Sprite key="ui_panel.png" anchor={0.5} width={512} height={256} />
		<Sprite key="type_free_spins.png" anchor={0.5} y={-66} width={400} height={100} />
		<Text anchor={0.5} y={36} scale={punch} text={`${current} / ${total}`} style={display(96, PAL.ember3)} />
	</Container>
{/if}
