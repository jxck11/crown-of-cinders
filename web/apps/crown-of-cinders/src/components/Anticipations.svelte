<script lang="ts">
	import { OnMount } from 'components-shared';

	import { getContext } from '../game/context';
	import BoardContainer from './BoardContainer.svelte';
	import AnticipationEffect from './AnticipationEffect.svelte';

	type Props = { layer: 'back' | 'front' };

	const props: Props = $props();
	const context = getContext();
	const hasAnticipation = $derived(
		context.stateGame.board.some((reel) => reel.reelState.anticipating),
	);

	$effect(() => {
		if (props.layer !== 'back') return;
		// the reel utils leave the flag on, so clear it when the reel has stopped
		context.stateGame.board.forEach((reel) => {
			if (reel.reelState.anticipating && reel.reelState.motion === 'stopped') {
				reel.reelState.anticipating = false;
			}
		});
	});
</script>


{#if hasAnticipation && props.layer === 'back'}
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
	<AnticipationEffect layer={props.layer} />
</BoardContainer>
