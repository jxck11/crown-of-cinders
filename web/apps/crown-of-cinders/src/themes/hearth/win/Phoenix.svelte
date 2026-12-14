<script lang="ts">
	// STUB (win worker owns this file). 'phoenixFlash' { positions }: the Phoenix has landed (free
	// spins): it rises from its cell(s) over the whole screen while every ember doubles. Not awaited;
	// the round gives it about 0.9 s (0.45 s until the embers double, 0.45 s after) at normal speed.
	import { Sprite } from 'pixi-svelte';
	import { MainContainer } from 'components-layout';

	import { getContext } from '../../../game/context';
	import BoardContainer from '../../../components/BoardContainer.svelte';
	import { createAnim, EASE } from '../anim';
	import { cellCentre, CELL } from '../layout';
	import { PAL } from '../palette';

	const context = getContext();
	const anim = createAnim();
	const canvas = $derived(context.stateLayoutDerived.canvasSizes());
	let flash = $state(0);
	let marks = $state<{ x: number; y: number }[]>([]);

	context.eventEmitter.subscribeOnMount({
		phoenixFlash: ({ positions }) => {
			marks = positions.map((position) => cellCentre(position.reel, position.row - 1));
			const proxy = { flash: 0 };
			const write = () => (flash = proxy.flash);
			anim
				.timeline()
				.to(proxy, { flash: 1, duration: 0.18, ease: EASE.out, onUpdate: write })
				.to(proxy, { flash: 0, duration: 0.7, ease: EASE.linger, onUpdate: write })
				.call(() => (marks = []));
			anim.shake(context.stateGame.shake, { intensity: 10, duration: 0.5 });
		},
	});
</script>

{#if flash > 0.001}
	<MainContainer>
		<BoardContainer>
			{#each marks as mark}
				<Sprite key="fx_glow.png" anchor={0.5} blendMode="add" tint={PAL.white} alpha={flash} x={mark.x} y={mark.y} width={CELL * (2 + 4 * flash)} height={CELL * (2 + 4 * flash)} />
			{/each}
		</BoardContainer>
	</MainContainer>
	<Sprite key="fx_white.png" blendMode="add" tint={PAL.ember2} alpha={flash * 0.35} width={canvas.width} height={canvas.height} />
{/if}
