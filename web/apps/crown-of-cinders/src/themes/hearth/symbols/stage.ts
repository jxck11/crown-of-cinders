// THE BOARD'S EFFECT STAGE: one shared, pooled particle system and the small amount of state that
// the symbols, the ember cells, the anticipation and the bed have to agree on. Plain Pixi, no Svelte:
// a Symbol is re-created every time the engine moves it between the masked and the unmasked board,
// so anything that must survive that (the dimming of a win, which cells are winners, effects in
// flight) lives here, not in the component.
//
// Two layers, both in board units (cell (reel, row) has its centre at reel * 100 + 50, row * 100 + 50):
//   stage.under   below the symbols: slabs, their glow, cell highlights, symbols falling out of a spin
//   stage.over    above the symbols: multiplier numbers, sparks, dust, rings, flashes
// symbols/EmberCells.svelte mounts them (layer="under" / "over"), steps the stage every frame with
// game-speed time and owns the cells themselves; everybody else only calls the recipes below.
import * as PIXI from 'pixi.js';

import { CELL, BOARD_UNITS } from '../layout';
import { PAL } from '../palette';

type Tex = (key: string) => PIXI.Texture;
type Layer = 'under' | 'over';

type Particle = {
	sprite: PIXI.Sprite;
	live: boolean;
	age: number;
	life: number;
	x: number;
	y: number;
	vx: number;
	vy: number;
	gravity: number;
	drag: number;
	spin: number;
	align: boolean; // rotate to the velocity (sparks have their tail along -x)
	from: number; // size (width, board units) at birth and at death
	to: number;
	stretch: number; // height / width, on top of the picture's own
	alpha: number;
	fadeIn: number; // share of the life spent fading in, and the share after which it fades out
	fadeOut: number;
	easeOut: boolean; // size runs fast then slow (rings, bursts) instead of evenly
	frames: PIXI.Texture[] | null;
	fps: number;
	loop: boolean;
};

export type EmitOptions = {
	layer?: Layer;
	x: number;
	y: number;
	life: number;
	delay?: number;
	vx?: number;
	vy?: number;
	gravity?: number;
	drag?: number;
	rotation?: number;
	spin?: number;
	align?: boolean;
	from: number;
	to?: number;
	stretch?: number;
	alpha?: number;
	fadeIn?: number;
	fadeOut?: number;
	easeOut?: boolean;
	tint?: number;
	add?: boolean;
	fps?: number;
	loop?: boolean;
};

type Ghost = { sprite: PIXI.Sprite; vy: number; spin: number; wait: number };

export type LandEvent = { x: number; y: number; name: string; strength: number };
export type CellEvent = { x: number; y: number; name: string };
export type WinEvent = { x: number; y: number; name: string; tier: number; seconds: number };
type Events = { land: LandEvent; explode: CellEvent; vacate: CellEvent; win: WinEvent; shake: { intensity: number; duration: number } };

const POOL = 420;
const rand = (min: number, max: number) => min + Math.random() * (max - min);
const pick = <T>(list: readonly T[]) => list[Math.floor(Math.random() * list.length)];
const frameKeys = (prefix: string, count: number) => Array.from({ length: count }, (_, index) => `${prefix}${String(index).padStart(2, '0')}.png`);

