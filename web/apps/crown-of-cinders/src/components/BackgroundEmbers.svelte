<script lang="ts">
	import { onMount } from 'svelte';
	import * as PIXI from 'pixi.js';

	import { getContextParent } from 'pixi-svelte';

	import { getContext } from '../game/context';

	type Props = { count: number };

	const props: Props = $props();
	const context = getContext();
	const parentContext = getContextParent();

	// Rising sparks, drawn straight with Pixi so that they cost nothing in Svelte.
	const MAX = 80;
	const container = new PIXI.Container();
	container.zIndex = -1;
	const texture = context.stateApp.loadedAssets['spark.png'] as PIXI.Texture;
	const sparks = Array.from({ length: MAX }, () => {
		const sprite = new PIXI.Sprite(texture);
		sprite.anchor.set(0.5);
		sprite.blendMode = 'add';
		container.addChild(sprite);
		return { sprite, x: Math.random(), y: Math.random(), speed: 0, sway: 0, phase: 0, size: 0 };
	});
	const reset = (spark: (typeof sparks)[number], fromBottom: boolean) => {
		spark.x = Math.random();
		spark.y = fromBottom ? 1.05 : Math.random();
		spark.speed = 0.03 + Math.random() * 0.09;
		spark.sway = 0.01 + Math.random() * 0.03;
		spark.phase = Math.random() * Math.PI * 2;
		spark.size = 5 + Math.random() * 13;
	};
	sparks.forEach((spark) => reset(spark, false));

	parentContext.addToParent(container);

	onMount(() => {
		let time = 0;
		const tick = (ticker: PIXI.Ticker) => {
			const delta = ticker.deltaMS / 1000;
			time += delta;
			const { width, height } = context.stateLayoutDerived.canvasSizes();
			const unit = Math.min(width, height) / 800;
			sparks.forEach((spark, index) => {
				spark.sprite.visible = index < props.count;
				if (!spark.sprite.visible) return;
				spark.y -= spark.speed * delta;
				if (spark.y < -0.05) reset(spark, true);
				spark.sprite.x = (spark.x + Math.sin(time * 0.8 + spark.phase) * spark.sway) * width;
				spark.sprite.y = spark.y * height;
				spark.sprite.width = spark.sprite.height = spark.size * unit;
				spark.sprite.alpha = Math.min(1, spark.y * 2.2) * (0.5 + 0.5 * Math.sin(time * 3 + spark.phase));
			});
		};
		PIXI.Ticker.shared.add(tick);
		return () => {
			PIXI.Ticker.shared.remove(tick);
		};
	});
</script>
