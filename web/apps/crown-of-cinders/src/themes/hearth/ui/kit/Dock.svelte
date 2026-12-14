<script lang="ts">
	// The dock the controls sit on: the rendered stone course with its ember-gold top rail
	// (ui_bar_tile, 512 x 176, seamless along x), laid across the whole window. Taller docks (phones
	// upright, tablet) continue downwards with the tile's two stone courses (rows 40..176).
	import * as PIXI from 'pixi.js';
	import { BaseSprite, getContextApp } from 'pixi-svelte';

	type Props = { left: number; right: number; bottom: number; height: number; tile: number };
	const props: Props = $props();
	const app = getContextApp();
	const RAIL = 40;
	const base = app.stateApp.loadedAssets?.['ui_bar_tile.png'] as PIXI.Texture;
	// half a texel in from the edges so neighbours never show a seam
	const cut = (y: number, height: number) => new PIXI.Texture({ source: base.source, frame: new PIXI.Rectangle(base.frame.x + 0.5, base.frame.y + y, base.frame.width - 1, height) });
	const whole = cut(0.5, 175);
	const stone = cut(RAIL + 0.5, 135);

	const pieces = $derived.by(() => {
		const { left, right, bottom, height, tile } = props;
		const width = 511 * tile;
		const top = bottom - height;
		const start = Math.floor(left / width) * width;
		const list: { texture: PIXI.Texture; x: number; y: number; width: number; height: number }[] = [];
		for (let x = start; x < right; x += width) {
			list.push({ texture: whole, x, y: top, width: width + 0.6, height: 175 * tile + 0.6 });
			for (let y = top + 175 * tile; y < bottom + 60; y += 135 * tile) list.push({ texture: stone, x, y, width: width + 0.6, height: 135 * tile + 0.6 });
		}
		return list;
	});
</script>

{#each pieces as piece, index (index)}
	<BaseSprite texture={piece.texture} x={piece.x} y={piece.y} width={piece.width} height={piece.height} />
{/each}
