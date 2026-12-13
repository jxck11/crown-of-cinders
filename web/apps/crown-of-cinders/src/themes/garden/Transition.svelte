<script lang="ts">
	import { onMount } from 'svelte';
	import * as PIXI from 'pixi.js';

	import { getContextParent } from 'pixi-svelte';
	import { waitForTimeout } from 'utils-shared/wait';

	import { getContext } from '../../game/context';
	import { PAL, clamp, smooth } from './kit';

	// Between the day garden and the night garden a gust carries a wall of maple leaves across the
	// screen. The promise resolves while the screen is fully covered, so the scene behind can change
	// before the leaves have blown through.
	const context = getContext();
	const texture = (key: string) => context.stateApp.loadedAssets[key] as PIXI.Texture;

	const COVER = 0.5; // seconds until nothing shows through
	const HOLD = 0.14;
	const CLEAR = 0.7;

	const root = new PIXI.Container();
	root.visible = false;
	// the solid colour behind the leaves guarantees nothing shows through at the peak
	const wash = new PIXI.Sprite(texture('g_white.png'));
	wash.tint = 0x3a1420;
	root.addChild(wash);
	const TINTS = [0xffffff, 0xffeedd, 0xf0d8c8, 0xd8b8b0];
	const leaves = Array.from({ length: 190 }, (_, index) => {
		const item = new PIXI.Sprite(texture(`g_maple_${index % 3}.png`));
		item.anchor.set(0.5);
		item.tint = TINTS[index % TINTS.length];
		root.addChild(item);
		return {
			item,
			lane: Math.random(), // where across the wind it flies
			lead: Math.random(), // how far ahead of the gust's front
			size: 0.06 + Math.random() * 0.09,
			spin: (Math.random() - 0.5) * 9,
			phase: Math.random() * 6.28,
		};
	});

	let time = -1;

	context.eventEmitter.subscribeOnMount({
		transition: async () => {
			time = 0;
			await waitForTimeout((COVER + HOLD * 0.5) * 1000);
		},
	});

	getContextParent().addToParent(root);

	onMount(() => {
		const tick = (ticker: PIXI.Ticker) => {
			if (time < 0) return;
			time += Math.min(ticker.deltaMS, 50) / 1000;
			const total = COVER + HOLD + CLEAR;
			if (time >= total) {
				time = -1;
				root.visible = false;
				return;
			}
			root.visible = true;
			const { width, height } = context.stateLayoutDerived.canvasSizes();
			const reach = Math.hypot(width, height);
			const cover = clamp(time / COVER);
			const clear = clamp((time - COVER - HOLD) / CLEAR);
			wash.width = width;
			wash.height = height;
			wash.alpha = smooth(clamp((cover - 0.35) / 0.55)) * (1 - smooth(clamp(clear / 0.6)));

			// the gust travels from the top left corner to the bottom right; a leaf's place along it is
			// the front of the gust less its own lead, so the leaves arrive as a wall and leave as one
			const front = (time / total) * 2.3 - 0.15;
			const along = { x: width / reach, y: height / reach };
			leaves.forEach((leaf) => {
				const travel = front - leaf.lead * 0.95;
				const across = (leaf.lane - 0.5) * 1.5 + 0.06 * Math.sin(time * 5 + leaf.phase);
				leaf.item.position.set(
					width / 2 + (travel - 0.5) * reach * along.x - across * reach * along.y,
					height / 2 + (travel - 0.5) * reach * along.y + across * reach * along.x,
				);
				const size = leaf.size * Math.max(width, height) * 1.25;
				leaf.item.rotation = leaf.phase + time * leaf.spin;
				leaf.item.width = size * (0.6 + 0.4 * Math.abs(Math.sin(time * 4 + leaf.phase)));
				leaf.item.height = size;
			});
		};
		PIXI.Ticker.shared.add(tick);
		return () => {
			PIXI.Ticker.shared.remove(tick);
		};
	});
</script>
