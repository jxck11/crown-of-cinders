<script lang="ts">
	// THE FIRE WIPE between the base game and free spins (both ways): a wall of fire climbs the
	// screen from the hearth, holds white-hot for a breath, and burns away upward off the new world.
	//   anticipation  the floor of the screen heats (a wide glow rises), first sparks fly      ~0.14 s
	//   cover         two rows of flame (orange ahead, white-hot behind) and the solid sheet    ~0.5 s
	//   hold          the screen is one sheet of fire; THE PROMISE RESOLVES HERE, the game swaps
	//                 the world behind it (stateGame.gameType) and Background starts its relight ~0.14 s
	//   reveal        the sheet's lower edge burns away upward, the sheet cools from white to orange
	//                 and thins, late sparks drift up over the new scene                         ~0.8 s
	// 'transition' is AWAITED: resolved by anim.play (end of cover, or unmount). The cover is not
	// skippable (a stop press must not show the world being swapped); turbo runs it at double speed.
	// Built from fx_wipe_00..07 (edge loop, 16 fps), fx_white, fx_glow, fx_spark. No filters.
	import * as PIXI from 'pixi.js';

	import { getContextParent } from 'pixi-svelte';

	import { getContext } from '../../../game/context';
	import { createAnim, EASE } from '../anim';
	import { PAL } from '../palette';
	import { pulse, gust, mix } from './hall';

	const context = getContext();
	const anim = createAnim();
	const texture = (key: string) => (context.stateApp.loadedAssets?.[key] ?? PIXI.Texture.EMPTY) as PIXI.Texture;

	const SHEET = 0xffedb3; // the solid colour of the wipe frames below their flames
	const TILES = 12;
	const SPARKS = 44;

	const root = new PIXI.Container();
	root.visible = false;
	root.eventMode = 'none';
	const sprite = (key: string, add = false) => {
		const item = new PIXI.Sprite(texture(key));
		if (add) item.blendMode = 'add';
		root.addChild(item);
		return item;
	};
	let built = false;
	let frames: PIXI.Texture[] = [];
	let heat!: PIXI.Sprite;
	let lead: PIXI.Sprite[] = [];
	let edge: PIXI.Sprite[] = [];
	let trail: PIXI.Sprite[] = [];
	let fill!: PIXI.Sprite;
	let wash!: PIXI.Sprite;
	type Spark = { sprite: PIXI.Sprite; x: number; y: number; vx: number; vy: number; life: number; span: number; size: number };
	let sparks: Spark[] = [];
	const build = () => {
		built = true;
		frames = Array.from({ length: 8 }, (_, index) => texture(`fx_wipe_0${index}.png`));
		heat = sprite('fx_glow.png', true);
		heat.anchor.set(0.5);
		const row = () =>
			Array.from({ length: TILES }, () => {
				const tile = sprite('fx_wipe_00.png');
				tile.anchor.set(0, 0.9);
				return tile;
			});
		lead = row();
		trail = row();
		fill = new PIXI.Sprite(PIXI.Texture.WHITE); // (the atlas's 8 px white bleeds at its edges when stretched this far)
		root.addChild(fill);
		fill.tint = SHEET;
		edge = row();
		wash = new PIXI.Sprite(PIXI.Texture.WHITE);
		wash.blendMode = 'add';
		root.addChild(wash);
		sparks = Array.from({ length: SPARKS }, () => {
			const item = sprite('fx_spark.png', true);
			item.anchor.set(0.5);
			item.visible = false;
			return { sprite: item, x: 0, y: 0, vx: 0, vy: 0, life: 0, span: 1, size: 1 };
		});
	};

	// the whole wipe is these numbers, tweened; the ticker draws them
	const state = {
		front: 0, // 0..1: the leading edge, from under the screen to over its top
		tail: 0, // 0..1: the burning-away lower edge, same travel
		cool: 0, // 0..1: white-hot -> orange -> gone
		glow: 0, // the heat that runs ahead
		flash: 0, // additive wash at the moment of cover
		sparks: 0, // spawn rate
	};
	let running = false;
	let cover: ReturnType<typeof anim.timeline> | null = null;
	let reveal: ReturnType<typeof anim.timeline> | null = null;

	context.eventEmitter.subscribeOnMount({
		transition: async () => {
			cover?.kill();
			reveal?.kill();
			Object.assign(state, { front: 0, tail: 0, cool: 0, glow: 0, flash: 0, sparks: 0 });
			running = true;
			gust(1, 2.4);
			cover = anim.timeline({ skippable: false });
			cover
				.to(state, { glow: 1, duration: 0.3, ease: EASE.out }, 0)
				.to(state, { sparks: 1, duration: 0.2, ease: EASE.out }, 0)
				// the fire gathers at the foot of the screen, then goes up fast
				.to(state, { front: 0.1, duration: 0.16, ease: EASE.outSoft }, 0)
				.to(state, { front: 1, duration: 0.46, ease: 'power2.in' }, 0.14)
				.to(state, { flash: 1, duration: 0.14, ease: EASE.in }, 0.46);
			await anim.play(cover);
			// covered: the round carries on (the world is swapped behind the sheet); the rest plays by itself
			pulse(1.3);
			reveal = anim.timeline({ skippable: false, onComplete: () => (running = false) });
			reveal
				.to(state, { flash: 0, duration: 0.5, ease: EASE.out }, 0.06)
				.to(state, { tail: 1, duration: 0.74, ease: 'power2.inOut' }, 0.04)
				.to(state, { cool: 1, duration: 0.86, ease: 'power2.in' }, 0.1)
				.to(state, { glow: 0, duration: 0.7, ease: EASE.inOut }, 0.3)
				.to(state, { sparks: 0.35, duration: 0.3 }, 0.1)
				.to(state, { sparks: 0, duration: 0.5 }, 0.5)
				.to({}, { duration: 0.5 }); // the last sparks die
		},
	});

	getContextParent().addToParent(root);

	let clock = 0;
	let due = 0;
	anim.tick((dt, _, real) => {
		if (!running) {
			if (root.visible) root.visible = false;
			return;
		}
		if (!built) {
			if (!context.stateApp.loadedAssets?.['fx_wipe_07.png']) return;
			build();
		}
		root.visible = true;
		clock += real;
		const { width, height } = context.stateLayoutDerived.canvasSizes();
		// one tile of flame: wide enough to read as fire on a phone, never more tiles than the pool
		const tile = Math.max(width / 6, height / 3.4, 150);
		const tall = tile * 0.75;
		const scale = tile / 256;
		const travel = height + tall * 2.1; // from under the screen to clear of its top
		const frontY = height + tall * 1.0 - state.front * travel; // y of the solid line of the leading edge
		const tailY = height + tall * 1.2 - state.tail * (travel + tall * 0.4);
		const frame = Math.floor(clock * 16);
		const hot = 1 - state.cool;
		const sheetTint = mix(0xff8a30, SHEET, hot * hot);
		const sheetAlpha = Math.min(1, hot * 1.7);

		// leading row: larger, orange, half a tile across and a little ahead
		const leadScale = scale * 1.32;
		const drift = (clock * tile * 0.35) % tile;
		lead.forEach((item, index) => {
			item.texture = frames[(frame + 3) % 8];
			item.position.set((index - 1) * tile * 1.32 - tile * 0.66 + drift, frontY - tall * 0.3);
			item.scale.set(leadScale);
			item.tint = 0xff8a3a;
			item.alpha = sheetAlpha;
		});
		edge.forEach((item, index) => {
			item.texture = frames[frame % 8];
			item.position.set((index - 1) * tile - drift, frontY);
			item.scale.set(scale);
			item.tint = sheetTint;
			item.alpha = sheetAlpha;
		});
		// the lower edge that burns away upward: the same flames hanging down, cooler
		trail.forEach((item, index) => {
			item.texture = frames[(frame + 5) % 8];
			item.position.set((index - 1) * tile - tile * 0.4 + drift * 0.6, tailY);
			item.scale.set(scale, -scale * 0.8);
			item.tint = sheetTint;
			item.alpha = sheetAlpha * (state.tail > 0 ? 1 : 0);
		});
		const top = Math.max(-2, frontY - 2);
		const bottom = Math.min(height + 2, state.tail > 0 ? tailY + 2 : height + 2);
		fill.visible = bottom > top;
		fill.position.set(-2, top);
		fill.width = width + 4;
		fill.height = Math.max(0, bottom - top);
		fill.tint = sheetTint;
		fill.alpha = sheetAlpha;
		// heat running ahead of the fire, and the white flash as the screen closes
		heat.position.set(width / 2, frontY - tall * 0.6);
		heat.width = width * 2.2;
		heat.height = tall * 4.5 + height * 0.25;
		heat.tint = PAL.ember1;
		heat.alpha = state.glow * 0.85 * (0.9 + 0.1 * Math.sin(clock * 31));
		wash.position.set(0, 0);
		wash.width = width;
		wash.height = height;
		wash.tint = 0xffc070;
		wash.alpha = state.flash * 0.5;

		// sparks thrown up ahead of the front (cover) and off the burning edge (reveal)
		due -= dt * state.sparks * 130;
		while (due <= 0) {
			due += 1;
			const spark = sparks.find((item) => item.life <= 0);
			if (!spark) break;
			const fromTail = state.tail > 0.02;
			spark.x = Math.random() * width;
			spark.y = (fromTail ? tailY : frontY) - Math.random() * tall * 0.9;
			spark.vx = (Math.random() - 0.5) * width * 0.35;
			spark.vy = -height * (fromTail ? 0.35 + Math.random() * 0.5 : 0.9 + Math.random() * 1.1);
			spark.span = spark.life = fromTail ? 0.6 + Math.random() * 0.6 : 0.35 + Math.random() * 0.4;
			spark.size = (0.5 + Math.random() * 0.9) * Math.max(0.6, scale);
			spark.sprite.visible = true;
		}
		for (const spark of sparks) {
			if (spark.life <= 0) continue;
			spark.life -= dt;
			if (spark.life <= 0) {
				spark.sprite.visible = false;
				continue;
			}
			spark.vx += Math.sin(clock * 9 + spark.span * 20) * width * 0.6 * dt;
			spark.vy += height * 0.5 * dt;
			spark.x += spark.vx * dt;
			spark.y += spark.vy * dt;
			const age = 1 - spark.life / spark.span;
			spark.sprite.position.set(spark.x, spark.y);
			spark.sprite.rotation = Math.atan2(spark.vy, spark.vx);
			spark.sprite.scale.set(spark.size * (1.2 - 0.6 * age), spark.size * (1 - 0.5 * age));
			spark.sprite.alpha = Math.min(1, age * 10) * (1 - age * age);
			spark.sprite.tint = mix(PAL.white, PAL.ember1, age * 1.2);
		}
	});
</script>
