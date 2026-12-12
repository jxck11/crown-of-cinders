<script lang="ts">
	import { onMount } from 'svelte';
	import * as PIXI from 'pixi.js';

	import { getContextParent } from 'pixi-svelte';

	import { getContext } from '../game/context';

	// Everything that moves in the hall behind the board: the six wall torches burn and throw
	// flickering light, smoke drifts across in two layers, the great window breathes with light,
	// and in free spins a line of fire burns along the floor. Wins make the torches leap.
	// Positions are fractions of the square background art.
	const context = getContext();
	const parentContext = getContextParent();
	const texture = (key: string) => context.stateApp.loadedAssets[key] as PIXI.Texture;

	const TORCHES = [
		{ x: 0.036, y: 0.522, height: 0.125 },
		{ x: 0.163, y: 0.507, height: 0.105 },
		{ x: 0.28, y: 0.49, height: 0.08 },
		{ x: 0.72, y: 0.49, height: 0.08 },
		{ x: 0.837, y: 0.507, height: 0.105 },
		{ x: 0.964, y: 0.522, height: 0.125 },
	];
	const WINDOW = { x: 0.5, y: 0.3 };

	const root = new PIXI.Container();
	root.zIndex = -1;

	const add = (key: string, tint = 0xffffff) => {
		const item = new PIXI.Sprite(texture(key));
		item.anchor.set(0.5);
		item.blendMode = 'add';
		item.tint = tint;
		root.addChild(item);
		return item;
	};

	// light through the window: a wide glow and slow rays
	const windowGlow = add('glow.png');
	const windowRays = add('rays.png', 0xff9a5a);

	// smoke: the far layer is cooler and slower, the near layer warmer
	const fog = (tint: number) => {
		const item = new PIXI.TilingSprite({ texture: texture('fog'), width: 16, height: 16 });
		item.blendMode = 'add';
		item.tint = tint;
		root.addChild(item);
		return item;
	};
	const fogFar = fog(0x7a2a52);
	const fogNear = fog(0xb8482c);

	const torches = TORCHES.map((torch, index) => {
		const light = add('glow.png');
		const flames = [0, 1, 2].map((layer) => {
			const item = add('flame_0.png');
			item.anchor.set(0.5, 1);
			return { item, phase: index * 3 + layer * 3, layer };
		});
		return { ...torch, light, flames, seed: Math.random() * 100 };
	});

	// free spins: fire along the foot of the hall
	const floorFire = Array.from({ length: 16 }, (_, index) => {
		const item = add('flame_0.png');
		item.anchor.set(0.5, 1);
		return { item, phase: (index * 5) % 8, tall: 0.7 + Math.random() * 0.6, seed: Math.random() * 100 };
	});

	// a few big, soft embers close to the eye
	const near = Array.from({ length: 9 }, () => {
		const item = add('glow.png');
		return { item, x: Math.random(), y: Math.random(), speed: 0.05 + Math.random() * 0.07, size: 0.02 + Math.random() * 0.03, sway: Math.random() * 6 };
	});

	let surge = 0;
	context.eventEmitter.subscribeOnMount({
		winPopShow: () => (surge = Math.max(surge, 0.6)),
		tumbleBoardExplode: () => (surge = Math.max(surge, 0.8)),
		winUpdate: ({ tier }) => (surge = Math.max(surge, tier ? 1.6 : 0.4)),
		transition: () => (surge = 2),
	});

	parentContext.addToParent(root);

	onMount(() => {
		let time = Math.random() * 100;
		let featureMix = 0;
		const tick = (ticker: PIXI.Ticker) => {
			const delta = Math.min(ticker.deltaMS, 50) / 1000;
			time += delta;
			surge = Math.max(0, surge - delta * 1.1);
			const feature = context.stateGame.gameType === 'freegame';
			featureMix = Math.max(0, Math.min(1, featureMix + (feature ? delta : -delta)));

			const canvas = context.stateLayoutDerived.canvasSizes();
			const size = Math.max(canvas.width, canvas.height) * 1.02;
			const at = (x: number, y: number) => ({
				x: canvas.width / 2 + (x - 0.5) * size,
				y: canvas.height / 2 + (y - 0.5) * size,
			});
			const frame = Math.floor(time * 13);
			const heat = 1 + surge * 0.45 + featureMix * 0.25;

			const windowAt = at(WINDOW.x, WINDOW.y);
			const breathe = 0.5 + 0.5 * Math.sin(time * 0.7);
			windowGlow.position.set(windowAt.x, windowAt.y + size * 0.08);
			windowGlow.width = size * 0.42;
			windowGlow.height = size * 0.62;
			windowGlow.alpha = 0.06 + 0.06 * breathe + surge * 0.08 + featureMix * 0.08;
			windowRays.position.set(windowAt.x, windowAt.y - size * 0.06);
			windowRays.width = windowRays.height = size * (0.95 + 0.05 * breathe);
			windowRays.rotation = time * 0.03;
			windowRays.alpha = 0.06 + 0.05 * breathe + surge * 0.1 + featureMix * 0.08;

			[fogFar, fogNear].forEach((layer, index) => {
				layer.width = canvas.width;
				layer.height = canvas.height;
				const scale = (size / 512) * (index ? 0.95 : 0.6);
				layer.tileScale.set(scale);
				layer.tilePosition.set(time * (index ? 26 : -11), canvas.height * 0.3 + time * (index ? -7 : -3));
				layer.alpha = (index ? 0.09 : 0.12) + featureMix * 0.06 + surge * 0.03;
			});

			torches.forEach((torch) => {
				const point = at(torch.x, torch.y);
				// two beats against each other give an uneven flicker
				const flicker = 0.82 + 0.1 * Math.sin(time * 9 + torch.seed) + 0.08 * Math.sin(time * 23.7 + torch.seed * 2);
				const height = torch.height * size * heat * 0.62;
				torch.flames.forEach((flame) => {
					flame.item.texture = texture(`flame_${(frame + flame.phase) % 8}.png`);
					flame.item.position.set(point.x + (flame.layer - 1) * height * 0.13, point.y);
					flame.item.height = height * (flame.layer === 1 ? 1.15 : 0.8) * (0.9 + 0.2 * flicker);
					flame.item.width = height * (flame.layer === 1 ? 0.78 : 0.56);
					flame.item.alpha = flame.layer === 1 ? 0.7 : 0.4;
				});
				torch.light.position.set(point.x, point.y - height * 0.3);
				torch.light.width = torch.light.height = height * 4.6 * flicker;
				torch.light.alpha = 0.13 * flicker + surge * 0.06;
			});

			floorFire.forEach((fire, index) => {
				fire.item.visible = featureMix > 0;
				if (!fire.item.visible) return;
				const height = canvas.height * 0.2 * fire.tall * featureMix * (1 + surge * 0.3) * (0.9 + 0.1 * Math.sin(time * 6 + fire.seed));
				fire.item.texture = texture(`flame_${(frame + fire.phase) % 8}.png`);
				fire.item.position.set((canvas.width * (index + 0.5)) / floorFire.length, canvas.height * 1.03);
				fire.item.height = height;
				fire.item.width = (canvas.width / floorFire.length) * 2.6;
				fire.item.alpha = 0.55 * featureMix;
			});

			near.forEach((ember) => {
				ember.y -= ember.speed * delta * (1 + surge + featureMix * 0.6);
				if (ember.y < -0.1) {
					ember.y = 1.1;
					ember.x = Math.random();
				}
				ember.item.position.set((ember.x + Math.sin(time * 0.6 + ember.sway) * 0.04) * canvas.width, ember.y * canvas.height);
				ember.item.width = ember.item.height = ember.size * size;
				ember.item.alpha = 0.22 + 0.12 * Math.sin(time * 2 + ember.sway);
			});
		};
		PIXI.Ticker.shared.add(tick);
		return () => {
			PIXI.Ticker.shared.remove(tick);
		};
	});
</script>
