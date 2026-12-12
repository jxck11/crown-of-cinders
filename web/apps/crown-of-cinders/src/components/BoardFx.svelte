<script lang="ts" module>
	export type EmitterEventBoardFx =
		| { type: 'fxLand'; x: number; y: number; name: string }
		| { type: 'fxEmber'; x: number; y: number; value: number };
</script>

<script lang="ts">
	import { onMount } from 'svelte';
	import * as PIXI from 'pixi.js';

	import { getContextParent } from 'pixi-svelte';
	import { stateBetDerived } from 'state-shared';

	import { getContext } from '../game/context';
	import { BOARD_SIZES, SYMBOL_SIZE, SYMBOL_FX_COLOR, BOARD_DIMENSIONS } from '../game/constants';
	import { getSymbolX, getSymbolY, getExplodeDelay } from '../game/utils';
	import type { Position } from '../game/types';

	// Every effect that plays over the board: the burst when symbols burn away, sparks and glints on
	// winning symbols, the puff when a symbol lands and an idle twinkle while the board rests.
	// One pool of sprites is reused for all of them, in board units (600 x 500).
	const context = getContext();
	const parentContext = getContextParent();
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
		frames: string | null; // name stem of a frame strip that plays once over the particle's life
		frameCount: number;
		aspect: number;
	};
	type Spawn = Partial<Omit<Particle, 'sprite' | 'active' | 'age'>> & {
		key?: string;
		tint?: number;
		add?: boolean;
		rotation?: number;
		size?: number;
	};

	const root = new PIXI.Container();
	const pool: Particle[] = [];
	const POOL_LIMIT = 700;

	const spawn = (options: Spawn) => {
		let particle = pool.find((item) => !item.active);
		if (!particle) {
			if (pool.length >= POOL_LIMIT) return;
			const sprite = new PIXI.Sprite();
			sprite.anchor.set(0.5);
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
			...options,
		});
		const { sprite } = particle;
		sprite.texture = texture(options.frames ? `${options.frames}0.png` : (options.key ?? 'spark.png'));
		sprite.tint = options.tint ?? 0xffffff;
		sprite.blendMode = options.add === false ? 'normal' : 'add';
		sprite.rotation = options.rotation ?? 0;
		sprite.visible = false;
		// drawn above the older ones
		root.setChildIndex(sprite, root.children.length - 1);
	};

	const random = (low: number, high: number) => low + Math.random() * (high - low);

	// a lick of fire that leaps up from a point and burns out
	const fireAt = (x: number, y: number, height: number, delay = 0, count = 3) => {
		for (let index = 0; index < count; index += 1) {
			const tall = height * random(0.7, 1.1);
			const shift = count > 1 ? (index / (count - 1) - 0.5) * height * 0.7 : 0;
			spawn({
				frames: 'flame_',
				frameCount: 8,
				aspect: 1.5,
				x: x + shift + random(-6, 6),
				y: y - tall * 0.55,
				vy: -random(30, 70),
				delay: delay + index * 0.04,
				life: random(0.4, 0.55),
				size0: tall * 0.75,
				size1: tall * 0.45,
				alpha: 0.9,
				fadeIn: 0.15,
			});
		}
	};

	const burstAt = (x: number, y: number, name: string, delay: number) => {
		const colour = SYMBOL_FX_COLOR[name] ?? 0xffc23a;
		const strong = ['H1', 'S', 'W', 'P'].includes(name) ? 1.25 : 1;
		spawn({ key: 'glow.png', x, y, delay, life: 0.28, size0: 80, size1: 170 * strong, alpha: 0.3 });
		spawn({ frames: 'burst_', frameCount: 12, x, y, delay, life: 0.45, size0: 120 * strong, size1: 165 * strong, alpha: 0.8, rotation: random(0, 6.28) });
		for (let index = 0; index < 7; index += 1) {
			const angle = random(0, Math.PI * 2);
			const speed = random(150, 360);
			spawn({
				key: 'shard.png',
				add: false,
				tint: colour,
				x: x + Math.cos(angle) * 14,
				y: y + Math.sin(angle) * 14,
				vx: Math.cos(angle) * speed,
				vy: Math.sin(angle) * speed - 120,
				gravity: 900,
				drag: 1.2,
				delay,
				life: random(0.45, 0.75),
				size0: random(13, 24),
				size1: 4,
				spin: random(-14, 14),
				rotation: angle,
			});
		}
		for (let index = 0; index < 8; index += 1) {
			const angle = random(0, Math.PI * 2);
			const speed = random(120, 420);
			spawn({
				key: 'spark.png',
				x,
				y,
				vx: Math.cos(angle) * speed,
				vy: Math.sin(angle) * speed - 60,
				gravity: 420,
				drag: 2.2,
				delay,
				life: random(0.35, 0.8),
				size0: random(10, 22),
				size1: 2,
			});
		}
		spawn({ key: 'puff.png', add: false, tint: 0x4a3a44, x, y, vy: -26, delay: delay + 0.16, life: 0.7, size0: 70, size1: 150, alpha: 0.5, fadeIn: 0.12, spin: random(-1, 1) });
	};

	const winAt = (x: number, y: number, name: string) => {
		const special = ['S', 'W', 'P'].includes(name);
		spawn({ key: 'glow.png', x, y, life: 0.6, size0: 150, size1: 190, alpha: 0.55, fadeIn: 0.12 });
		[0, 0.42].forEach((delay, pass) => {
			spawn({
				key: 'flare.png',
				x: x + (pass ? 20 : -22),
				y: y + (pass ? 16 : -24),
				delay,
				life: 0.5,
				size0: 30,
				size1: special ? 150 : 118,
				fadeIn: 0.1,
				spin: 1.6,
			});
			for (let index = 0; index < 5; index += 1) {
				spawn({
					key: 'spark.png',
					x: x + random(-40, 40),
					y: y + random(-6, 42),
					vx: random(-36, 36),
					vy: random(-190, -90),
					drag: 0.8,
					delay: delay + random(0, 0.25),
					life: random(0.5, 0.9),
					size0: random(9, 18),
					size1: 2,
					fadeIn: 0.08,
				});
			}
		});
	};

	const landAt = (x: number, y: number, name: string) => {
		const heavy = ['S', 'W', 'P'].includes(name);
		const foot = y + SYMBOL_SIZE * 0.4;
		if (foot > BOARD_SIZES.height + 4 || y < 0) return;
		for (let side = -1; side <= 1; side += 2) {
			spawn({ key: 'puff.png', add: false, tint: 0x6a5560, x: x + side * 18, y: foot, vx: side * random(50, 90), vy: -12, drag: 3, life: 0.4, size0: 16, size1: heavy ? 60 : 40, alpha: heavy ? 0.4 : 0.22, spin: side * 2 });
		}
		if (!heavy) return;
		fireAt(x, foot, 120, 0, 4);
		spawn({ key: 'glow.png', tint: 0xff7a2a, x, y: foot - 20, life: 0.5, size0: 120, size1: 200, alpha: 0.4, fadeIn: 0.2 });
		for (let index = 0; index < 10; index += 1) {
			const angle = random(Math.PI, Math.PI * 2);
			const speed = random(120, 300);
			spawn({ key: 'spark.png', x: x + random(-30, 30), y: foot - 6, vx: Math.cos(angle) * speed, vy: Math.sin(angle) * speed, gravity: 620, drag: 1.4, life: random(0.35, 0.7), size0: random(9, 17), size1: 2 });
		}
	};

	const symbolPoint = (position: Position) => ({ x: getSymbolX(position.reel), y: getSymbolY(position.row - 1) });

	context.eventEmitter.subscribeOnMount({
		tumbleBoardExplode: ({ explodingPositions }) => {
			explodingPositions.forEach((position) => {
				const name = context.stateGame.tumbleBoardBase[position.reel]?.[position.row]?.rawSymbol.name ?? '';
				const point = symbolPoint(position);
				burstAt(point.x, point.y, name, 0.1 + getExplodeDelay(position, explodingPositions) / 1000);
			});
			// a big group going up jolts the board
			if (explodingPositions.length >= 6) shake = Math.min(1, 0.45 + explodingPositions.length * 0.03);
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
			fireAt(x, y + 44, hot ? 100 : 74, 0, hot ? 3 : 2);
			spawn({ key: 'flare.png', x: x + 22, y: y + 24, life: 0.45, size0: 40, size1: hot ? 170 : 120, fadeIn: 0.15, spin: 2 });
			for (let index = 0; index < (hot ? 9 : 5); index += 1) {
				const angle = random(0, Math.PI * 2);
				const speed = random(60, 220);
				spawn({ key: 'spark.png', x: x + 22, y: y + 24, vx: Math.cos(angle) * speed, vy: Math.sin(angle) * speed - 50, gravity: 300, drag: 2, life: random(0.35, 0.7), size0: random(8, 16), size1: 2 });
			}
		},
	});

	let shake = 0;

	parentContext.addToParent(root);

	onMount(() => {
		let idle = 1.5;
		const tick = (ticker: PIXI.Ticker) => {
			const delta = (Math.min(ticker.deltaMS, 50) / 1000) * Math.max(1, stateBetDerived.timeScale());

			if (shake > 0) {
				shake = Math.max(0, shake - delta * 3.2);
				const reach = shake * shake * 9;
				context.stateGame.shake.x = shake > 0 ? (Math.random() - 0.5) * 2 * reach : 0;
				context.stateGame.shake.y = shake > 0 ? (Math.random() - 0.5) * 2 * reach : 0;
			}

			// a glint crosses a resting symbol now and then, so the board is never completely still
			idle -= delta;
			if (idle <= 0) {
				idle = random(0.5, 1.3);
				const reel = Math.floor(Math.random() * BOARD_DIMENSIONS.x);
				const row = Math.floor(Math.random() * BOARD_DIMENSIONS.y);
				spawn({
					key: 'flare.png',
					x: getSymbolX(reel) + random(-22, -8),
					y: getSymbolY(row) + random(-26, -10),
					life: 0.7,
					size0: 16,
					size1: 62,
					alpha: 0.85,
					fadeIn: 0.4,
					spin: 1.2,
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
					sprite.texture = texture(`${particle.frames}${Math.min(particle.frameCount - 1, Math.floor(t * particle.frameCount))}.png`);
				}
				const grow = 1 - (1 - t) * (1 - t);
				const size = particle.size0 + (particle.size1 - particle.size0) * grow;
				sprite.visible = true;
				sprite.position.set(particle.x, particle.y);
				sprite.width = size;
				sprite.height = size * particle.aspect;
				sprite.rotation += particle.spin * delta;
				const rise = particle.fadeIn > 0 ? Math.min(1, t / particle.fadeIn) : 1;
				const fall = particle.frames ? 1 : particle.fadeIn > 0 ? 1 - Math.max(0, (t - particle.fadeIn) / (1 - particle.fadeIn)) : 1 - t * t;
				sprite.alpha = particle.alpha * rise * fall;
			}
		};
		PIXI.Ticker.shared.add(tick);
		return () => {
			PIXI.Ticker.shared.remove(tick);
		};
	});
</script>
