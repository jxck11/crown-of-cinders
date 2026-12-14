<script lang="ts">
	// STUB (symbols worker owns this file). Anticipation: two Braziers are down and the remaining
	// reels fall slowly (the engine sets reelState.anticipating on them). This draws the heat over
	// those reels and starts / stops the anticipation sound. In board units, inside <BoardContainer>.
	// stateGame.anticipationPreview (debug panel) shows the effect on chosen reels without a spin.
	import { OnMount } from 'components-shared';
	import { Sprite } from 'pixi-svelte';

	import { getContext } from '../../../game/context';
	import BoardContainer from '../../../components/BoardContainer.svelte';
	import { createAnim } from '../anim';
	import { CELL, BOARD_UNITS } from '../layout';
	import { PAL } from '../palette';

	const context = getContext();
	const anim = createAnim();
	const reels = $derived(
		context.stateGame.anticipationPreview ??
			context.stateGame.board.map((reel, index) => (reel.reelState.anticipating ? index : -1)).filter((index) => index >= 0),
	);
	let pulse = $state(0);
	anim.tick((_, time) => (pulse = 0.55 + 0.35 * Math.sin(time * 9)));

	// the reel utils leave the flag on, so clear it when the reel has stopped
	$effect(() => {
		context.stateGame.board.forEach((reel) => {
			if (reel.reelState.anticipating && reel.reelState.motion === 'stopped') reel.reelState.anticipating = false;
		});
	});
</script>

{#if reels.length > 0}
	<OnMount
		onmount={() => {
			context.eventEmitter.broadcast({ type: 'soundLoop', name: 'sfx_anticipation' });
			return () => context.eventEmitter.broadcast({ type: 'soundStop', name: 'sfx_anticipation' });
		}}
	/>
{/if}

<BoardContainer>
	{#each reels as reel (reel)}
		<Sprite key="fx_heat_column.png" anchor={{ x: 0.5, y: 1 }} blendMode="add" tint={PAL.ember2} alpha={pulse} x={reel * CELL + CELL / 2} y={BOARD_UNITS.height} width={CELL * 1.28} height={BOARD_UNITS.height * 1.024} />
	{/each}
</BoardContainer>
