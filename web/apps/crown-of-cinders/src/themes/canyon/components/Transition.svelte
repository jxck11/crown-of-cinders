<script lang="ts">
	import { onMount } from 'svelte';
	import * as PIXI from 'pixi.js';

	import { getContextParent } from 'pixi-svelte';
	import { waitForTimeout } from 'utils-shared/wait';

	import { getContext } from '../../../game/context';

	// Coyote Canyon's scene change: a dust storm blows in from the left, covers the screen, and blows
	// on out to the right with tumbleweeds bowling along in it. The promise resolves while the screen
	// is fully covered, so the scene behind can change before it clears.
	const context = getContext();
	const parentContext = getContextParent();
	const texture = (key: string) => context.stateApp.loadedAssets[key] as PIXI.Texture;

	const COVER = 0.48; // seconds until the screen is covered
	const HOLD = 0.12;
	const CLEAR = 0.75;
	const DUST = 0xd9a066;

	const root = new PIXI.Container();
	root.visible = false;
	const wash = new PIXI.Sprite(PIXI.Texture.WHITE);
	wash.tint = DUST;
	root.addChild(wash);
	const clouds = Array.from({ length: 34 }, (_, index) => {
		const item = new PIXI.Sprite(texture('puff.png'));
		item.anchor.set(0.5);
		item.tint = index % 3 === 0 ? 0xf0c890 : index % 3 === 1 ? DUST : 0xb97a48;
		root.addChild(item);
		return { item, lane: Math.random(), lead: Math.random() * 0.35, size: 0.45 + Math.random() * 0.5, turn: (Math.random() - 0.5) * 3 };
	});
	// a tumbleweed is a ball of scribbled twigs
	const weeds = [0.62, 0.8, 0.9].map((lane, index) => {
		const item = new PIXI.Graphics();
		for (let twig = 0; twig < 9; twig += 1) {
			const tilt = (twig / 9) * Math.PI;
			item.ellipse(Math.cos(tilt * 3) * 6, Math.sin(tilt * 2) * 6, 44 - (twig % 3) * 9, 30 + (twig % 4) * 4).stroke({ color: twig % 2 ? 0x7a4a22 : 0x3b1a16, width: 4 });
			item.rotation = 0;
		}
		item.circle(0, 0, 46).stroke({ color: 0x3b1a16, width: 5 });
		root.addChild(item);
		return { item, lane, lag: 0.1 + index * 0.16, size: 1 + index * 0.35 };
	});
	const streaks = Array.from({ length: 26 }, () => {
		const item = new PIXI.Sprite(texture('streak.png'));
		item.anchor.set(0.5);
		item.blendMode = 'add';
		root.addChild(item);
		return { item, lane: Math.random(), speed: 1.6 + Math.random() * 1.6, offset: Math.random(), size: 0.12 + Math.random() * 0.2 };
	});

	let time = -1;

	context.eventEmitter.subscribeOnMount({
		transition: async () => {
			time = 0;
			await waitForTimeout((COVER + HOLD * 0.5) * 1000);
		},
	});

	parentContext.addToParent(root);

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
			const cover = Math.min(1, time / COVER);
			const clear = Math.max(0, (time - COVER - HOLD) / CLEAR);
			const span = Math.max(width, height);

			// the solid colour behind the clouds guarantees nothing shows through at the peak
			wash.width = width;
			wash.height = height;
			wash.alpha = Math.max(0, Math.min(1, (cover - 0.45) / 0.45)) * (1 - clear) ** 2;

			// the storm front runs left to right over the whole change
			const along = time / total;
			clouds.forEach((cloud) => {
				const size = span * cloud.size;
				const run = Math.min(1.4, (along * 1.9 + cloud.lead) * (0.8 + cloud.lane * 0.4));
				cloud.item.x = -size * 0.6 + (width + size * 1.2) * run;
				cloud.item.y = height * (cloud.lane * 1.1 - 0.05) + Math.sin(time * 5 + cloud.lead * 20) * 12;
				cloud.item.width = cloud.item.height = size;
				cloud.item.rotation += cloud.turn * (ticker.deltaMS / 1000);
				cloud.item.alpha = Math.min(1, cover * 3) * 0.85 * (1 - clear) ** 1.2;
			});
			streaks.forEach((streak) => {
				const run = (time * streak.speed + streak.offset) % 1;
				streak.item.x = width * (run * 1.4 - 0.2);
				streak.item.y = height * streak.lane;
				streak.item.width = span * streak.size;
				streak.item.height = 5;
				streak.item.rotation = 0;
				streak.item.alpha = Math.min(1, cover * 2) * (1 - clear) * 0.5;
			});
			weeds.forEach((weed) => {
				const run = Math.max(0, along - weed.lag) / (1 - weed.lag);
				const radius = 46 * weed.size * (span / 1400);
				weed.item.scale.set(weed.size * (span / 1400));
				weed.item.x = -radius * 2 + (width + radius * 4) * run;
				// bowls along in low hops
				weed.item.y = height * weed.lane - Math.abs(Math.sin(run * Math.PI * 4.5)) * height * 0.09;
				weed.item.rotation = (weed.item.x / radius) * 0.9;
				weed.item.alpha = run > 0 ? 1 : 0;
			});
		};
		PIXI.Ticker.shared.add(tick);
		return () => {
			PIXI.Ticker.shared.remove(tick);
		};
	});
</script>
