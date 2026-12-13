<script lang="ts">
	import { onMount } from 'svelte';
	import * as PIXI from 'pixi.js';

	import { getContextParent } from 'pixi-svelte';

	import { getContext } from '../../game/context';
	import { BOARD_DIMENSIONS, SYMBOL_SIZE } from '../../game/constants';
	import { getSymbolX, getSymbolY } from '../../game/utils';
	import { PAL, approach } from './kit';

	// See Anticipation.svelte: the dishes of a reel that is still turning, lit in a wave from the foot up.
	const context = getContext();
	const texture = (key: string) => context.stateApp.loadedAssets[key] as PIXI.Texture;

	const root = new PIXI.Container();
	const reels = context.stateGame.board.map((_, reelIndex) => {
		const group = new PIXI.Container();
		group.x = getSymbolX(reelIndex);
		group.visible = false;
		root.addChild(group);
		const dishes = Array.from({ length: BOARD_DIMENSIONS.y }, (_, row) => {
			const glow = new PIXI.Sprite(texture('g_glow.png'));
			const dish = new PIXI.Sprite(texture('g_dish_hot.png'));
			[glow, dish].forEach((item) => {
				item.anchor.set(0.5);
				item.y = getSymbolY(row);
				group.addChild(item);
			});
			glow.blendMode = 'add';
			glow.tint = PAL.lava2;
			return { glow, dish };
		});
		return { group, dishes, level: 0, run: 0 };
	});
	getContextParent().addToParent(root);
	onMount(() => {
		const tick = (ticker: PIXI.Ticker) => {
			const seconds = Math.min(ticker.deltaMS, 50) / 1000;
			reels.forEach((reel, reelIndex) => {
				const lit = context.stateGame.board[reelIndex]?.reelState.anticipating ? 1 : 0;
				reel.level = approach(reel.level, lit, lit ? 14 : 7, seconds);
				reel.run = lit ? reel.run + seconds : 0;
				reel.group.visible = reel.level > 0.01;
				if (!reel.group.visible) return;
				const pace = 2.2 + Math.min(2.4, reel.run * 1.2); // waves a second
				reel.dishes.forEach(({ glow, dish }, row) => {
					const wave = (reel.run * pace + row / BOARD_DIMENSIONS.y) % 1;
					const hit = Math.max(0, 1 - wave * 2.4);
					dish.alpha = reel.level * (0.35 + 0.65 * hit);
					dish.width = dish.height = SYMBOL_SIZE * 1.28 * (1 + 0.12 * hit);
					glow.alpha = reel.level * (0.2 + 0.5 * hit);
					glow.width = glow.height = SYMBOL_SIZE * (1.5 + 0.5 * hit);
				});
			});
		};
		PIXI.Ticker.shared.add(tick);
		return () => PIXI.Ticker.shared.remove(tick);
	});
</script>
