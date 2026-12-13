<script lang="ts">
	import { Tween } from 'svelte/motion';
	import { backOut, cubicIn } from 'svelte/easing';

	import { waitForTimeout } from 'utils-shared/wait';

	import { getContext } from '../../../game/context';
	import { BOARD_SIZES } from '../../../game/constants';
	import BoardContainer from '../../../components/BoardContainer.svelte';
	import GameText from '../../../components/GameText.svelte';

	// Coyote Canyon's "more free spins" call: it rides in from the left leaning into the run, pulls
	// up in the middle of the board, and rides out to the right.
	const context = getContext();
	const ride = new Tween(-1); // -1 off the left edge, 0 in the middle, 1 off the right edge
	let showing = $state(false);

	let extra = $state(0);
	let knownTotal = 0;

	context.eventEmitter.subscribeOnMount({
		freeSpinCounterUpdate: (emitterEvent) => {
			if (emitterEvent.total !== undefined) knownTotal = emitterEvent.total;
		},
		freeSpinRetriggerShow: async (emitterEvent) => {
			extra = emitterEvent.total - knownTotal;
			await ride.set(-1, { duration: 0 });
			showing = true;
			await ride.set(0, { duration: 380, easing: backOut });
			await waitForTimeout(850);
			await ride.set(1, { duration: 320, easing: cubicIn });
			showing = false;
		},
	});
</script>

{#if showing}
	<BoardContainer>
		<GameText
			anchor={0.5}
			x={BOARD_SIZES.width / 2 + ride.current * BOARD_SIZES.width * 1.1}
			y={BOARD_SIZES.height / 2}
			alpha={1 - Math.max(0, Math.abs(ride.current) - 0.6) / 0.4}
			skew={{ x: -ride.current * 0.45, y: 0 }}
			size={70}
			text={extra > 0 ? `+${extra} FREE SPINS` : 'MORE FREE SPINS'}
		/>
	</BoardContainer>
{/if}
