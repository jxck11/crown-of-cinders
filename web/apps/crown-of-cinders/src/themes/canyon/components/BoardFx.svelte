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

	import { getContext } from '../../../game/context';
	import { BOARD_SIZES, SYMBOL_SIZE, SYMBOL_FX_COLOR, BOARD_DIMENSIONS } from '../../../game/constants';
	import { getSymbolX, getSymbolY, getExplodeDelay } from '../../../game/utils';
	import type { Position } from '../../../game/types';

	// Coyote Canyon's own effects over the board, in board units (600 x 500), from one pool of sprites:
	//   cleared symbols  a dust ring on the ground and splinters thrown up after the symbol
	//   winning symbols  coins flipped out of the symbol, and a ring that closes on it
	//   landing          a low ring of dust and pebbles; heavy symbols add a second ring and a star
	//   a cell lighting  a ring closing onto the cell like a stamp, sparks to the four corners
	//   at rest          a glint that runs along one row
	//   big clears       the board thumps down and rings, it does not jitter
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

	const SAND = 0xe8b77a;
	const burstAt = (x: number, y: number, name: string, delay: number) => {
		const colour = SYMBOL_FX_COLOR[name] ?? 0xffc23a;
		const strong = ['H1', 'S', 'W', 'P'].includes(name) ? 1.25 : 1;
		const foot = y + SYMBOL_SIZE * 0.36;
		spawn({ frames: 'burst_', frameCount: 12, x, y, delay, life: 0.3, size0: 80 * strong, size1: 135 * strong, alpha: 0.9, rotation: random(0, 6.28) });
		// the ring lies flat on the ground
		spawn({ key: 'ring.png', tint: SAND, x, y: foot, delay, life: 0.4, size0: 40, size1: 190 * strong, aspect: 0.32, alpha: 0.8 });
		for (let side = -1; side <= 1; side += 1) {
			spawn({ key: 'puff.png', add: false, tint: SAND, x: x + side * 22, y: foot - 6, vx: side * random(70, 120), vy: random(-70, -30), drag: 2.6, delay: delay + 0.03, life: random(0.45, 0.65), size0: 24, size1: random(70, 96), alpha: 0.6, spin: side * 1.5 });
		}
		// splinters follow the symbol up in a fan and fall back
		for (let index = 0; index < 6; index += 1) {
			const angle = -Math.PI / 2 + random(-0.75, 0.75);
			const speed = random(260, 460);
			spawn({ key: 'shard.png', add: false, tint: colour, x: x + random(-18, 18), y, vx: Math.cos(angle) * speed, vy: Math.sin(angle) * speed, gravity: 1300, drag: 0.6, delay: delay + 0.06, life: random(0.5, 0.8), size0: random(12, 22), size1: 8, spin: random(-16, 16), rotation: angle });
		}
		for (let index = 0; index < 5; index += 1) {
			spawn({ key: 'spark.png', x: x + random(-26, 26), y: y - random(10, 50), vy: random(-240, -120), drag: 2.4, delay: delay + 0.08 + index * 0.02, life: random(0.3, 0.55), size0: random(12, 20), size1: 2 });
		}
	};

	const winAt = (x: number, y: number, name: string) => {
		const special = ['S', 'W', 'P'].includes(name);
		// closes onto the symbol as it is tossed
		spawn({ key: 'ring.png', x, y, life: 0.32, size0: SYMBOL_SIZE * 2.1, size1: SYMBOL_SIZE * 1.05, alpha: 0.85, fadeIn: 0.3 });
		// coins flipped up as the symbol comes back down
		const coins = special ? 5 : 3;
		for (let index = 0; index < coins; index += 1) {
			const lean = (index - (coins - 1) / 2) / coins;
			spawn({ frames: 'coin_', frameCount: 8, add: false, x: x + lean * 30, y: y - 8, vx: lean * random(160, 240), vy: random(-420, -330), gravity: 1150, delay: 0.42 + index * 0.035, life: random(0.62, 0.74), size0: 24, size1: 30, alpha: 1, fadeIn: 0.08 });
		}
		for (let index = 0; index < 6; index += 1) {
			const angle = (index / 6) * Math.PI * 2 + random(-0.2, 0.2);
			spawn({ key: 'spark.png', x: x + Math.cos(angle) * 20, y: y + Math.sin(angle) * 20, vx: Math.cos(angle) * 210, vy: Math.sin(angle) * 210, drag: 3.4, delay: 0.43, life: 0.42, size0: 18, size1: 3 });
		}
	};

	const landAt = (x: number, y: number, name: string) => {
		const heavy = ['S', 'W', 'P'].includes(name);
		const foot = y + SYMBOL_SIZE * 0.4;
		if (foot > BOARD_SIZES.height + 4 || y < 0) return;
		spawn({ key: 'ring.png', add: false, tint: SAND, x, y: foot, life: 0.3, size0: 30, size1: heavy ? 150 : 104, aspect: 0.26, alpha: heavy ? 0.7 : 0.4 });
		for (let index = 0; index < (heavy ? 5 : 2); index += 1) {
			const side = index % 2 ? 1 : -1;
			spawn({ key: 'shard.png', add: false, tint: SAND, x: x + side * random(10, 30), y: foot - 4, vx: side * random(40, 120), vy: random(-190, -110), gravity: 1100, life: random(0.28, 0.42), size0: random(5, 9), size1: 4, spin: side * 9 });
		}
		if (!heavy) return;
		spawn({ key: 'ring.png', x, y, delay: 0.06, life: 0.36, size0: SYMBOL_SIZE * 0.7, size1: SYMBOL_SIZE * 1.7, alpha: 0.8 });
		spawn({ key: 'flare.png', x, y: y - 6, life: 0.4, size0: 50, size1: 170, alpha: 0.9, fadeIn: 0.15, spin: -2.4 });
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
			if (explodingPositions.length >= 6) thump = 0;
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
			spawn({ key: 'ring.png', x, y, life: 0.26, size0: SYMBOL_SIZE * (hot ? 2.4 : 1.9), size1: SYMBOL_SIZE * 0.95, alpha: hot ? 1 : 0.8, fadeIn: 0.35 });
			spawn({ key: 'win_frame.png', x, y, delay: 0.2, life: 0.3, size0: SYMBOL_SIZE * 1.04, size1: SYMBOL_SIZE * 1.12, alpha: 0.9 });
			[[-1, -1], [1, -1], [1, 1], [-1, 1]].forEach(([dx, dy]) => {
				for (let index = 0; index < (hot ? 2 : 1); index += 1) {
					const speed = random(240, 330) - index * 90;
					spawn({ key: 'spark.png', x: x + dx * 30, y: y + dy * 30, vx: dx * speed, vy: dy * speed, drag: 4.5, delay: 0.2, life: 0.36, size0: 17, size1: 3 });
				}
			});
		},
	});

	let shake = 0;
	let thump = 0;

	parentContext.addToParent(root);

	onMount(() => {
		let idle = 1.5;
		const tick = (ticker: PIXI.Ticker) => {
			const delta = (Math.min(ticker.deltaMS, 50) / 1000) * Math.max(1, stateBetDerived.timeScale());

			if (shake > 0) {
				// one thump straight down that rings out
				shake = Math.max(0, shake - delta * 2.6);
				thump += delta;
				context.stateGame.shake.x = 0;
				context.stateGame.shake.y = shake > 0 ? Math.abs(Math.cos(thump * 21)) * shake * shake * 11 : 0;
			}

			// now and then a glint runs along one row, cell by cell
			idle -= delta;
			if (idle <= 0) {
				idle = random(2.4, 4.2);
				const row = Math.floor(Math.random() * BOARD_DIMENSIONS.y);
				const back = Math.random() < 0.5;
				for (let reel = 0; reel < BOARD_DIMENSIONS.x; reel += 1) {
					spawn({
						key: 'flare.png',
						x: getSymbolX(back ? BOARD_DIMENSIONS.x - 1 - reel : reel) - 16,
						y: getSymbolY(row) - 20,
						delay: reel * 0.07,
						life: 0.34,
						size0: 12,
						size1: 46,
						alpha: 0.8,
						fadeIn: 0.35,
						spin: back ? -3 : 3,
					});
				}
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
				const fall = particle.frames ? Math.min(1, (1 - t) / 0.18) : particle.fadeIn > 0 ? 1 - Math.max(0, (t - particle.fadeIn) / (1 - particle.fadeIn)) : 1 - t * t;
				sprite.alpha = particle.alpha * rise * fall;
			}
		};
		PIXI.Ticker.shared.add(tick);
		return () => {
			PIXI.Ticker.shared.remove(tick);
		};
	});
</script>
