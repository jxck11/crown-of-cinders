<script lang="ts">
	import { onMount } from 'svelte';
	import * as PIXI from 'pixi.js';

	import { getContextParent } from 'pixi-svelte';

	import { getContext } from '../../game/context';
	import { LAYOUTS, type LayoutType } from './layout';
	import { PAL } from './kit';

	// The title, set down in the garden like a painted sign. It floats a little and its fire glows.
	const context = getContext();
	const texture = (key: string) => context.stateApp.loadedAssets[key] as PIXI.Texture;
	const root = new PIXI.Container();
	const glow = new PIXI.Sprite(texture('g_glow.png'));
	glow.anchor.set(0.5);
	glow.blendMode = 'add';
	glow.tint = PAL.lava1;
	const sign = new PIXI.Sprite(texture('logo.png'));
	sign.anchor.set(0.5);
	root.addChild(glow, sign);
	getContextParent().addToParent(root);

	onMount(() => {
		let time = 0;
		const tick = (ticker: PIXI.Ticker) => {
			time += Math.min(ticker.deltaMS, 50) / 1000;
			const spot = LAYOUTS[context.stateLayoutDerived.layoutType() as LayoutType].logo;
			root.position.set(spot.x, spot.y + 4 * Math.sin(time * 1.1));
			root.scale.set(spot.scale * (1 + 0.012 * Math.sin(time * 1.7)));
			root.rotation = 0.012 * Math.sin(time * 0.8);
			glow.width = 900;
			glow.height = 520;
			glow.alpha = 0.2 + 0.06 * Math.sin(time * 2.3) + (context.stateGame.gameType === 'freegame' ? 0.14 : 0);
		};
		tick({ deltaMS: 0 } as PIXI.Ticker);
		PIXI.Ticker.shared.add(tick);
		return () => PIXI.Ticker.shared.remove(tick);
	});
</script>
