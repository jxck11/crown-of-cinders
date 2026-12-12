<script lang="ts">
	import { onMount } from 'svelte';
	import * as PIXI from 'pixi.js';

	import { getContextParent } from 'pixi-svelte';

	import { getContext } from '../game/context';

	// The shower behind the big win banner: gold coins thrown up from below the screen, turning as
	// they fall, with sparks among them. `level` (0 to 4) is the win tier; higher tiers throw more.
	type Props = { emit: boolean; level: number };

	const props: Props = $props();
	const context = getContext();
	const parentContext = getContextParent();
	const texture = (key: string) => context.stateApp.loadedAssets[key] as PIXI.Texture;

	const container = new PIXI.Container();
	const make = (count: number, coin: boolean) =>
		Array.from({ length: count }, () => {
			const sprite = new PIXI.Sprite(texture(coin ? 'coin_0.png' : 'spark.png'));
			sprite.anchor.set(0.5);
			if (!coin) sprite.blendMode = 'add';
			sprite.visible = false;
			container.addChild(sprite);
			return { sprite, coin, x: 0, y: 0, vx: 0, vy: 0, life: 0, size: 0, turn: 0, rate: 0, spin: 0 };
		});
	const items = [...make(110, false), ...make(90, true)];

	parentContext.addToParent(container);

	onMount(() => {
		let coinDebt = 0;
		let sparkDebt = 0;
		const tick = (ticker: PIXI.Ticker) => {
			const delta = Math.min(ticker.deltaMS, 50) / 1000;
			const { width, height } = context.stateLayoutDerived.canvasSizes();
			const unit = Math.min(width, height) / 800;
			if (props.emit) {
				coinDebt += delta * (14 + props.level * 9);
				sparkDebt += delta * (50 + props.level * 16);
			}
			items.forEach((item) => {
				if (item.life <= 0) {
					const ready = item.coin ? coinDebt >= 1 : sparkDebt >= 1;
					if (!ready) {
						item.sprite.visible = false;
						return;
					}
					if (item.coin) coinDebt -= 1;
					else sparkDebt -= 1;
					// two fountains, one from each lower corner, crossing in the middle
					const left = Math.random() < 0.5;
					item.x = width * (left ? 0.08 + Math.random() * 0.25 : 0.67 + Math.random() * 0.25);
					item.y = height * 1.04;
					item.vx = (left ? 1 : -1) * (40 + Math.random() * 420) * unit;
					// thrown high enough to cross the banner on any screen shape
					item.vy = -height * (item.coin ? 1.25 + Math.random() * 0.85 : 1 + Math.random());
					item.life = 1;
					item.size = (item.coin ? 34 + Math.random() * 34 : 10 + Math.random() * 22) * unit;
					item.turn = Math.random() * 8;
					item.rate = 9 + Math.random() * 9;
					item.spin = (Math.random() - 0.5) * 3;
					item.sprite.rotation = Math.random() * Math.PI;
				}
				item.vy += height * (item.coin ? 1.6 : 1.2) * delta;
				item.x += item.vx * delta;
				item.y += item.vy * delta;
				item.life -= delta * (item.coin ? 0.36 : 0.55);
				if (item.y > height * 1.1 && item.vy > 0) item.life = 0;
				item.sprite.visible = item.life > 0;
				item.sprite.position.set(item.x, item.y);
				item.sprite.width = item.sprite.height = item.size;
				if (item.coin) {
					item.turn += item.rate * delta;
					item.sprite.texture = texture(`coin_${Math.floor(item.turn) % 8}.png`);
					item.sprite.rotation += item.spin * delta;
					item.sprite.alpha = Math.min(1, item.life * 6);
				} else {
					item.sprite.alpha = Math.max(0, item.life);
				}
			});
		};
		PIXI.Ticker.shared.add(tick);
		return () => {
			PIXI.Ticker.shared.remove(tick);
		};
	});
</script>
