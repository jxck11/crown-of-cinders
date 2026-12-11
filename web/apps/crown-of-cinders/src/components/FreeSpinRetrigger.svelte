<script lang="ts" module>
	export type EmitterEventFreeSpinRetrigger = { type: 'freeSpinRetriggerShow'; total: number };
</script>

<script lang="ts">
	import { Tween } from 'svelte/motion';
	import { backOut } from 'svelte/easing';

	import { waitForTimeout } from 'utils-shared/wait';

	import { getContext } from '../game/context';
	import { BOARD_SIZES } from '../game/constants';
	import BoardContainer from './BoardContainer.svelte';
	import GameText from './GameText.svelte';

	const context = getContext();
	const scale = new Tween(0);
	const alpha = new Tween(0);

	let extra = $state(0);
	let knownTotal = 0;

	context.eventEmitter.subscribeOnMount({
		freeSpinCounterUpdate: (emitterEvent) => {
			if (emitterEvent.total !== undefined) knownTotal = emitterEvent.total;
		},
		freeSpinRetriggerShow: async (emitterEvent) => {
			extra = emitterEvent.total - knownTotal;
			alpha.set(1, { duration: 0 });
			await scale.set(0.4, { duration: 0 });
			await scale.set(1, { duration: 350, easing: backOut });
			await waitForTimeout(900);
			await alpha.set(0, { duration: 300 });
		},
	});
</script>

{#if alpha.current > 0}
	<BoardContainer>
		<GameText
			anchor={0.5}
			x={BOARD_SIZES.width / 2}
			y={BOARD_SIZES.height / 2}
			alpha={alpha.current}
			scale={scale.current}
			size={70}
			text={extra > 0 ? `+${extra} FREE SPINS` : 'MORE FREE SPINS'}
		/>
	</BoardContainer>
{/if}
