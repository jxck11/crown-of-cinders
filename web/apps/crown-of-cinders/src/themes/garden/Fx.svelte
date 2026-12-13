<script lang="ts">
	import { onMount } from 'svelte';
	import * as PIXI from 'pixi.js';

	import { getContextParent } from 'pixi-svelte';
	import { stateBetDerived } from 'state-shared';

	import { getContext } from '../../game/context';
	import { BOARD_SIZES, SYMBOL_SIZE, BOARD_DIMENSIONS } from '../../game/constants';
	import { getSymbolX, getSymbolY, getExplodeDelay } from '../../game/utils';
	import type { Position } from '../../game/types';
	import { PAL, random } from './kit';

	// Everything that plays over the board, in board units (600 x 500): ash puffed out when a symbol
	// lands, stars around a winner, the flames a symbol burns away in, sparks off a cell that lights,
	// a spark climbing a reel that is still turning with the bonus in reach, and a twinkle now and
	// then while the board rests. One pool of sprites serves all of them.
	const context = getContext();
	const texture = (key: string) => context.stateApp.loadedAssets[key] as PIXI.Texture;

	type Particle = {
		sprite: PIXI.Sprite;
		active: boolean;
		delay: number;
		age: number;
		life: number;
		x: number;
		y: number;
		vx: number;
		vy: number;
		gravity: number;
		drag: number;
		size0: number;
		size1: number;
		alpha: number;
		fadeIn: number;
		spin: number;
		frames: string | null; // name stem of a strip of frames that keeps cycling
		frameCount: number;
		aspect: number;
		twinkle: boolean; // grows and shrinks once instead of growing all the way
		fadeOut: number; // stays whole until this much of its life is left (0: fades all the way through)
	};
	type Spawn = Partial<Omit<Particle, 'sprite' | 'active' | 'age'>> & {
		key?: string;
		tint?: number;
		add?: boolean;
		rotation?: number;
		size?: number;
		anchorY?: number;
	};

	const root = new PIXI.Container();
	const pool: Particle[] = [];
	const POOL_LIMIT = 600;

	const spawn = (options: Spawn) => {
		let particle = pool.find((item) => !item.active);
		if (!particle) {
			if (pool.length >= POOL_LIMIT) return;
			const sprite = new PIXI.Sprite();
			root.addChild(sprite);
			particle = { sprite } as Particle;
			pool.push(particle);
		}
		const size = options.size ?? 20;
		Object.assign(particle, {
			active: true,
			delay: 0,
			age: 0,
			life: 0.5,
			x: 0,
			y: 0,
			vx: 0,
			vy: 0,
			gravity: 0,
			drag: 0,
			size0: size,
			size1: size,
			alpha: 1,
			fadeIn: 0,
			spin: 0,
			frames: null,
			frameCount: 1,
			aspect: 1,
			twinkle: false,
			fadeOut: 0,
			...options,
		});
		const { sprite } = particle;
		sprite.texture = texture(options.frames ? `${options.frames}0.png` : (options.key ?? 'g_ember.png'));
		sprite.anchor.set(0.5, options.anchorY ?? 0.5);
		sprite.tint = options.tint ?? 0xffffff;
		sprite.blendMode = options.add ? 'add' : 'normal';
		sprite.rotation = options.rotation ?? 0;
		sprite.visible = false;
		root.setChildIndex(sprite, root.children.length - 1);
	};

	const sparks = (x: number, y: number, count: number, delay = 0, power = 1) => {
		for (let index = 0; index < count; index += 1) {
			const angle = random(-Math.PI * 0.95, -Math.PI * 0.05);
			const speed = random(90, 300) * power;
			spawn({ key: 'g_ember.png', add: true, x: x + random(-14, 14), y, vx: Math.cos(angle) * speed, vy: Math.sin(angle) * speed, gravity: 520, drag: 1.6, delay: delay + random(0, 0.1), life: random(0.45, 0.9), size0: random(9, 17), size1: 3 });
		}
	};

	// a symbol burns away: a ring of light, three tongues of flame standing in the dish, sparks, then ash
	const burnAt = (x: number, y: number, name: string, delay: number) => {
		const strong = ['H1', 'S', 'W', 'P'].includes(name) ? 1.2 : 1;
		spawn({ key: 'g_ringsoft.png', add: true, tint: PAL.lava3, x, y, delay, life: 0.34, size0: 60, size1: 150 * strong, alpha: 0.8 });
		[-20, 0, 20].forEach((dx, index) => {
			const tall = (index === 1 ? 104 : 74) * strong;
			spawn({ frames: 'g_flame_', frameCount: 6, anchorY: 0.94, x: x + dx, y: y + 34, vy: -18, delay: delay + 0.04 + index * 0.03, life: 0.5, size0: tall * 0.3, size1: tall * 0.64, aspect: 1.6, alpha: 0.96, fadeOut: 0.35 });
		});
		sparks(x, y + 8, 6, delay + 0.08);
		spawn({ key: `g_puff_${Math.floor(random(0, 3))}.png`, tint: 0x8c86b4, x, y: y + 4, vy: -30, delay: delay + 0.3, life: 0.7, size0: 44, size1: 104, alpha: 0.42, fadeIn: 0.2, spin: random(-1, 1) });
	};

	const winAt = (x: number, y: number, name: string) => {
		const special = ['S', 'W', 'P'].includes(name);
		for (let index = 0; index < (special ? 6 : 4); index += 1) {
			const angle = random(0, Math.PI * 2);
			const reach = random(34, 52);
			spawn({ key: 'g_spark.png', add: true, tint: index % 2 ? PAL.gold3 : 0xffffff, x: x + Math.cos(angle) * reach, y: y + Math.sin(angle) * reach, delay: random(0, 0.55), life: random(0.4, 0.6), size0: 6, size1: random(22, 38), spin: 1.5, twinkle: true });
		}
		for (let index = 0; index < 4; index += 1) {
			spawn({ key: 'g_ember.png', add: true, x: x + random(-38, 38), y: y + random(10, 40), vx: random(-20, 20), vy: random(-150, -80), drag: 0.8, delay: random(0.05, 0.6), life: random(0.5, 0.85), size0: random(8, 14), size1: 3, fadeIn: 0.1 });
		}
	};

	// a symbol comes down in its dish: ash is pushed out to both sides and a soft ring spreads over the ground
	const landAt = (x: number, y: number, name: string) => {
		const heavy = ['S', 'W', 'P'].includes(name);
		const foot = y + SYMBOL_SIZE * 0.34;
		if (foot > BOARD_SIZES.height + 4 || y < 0) return;
		spawn({ key: 'g_ringsoft.png', tint: 0xb6b2da, x, y: foot - 2, life: 0.36, size0: 46, size1: heavy ? 150 : 112, aspect: 0.36, alpha: heavy ? 0.5 : 0.3 });
		for (let side = -1; side <= 1; side += 2) {
			spawn({ key: `g_puff_${side < 0 ? 0 : 1}.png`, tint: 0x9a94c4, x: x + side * 20, y: foot, vx: side * random(46, 84), vy: -16, drag: 3, life: 0.42, size0: 12, size1: heavy ? 48 : 32, alpha: heavy ? 0.5 : 0.34, spin: side * 2 });
		}
		if (!heavy) return;
		spawn({ key: 'g_ring.png', add: true, tint: PAL.lava3, x, y, life: 0.4, size0: SYMBOL_SIZE * 0.9, size1: SYMBOL_SIZE * 1.5, alpha: 0.9 });
		spawn({ key: 'g_glow.png', add: true, tint: PAL.lava2, x, y, life: 0.4, size0: 110, size1: 190, alpha: 0.4 });
		sparks(x, foot - 8, 9);
	};

	const symbolPoint = (position: Position) => ({ x: getSymbolX(position.reel), y: getSymbolY(position.row - 1) });
	let shake = 0;

	context.eventEmitter.subscribeOnMount({
		tumbleBoardExplode: ({ explodingPositions }) => {
			explodingPositions.forEach((position) => {
				const name = context.stateGame.tumbleBoardBase[position.reel]?.[position.row]?.rawSymbol.name ?? '';
				const point = symbolPoint(position);
				burnAt(point.x, point.y, name, 0.08 + getExplodeDelay(position, explodingPositions) / 1000);
			});
			// a big group going up thumps the ground
			if (explodingPositions.length >= 8) shake = Math.min(0.8, 0.3 + explodingPositions.length * 0.025);
		},
		boardWithAnimateSymbols: ({ symbolPositions }) => {
			symbolPositions.forEach((position) => {
				const name = context.stateGame.board[position.reel]?.reelState.symbols[position.row]?.rawSymbol.name ?? '';
				const point = symbolPoint(position);
				winAt(point.x, point.y, name);
			});
		},
		fxLand: ({ x, y, name }) => landAt(x, y, name),
		fxEmber: ({ x, y, value }) => {
			const hot = value >= 10;
			spawn({ key: 'g_ringsoft.png', add: true, tint: hot ? PAL.lava3 : PAL.lava2, x, y, life: 0.36, size0: SYMBOL_SIZE * 0.8, size1: SYMBOL_SIZE * (hot ? 1.7 : 1.45), alpha: hot ? 0.8 : 0.6 });
			sparks(x + 22, y + 30, hot ? 8 : 4, 0, 0.7);
		},
	});

	getContextParent().addToParent(root);

	onMount(() => {
		let idle = 1.2;
		let climb = 0;
		const tick = (ticker: PIXI.Ticker) => {
			const delta = (Math.min(ticker.deltaMS, 50) / 1000) * Math.max(1, stateBetDerived.timeScale());

			if (shake > 0) {
				shake = Math.max(0, shake - delta * 3.4);
				const reach = shake * shake * 7;
				// one soft thump that rings down, not a rattle
				context.stateGame.shake.x = 0;
				context.stateGame.shake.y = shake > 0 ? Math.sin(shake * 22) * reach : 0;
			}

			// a star crosses a resting symbol now and then
			idle -= delta;
			if (idle <= 0) {
				idle = random(0.45, 1.1);
				const reel = Math.floor(Math.random() * BOARD_DIMENSIONS.x);
				const row = Math.floor(Math.random() * BOARD_DIMENSIONS.y);
				spawn({ key: 'g_spark.png', add: true, x: getSymbolX(reel) + random(-24, 4), y: getSymbolY(row) + random(-28, -6), life: 0.75, size0: 4, size1: random(20, 30), alpha: 0.9, spin: 1.1, twinkle: true });
			}

			// sparks climb a reel that is still turning with the bonus in reach
			climb -= delta;
			if (climb <= 0) {
				climb = 0.035;
				context.stateGame.board.forEach((reel, reelIndex) => {
					if (!reel.reelState.anticipating) return;
					spawn({ key: 'g_ember.png', add: true, x: getSymbolX(reelIndex) + random(-40, 40), y: BOARD_SIZES.height + 6, vx: random(-14, 14), vy: random(-640, -380), drag: 0.5, life: random(0.6, 1), size0: random(10, 20), size1: 4 });
				});
			}

			for (const particle of pool) {
				if (!particle.active) continue;
				if (particle.delay > 0) {
					particle.delay -= delta;
					continue;
				}
				particle.age += delta;
				const t = particle.age / particle.life;
				if (t >= 1) {
					particle.active = false;
					particle.sprite.visible = false;
					continue;
				}
				const slow = Math.max(0, 1 - particle.drag * delta);
				particle.vx *= slow;
				particle.vy = particle.vy * slow + particle.gravity * delta;
				particle.x += particle.vx * delta;
				particle.y += particle.vy * delta;
				const { sprite } = particle;
				if (particle.frames) {
					sprite.texture = texture(`${particle.frames}${Math.floor(particle.age * 14 + particle.x) % particle.frameCount}.png`);
				}
				const grow = particle.twinkle ? Math.sin(Math.min(1, t * 1.15) * Math.PI) : 1 - (1 - t) * (1 - t);
				const size = particle.size0 + (particle.size1 - particle.size0) * grow;
				sprite.visible = true;
				sprite.position.set(particle.x, particle.y);
				sprite.width = size;
				sprite.height = size * particle.aspect;
				sprite.rotation += particle.spin * delta;
				const rise = particle.fadeIn > 0 ? Math.min(1, t / particle.fadeIn) : 1;
				const fall = particle.fadeOut > 0 ? Math.min(1, (1 - t) / particle.fadeOut) : particle.twinkle ? Math.min(1, (1 - t) * 4) : particle.fadeIn > 0 ? 1 - Math.max(0, (t - particle.fadeIn) / (1 - particle.fadeIn)) : 1 - t * t;
				sprite.alpha = particle.alpha * rise * fall;
			}
		};
		PIXI.Ticker.shared.add(tick);
		return () => {
			PIXI.Ticker.shared.remove(tick);
		};
	});
</script>
