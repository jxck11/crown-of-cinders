<script lang="ts">
	// STUB (scene worker owns this file). The hearth bed: the board has NO frame, the 6 x 5 slabs
	// are part of this sprite (scene_bed, 760 x 660 board units around the 600 x 500 board), relit in
	// free spins (scene_bed_feature crossfaded over it). Inside <BoardContainer>, so it moves and
	// shakes with the board. Ember slabs are drawn over it by symbols/EmberCells.
	import { Sprite } from 'pixi-svelte';

	import { getContext } from '../../../game/context';
	import BoardContainer from '../../../components/BoardContainer.svelte';
	import { createAnim, EASE } from '../anim';
	import { BOARD_UNITS, BED_UNITS } from '../layout';

	const context = getContext();
	const anim = createAnim();
	let feature = $state(context.stateGame.gameType === 'freegame' ? 1 : 0);
	const proxy = { value: context.stateGame.gameType === 'freegame' ? 1 : 0 };
	$effect(() => {
		const target = context.stateGame.gameType === 'freegame' ? 1 : 0;
		anim.to(proxy, { value: target, duration: 0.9, ease: EASE.inOut, onUpdate: () => (feature = proxy.value) });
	});
	const place = { anchor: 0.5, x: BOARD_UNITS.width / 2, y: BOARD_UNITS.height / 2, ...BED_UNITS };
</script>

<BoardContainer>
	<Sprite key="sceneBed" {...place} />
	{#if feature > 0.001}
		<Sprite key="sceneBedFeature" {...place} alpha={feature} />
	{/if}
</BoardContainer>