const createStage = () => {
	const under = new PIXI.Container();
	const over = new PIXI.Container();
	// filled by EmberCells: the cells' own sprites sit below the particles of their layer
	const cellsUnder = new PIXI.Container();
	const cellsOver = new PIXI.Container();
	const fxUnder = new PIXI.Container();
	const fxOver = new PIXI.Container();
	// symbols that fall out of a spin: clipped to the bed like the reels are
	const ghosts = new PIXI.Container();
	const ghostMask = new PIXI.Graphics().rect(0, 0, BOARD_UNITS.width, BOARD_UNITS.height).fill(0xffffff);
	ghosts.addChild(ghostMask);
	ghosts.mask = ghostMask;
	under.addChild(cellsUnder, fxUnder, ghosts);
	over.addChild(cellsOver, fxOver);

	let tex: Tex = () => PIXI.Texture.EMPTY;
	const cache = new Map<string, PIXI.Texture[]>();
	const frames = (prefix: string, count: number) => {
		const key = `${prefix}:${count}`;
		let list = cache.get(key);
		if (!list || list[0] === PIXI.Texture.EMPTY) {
			list = frameKeys(prefix, count).map((name) => tex(name));
			cache.set(key, list);
		}
		return list;
	};

	const particles: Particle[] = [];
	const free: Particle[] = [];
	const ghostList: Ghost[] = [];
	const listeners: { [K in keyof Events]: Set<(event: Events[K]) => void> } = { land: new Set(), explode: new Set(), vacate: new Set(), win: new Set(), shake: new Set() };

	const state = {
		time: 0, // seconds of game time since the stage first ran
		focus: 0, // 0..1: how dark the symbols outside a win are; eased towards focusTarget
		focusTarget: 0,
		bedFeature: 0, // 0 base game .. 1 free spins (written by scene/BoardBed)
		bedFlare: 0, // a kick of extra heat in the bed after a big moment; decays by itself
		tremble: [0, 0, 0, 0, 0, 0], // per reel: how hard its slabs shake (anticipation)
		special: { S: 0, W: 0, P: 0 } as Record<string, number>, // special symbols landed in this spin
		lastScatter: { reel: -1, y: 0, at: -10 },
		winners: new Set<string>(), // cells that are part of the win being read out
	};
	const cellKey = (x: number, y: number) => `${Math.floor(x / CELL)}_${Math.floor(y / CELL)}`;

	const emit = (key: string | PIXI.Texture[], options: EmitOptions) => {
		const particle = free.pop() ?? (particles.length < POOL ? { sprite: new PIXI.Sprite(), live: false } as Particle : null);
		if (!particle) return;
		if (!particles.includes(particle)) {
			particle.sprite.anchor.set(0.5);
			particles.push(particle);
		}
		const sprite = particle.sprite;
		const list = Array.isArray(key) ? key : null;
		sprite.texture = list ? list[0] : tex(key as string);
		sprite.blendMode = options.add === false ? 'normal' : 'add';
		sprite.tint = options.tint ?? 0xffffff;
		sprite.rotation = options.rotation ?? 0;
		sprite.alpha = 0;
		sprite.visible = false;
		Object.assign(particle, {
			live: true,
			age: -(options.delay ?? 0),
			life: options.life,
			x: options.x,
			y: options.y,
			vx: options.vx ?? 0,
			vy: options.vy ?? 0,
			gravity: options.gravity ?? 0,
			drag: options.drag ?? 0,
			spin: options.spin ?? 0,
			align: options.align ?? false,
			from: options.from,
			to: options.to ?? options.from,
			stretch: options.stretch ?? 1,
			alpha: options.alpha ?? 1,
			fadeIn: options.fadeIn ?? 0,
			fadeOut: options.fadeOut ?? 0.5,
			easeOut: options.easeOut ?? false,
			frames: list,
			fps: options.fps ?? 30,
			loop: options.loop ?? false,
		});
		(options.layer === 'under' ? fxUnder : fxOver).addChild(sprite);
	};

	const update = (dt: number) => {
		state.time += dt;
		state.focus += (state.focusTarget - state.focus) * Math.min(1, dt * 11);
		if (Math.abs(state.focusTarget - state.focus) < 0.004) state.focus = state.focusTarget;
		state.bedFlare *= Math.exp(-dt * 2.6);
		for (const particle of particles) {
			if (!particle.live) continue;
			particle.age += dt;
			if (particle.age < 0) continue;
			const sprite = particle.sprite;
			const t = particle.age / particle.life;
			if (t >= 1) {
				particle.live = false;
				sprite.visible = false;
				sprite.parent?.removeChild(sprite);
				free.push(particle);
				continue;
			}
			if (particle.drag) {
				const keep = Math.exp(-particle.drag * dt);
				particle.vx *= keep;
				particle.vy *= keep;
			}
			particle.vy += particle.gravity * dt;
			particle.x += particle.vx * dt;
			particle.y += particle.vy * dt;
			if (particle.frames) {
				const index = Math.floor(particle.age * particle.fps);
				sprite.texture = particle.frames[particle.loop ? index % particle.frames.length : Math.min(particle.frames.length - 1, index)];
			}
			const grow = particle.easeOut ? 1 - (1 - t) * (1 - t) * (1 - t) : t;
			const size = particle.from + (particle.to - particle.from) * grow;
			const width = sprite.texture.orig.width || 1;
			sprite.scale.set(size / width, (size / width) * particle.stretch);
			sprite.position.set(particle.x, particle.y);
			if (particle.align) sprite.rotation = Math.atan2(particle.vy, particle.vx);
			else sprite.rotation += particle.spin * dt;
			const fade = t < particle.fadeIn ? t / particle.fadeIn : t > particle.fadeOut ? 1 - (t - particle.fadeOut) / (1 - particle.fadeOut) : 1;
			sprite.alpha = particle.alpha * fade;
			sprite.visible = true;
		}
		for (let index = ghostList.length - 1; index >= 0; index -= 1) {
			const ghost = ghostList[index];
			if (ghost.wait > 0) {
				ghost.wait -= dt;
				continue;
			}
			ghost.vy += 8200 * dt;
			ghost.sprite.y += ghost.vy * dt;
			ghost.sprite.rotation += ghost.spin * dt;
			const fall = Math.min(0.16, Math.max(0, ghost.vy) / 22000);
			ghost.sprite.scale.y = ghost.sprite.scale.x * ((1 + fall) / (1 - fall * 0.5));
			if (ghost.sprite.y > BOARD_UNITS.height + CELL) {
				ghost.sprite.destroy();
				ghostList.splice(index, 1);
			}
		}
	};

	// ---- recipes ------------------------------------------------------------------------------
	const sparks = (x: number, y: number, count: number, options: { speed?: [number, number]; tint?: number; up?: number; size?: [number, number]; life?: [number, number]; spread?: number; angle?: number; layer?: Layer; delay?: number } = {}) => {
		const [slow, fast] = options.speed ?? [140, 380];
		const [small, large] = options.size ?? [12, 22];
		const [short, long] = options.life ?? [0.32, 0.6];
		for (let index = 0; index < count; index += 1) {
			const angle = (options.angle ?? -Math.PI / 2) + rand(-1, 1) * (options.spread ?? Math.PI);
			const velocity = rand(slow, fast);
			emit('fx_spark.png', {
				layer: options.layer,
				x: x + Math.cos(angle) * 8,
				y: y + Math.sin(angle) * 8,
				vx: Math.cos(angle) * velocity,
				vy: Math.sin(angle) * velocity - (options.up ?? 60),
				gravity: 520,
				drag: 1.6,
				align: true,
				from: rand(small, large),
				to: small * 0.4,
				life: rand(short, long),
				delay: options.delay,
				tint: options.tint,
				fadeOut: 0.55,
			});
		}
	};
	const motes = (x: number, y: number, count: number, tint: number = PAL.ember3, spreadX = 34) => {
		for (let index = 0; index < count; index += 1) {
			emit('fx_ember_dot.png', { x: x + rand(-spreadX, spreadX), y: y + rand(-20, 30), vx: rand(-14, 14), vy: rand(-90, -40), gravity: -30, from: rand(5, 9), to: 2, life: rand(0.7, 1.3), delay: rand(0, 0.25), tint, fadeIn: 0.15, fadeOut: 0.5 });
		}
	};
	const ring = (x: number, y: number, to: number, options: { tint?: number; life?: number; delay?: number; alpha?: number; layer?: Layer; from?: number } = {}) =>
		emit('fx_ring.png', { layer: options.layer, x, y, from: options.from ?? to * 0.18, to, life: options.life ?? 0.42, delay: options.delay, alpha: options.alpha ?? 0.9, tint: options.tint ?? PAL.ember3, easeOut: true, fadeOut: 0.25 });
	const flash = (x: number, y: number, size: number, tint: number, options: { life?: number; alpha?: number; layer?: Layer; delay?: number; from?: number } = {}) =>
		emit('fx_glow.png', { layer: options.layer, x, y, from: options.from ?? size * 0.55, to: size, life: options.life ?? 0.36, delay: options.delay, alpha: options.alpha ?? 0.9, tint, easeOut: true, fadeIn: 0.12, fadeOut: 0.2 });
	const smoke = (x: number, y: number, options: { size?: number; alpha?: number; vx?: number; vy?: number; life?: number; delay?: number; tint?: number } = {}) =>
		emit(pick(['fx_smoke_1.png', 'fx_smoke_2.png']), {
			x,
			y,
			vx: options.vx ?? rand(-10, 10),
			vy: options.vy ?? -55,
			drag: 1.2,
			from: (options.size ?? 60) * 0.55,
			to: options.size ?? 60,
			rotation: rand(0, 6.28),
			spin: rand(-0.6, 0.6),
			life: options.life ?? 0.8,
			delay: options.delay,
			alpha: options.alpha ?? 0.4,
			tint: options.tint ?? 0x9aa0ac,
			add: false,
			easeOut: true,
			fadeIn: 0.12,
			fadeOut: 0.3,
		});
	const debris = (x: number, y: number, count: number, power = 1, hot = true) => {
		for (let index = 0; index < count; index += 1) {
			const angle = -Math.PI / 2 + rand(-1.25, 1.25);
			const velocity = rand(130, 300) * power;
			emit(hot ? pick(['fx_debris_0.png', 'fx_debris_1.png', 'fx_debris_2.png', 'fx_debris_3.png']) : 'fx_debris_3.png', {
				x: x + rand(-18, 18),
				y: y + rand(-10, 14),
				vx: Math.cos(angle) * velocity,
				vy: Math.sin(angle) * velocity,
				gravity: 900,
				rotation: rand(0, 6.28),
				spin: rand(-9, 9),
				from: rand(11, 19),
				to: 8,
				life: rand(0.5, 0.8),
				add: false,
				fadeOut: 0.7,
			});
		}
	};

	// a symbol has hit its slab. strength 0.4 (a one-row tumble) .. 1.2 (a full drop)
	const land = (event: LandEvent) => {
		const { x, y, name, strength } = event;
		const base = y + 36;
		state.winners.delete(cellKey(x, y));
		// ash thrown out sideways along the slab, a few flecks
		[-1, 1].forEach((side) => smoke(x + side * 22, base, { size: 46 + 26 * strength, alpha: 0.26 * strength, vx: side * rand(70, 120) * strength, vy: -18, life: 0.5, tint: 0x8d93a0 }));
		for (let index = 0; index < Math.round(2 + 3 * strength); index += 1) {
			emit(pick(['fx_ash.png', 'fx_ash_1.png', 'fx_ash_2.png', 'fx_ash_3.png']), { x: x + rand(-30, 30), y: base, vx: rand(-110, 110), vy: rand(-150, -50) * strength, gravity: 520, spin: rand(-6, 6), from: rand(4, 8), life: rand(0.35, 0.6), add: false, alpha: 0.8, tint: 0xb8bcc6, fadeOut: 0.5 });
		}
		// the slab takes the weight: the coals under it flare through its seams
		emit('scene_cell_win.png', { layer: 'under', x, y, from: 128, to: 124, life: 0.4, alpha: Math.min(0.5, 0.3 * strength), tint: PAL.ember1, fadeIn: 0.1, fadeOut: 0.2 });
		if (strength > 0.7) emit('fx_ember_dot.png', { x: x + rand(-26, 26), y: base, vx: rand(-60, 60), vy: rand(-170, -90), gravity: 420, from: 6, to: 2, life: 0.5, tint: PAL.ember2 });
		if (name === 'S' || name === 'W' || name === 'P') specialLand(x, y, name);
		listeners.land.forEach((listener) => listener(event));
	};
	// the heavier accent of the three special symbols; the Brazier escalates with each one in view
	const specialLand = (x: number, y: number, name: string) => {
		const count = Math.max(1, Math.min(4, state.special[name] ?? 1));
		if (name === 'S') {
			state.lastScatter = { reel: Math.floor(x / CELL), y, at: state.time };
			flash(x, y, 190 + 70 * count, PAL.ember2, { alpha: 0.75 + 0.1 * count });
			flash(x, y, 90 + 20 * count, PAL.white, { alpha: 0.9, life: 0.22 });
			ring(x, y + 6, 170 + 70 * count, { tint: PAL.ember3 });
			sparks(x, y - 6, 6 + 7 * count, { speed: [160, 300 + 90 * count], tint: PAL.ember3, up: 120 });
			emit(frames('fx_flame_', 24), { x, y: y - 4, from: 62 + 16 * count, to: 78 + 26 * count, life: 0.55 + 0.1 * count, fps: 24, loop: true, alpha: 0.95, easeOut: true, fadeIn: 0.08, fadeOut: 0.45, vy: -20 });
			motes(x, y - 20, 3 + 3 * count);
			if (count >= 2) {
				ring(x, y + 6, 250 + 80 * count, { tint: PAL.ember2, delay: 0.09, alpha: 0.6, life: 0.5 });
				shake(1.5 + 1.5 * count, 0.3);
			}
			if (count >= 3) {
				emit('fx_bigwin_rays.png', { x, y, from: 240, to: 420, spin: 1.4, life: 0.8, alpha: 0.85, tint: PAL.ember3, easeOut: true, fadeIn: 0.1, fadeOut: 0.35 });
				emit('fx_bigwin_rays.png', { x, y, from: 220, to: 360, spin: -1.1, rotation: 1, life: 0.8, alpha: 0.6, tint: PAL.white, easeOut: true, fadeIn: 0.1, fadeOut: 0.35 });
				flash(x, y, 520, PAL.ember1, { alpha: 0.5, life: 0.6 });
				debris(x, y + 30, 5, 1.2);
				state.bedFlare = Math.max(state.bedFlare, 0.8);
			}
		} else if (name === 'W') {
			flash(x, y, 230, PAL.gold, { alpha: 0.8 });
			ring(x, y, 210, { tint: PAL.gold });
			sparks(x, y, 12, { tint: PAL.ember3, speed: [160, 360] });
			motes(x, y, 5, PAL.gold);
			shake(1.6, 0.22);
		} else {
			flash(x, y, 330, PAL.white, { alpha: 0.95, life: 0.45 });
			flash(x, y, 520, PAL.ember2, { alpha: 0.5, life: 0.65 });
			ring(x, y, 300, { tint: PAL.white });
			ring(x, y, 420, { tint: PAL.ember2, delay: 0.1, alpha: 0.6, life: 0.55 });
			sparks(x, y, 22, { tint: PAL.white, speed: [200, 520], up: 100 });
			motes(x, y, 8, PAL.white, 50);
			shake(4, 0.35);
			state.bedFlare = Math.max(state.bedFlare, 0.7);
		}
	};
	// a symbol starts its win: tier 0 low, 1 premium, 2 special
	const win = (event: WinEvent) => {
		const { x, y, tier } = event;
		state.winners.add(cellKey(x, y));
		// the cell itself lights: hot rim and inner glow for as long as the win is read out
		emit('scene_cell_win.png', { layer: 'under', x, y, from: 118, to: 128, life: event.seconds + 0.5, alpha: 0.75 + 0.12 * tier, easeOut: true, fadeIn: 0.1, fadeOut: 0.72 });
		flash(x, y, 150, PAL.ember1, { layer: 'under', alpha: 0.4, life: 0.5, delay: 0.1 });
		sparks(x, y, [5, 9, 14][tier], { speed: [120, 260 + 70 * tier], tint: tier === 0 ? PAL.ember2 : PAL.ember3, up: 90, delay: 0.12 });
		motes(x, y + 10, 2 + 2 * tier);
		if (tier >= 1) {
			ring(x, y, 150 + 40 * tier, { tint: PAL.ember3, delay: 0.12, alpha: 0.7 });
			emit('fx_bigwin_rays.png', { layer: 'under', x, y, from: 120, to: 190 + 40 * tier, spin: 0.9, life: event.seconds * 0.9, delay: 0.1, alpha: 0.55 + 0.15 * tier, tint: PAL.ember3, easeOut: true, fadeIn: 0.15, fadeOut: 0.6 });
		}
		if (tier >= 2) {
			flash(x, y, 280, PAL.ember2, { alpha: 0.6, delay: 0.1, life: 0.5 });
			sparks(x, y, 8, { speed: [200, 420], tint: PAL.white, up: 140, delay: 0.5 });
		}
		listeners.win.forEach((listener) => listener(event));
	};
	// a symbol burns away: tint = the colour of its gem or metal
	const explode = (event: CellEvent & { tint: number; tier: number }) => {
		const { x, y, tint, tier } = event;
		state.winners.delete(cellKey(x, y));
		emit(frames('fx_burst_', 12), { x, y, from: 136 + 14 * tier, life: 0.4, fps: 30, alpha: 1, fadeOut: 0.8, rotation: rand(0, 6.28) });
		flash(x, y, 170, PAL.ember3, { alpha: 0.7, life: 0.24 });
		debris(x, y, 4 + tier, 1);
		sparks(x, y, 5 + 2 * tier, { tint, speed: [150, 330], up: 80 });
		sparks(x, y, 3, { tint: PAL.ember3, speed: [100, 240] });
		smoke(x, y - 6, { size: 96, alpha: 0.34, vy: -70, life: 0.95, delay: 0.14, tint: 0x5c606a });
		// the slab is left glowing where it stood
		emit('fx_glow.png', { layer: 'under', x, y, from: 150, to: 110, life: 1.1, alpha: 0.5, tint: PAL.ember1, fadeIn: 0.08, fadeOut: 0.25 });
		listeners.explode.forEach((listener) => listener(event));
	};
	// a symbol leaves its cell at the start of a spin: it drops out of the bed under its own weight
	const drop = (options: { texture: PIXI.Texture; x: number; y: number; size: number; tint: number }) => {
		const sprite = new PIXI.Sprite(options.texture);
		sprite.anchor.set(0.5);
		sprite.position.set(options.x, options.y);
		sprite.scale.set(options.size / (options.texture.orig.width || 1));
		sprite.tint = options.tint;
		ghosts.addChild(sprite);
		ghostList.push({ sprite, vy: 160, spin: rand(-0.5, 0.5), wait: 0 });
		listeners.vacate.forEach((listener) => listener({ x: options.x, y: options.y, name: '' }));
	};
	const shake = (intensity: number, duration: number) => listeners.shake.forEach((listener) => listener({ intensity, duration }));
	const clear = () => {
		ghostList.forEach((ghost) => ghost.sprite.destroy());
		ghostList.length = 0;
	};

	return {
		under,
		over,
		cellsUnder,
		cellsOver,
		state,
		setTextures: (getter: Tex) => (tex = getter),
		tex: (key: string) => tex(key),
		frames,
		on: <K extends keyof Events>(type: K, listener: (event: Events[K]) => void) => {
			listeners[type].add(listener);
			return () => listeners[type].delete(listener);
		},
		isWinner: (x: number, y: number) => state.winners.has(cellKey(x, y)),
		update,
		emit,
		sparks,
		motes,
		ring,
		flash,
		smoke,
		debris,
		land,
		win,
		explode,
		drop,
		shake,
		clear,
	};
};

export const stage = createStage();
export type Stage = typeof stage;
export { rand, pick };
