<script lang="ts">
	import { Sprite } from 'pixi-svelte';
	import { OnMount } from 'components-shared';

	import { getContext } from '../game/context';
	import { BOARD_SIZES } from '../game/constants';
	import { getSymbolX } from '../game/utils';
	import BoardContainer from './BoardContainer.svelte';

	const context = getContext();
	const hasAnticipation = $derived(
		context.stateGame.board.some((reel) => reel.reelState.anticipating),
	);

	$effect(() => {
		// the reel utils leave the flag on, so clear it when the reel has stopped
		context.stateGame.board.forEach((reel) => {
			if (reel.reelState.anticipating && reel.reelState.motion === 'stopped') {
				reel.reelState.anticipating = false;
			}
		});
	});
</script>

{#if hasAnticipation}
	<OnMount
		onmount={() => {
			context.eventEmitter.broadcast({ type: 'soundLoop', name: 'sfx_anticipation' });
			return () => {
				context.eventEmitter.broadcast({ type: 'soundStop', name: 'sfx_anticipation' });
			};
		}}
	/>
{/if}

<BoardContainer>
	{#each context.stateGame.board as reel}
		{#if reel.reelState.anticipating}
			<Sprite
				key="glow.png"
				anchor={0.5}
				blendMode="add"
				alpha={0.6}
				x={getSymbolX(reel.reelIndex)}
				y={BOARD_SIZES.height / 2}
				width={150}
				height={BOARD_SIZES.height * 1.25}
			/>
		{/if}
	{/each}
</BoardContainer>
