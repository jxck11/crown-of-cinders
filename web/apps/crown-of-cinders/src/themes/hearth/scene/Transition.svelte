<script lang="ts">
	// STUB (scene worker owns this file). The wipe between the base game and free spins (both ways).
	// 'transition' is AWAITED and must resolve WHEN THE SCREEN IS FULLY COVERED: the game then swaps
	// the world (stateGame.gameType) behind it and this component clears by itself.
	import { Sprite } from 'pixi-svelte';

	import { getContext } from '../../../game/context';
	import { createAnim, EASE } from '../anim';
	import { PAL } from '../palette';

	const context = getContext();
	const anim = createAnim();
	const canvas = $derived(context.stateLayoutDerived.canvasSizes());
	let cover = $state(0);
	const proxy = { cover: 0 };
	const update = () => (cover = proxy.cover);

	context.eventEmitter.subscribeOnMount({
		transition: async () => {
			const tl = anim.timeline({ skippable: false });
			tl.to(proxy, { cover: 1, duration: 0.45, ease: EASE.in, onUpdate: update });
			await anim.play(tl);
			// covered: the round carries on; the clearing plays on its own
			anim.timeline({ skippable: false }).to(proxy, { cover: 0, duration: 0.7, delay: 0.15, ease: EASE.out, onUpdate: update });
		},
	});
</script>

{#if cover > 0.001}
	<Sprite key="fx_white.png" tint={PAL.ember0} alpha={cover} width={canvas.width} height={canvas.height} />
{/if}
