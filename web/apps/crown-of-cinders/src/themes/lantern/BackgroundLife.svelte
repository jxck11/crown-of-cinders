<script lang="ts">
	import { onMount } from 'svelte';
	import * as PIXI from 'pixi.js';

	import { getContextParent } from 'pixi-svelte';

	import { getContext } from '../../game/context';
	import scene from '$themeStatic/assets/sprites/scene.json';

	// Everything that moves in the festival behind the board: every paper lantern glows and
	// flickers on its own, the moon breathes, mist drifts between the pagodas, cherry petals fall
	// across the whole picture, and in free spins spirit flames rise and bob over the stalls.
	// Wins make the lanterns flare and shake more petals loose. scene.json (written with the art)
	// says where the lanterns, the moon and the flames are.
	const context = getContext();
	const parentContext = getContextParent();
	const texture = (key: string) => context.stateApp.loadedAssets[key] as PIXI.Texture;

	const root = new PIXI.Container();
	root.zIndex = -1;

	const add = (key: string, blend: 'add' | 'normal' = 'add', tint = 0xffffff) => {
		const item = new PIXI.Sprite(texture(key));
		item.anchor.set(0.5);
		item.blendMode = blend;
		item.tint = tint;
		root.addChild(item);
		return item;
	};

	const moonGlow = add('glow.png', 'add', 0xfff2c8);
	const moonRays = add('rays.png', 'add', 0xffe08a);

	const mist = new PIXI.TilingSprite({ texture: texture('fog'), width: 16, height: 16 });
	mist.blendMode = 'add';
	mist.tint = 0x6f8fe0;
	root.addChild(mist);

	const lanterns = scene.lanterns.map((point, index) => ({
		...point,
		item: add('glow.png', 'add', index % 3 === 1 ? 0xffd27a : 0xff9a66),
		seed: Math.random() * 100,
		speed: 1.6 + Math.random() * 1.8,
	}));

	const wisps = scene.wisps.map((point, index) => ({
		...point,
		glow: add('glow.png', 'add', 0x38c9c0),
		item: (() => {
			const item = add('flame_0.png');
			item.anchor.set(0.5, 1);
			return item;
		})(),
		phase: index * 3,
		seed: Math.random() * 100,
	}));

	const newPetal = (anywhere: boolean) => ({
		x: Math.random() * 1.2 - 0.2,
		y: anywhere ? Math.random() : -0.06,
		fall: 0.035 + Math.random() * 0.05,
		drift: 0.02 + Math.random() * 0.035,
		size: 0.011 + Math.random() * 0.014,
		spin: (Math.random() - 0.5) * 2.4,
		turn: Math.random() * 6,
		flutter: 1.5 + Math.random() * 2.5,
		sway: Math.random() * 6,
	});
	const petals = Array.from({ length: 34 }, (_, index) => ({
		item: add('ash.png', 'normal', index % 4 === 0 ? 0xffffff : 0xffe3ea),
		...newPetal(true),
	}));

	let surge = 0;
	context.eventEmitter.subscribeOnMount({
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

			const moon = at(scene.moon.x, scene.moon.y);
			const breathe = 0.5 + 0.5 * Math.sin(time * 0.6);
			moonGlow.position.set(moon.x, moon.y);
			moonGlow.width = moonGlow.height = scene.moon.size * size * (2.3 + 0.15 * breathe);
			moonGlow.alpha = 0.16 + 0.08 * breathe + surge * 0.08;
			moonRays.position.set(moon.x, moon.y);
			moonRays.width = moonRays.height = scene.moon.size * size * (3.2 + 0.2 * breathe);
			moonRays.rotation = time * 0.025;
			moonRays.alpha = 0.03 + featureMix * 0.09 + surge * 0.07;

			mist.width = canvas.width;
			mist.height = canvas.height;
			mist.tileScale.set((size / 512) * 0.8);
			mist.tilePosition.set(time * 14, canvas.height * 0.2);
			mist.alpha = 0.07 + featureMix * 0.04;

			lanterns.forEach((lantern) => {
				const point = at(lantern.x, lantern.y);
				// two slow waves and one quick one: a candle behind paper, never a steady blink
				const flicker =
					0.78 + 0.12 * Math.sin(time * lantern.speed + lantern.seed) + 0.07 * Math.sin(time * lantern.speed * 2.7 + lantern.seed * 3) + 0.03 * Math.sin(time * 17 + lantern.seed);
				lantern.item.position.set(point.x, point.y + Math.sin(time * 0.9 + lantern.seed) * lantern.size * size * 0.04);
				lantern.item.width = lantern.item.height = lantern.size * size * (2.6 + surge * 0.7) * (0.9 + 0.2 * flicker);
				lantern.item.alpha = (0.34 + surge * 0.2 + featureMix * 0.1) * flicker;
			});

			const frame = Math.floor(time * 12);
			wisps.forEach((wisp) => {
				const point = at(wisp.x, wisp.y);
				const bob = Math.sin(time * 1.1 + wisp.seed);
				const x = point.x + Math.sin(time * 0.5 + wisp.seed * 2) * wisp.size * size * 0.5;
				const y = point.y + bob * wisp.size * size * 0.35;
				const height = wisp.size * size * (1 + surge * 0.25);
				wisp.item.texture = texture(`flame_${(frame + wisp.phase) % 8}.png`);
				wisp.item.position.set(x, y);
				wisp.item.height = height;
				wisp.item.width = height * (128 / 192);
				wisp.item.alpha = featureMix;
				wisp.glow.position.set(x, y - height * 0.4);
				wisp.glow.width = wisp.glow.height = height * 2.6;
				wisp.glow.alpha = featureMix * (0.3 + 0.08 * bob);
			});

			const wind = 1 + surge * 0.9 + featureMix * 0.4;
			petals.forEach((petal) => {
				petal.y += petal.fall * delta * wind;
				petal.x += petal.drift * delta * wind;
				petal.turn += petal.spin * delta;
				if (petal.y > 1.06 || petal.x > 1.1) Object.assign(petal, newPetal(false));
				const flutter = Math.sin(time * petal.flutter + petal.sway);
				petal.item.position.set((petal.x + flutter * 0.012) * canvas.width, petal.y * canvas.height);
				petal.item.rotation = petal.turn + flutter * 0.5;
				// a falling petal turns over: it narrows to an edge and opens again
				petal.item.height = petal.size * size;
				petal.item.width = petal.size * size * (0.35 + 0.65 * Math.abs(Math.cos(time * petal.flutter * 0.7 + petal.sway)));
				petal.item.alpha = 0.85 * Math.min(1, (1.06 - petal.y) * 8, (petal.y + 0.06) * 8);
			});
		};
		PIXI.Ticker.shared.add(tick);
		return () => {
			PIXI.Ticker.shared.remove(tick);
		};
	});
</script>
