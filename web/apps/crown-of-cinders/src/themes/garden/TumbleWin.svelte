<script lang="ts">
	import { Tween } from 'svelte/motion';
	import { backOut } from 'svelte/easing';

	import { bookEventAmountToCurrencyString } from 'utils-shared/amount';

	import { getContext } from '../../game/context';
	import { LAYOUTS, type LayoutType } from './layout';
	import Slab from './Slab.svelte';
	import Chunky from './Chunky.svelte';

	// What the run of tumbles has won so far, on a stone beside the board.
	const context = getContext();
	const amount = new Tween(0);
	const pulse = new Tween(1);
	let show = $state(false);

	const text = $derived(bookEventAmountToCurrencyString(amount.current));
	const spot = $derived(LAYOUTS[context.stateLayoutDerived.layoutType() as LayoutType].tumble);

	context.eventEmitter.subscribeOnMount({
		tumbleWinAmountShow: () => (show = true),
		tumbleWinAmountHide: () => (show = false),
		// the number is cleared once the stone is gone, so it never flashes zero
		tumbleWinAmountReset: () => {
			if (!show) amount.set(0, { duration: 0 });
		},
		tumbleWinAmountUpdate: async (emitterEvent) => {
			amount.set(emitterEvent.amount, { duration: 350 });
			await pulse.set(1.22, { duration: 100 });
			pulse.set(1, { duration: 260, easing: backOut });
		},
	});
	$effect(() => {
		if (!show) setTimeout(() => !show && amount.set(0, { duration: 0 }), 220);
	});
</script>

<Slab {show} {...spot}>
	<Chunky text="TUMBLE WIN" size={40} y={-66} ink="cream" />
	<Chunky {text} size={78} y={34} ink="fire" scale={pulse.current * Math.min(1, 8.5 / text.length)} />
</Slab>
