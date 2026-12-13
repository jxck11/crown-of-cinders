<script lang="ts">
	import { onMount } from 'svelte';
	import * as PIXI from 'pixi.js';

	import { getContextParent } from 'pixi-svelte';

	import { getContext } from '../../game/context';
	import { LAYOUTS, type LayoutType, type Piece } from './layout';
	import { PAL, approach, clamp, mixColor, random } from './kit';

	// The garden. layer "ground": the raked ash, stones, lanterns and lava, under the board.
	// layer "canopy": the trees that lean in over the corners, leaves on the wind and ash in the air,
	// above the board. Free spins are the same garden after dark: everything cools and dims and only
	// fire gives light, so lanterns, lava and mushrooms glow harder and more sparks rise.
	type Props = { layer: 'ground' | 'canopy' };
	const props: Props = $props();

	const context = getContext();
	const texture = (key: string) => context.stateApp.loadedAssets[key] as PIXI.Texture;
	const NIGHT_TINT = 0x7c88c8;

	const root = new PIXI.Container();
	const world = new PIXI.Container(); // in the units of the main area
	const day = new PIXI.Sprite();
	const night = new PIXI.Sprite();
	if (props.layer === 'ground') {
		[day, night].forEach((item) => item.anchor.set(0.5));
		root.addChild(day, night);
	}
	root.addChild(world);
	// the ground is mounted once its pictures have loaded, which is after the loading screen: it must still lie under it
	if (props.layer === 'ground') root.zIndex = -5;

	type Lit = { glow: PIXI.Sprite; core?: PIXI.Sprite; size: number; phase: number; kind: NonNullable<Piece[5]> };
	type Tree = { item: PIXI.Sprite; rotation: number; scale: number; phase: number };
	let pieces: PIXI.Sprite[] = [];
	let lights: Lit[] = [];
	let trees: Tree[] = [];
	let built: LayoutType | null = null;

	const glowSprite = (x: number, y: number, size: number, tint: number) => {
		const item = new PIXI.Sprite(texture('g_glow.png'));
		item.anchor.set(0.5);
		item.blendMode = 'add';
		item.tint = tint;
		item.position.set(x, y);
		item.width = item.height = size;
		return item;
	};

	const build = (type: LayoutType) => {
		built = type;
		scenery.removeChildren().forEach((child) => child.destroy());
		lightLayer.removeChildren().forEach((child) => child.destroy());
		pieces = [];
		lights = [];
		trees = [];
		const list = props.layer === 'ground' ? LAYOUTS[type].ground : LAYOUTS[type].canopy;
		list.forEach(([key, x, y, scale, rotation = 0, life], index) => {
			const item = new PIXI.Sprite(texture(key));
			item.anchor.set(0.5);
			item.position.set(x, y);
			item.scale.set(scale);
			item.rotation = (rotation * Math.PI) / 180;
			scenery.addChild(item);
			pieces.push(item);
			if (props.layer === 'canopy') trees.push({ item, rotation: item.rotation, scale, phase: index * 1.7 });
			const add = (dx: number, dy: number, size: number, tint: number) => {
				const glow = glowSprite(x + dx * scale, y + dy * scale, size * scale, tint);
				lightLayer.addChild(glow);
				lights.push({ glow, size: size * scale, phase: index * 2.1 + lights.length, kind: life! });
			};
			if (life === 'lantern') add(0, -146, 560, PAL.lava2);
			if (life === 'pool') add(0, 0, 1000, PAL.lava1);
			if (life === 'mushrooms') add(0, -14, 300, PAL.lava2);
			if (life === 'rill') {
				add(-135, 35, 850, PAL.lava1);
				add(154, -42, 700, PAL.lava1);
			}
		});
	};

	const scenery = new PIXI.Container();
	const lightLayer = new PIXI.Container();
	const air = new PIXI.Container();
	world.addChild(scenery, lightLayer, air);

	// leaves on the wind, ash motes and sparks, all in the units of the main area
	type Mote = { item: PIXI.Sprite; kind: 'leaf' | 'ash' | 'spark'; x: number; y: number; vx: number; vy: number; spin: number; sway: number; phase: number; size: number; life: number; age: number };
	const motes: Mote[] = [];
	const launch = (kind: Mote['kind'], width: number, height: number, anywhere = false) => {
		let mote = motes.find((entry) => entry.age >= entry.life);
		if (!mote) {
			if (motes.length >= 90) return;
			const item = new PIXI.Sprite();
			item.anchor.set(0.5);
			air.addChild(item);
			mote = { item } as Mote;
			motes.push(mote);
		}
		mote.kind = kind;
		mote.age = 0;
		mote.phase = random(0, 6.28);
		const { item } = mote;
		if (kind === 'leaf') {
			item.texture = texture(`g_maple_${Math.floor(random(0, 3))}.png`);
			item.blendMode = 'normal';
			item.tint = 0xffffff;
			mote.size = random(18, 32);
			// the wind comes from the top left
			const fromTop = Math.random() < 0.6;
			mote.x = anywhere ? random(0, width) : fromTop ? random(-200, width * 0.8) : -40;
			mote.y = anywhere ? random(0, height) : fromTop ? -40 : random(-50, height * 0.7);
			mote.vx = random(34, 70);
			mote.vy = random(22, 46);
			mote.spin = random(-1.6, 1.6);
			mote.sway = random(14, 30);
			mote.life = random(14, 22);
		} else {
			const spark = kind === 'spark';
			item.texture = texture(spark ? 'g_ember.png' : 'g_dot.png');
			item.blendMode = spark ? 'add' : 'normal';
			item.tint = spark ? 0xffffff : PAL.stone3;
			mote.size = spark ? random(7, 15) : random(3, 7);
			mote.x = random(-100, width + 100);
			mote.y = anywhere ? random(0, height) : height + 30;
			mote.vx = random(-8, 14);
			mote.vy = spark ? random(-70, -34) : random(-22, -9);
			mote.spin = 0;
			mote.sway = random(8, 22);
			mote.life = spark ? random(5, 9) : random(12, 20);
		}
	};

	getContextParent().addToParent(root);

	onMount(() => {
		let time = 0;
		let dark = context.stateGame.gameType === 'freegame' ? 1 : 0;
		let leafIn = 0;
		let ashIn = 0;
		let sparkIn = 0;
		let seeded = false;
		const tick = (ticker: PIXI.Ticker) => {
			const seconds = Math.min(ticker.deltaMS, 50) / 1000;
			time += seconds;
			const canvas = context.stateLayoutDerived.canvasSizes();
			const main = context.stateLayoutDerived.mainLayout();
			const type = context.stateLayoutDerived.layoutType() as LayoutType;
			if (type !== built) build(type);
			world.position.set(canvas.width / 2, canvas.height / 2);
			world.scale.set(main.scale);
			world.pivot.set(main.width / 2, main.height / 2);

			dark = approach(dark, context.stateGame.gameType === 'freegame' ? 1 : 0, 2.2, seconds);
			const tint = mixColor(0xffffff, NIGHT_TINT, dark);

			if (props.layer === 'ground') {
				const cover = Math.max(canvas.width, canvas.height) * 1.02;
				[day, night].forEach((item) => {
					item.position.set(canvas.width / 2, canvas.height / 2);
					item.width = item.height = cover;
				});
				if (!day.texture || day.texture === PIXI.Texture.EMPTY) day.texture = texture('bgBase');
				const feature = texture('bgFeature');
				if (feature && night.texture !== feature) night.texture = feature;
				night.visible = !!feature && dark > 0.01;
				night.alpha = clamp(dark * 1.2);
				night.tint = mixColor(0xffffff, 0xa4aee0, dark);
			}
			pieces.forEach((item) => (item.tint = tint));

			// fire light: lanterns flicker, lava breathes, mushrooms glimmer; all of it stronger after dark
			lights.forEach((light) => {
				const flicker =
					light.kind === 'lantern'
						? 0.82 + 0.1 * Math.sin(time * 9 + light.phase) + 0.08 * Math.sin(time * 23 + light.phase * 2)
						: light.kind === 'mushrooms'
							? 0.7 + 0.3 * Math.sin(time * 1.6 + light.phase)
							: 0.82 + 0.18 * Math.sin(time * 1.1 + light.phase);
				const base = light.kind === 'lantern' ? 0.3 : light.kind === 'mushrooms' ? 0.1 : 0.34;
				light.glow.alpha = (base + (0.78 - base) * dark) * flicker;
				light.glow.width = light.glow.height = light.size * (0.94 + 0.08 * flicker);
			});

			// the trees stir in the wind, each in its own time
			trees.forEach((tree) => {
				const gust = Math.sin(time * 0.7 + tree.phase) + 0.4 * Math.sin(time * 1.9 + tree.phase * 2);
				tree.item.rotation = tree.rotation + 0.022 * gust;
				tree.item.scale.set(tree.scale * (1 + 0.012 * Math.sin(time * 1.1 + tree.phase)));
			});

			if (props.layer === 'canopy') {
				if (!seeded) {
					seeded = true;
					for (let index = 0; index < 7; index += 1) launch('leaf', main.width, main.height, true);
					for (let index = 0; index < 16; index += 1) launch('ash', main.width, main.height, true);
				}
				leafIn -= seconds;
				ashIn -= seconds;
				sparkIn -= seconds;
				if (leafIn <= 0) {
					leafIn = random(1.1, 2.4);
					launch('leaf', main.width, main.height);
				}
				if (ashIn <= 0) {
					ashIn = random(0.5, 0.9);
					launch('ash', main.width, main.height);
				}
				if (sparkIn <= 0) {
					// a few sparks by day, a steady rise of them at night
					sparkIn = random(0.12, 0.3) / (0.12 + dark);
					launch('spark', main.width, main.height);
				}
				motes.forEach((mote) => {
					if (mote.age >= mote.life) {
						mote.item.visible = false;
						return;
					}
					mote.age += seconds;
					const t = mote.age / mote.life;
					mote.x += (mote.vx + Math.sin(time * 1.3 + mote.phase) * mote.sway) * seconds;
					mote.y += (mote.vy + Math.cos(time * 0.9 + mote.phase) * mote.sway * 0.5) * seconds;
					const { item } = mote;
					item.visible = true;
					item.position.set(mote.x, mote.y);
					const fade = Math.min(1, t * 8) * Math.min(1, (1 - t) * 5);
					if (mote.kind === 'leaf') {
						item.rotation += mote.spin * seconds;
						// a leaf turns over as it falls
						item.width = mote.size * (0.55 + 0.45 * Math.abs(Math.sin(time * 1.7 + mote.phase)));
						item.height = mote.size;
						item.alpha = fade;
						item.tint = tint;
					} else if (mote.kind === 'spark') {
						item.width = item.height = mote.size * (1 - t * 0.6);
						item.alpha = fade * (0.6 + 0.4 * Math.sin(time * 11 + mote.phase));
					} else {
						item.width = item.height = mote.size;
						item.alpha = fade * 0.28;
					}
				});
			}
		};
		PIXI.Ticker.shared.add(tick);
		return () => {
			PIXI.Ticker.shared.remove(tick);
		};
	});
</script>
