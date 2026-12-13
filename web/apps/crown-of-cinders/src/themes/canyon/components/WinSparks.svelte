<script lang="ts">
	import { onMount } from 'svelte';
	import * as PIXI from 'pixi.js';

	import { getContextParent } from 'pixi-svelte';

	import { getContext } from '../../../game/context';

	// Coyote Canyon's shower behind the big win sign: coins pour down from above, hit the bottom of
	// the screen and bounce once, while star bursts pop open around the sign like fireworks.
	// `level` (0 to 4) is the win tier; higher tiers pour and pop more.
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
			return { sprite, coin, x: 0, y: 0, vx: 0, vy: 0, life: 0, size: 0, turn: 0, rate: 0, spin: 0, bounced: false };
		});
	const sparks = make(120, false);
	const coins = make(90, true);

	parentContext.addToParent(container);

	onMount(() => {
		let coinDebt = 0;
		let popIn = 0.2;
		const tick = (ticker: PIXI.Ticker) => {
			const delta = Math.min(ticker.deltaMS, 50) / 1000;
			const { width, height } = context.stateLayoutDerived.canvasSizes();
			const unit = Math.min(width, height) / 800;
			if (props.emit) {
				coinDebt += delta * (12 + props.level * 8);
				popIn -= delta;
			}
			coins.forEach((item) => {
				if (item.life <= 0) {
					if (coinDebt < 1) {
						item.sprite.visible = false;
						return;
					}
					coinDebt -= 1;
					item.x = width * Math.random();
					item.y = -height * 0.06;
					item.vx = (Math.random() - 0.5) * 120 * unit;
					item.vy = height * (0.25 + Math.random() * 0.5);
					item.life = 1;
					item.bounced = false;
					item.size = (30 + Math.random() * 34) * unit;
					item.turn = Math.random() * 8;
					item.rate = 9 + Math.random() * 9;
					item.spin = (Math.random() - 0.5) * 3;
					item.sprite.rotation = Math.random() * Math.PI;
				}
				item.vy += height * 1.5 * delta;
				item.x += item.vx * delta;
				item.y += item.vy * delta;
				if (!item.bounced && item.y > height - item.size * 0.5) {
					item.bounced = true;
					item.y = height - item.size * 0.5;
					item.vy *= -(0.3 + Math.random() * 0.2);
					item.vx += (Math.random() - 0.5) * 260 * unit;
				}
				if (item.y > height * 1.1) item.life = 0;
				item.sprite.visible = item.life > 0;
				item.sprite.position.set(item.x, item.y);
				item.sprite.width = item.sprite.height = item.size;
				item.turn += item.rate * delta;
				item.sprite.texture = texture(`coin_${Math.floor(item.turn) % 8}.png`);
				item.sprite.rotation += item.spin * delta;
			});

			if (popIn <= 0) {
				popIn = Math.max(0.16, 0.55 - props.level * 0.08) * (0.7 + Math.random() * 0.6);
				// a burst somewhere around the sign, never on top of the amount
				const side = Math.random() < 0.5 ? -1 : 1;
				const cx = width * (0.5 + side * (0.18 + Math.random() * 0.3));
				const cy = height * (0.12 + Math.random() * 0.5);
				const free = sparks.filter((item) => item.life <= 0).slice(0, 14);
				const reach = (240 + Math.random() * 160) * unit;
				free.forEach((item, index) => {
					const angle = (index / free.length) * Math.PI * 2;
					item.x = cx;
					item.y = cy;
					item.vx = Math.cos(angle) * reach;
					item.vy = Math.sin(angle) * reach;
					item.life = 1;
					item.size = (20 + Math.random() * 10) * unit;
				});
			}
			sparks.forEach((item) => {
				if (item.life <= 0) {
					item.sprite.visible = false;
					return;
				}
				const slow = Math.max(0, 1 - 2.6 * delta);
				item.vx *= slow;
				item.vy = item.vy * slow + 160 * unit * delta;
				item.x += item.vx * delta;
				item.y += item.vy * delta;
				item.life -= delta * 1.25;
				item.sprite.visible = item.life > 0;
				item.sprite.position.set(item.x, item.y);
				item.sprite.width = item.sprite.height = item.size * (0.4 + 0.6 * Math.max(0, item.life));
				item.sprite.alpha = Math.min(1, Math.max(0, item.life) * 2.5);
			});
		};
		PIXI.Ticker.shared.add(tick);
		return () => {
			PIXI.Ticker.shared.remove(tick);
		};
	});
</script>
