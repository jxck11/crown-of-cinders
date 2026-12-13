<script lang="ts">
	import { onMount } from 'svelte';
	import * as PIXI from 'pixi.js';

	import { getContextParent } from 'pixi-svelte';

	import { getContext } from '../../game/context';
	import { BOARD_SIZES, SYMBOL_SIZE } from '../../game/constants';
	import type { Position } from '../../game/types';
	import { PAL, clamp, hump, outCubic, random } from './kit';

	// A Phoenix lands. Seen from above, the first thing is its shadow: a great winged shape crosses
	// the garden. Then the whole garden flashes with firelight and a ring of fire rolls out from the
	// bird over every dish, with feathers of flame falling behind it.
	const context = getContext();
	const texture = (key: string) => context.stateApp.loadedAssets[key] as PIXI.Texture;

	const root = new PIXI.Container();
	const flash = new PIXI.Sprite(texture('g_white.png'));
	flash.tint = PAL.lava2;
	flash.blendMode = 'add';
	const wings = new PIXI.Container();
	// body and two swept wings, all soft shadow
	const shadowPart = (x: number, y: number, width: number, height: number, rotation: number) => {
		const item = new PIXI.Sprite(texture('g_shadow.png'));
		item.anchor.set(0.5);
		item.position.set(x, y);
		item.width = width;
		item.height = height;
		item.rotation = rotation;
		wings.addChild(item);
		return item;
	};
	shadowPart(0, 0, 520, 260, Math.PI / 2);
	const wingL = shadowPart(-300, -40, 820, 330, -0.35);
	const wingR = shadowPart(300, -40, 820, 330, 0.35);
	const rings = new PIXI.Container();
	const feathers = new PIXI.Container();
	root.addChild(wings, flash, rings, feathers);
	root.visible = false;

	type Ring = { item: PIXI.Sprite; x: number; y: number };
	type Feather = { item: PIXI.Sprite; x: number; y: number; vx: number; vy: number; spin: number; delay: number };
	let ringList: Ring[] = [];
	let featherList: Feather[] = [];
	let time = -1;
	const SWEEP = 0.5;
	const TOTAL = 1.5;

	context.eventEmitter.subscribeOnMount({
		phoenixFlash: ({ positions }: { positions: Position[] }) => {
			rings.removeChildren().forEach((child) => child.destroy());
			feathers.removeChildren().forEach((child) => child.destroy());
			const board = context.stateGameDerived.boardLayout();
			const main = context.stateLayoutDerived.mainLayout();
			const canvas = context.stateLayoutDerived.canvasSizes();
			// board units to canvas pixels
			const toCanvas = (x: number, y: number) => ({
				x: canvas.width / 2 + (board.x + (x - BOARD_SIZES.width / 2) * board.scale - main.width / 2) * main.scale,
				y: canvas.height / 2 + (board.y + (y - BOARD_SIZES.height / 2) * board.scale - main.height / 2) * main.scale,
			});
			ringList = positions.flatMap((position) => {
				const point = toCanvas((position.reel + 0.5) * SYMBOL_SIZE, (position.row - 0.5) * SYMBOL_SIZE);
				return ['g_ring.png', 'g_ringsoft.png'].map((key) => {
					const item = new PIXI.Sprite(texture(key));
					item.anchor.set(0.5);
					item.blendMode = 'add';
					item.tint = key === 'g_ring.png' ? PAL.lava3 : PAL.lava1;
					rings.addChild(item);
					return { item, ...point };
				});
			});
			featherList = Array.from({ length: 26 }, () => {
				const item = new PIXI.Sprite(texture(`g_flame_${Math.floor(random(0, 6))}.png`));
				item.anchor.set(0.5);
				item.blendMode = 'add';
				feathers.addChild(item);
				return { item, x: random(0, canvas.width), y: random(-0.3, 0.5) * canvas.height, vx: random(-40, 40), vy: random(160, 420), spin: random(-3, 3), delay: SWEEP + random(0, 0.35) };
			});
			time = 0;
		},
	});

	getContextParent().addToParent(root);

	onMount(() => {
		const tick = (ticker: PIXI.Ticker) => {
			if (time < 0) return;
			const seconds = Math.min(ticker.deltaMS, 50) / 1000;
			time += seconds;
			if (time >= TOTAL) {
				time = -1;
				root.visible = false;
				return;
			}
			root.visible = true;
			const canvas = context.stateLayoutDerived.canvasSizes();
			const reach = Math.max(canvas.width, canvas.height);
			const unit = reach / 1400;

			// the shadow crosses from the top left to the bottom right, wings beating once
			const sweep = clamp(time / SWEEP);
			wings.visible = sweep < 1;
			wings.position.set(canvas.width * (-0.3 + 1.6 * sweep), canvas.height * (-0.2 + 1.4 * sweep));
			wings.rotation = 0.6;
			wings.scale.set(unit * 1.5);
			wings.alpha = 0.75 * hump(sweep) ** 0.5;
			const beat = Math.sin(sweep * Math.PI * 2) * 0.25;
			wingL.rotation = -0.35 - beat;
			wingR.rotation = 0.35 + beat;

			const after = clamp((time - SWEEP * 0.8) / (TOTAL - SWEEP * 0.8));
			flash.width = canvas.width;
			flash.height = canvas.height;
			flash.alpha = after > 0 ? 0.42 * (1 - after) ** 2 * clamp(after * 12) : 0;
			ringList.forEach(({ item, x, y }, index) => {
				const grow = outCubic(after);
				item.visible = after > 0;
				item.position.set(x, y);
				item.width = item.height = (index % 2 ? 0.9 : 1) * (80 * unit + reach * 1.5 * grow);
				item.alpha = (1 - after) * (index % 2 ? 0.5 : 0.85);
			});
			featherList.forEach((feather) => {
				const age = time - feather.delay;
				feather.item.visible = age > 0;
				if (age <= 0) return;
				feather.x += feather.vx * seconds;
				feather.y += feather.vy * unit * seconds;
				feather.item.position.set(feather.x, feather.y);
				feather.item.rotation += feather.spin * seconds;
				feather.item.width = 26 * unit;
				feather.item.height = 42 * unit;
				feather.item.alpha = clamp(age * 6) * clamp((TOTAL - time) * 3);
			});
		};
		PIXI.Ticker.shared.add(tick);
		return () => PIXI.Ticker.shared.remove(tick);
	});
</script>
