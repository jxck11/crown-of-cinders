<script lang="ts">
	import { OnMount } from 'components-shared';

	import { getContext } from '../../game/context';
	import BoardContainer from '../../components/BoardContainer.svelte';
	import AnticipationDishes from './AnticipationDishes.svelte';

	// A reel still turning with the bonus in reach: its five dishes light one after another from the
	// foot upward, over and over, faster the longer it runs. Sparks climbing the reel come from Fx.
	const context = getContext();
	const hasAnticipation = $derived(context.stateGame.board.some((reel) => reel.reelState.anticipating));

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
	<AnticipationDishes />
</BoardContainer>
