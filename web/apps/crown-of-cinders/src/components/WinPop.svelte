<script lang="ts" module>
	export type EmitterEventWinPop = { type: 'winPopShow'; amount: number };
</script>

<script lang="ts">
	import { Tween } from 'svelte/motion';
	import { backOut, cubicIn, cubicOut } from 'svelte/easing';

	import { waitForTimeout } from 'utils-shared/wait';

	import { stateBetDerived } from 'state-shared';
	import { bookEventAmountToCurrencyString } from 'utils-shared/amount';

	import { getContext } from '../game/context';
	import { BOARD_SIZES } from '../game/constants';
	import BoardContainer from './BoardContainer.svelte';
	import GameText from './GameText.svelte';

	const context = getContext();
	const scale = new Tween(0);
	const alpha = new Tween(0);
	const rise = new Tween(0);

	let amount = $state(0);

	// the amount won by the current step of a tumble pops up over the board
	context.eventEmitter.subscribeOnMount({
		winPopShow: async (emitterEvent) => {
			const speed = stateBetDerived.timeScale();
			amount = emitterEvent.amount;
			rise.set(0, { duration: 0 });
			alpha.set(1, { duration: 0 });
			await scale.set(0.3, { duration: 0 });
			await scale.set(1.25, { duration: 170 / speed, easing: cubicOut });
			await scale.set(1, { duration: 150 / speed, easing: backOut });
			await waitForTimeout(140 / speed);
			rise.set(-40, { duration: 520 / speed });
			await alpha.set(0, { duration: 520 / speed, easing: cubicIn });
		},
	});
</script>

{#if alpha.current > 0}
	<BoardContainer>
		<GameText
			anchor={0.5}
			x={BOARD_SIZES.width / 2}
			y={BOARD_SIZES.height / 2 + rise.current}
			alpha={alpha.current}
			scale={scale.current}
			size={64}
			text={bookEventAmountToCurrencyString(amount)}
		/>
	</BoardContainer>
{/if}
