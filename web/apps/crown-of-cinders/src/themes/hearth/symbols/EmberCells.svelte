<script lang="ts">
	// STUB (symbols worker owns this file). The ember cells: a slab of the bed that has become a
	// multiplier (x2..x256) cracks and glows hotter with each level. Mounted twice by the Scene:
	//   layer="under"  below the symbols: the glowing slab (scene_ember_<level>.png, levels 1..4)
	//   layer="over"   above the symbols: the multiplier number, and the heat that runs to a cell
	// Reads stateGame.embers[reel][row] (0 = cold). Handles 'stageCast' (cells are about to light,
	// CAST_LANDS[power] ms from now, at game speed) and 'fxLand'; broadcasts 'fxEmber' when a cell
	// changes (the audio map and any effect layer listen to it). Nothing here is awaited.
	import { Container, Sprite, Text } from 'pixi-svelte';

	import { getContext } from '../../../game/context';
	import { CAST_LANDS } from '../../../game/constants';
	import { createAnim, EASE, SPRING } from '../anim';
	import { cellCentre, emberLevel, CELL } from '../layout';
	import { PAL, HEAT, display } from '../palette';

	type Props = { layer: 'under' | 'over' };
	const props: Props = $props();
	const context = getContext();
	const anim = createAnim();

	const REELS = context.stateGame.embers.length;
	const ROWS = context.stateGame.embers[0].length;
	const index = (reel: number, row: number) => reel * ROWS + row;
	// one animated scale per cell (the stamp when it lights, the punch when it grows)
	let pop = $state(Array.from({ length: REELS * ROWS }, () => 1));
	let heat = $state<{ x: number; y: number; alpha: number }[]>([]);
	const seen: number[] = Array.from({ length: REELS * ROWS }, () => 0);

	$effect(() => {
		context.stateGame.embers.forEach((reel, reelIndex) =>
			reel.forEach((value, rowIndex) => {
				const cell = index(reelIndex, rowIndex);
				if (value === seen[cell]) return;
				const before = seen[cell];
				seen[cell] = value;
				if (value <= 0) return;
				const proxy = { scale: before === 0 ? 0.3 : 1.5 };
				anim.to(proxy, { scale: 1, ...(before === 0 ? SPRING.pop : SPRING.punch), onUpdate: () => (pop[cell] = proxy.scale) });
				if (props.layer === 'over') {
					context.eventEmitter.broadcast({ type: 'fxEmber', ...cellCentre(reelIndex, rowIndex), value });
				}
			}),
		);
	});

	context.eventEmitter.subscribeOnMount({
		// heat runs to the cells and arrives when they light (book rows: 1 is the top row in view)
		stageCast: ({ cells, power }) => {
			if (props.layer !== 'over') return;
			const marks = cells.map((cell) => ({ ...cellCentre(cell.reel, cell.row - 1), alpha: 0 }));
			heat = marks;
			const proxy = { alpha: 0 };
			const tl = anim.timeline();
			tl.to(proxy, { alpha: 0.8, duration: CAST_LANDS[power] / 1000, ease: EASE.in, onUpdate: () => (heat = marks.map((mark) => ({ ...mark, alpha: proxy.alpha }))) })
				.to(proxy, { alpha: 0, duration: 0.25, ease: EASE.out, onUpdate: () => (heat = marks.map((mark) => ({ ...mark, alpha: proxy.alpha }))) })
				.call(() => (heat = []));
		},
		// a symbol has come to rest on a slab at x, y (board units): dust and sparks go here
		fxLand: () => {},
	});
</script>

{#each context.stateGame.embers as reel, reelIndex}
	{#each reel as value, rowIndex}
		{#if value > 0}
			{@const centre = cellCentre(reelIndex, rowIndex)}
			{@const level = emberLevel(value)}
			{#if props.layer === 'under'}
				<Sprite key="scene_ember_{level}.png" anchor={0.5} x={centre.x} y={centre.y} width={CELL * 1.28} height={CELL * 1.28} />
			{:else}
				<Container x={centre.x + CELL * 0.26} y={centre.y + CELL * 0.34} scale={pop[index(reelIndex, rowIndex)]}>
					<Sprite key="scene_ember_plate.png" anchor={0.5} width={46} height={23} />
					<Text anchor={0.5} text="x{value}" style={display(17, HEAT[level])} />
				</Container>
			{/if}
		{/if}
	{/each}
{/each}

{#each heat as mark}
	<Sprite key="fx_glow.png" anchor={0.5} blendMode="add" tint={PAL.ember2} alpha={mark.alpha} x={mark.x} y={mark.y} width={CELL * 1.6} height={CELL * 1.6} />
{/each}
