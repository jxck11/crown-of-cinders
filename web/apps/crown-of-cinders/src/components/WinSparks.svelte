<script lang="ts">
	import { onMount } from 'svelte';
	import * as PIXI from 'pixi.js';

	import { getContextParent } from 'pixi-svelte';

	import { getContext } from '../game/context';

	type Props = { emit: boolean };

	const props: Props = $props();
	const context = getContext();
	const parentContext = getContextParent();

	// a fountain of sparks behind the big win banner
	const container = new PIXI.Container();
	const texture = context.stateApp.loadedAssets['spark.png'] as PIXI.Texture;
	const sparks = Array.from({ length: 120 }, () => {
		const sprite = new PIXI.Sprite(texture);
		sprite.anchor.set(0.5);
		sprite.blendMode = 'add';
		sprite.visible = false;
		container.addChild(sprite);
		return { sprite, x: 0, y: 0, vx: 0, vy: 0, life: 0, size: 0 };
	});

	parentContext.addToParent(container);

	onMount(() => {
		const tick = (ticker: PIXI.Ticker) => {
			const delta = Math.min(ticker.deltaMS, 50) / 1000;
			const { width, height } = context.stateLayoutDerived.canvasSizes();
			const unit = Math.min(width, height) / 800;
			let toSpawn = props.emit ? 3 : 0;
			sparks.forEach((spark) => {
				if (spark.life <= 0) {
					if (toSpawn > 0) {
						toSpawn -= 1;
						spark.x = width * (0.2 + Math.random() * 0.6);
						spark.y = height * 1.02;
						spark.vx = (Math.random() - 0.5) * 500 * unit;
						spark.vy = -(700 + Math.random() * 700) * unit;
						spark.life = 1;
						spark.size = (10 + Math.random() * 22) * unit;
					} else {
						spark.sprite.visible = false;
						return;
					}
				}
				spark.vy += 900 * unit * delta;
				spark.x += spark.vx * delta;
				spark.y += spark.vy * delta;
				spark.life -= delta * 0.55;
				spark.sprite.visible = true;
				spark.sprite.position.set(spark.x, spark.y);
				spark.sprite.width = spark.sprite.height = spark.size;
				spark.sprite.alpha = Math.max(0, spark.life);
			});
		};
		PIXI.Ticker.shared.add(tick);
		return () => {
			PIXI.Ticker.shared.remove(tick);
		};
	});
</script>
