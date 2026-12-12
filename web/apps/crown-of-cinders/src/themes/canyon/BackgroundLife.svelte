<script lang="ts">
	import { onMount } from 'svelte';
	import * as PIXI from 'pixi.js';

	import { getContextParent } from 'pixi-svelte';

	import { getContext } from '../../game/context';
	import scene from '$themeStatic/assets/sprites/scene.json';

	// Everything that moves in the town behind the board: the sun burns and turns its rays, heat
	// haze drifts over the sand, dust blows across the street, gold flecks ride the wind, and in
	// free spins (the showdown at sunset) the sun swells and every window in town is lit.
	// Wins make the sun flare and kick up more dust. scene.json (written with the art) says where
	// the sun and the windows are.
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

	const sunGlow = add('glow.png', 'add', 0xfff2c8);
	const sunRays = add('rays.png', 'add', 0xffe98f);

	const haze = new PIXI.TilingSprite({ texture: texture('fog'), width: 16, height: 16 });
	haze.blendMode = 'add';
	haze.tint = 0xffd9a0;
	root.addChild(haze);

	const windows = scene.windows.map((point) => ({
		...point,
		item: add('glow.png', 'add', 0xffd27a),
		seed: Math.random() * 100,
		speed: 1.2 + Math.random() * 1.6,
	}));

	// dust: soft puffs that roll along the street from one side to the other
	const newDust = (anywhere: boolean) => ({
		x: anywhere ? Math.random() * 1.3 - 0.15 : -0.15,
		y: 0.64 + Math.random() * 0.3,
		speed: 0.03 + Math.random() * 0.05,
		size: 0.05 + Math.random() * 0.08,
		bob: Math.random() * 6,
		alpha: 0.1 + Math.random() * 0.14,
	});
	const dust = Array.from({ length: 12 }, () => ({ item: add('puff.png', 'normal', 0xffe9c4), ...newDust(true) }));

	// gold flecks carried on the wind
	const newFleck = (anywhere: boolean) => ({
		x: anywhere ? Math.random() * 1.2 - 0.1 : -0.06,
		y: 0.1 + Math.random() * 0.85,
		speed: 0.05 + Math.random() * 0.07,
		rise: (Math.random() - 0.6) * 0.03,
		size: 0.006 + Math.random() * 0.008,
		spin: (Math.random() - 0.5) * 3,
		turn: Math.random() * 6,
		twinkle: 2 + Math.random() * 4,
		seed: Math.random() * 6,
	});
	const flecks = Array.from({ length: 26 }, () => ({ item: add('ash.png', 'normal'), ...newFleck(true) }));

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

			// the sun moves from overhead to the horizon and swells as the showdown starts
			const mix = (a: number, b: number) => a + (b - a) * featureMix;
			const sun = at(mix(scene.sun.x, scene.sun_feature.x), mix(scene.sun.y, scene.sun_feature.y));
			const sunSize = mix(scene.sun.size, scene.sun_feature.size) * size;
			const breathe = 0.5 + 0.5 * Math.sin(time * 0.7);
			sunGlow.position.set(sun.x, sun.y);
			sunGlow.width = sunGlow.height = sunSize * (2.2 + 0.15 * breathe + surge * 0.25);
			sunGlow.tint = featureMix > 0.5 ? 0xff9a5a : 0xfff2c8;
			sunGlow.alpha = 0.22 + 0.08 * breathe + surge * 0.12;
			sunRays.position.set(sun.x, sun.y);
			sunRays.width = sunRays.height = sunSize * (3.4 + 0.2 * breathe + surge * 0.4);
			sunRays.rotation = time * 0.04;
			sunRays.alpha = 0.1 + featureMix * 0.08 + surge * 0.1;

			haze.width = canvas.width;
			haze.height = canvas.height;
			haze.tileScale.set((size / 512) * 0.8);
			haze.tilePosition.set(time * 10, canvas.height * 0.3);
			haze.alpha = 0.05 + featureMix * 0.04;

			windows.forEach((win) => {
				const point = at(win.x, win.y);
				const flicker = 0.8 + 0.12 * Math.sin(time * win.speed + win.seed) + 0.06 * Math.sin(time * win.speed * 2.7 + win.seed * 3);
				win.item.position.set(point.x, point.y);
				win.item.width = win.w * size * 3.2;
				win.item.height = win.h * size * 3.2;
				win.item.alpha = featureMix * (0.3 + surge * 0.15) * flicker;
			});

			const wind = 1 + surge * 1.2 + featureMix * 0.5;
			dust.forEach((puff) => {
				puff.x += puff.speed * delta * wind;
				if (puff.x > 1.15) Object.assign(puff, newDust(false));
				const lift = Math.sin(time * 0.8 + puff.bob) * 0.01;
				puff.item.position.set(puff.x * canvas.width, canvas.height / 2 + (puff.y + lift - 0.5) * size);
				puff.item.width = puff.size * size * (1.6 + 0.2 * Math.sin(time + puff.bob));
				puff.item.height = puff.size * size * 0.8;
				puff.item.alpha = puff.alpha * Math.min(1, (1.15 - puff.x) * 6, (puff.x + 0.15) * 6) * (1 + surge * 0.4);
			});

			flecks.forEach((fleck) => {
				fleck.x += fleck.speed * delta * wind;
				fleck.y += fleck.rise * delta * wind;
				fleck.turn += fleck.spin * delta;
				if (fleck.x > 1.08 || fleck.y < -0.05) Object.assign(fleck, newFleck(false));
				const glint = 0.5 + 0.5 * Math.sin(time * fleck.twinkle + fleck.seed);
				fleck.item.position.set(fleck.x * canvas.width, (fleck.y + Math.sin(time * 1.3 + fleck.seed) * 0.008) * canvas.height);
				fleck.item.rotation = fleck.turn;
				fleck.item.width = fleck.item.height = fleck.size * size;
				fleck.item.alpha = (0.35 + 0.55 * glint) * Math.min(1, (1.08 - fleck.x) * 8, (fleck.x + 0.06) * 8);
			});
		};
		PIXI.Ticker.shared.add(tick);
		return () => {
			PIXI.Ticker.shared.remove(tick);
		};
	});
</script>
