<script lang="ts">
	import { Tween } from 'svelte/motion';
	import { backOut } from 'svelte/easing';

	import { waitForTimeout } from 'utils-shared/wait';

	import { getContext } from '../../game/context';
	import Chunky from './Chunky.svelte';

	// More free spins are won during the feature: the news lands on the middle of the board.
	const context = getContext();
	const scale = new Tween(0);
	const alpha = new Tween(0);
	const tilt = new Tween(0);

	let extra = $state(0);
	let knownTotal = 0;
	const board = $derived(context.stateGameDerived.boardLayout());

	context.eventEmitter.subscribeOnMount({
		freeSpinCounterUpdate: (emitterEvent) => {
			if (emitterEvent.total !== undefined) knownTotal = emitterEvent.total;
		},
		freeSpinRetriggerShow: async (emitterEvent) => {
			extra = emitterEvent.total - knownTotal;
			alpha.set(1, { duration: 0 });
			tilt.set(-0.12, { duration: 0 });
			tilt.set(0, { duration: 420, easing: backOut });
			await scale.set(0.3, { duration: 0 });
			await scale.set(1, { duration: 380, easing: backOut });
			await waitForTimeout(900);
			scale.set(1.15, { duration: 280 });
			await alpha.set(0, { duration: 280 });
		},
	});
</script>

{#if alpha.current > 0}
	<Chunky
		x={board.x}
		y={board.y}
		alpha={alpha.current}
		scale={scale.current * board.scale}
		rotation={tilt.current}
		size={78}
		ink="gold"
		text={extra > 0 ? `+${extra} FREE SPINS` : 'MORE FREE SPINS'}
	/>
{/if}
