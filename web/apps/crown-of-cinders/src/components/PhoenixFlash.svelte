<script lang="ts" module>
	import type { Position } from '../game/types';

	export type EmitterEventPhoenixFlash = { type: 'phoenixFlash'; positions: Position[] };
</script>

<script lang="ts">
	import { Tween } from 'svelte/motion';
	import { cubicOut } from 'svelte/easing';

	import { Sprite } from 'pixi-svelte';
	import { CanvasSizeRectangle } from 'components-layout';
	import { MainContainer } from 'components-layout';

	import { getContext } from '../game/context';
	import { BOARD_SIZES, SYMBOL_SIZE } from '../game/constants';
	import { getSymbolX, getSymbolY } from '../game/utils';
	import BoardContainer from './BoardContainer.svelte';

	const context = getContext();
	const flash = new Tween(0);
	const ring = new Tween(0);

	let positions = $state<Position[]>([]);

	// a Phoenix sends a ring of fire across the grid and flashes the screen
	context.eventEmitter.subscribeOnMount({
		phoenixFlash: async (emitterEvent) => {
			positions = emitterEvent.positions;
			ring.set(0, { duration: 0 });
			ring.set(1, { duration: 800, easing: cubicOut });
			await flash.set(0.5, { duration: 120 });
			await flash.set(0, { duration: 600 });
			positions = [];
		},
	});
</script>

{#if flash.current > 0}
	<CanvasSizeRectangle backgroundColor={0xffb020} backgroundAlpha={flash.current} />
{/if}

{#if positions.length > 0}
	<MainContainer>
		<BoardContainer>
			{#each positions as position}
				<Sprite
					key="glow.png"
					anchor={0.5}
					blendMode="add"
					x={getSymbolX(position.reel)}
					y={getSymbolY(position.row - 1)}
					alpha={1 - ring.current}
					width={SYMBOL_SIZE + BOARD_SIZES.width * 2.2 * ring.current}
					height={SYMBOL_SIZE + BOARD_SIZES.width * 2.2 * ring.current}
				/>
			{/each}
		</BoardContainer>
	</MainContainer>
{/if}
