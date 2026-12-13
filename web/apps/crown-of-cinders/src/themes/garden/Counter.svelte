<script lang="ts">
	import { Tween } from 'svelte/motion';
	import { backOut } from 'svelte/easing';

	import { getContext } from '../../game/context';
	import { FEATURE_NAMES } from '../../game/constants';
	import { LAYOUTS, type LayoutType } from './layout';
	import Slab from './Slab.svelte';
	import Chunky from './Chunky.svelte';

	// Free spins played and in hand, on a stone. The number jumps as each spin is taken.
	const context = getContext();
	let show = $state(false);
	let current = $state(0);
	let total = $state(0);
	const pulse = new Tween(1);

	const spot = $derived(LAYOUTS[context.stateLayoutDerived.layoutType() as LayoutType].counter);
	const title = $derived(context.stateGame.feature ? FEATURE_NAMES[context.stateGame.feature] : 'FREE SPINS');

	context.eventEmitter.subscribeOnMount({
		freeSpinCounterShow: () => (show = true),
		freeSpinCounterHide: () => (show = false),
		freeSpinCounterUpdate: async (emitterEvent) => {
			if (emitterEvent.current !== undefined) current = emitterEvent.current;
			if (emitterEvent.total !== undefined) total = emitterEvent.total;
			await pulse.set(1.25, { duration: 90 });
			pulse.set(1, { duration: 260, easing: backOut });
		},
	});
</script>

<Slab {show} {...spot}>
	<Chunky text={title} size={40} y={-66} ink="cream" scale={Math.min(1, 13 / title.length)} />
	<Chunky text={`${current} / ${total}`} size={96} y={36} ink="gold" scale={pulse.current} />
</Slab>
