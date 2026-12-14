<script lang="ts">
	// THE HALL behind everything, alive. Mounted first by the Scene and never unmounted (it is also
	// the picture behind the loading page). Bottom to top:
	//   bg_base / bg_base_portrait      the cold hall, cover-fitted with its hearth mouth on the board centre
	//   bg_feature (alpha = hall.fire)  the same camera relit: free spins
	//   loading_bg (alpha = hall.loading)  the brighter hall of the loading page; crossfades into the game
	//   moonlight shafts                fx_ray, additive, breathing; they turn to firelight in free spins
	//   fog on the floor                two bands of the fog tile scrolling at different speeds
	//   the braziers                    light pools + the 24-frame flame loop on every brazier of the picture
	//   sparks                          a small pool thrown by the near braziers
	//   the light of the hearth         a wide additive pool: the relight surge and the beats of big moments
	// The picture is one PIXI container in ART PIXELS (hall.x / y / scale place it), so everything on
	// it stays registered on the art at every window size. This component also OWNS the state of the
	// hall (./hall.ts): the fire level, the surge, the pulses and the gusts the Ambient layers read.
	// 60 fps: plain sprites, no filters, nothing allocated per frame; the ticker stops with the tab.
	import * as PIXI from 'pixi.js';

	import { getContextParent } from 'pixi-svelte';

	import { getContext } from '../../../game/context';
	import { createAnim, EASE } from '../anim';
	import { BACKGROUND, BOARD_UNITS } from '../layout';
	import { PAL } from '../palette';
	import { hall, HEAT, pulse, gust, stepGust, flicker, mix, softFog } from './hall';

	const context = getContext();
	const anim = createAnim();
	const texture = (key: string) => (context.stateApp.loadedAssets?.[key] ?? PIXI.Texture.EMPTY) as PIXI.Texture;
	const has = (key: string) => !!context.stateApp.loadedAssets?.[key];

	// brazier fire positions in art pixels (art/hearth/scene/MANIFEST.md); near = it throws sparks
	type Fire = { x: number; y: number; scale: number; near: boolean };
	const FIRES: Record<'wide' | 'tall', Fire[]> = {
		wide: [
			{ x: 437, y: 833, scale: 1.34, near: true },
			{ x: 1601, y: 834, scale: 1.3, near: true },
			{ x: 867, y: 817, scale: 0.44, near: false },
			{ x: 1185, y: 817, scale: 0.44, near: false },
		],
		tall: [
			{ x: 388, y: 603, scale: 0.53, near: false },
			{ x: 769, y: 603, scale: 0.53, near: false },
			{ x: 19, y: 1453, scale: 2.39, near: true },
			{ x: 1132, y: 1453, scale: 2.39, near: true },
		],
	};
	// moonlight: source point (art px), direction (radians), length and width (art px), strength
	const RAYS: Record<'wide' | 'tall', { x: number; y: number; angle: number; length: number; width: number; alpha: number }[]> = {
		wide: [
			{ x: 1500, y: -60, angle: 2.2, length: 1180, width: 300, alpha: 0.3 },
			{ x: 1690, y: -80, angle: 2.16, length: 1320, width: 240, alpha: 0.22 },
			{ x: 1330, y: -40, angle: 2.26, length: 980, width: 200, alpha: 0.16 },
			{ x: 640, y: 150, angle: 0.6, length: 620, width: 260, alpha: 0.14 },
		],
		tall: [
			{ x: 1090, y: 330, angle: 2.2, length: 1050, width: 300, alpha: 0.2 },
			{ x: 1200, y: 60, angle: 2.14, length: 1300, width: 260, alpha: 0.14 },
			{ x: 700, y: 60, angle: 1.75, length: 720, width: 300, alpha: 0.12 },
		],
	};
	// the fog bands: top edge and height in art px
	const FOG: Record<'wide' | 'tall', { y: number; height: number }> = { wide: { y: 610, height: 560 }, tall: { y: 760, height: 900 } };

	const root = new PIXI.Container();
	const pictures = new PIXI.Container();
	const life = new PIXI.Container(); // everything that needs the fx atlas, built when it arrives
	const base = new PIXI.Sprite();
	const feature = new PIXI.Sprite();
	const loading = new PIXI.Sprite();
	feature.alpha = 0;
	loading.alpha = 0;
	pictures.addChild(base, feature, loading);
	root.addChild(pictures, life);

	const sprite = (key: string, parent: PIXI.Container, add = true) => {
		const item = new PIXI.Sprite(texture(key));
		item.anchor.set(0.5);
		if (add) item.blendMode = 'add';
		parent.addChild(item);
		return item;
	};

	// ---- the living layers (made once the fx atlas is in) ----
	type Brazier = { pool: PIXI.Sprite; floor: PIXI.Sprite; core: PIXI.Sprite; flame: PIXI.Sprite; back: PIXI.Sprite; seed: number };
	type Spark = { sprite: PIXI.Sprite; x: number; y: number; vx: number; vy: number; life: number; span: number; size: number };
	let built = false;
	let flames: PIXI.Texture[] = [];
	let rays: PIXI.Sprite[] = [];
	let fogs: PIXI.TilingSprite[] = [];
	let braziers: Brazier[] = [];
	let sparks: Spark[] = [];
	let hearthLight: PIXI.Sprite | null = null;
	let hearthCore: PIXI.Sprite | null = null;
	let layoutOf: 'wide' | 'tall' | null = null;

	const build = () => {
		built = true;
		flames = Array.from({ length: 24 }, (_, index) => texture(`fx_flame_${String(index).padStart(2, '0')}.png`));
		const rayLayer = new PIXI.Container();
		rays = Array.from({ length: 4 }, () => {
			const ray = sprite('fx_ray.png', rayLayer);
			ray.anchor.set(0, 0.5);
			return ray;
		});
		const fogLayer = new PIXI.Container();
		const fog = softFog(texture('fx_fog.png'));
		if (fog) {
			fogs = [0, 1].map(() => {
				const band = new PIXI.TilingSprite({ texture: fog, width: 16, height: 16 });
				fogLayer.addChild(band);
				return band;
			});
		}
		hearthLight = sprite('fx_glow.png', life);
		hearthCore = sprite('fx_glow.png', life);
		life.addChild(rayLayer, fogLayer);
		const fireLayer = new PIXI.Container();
		braziers = Array.from({ length: 4 }, (_, index) => {
			const pool = sprite('fx_glow.png', fireLayer); // light thrown on the walls
			const floor = sprite('fx_glow.png', fireLayer); // and on the floor under the basket
			const back = sprite('fx_flame_00.png', fireLayer); // a second, wider tongue behind for body
			const flame = sprite('fx_flame_00.png', fireLayer);
			const core = sprite('fx_glow.png', fireLayer); // the white heart of the fire
			back.anchor.set(0.5, 0.9);
			flame.anchor.set(0.5, 0.9);
			return { pool, floor, core, flame, back, seed: index * 2.37 + 0.6 };
		});
		const sparkLayer = new PIXI.Container();
		sparks = Array.from({ length: 22 }, () => {
			const item = sprite('fx_spark.png', sparkLayer);
			item.visible = false;
			return { sprite: item, x: 0, y: 0, vx: 0, vy: 0, life: 0, span: 1, size: 1 };
		});
		life.addChild(fireLayer, sparkLayer);
	};

	// ---- placement ----
	const place = () => {
		const { width, height } = context.stateLayoutDerived.canvasSizes();
		const main = context.stateLayoutDerived.mainLayout();
		const board = context.stateGameDerived.boardLayout();
		const tall = height > width * 1.1;
		const art = tall ? BACKGROUND.tall : BACKGROUND.wide;
		// the centre of the board in window pixels; the hearth mouth of the picture goes there
		const hearth = { x: width / 2 + (board.x - main.width / 2) * main.scale, y: height / 2 + (board.y - main.height / 2) * main.scale };
		const scale = Math.max(hearth.x / (art.focus.x * art.width), (width - hearth.x) / ((1 - art.focus.x) * art.width), hearth.y / (art.focus.y * art.height), (height - hearth.y) / ((1 - art.focus.y) * art.height));
		hall.tall = tall;
		hall.width = width;
		hall.height = height;
		hall.scale = scale;
		hall.x = hearth.x - art.focus.x * art.width * scale;
		hall.y = hearth.y - art.focus.y * art.height * scale;
		const unit = main.scale * board.scale;
		hall.board = { x: hearth.x - (BOARD_UNITS.width / 2) * unit, y: hearth.y - (BOARD_UNITS.height / 2) * unit, width: BOARD_UNITS.width * unit, height: BOARD_UNITS.height * unit };
		root.position.set(hall.x, hall.y);
		root.scale.set(scale);
		return art;
	};
	let seenBase = '';
	let seenFeature = '';
	let seenLoading = '';
	const pictureOf = (target: PIXI.Sprite, key: string, seen: string) => {
		if (seen === key || !has(key)) return seen;
		target.texture = texture(key);
		return key;
	};

	// ---- the state of the hall ----
	const world = { fire: context.stateGame.gameType === 'freegame' ? 1 : 0, surge: 0, loading: context.stateLayout.showLoadingScreen ? 1 : 0 };
	hall.fire = world.fire;
	hall.loading = world.loading;
	let fireTween: ReturnType<typeof anim.timeline> | null = null;
	let wasFree = context.stateGame.gameType === 'freegame';
	$effect(() => {
		const free = context.stateGame.gameType === 'freegame';
		if (free === wasFree) return;
		wasFree = free;
		// THE RELIGHT. Into free spins: the hearth catches (surge up fast), the fire light floods the
		// hall behind it and the surge falls away slowly. Back to the base game: the fire sinks, the
		// cold comes back more slowly, with a breath of wind that carries the last embers off.
		fireTween?.kill();
		fireTween = anim.timeline({ skippable: false });
		if (free) {
			fireTween
				.to(world, { surge: 1, duration: 0.42, ease: EASE.out }, 0)
				.to(world, { fire: 1, duration: 1.25, ease: EASE.inOut }, 0.08)
				.to(world, { surge: 0, duration: 1.9, ease: EASE.inOut }, 0.5);
			gust(1.2, 3.4);
		} else {
			fireTween
				.to(world, { surge: 0.45, duration: 0.3, ease: EASE.out }, 0)
				.to(world, { fire: 0, duration: 1.7, ease: EASE.inOut }, 0.1)
				.to(world, { surge: 0, duration: 1.5, ease: EASE.inOut }, 0.3);
			gust(1.4, 4.2);
		}
	});
	let wasLoading = context.stateLayout.showLoadingScreen;
	$effect(() => {
		const now = context.stateLayout.showLoadingScreen;
		if (now === wasLoading) return;
		wasLoading = now;
		// the loading page's hall settles into the game's (same camera): the centre darkens under the board
		anim.timeline({ skippable: false }).to(world, { loading: now ? 1 : 0, duration: 1.1, ease: EASE.inOut });
	});

	// reactions of the hall to the game
	context.eventEmitter.subscribeOnMount({
		stageScatter: () => {
			pulse(0.45);
			gust(0.7, 2.2);
		},
		stagePose: ({ name }) => {
			if (name === 'trigger') {
				pulse(1.2);
				gust(1.3, 3.4);
			} else if (name === 'win_big') {
				pulse(0.9);
				gust(1, 3);
			} else if (name === 'phoenix') {
				pulse(1.4);
				gust(1.4, 3.6);
			}
		},
		// an ember cell stepped up: the hotter the cell, the further its light reaches
		fxEmber: ({ value }) => pulse(Math.min(0.75, 0.16 + 0.1 * Math.log2(Math.max(2, value)))),
		winTierReached: ({ level }) => {
			pulse(Math.min(1.5, 0.9 + 0.2 * level));
			gust(1.1, 3);
		},
		freeSpinRetriggerShow: () => {
			pulse(1);
		},
		specialLand: ({ name }) => {
			if (name !== 'S') pulse(0.4);
		},
	});

	getContextParent().addToParent(root);

	let nextGust = 7 + Math.random() * 6;
	let sparkDue = 0;
	const throwSpark = (fire: Fire, power: number) => {
		const spark = sparks.find((item) => item.life <= 0);
		if (!spark) return;
		spark.x = fire.x + (Math.random() - 0.5) * 60 * fire.scale;
		spark.y = fire.y - (20 + Math.random() * 60) * fire.scale;
		spark.vx = (Math.random() - 0.5) * 70 * fire.scale;
		spark.vy = -(90 + Math.random() * 150) * fire.scale * (0.8 + 0.4 * power);
		spark.span = spark.life = 0.9 + Math.random() * 1.1;
		spark.size = (0.25 + Math.random() * 0.3) * Math.sqrt(fire.scale);
		spark.sprite.visible = true;
	};

	anim.tick((_, __, real) => {
		if (typeof document !== 'undefined' && document.hidden) return;
		const art = place();
		const which = hall.tall ? 'tall' : 'wide';
		seenBase = pictureOf(base, art.key, seenBase);
		seenFeature = pictureOf(feature, art.feature, seenFeature);
		seenLoading = pictureOf(loading, hall.tall ? 'loadingBgPortrait' : 'loadingBg', seenLoading);

		// state
		hall.time += real;
		const time = hall.time;
		hall.fire = world.fire;
		hall.surge = world.surge;
		hall.loading = seenLoading ? world.loading : 0;
		const tier = HEAT[context.stateGame.feature ?? 'none'];
		hall.heat += (tier - hall.heat) * Math.min(1, real * 2);
		hall.pulse = Math.max(0, hall.pulse - real * (0.9 + hall.pulse * 1.4));
		stepGust(real);
		nextGust -= real;
		if (nextGust <= 0) {
			nextGust = 9 + Math.random() * 9;
			gust(0.55 + Math.random() * 0.35, 3 + Math.random() * 1.5);
		}
		const fire = hall.fire;
		const hot = fire * hall.heat;
		const beat = Math.min(1.5, hall.pulse);

		feature.alpha = seenFeature ? fire : 0;
		loading.alpha = hall.loading;

		if (!built) {
			if (!has('fx_flame_23.png') || !has('fx_glow.png')) return;
			build();
		}
		const relaid = layoutOf !== which;
		layoutOf = which;

		// the light of the hearth itself, behind the board: the relight and the beats of the game
		if (hearthLight && hearthCore) {
			const cx = art.focus.x * art.width;
			const cy = art.focus.y * art.height;
			const reach = Math.max(art.width, art.height);
			hearthLight.position.set(cx, cy + art.height * 0.04);
			hearthLight.width = reach * (1.25 + 0.5 * hall.surge + 0.2 * beat);
			hearthLight.height = reach * (0.95 + 0.4 * hall.surge + 0.15 * beat);
			hearthLight.tint = mix(PAL.ember1, PAL.ember2, hall.surge + beat * 0.5);
			hearthLight.alpha = Math.min(1, hall.surge * 0.7 + beat * 0.3 + hot * (0.1 + 0.04 * Math.sin(time * 1.7) + 0.03 * flicker(time, 9)));
			hearthCore.position.set(cx, cy);
			hearthCore.width = hearthCore.height = reach * (0.3 + 0.5 * hall.surge + 0.18 * beat);
			hearthCore.tint = mix(PAL.ember2, PAL.white, hall.surge);
			hearthCore.alpha = Math.min(1, hall.surge * 0.85 + beat * 0.16);
		}

		// moonlight shafts: slow breathing, each on its own period; in free spins they carry firelight
		const set = RAYS[which];
		rays.forEach((ray, index) => {
			const spec = set[index];
			ray.visible = !!spec;
			if (!spec) return;
			if (relaid) {
				ray.position.set(spec.x, spec.y);
				ray.width = spec.length;
				ray.height = spec.width;
			}
			ray.rotation = spec.angle + 0.012 * Math.sin(time * 0.21 + index * 1.9);
			const breath = 0.72 + 0.28 * Math.sin(time * (0.33 + index * 0.07) + index * 2.3);
			ray.tint = mix(0xbcd0ff, 0xffa64a, fire);
			ray.alpha = spec.alpha * breath * (1 + 0.5 * fire + 0.6 * beat) * (1 - 0.35 * hall.loading);
		});

		// fog on the floor: two bands drifting against each other; a gust pushes both along
		const band = FOG[which];
		fogs.forEach((fog, index) => {
			if (relaid) {
				fog.position.set(-60, band.y - index * band.height * 0.12);
				fog.width = art.width + 120;
				fog.height = band.height * (index ? 0.8 : 1);
				fog.tileScale.set((index ? 2.3 : 3.4) * (hall.tall ? 1.3 : 1), fog.height / 256);
			}
			fog.tilePosition.x += real * ((index ? -9 : 14) + hall.wind * (index ? 70 : 110)) * (hall.tall ? 1.4 : 1);
			fog.tint = mix(index ? 0xa9bcdc : 0x8ea3c8, index ? 0xff8a3a : 0xd9541c, fire);
			fog.alpha = (index ? 0.2 : 0.26) * (0.85 + 0.15 * Math.sin(time * 0.27 + index * 2)) + 0.1 * hall.gust;
			fog.blendMode = fire > 0.5 ? 'add' : 'normal';
			if (fire > 0.5) fog.alpha *= 0.55;
		});

		// the braziers
		const frame = time * 24;
		const fires = FIRES[which];
		braziers.forEach((brazier, index) => {
			const spot = fires[index];
			const shown = !!spot;
			brazier.pool.visible = brazier.floor.visible = brazier.core.visible = brazier.flame.visible = brazier.back.visible = shown;
			if (!spot) return;
			const flick = flicker(time, brazier.seed); // 0..1
			const slow = 0.5 + 0.5 * Math.sin(time * 0.9 + brazier.seed);
			// flames stand taller in free spins (x1.5 and more by feature), flare with the relight and the beats, lean with the wind
			const grow = 1 + 0.5 * hot + 0.45 * hall.surge + 0.22 * beat;
			const size = spot.scale * grow;
			const lean = hall.wind * 0.22 + 0.03 * Math.sin(time * 1.3 + brazier.seed);
			const at = Math.floor(frame + index * 7) % 24;
			brazier.flame.texture = flames[at];
			brazier.flame.position.set(spot.x, spot.y);
			brazier.flame.scale.set(size * (1 + 0.04 * flick), size * (1 + 0.08 * flick));
			brazier.flame.skew.x = -lean;
			brazier.flame.alpha = 0.95;
			brazier.back.texture = flames[(at + 11) % 24];
			brazier.back.position.set(spot.x + 6 * spot.scale * Math.sin(time * 2.1 + brazier.seed), spot.y + 4 * spot.scale);
			brazier.back.scale.set(-size * 1.28, size * 0.86);
			brazier.back.skew.x = lean * 0.7;
			brazier.back.alpha = 0.5;
			const warm = mix(0xff6a1a, 0xff8a2e, 0.5 * fire + 0.4 * beat);
			const light = (0.3 + 0.1 * flick + 0.05 * slow) * (1 + 0.55 * fire + 0.6 * hall.surge + 0.5 * beat);
			brazier.pool.position.set(spot.x, spot.y - 70 * spot.scale);
			brazier.pool.width = brazier.pool.height = 640 * spot.scale * (0.94 + 0.1 * flick) * (1 + 0.25 * hot);
			brazier.pool.tint = warm;
			brazier.pool.alpha = Math.min(1, light);
			brazier.floor.position.set(spot.x, spot.y + 150 * spot.scale);
			brazier.floor.width = 760 * spot.scale * (0.95 + 0.08 * flick);
			brazier.floor.height = 190 * spot.scale;
			brazier.floor.tint = warm;
			brazier.floor.alpha = Math.min(1, light * 0.8);
			brazier.core.position.set(spot.x, spot.y - 40 * size);
			brazier.core.width = brazier.core.height = 150 * size * (0.9 + 0.2 * flick);
			brazier.core.tint = 0xffc070;
			brazier.core.alpha = 0.3 + 0.25 * flick;
		});

		// sparks off the near braziers: a few in the cold hall, a stream when the hearth roars
		sparkDue -= real * (1.6 + 5 * hot + 14 * hall.surge + 6 * beat + 3 * hall.gust);
		while (sparkDue <= 0) {
			sparkDue += 0.6 + Math.random() * 0.8;
			const near = fires.filter((item) => item.near);
			if (near.length) throwSpark(near[Math.floor(Math.random() * near.length)], hot + hall.surge);
		}
		sparks.forEach((spark) => {
			if (spark.life <= 0) return;
			spark.life -= real;
			if (spark.life <= 0) {
				spark.sprite.visible = false;
				return;
			}
			spark.vx += (hall.wind * 240 + Math.sin(time * 5 + spark.span * 9) * 60) * real;
			spark.vy += 26 * real; // they lose their lift
			spark.x += spark.vx * real;
			spark.y += spark.vy * real;
			const age = 1 - spark.life / spark.span;
			spark.sprite.position.set(spark.x, spark.y);
			spark.sprite.rotation = Math.atan2(spark.vy, spark.vx);
			spark.sprite.scale.set(spark.size * (1 - 0.5 * age));
			spark.sprite.alpha = Math.min(1, age * 8) * (1 - age * age);
			spark.sprite.tint = mix(PAL.white, PAL.ember1, age * 1.4);
		});
	});
</script>
