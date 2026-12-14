<script lang="ts">
	// A 9-slice (or 3-slice) piece of the rendered kit, stretched without squashing its ends.
	// The insets are in source pixels; `k` scales the ends (source px -> units).
	import * as PIXI from 'pixi.js';
	import { getContextApp, getContextParent } from 'pixi-svelte';

	type Props = {
		key: string;
		width: number;
		height: number;
		x?: number;
		y?: number;
		slice: [number, number, number, number]; // left, top, right, bottom
		k?: number;
		alpha?: number;
		tint?: number;
	};
	const props: Props = $props();
	const app = getContextApp();
	const parent = getContextParent();
	const texture = (app.stateApp.loadedAssets?.[props.key] ?? PIXI.Texture.EMPTY) as PIXI.Texture;
	const [leftWidth, topHeight, rightWidth, bottomHeight] = props.slice;
	const sprite = new PIXI.NineSliceSprite({ texture, leftWidth, topHeight, rightWidth, bottomHeight });

	$effect(() => {
		const k = props.k ?? 1;
		// centred on x, y
		sprite.scale.set(k);
		sprite.width = props.width / k;
		sprite.height = props.height / k;
		sprite.scale.set(k);
		// atlas frames carry a centre anchor; older NineSliceSprites have none and hang from their corner
		const centred = 'anchor' in sprite && !!sprite.anchor;
		if (centred) sprite.anchor.set(0.5);
		sprite.x = (props.x ?? 0) - (centred ? 0 : props.width / 2);
		sprite.y = (props.y ?? 0) - (centred ? 0 : props.height / 2);
		sprite.alpha = props.alpha ?? 1;
		sprite.tint = props.tint ?? 0xffffff;
	});
	parent.addToParent(sprite);
</script>
