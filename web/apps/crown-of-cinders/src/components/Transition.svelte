<script lang="ts" module>
	export type EmitterEventTransition = { type: 'transition' };
</script>

<script lang="ts">
	import { onMount } from 'svelte';
	import * as PIXI from 'pixi.js';

	import { getContextParent } from 'pixi-svelte';
	import { waitForTimeout } from 'utils-shared/wait';

	import { getContext } from '../game/context';

	// A wall of fire climbs the screen, whites out, and burns off upward. The promise resolves while the
	// screen is fully covered, so the scene behind can change before it clears.
	const context = getContext();
	const parentContext = getContextParent();
	const texture = (key: string) => context.stateApp.loadedAssets[key] as PIXI.Texture;

	const RISE = 0.48; // seconds to cover the screen
	const HOLD = 0.12;
	const CLEAR = 0.75;

	const root = new PIXI.Container();
	root.visible = false;
	const wash = new PIXI.Sprite(PIXI.Texture.WHITE);
	wash.tint = 0xd8481c;
	root.addChild(wash);
	const COLUMNS = 13;
	const flames = Array.from({ length: COLUMNS * 2 }, (_, index) => {
		const item = new PIXI.Sprite(texture('flame_0.png'));
		item.anchor.set(0.5, 1);
		item.blendMode = 'add';
		root.addChild(item);
		return { item, column: index % COLUMNS, back: index >= COLUMNS, phase: Math.floor(Math.random() * 8), lag: Math.random() * 0.22, tall: 0.85 + Math.random() * 0.4 };
	});
	const white = new PIXI.Sprite(PIXI.Texture.WHITE);
	white.tint = 0xfff3be;
	white.blendMode = 'add';
	root.addChild(white);
	const sparks = Array.from({ length: 70 }, () => {
		const item = new PIXI.Sprite(texture('spark.png'));
		item.anchor.set(0.5);
		item.blendMode = 'add';
		root.addChild(item);
		return { item, x: Math.random(), speed: 0.9 + Math.random() * 1.3, offset: Math.random(), size: 10 + Math.random() * 26, sway: Math.random() * 6 };
	});

	let time = -1;

	context.eventEmitter.subscribeOnMount({
		transition: async () => {
			time = 0;
			await waitForTimeout((RISE + HOLD * 0.5) * 1000);
		},
	});

	parentContext.addToParent(root);

	onMount(() => {
		const tick = (ticker: PIXI.Ticker) => {
			if (time < 0) return;
			time += Math.min(ticker.deltaMS, 50) / 1000;
			const total = RISE + HOLD + CLEAR;
			if (time >= total) {
				time = -1;
				root.visible = false;
				return;
			}
			root.visible = true;
			const { width, height } = context.stateLayoutDerived.canvasSizes();
			const rise = Math.min(1, time / RISE);
			const clear = Math.max(0, (time - RISE - HOLD) / CLEAR);
			const frame = Math.floor(time * 14);

			// the solid colour behind the flames guarantees nothing shows through at the peak
			wash.width = width;
			wash.height = height;
			wash.alpha = Math.max(0, Math.min(1, (rise - 0.45) / 0.45)) * (1 - clear) ** 2;
			white.width = width;
			white.height = height;
			white.alpha = Math.max(0, 1 - Math.abs(time - RISE - HOLD * 0.5) / 0.25) * 0.3;

			const columnWidth = width / (COLUMNS - 1);
			flames.forEach((flame) => {
				const grow = Math.max(0, Math.min(1, (rise - flame.lag) / (1 - flame.lag)));
				const eased = 1 - (1 - grow) ** 2;
				const flameHeight = height * (flame.back ? 1.75 : 1.35) * flame.tall * eased;
				flame.item.texture = texture(`flame_${(frame + flame.phase) % 8}.png`);
				flame.item.height = Math.max(1, flameHeight);
				flame.item.width = columnWidth * (flame.back ? 3.4 : 2.6);
				flame.item.x = flame.column * columnWidth + (flame.back ? columnWidth * 0.5 : 0);
				// burning off: the fire lifts away and thins out
				flame.item.y = height * (1.04 - clear * clear * 1.7 * flame.tall);
				flame.item.alpha = (flame.back ? 0.4 : 0.6) * (1 - clear) ** 1.5;
			});
			sparks.forEach((spark) => {
				const along = (time * spark.speed * 0.9 + spark.offset) % 1;
				spark.item.x = (spark.x + Math.sin(time * 3 + spark.sway) * 0.03) * width;
				spark.item.y = height * (1.05 - along * 1.2);
				spark.item.width = spark.item.height = spark.size * (1 - along * 0.6);
				spark.item.alpha = Math.min(1, rise * 2) * (1 - clear) * (1 - along);
			});
		};
		PIXI.Ticker.shared.add(tick);
		return () => {
			PIXI.Ticker.shared.remove(tick);
		};
	});
</script>
