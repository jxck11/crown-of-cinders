// SHARED TOOLS of the win folder: atlas sprites made by hand, the forged glyph lines (amounts drawn
// with the delivered numeral art, with a live-text fallback for signs the art does not cover),
// a pooled particle field and the flame loop. Everything here is plain Pixi so that a count-up or a
// shower of sparks costs no Svelte work per frame. Motion still goes through createAnim (turbo).
import * as PIXI from 'pixi.js';

import { stateBetDerived } from 'state-shared';

import { stateApp } from '../../../game/stateApp';
import { getWinTiers } from '../../../game/utils';
import { FONT_DISPLAY, FONT_TEXT } from '../index';
import { PAL } from '../palette';

export const tex = (key: string) => ((stateApp.loadedAssets as Record<string, unknown>)?.[key] ?? PIXI.Texture.EMPTY) as PIXI.Texture;

type SpriteOptions = { anchor?: number | [number, number]; add?: boolean; tint?: number; alpha?: number; x?: number; y?: number; scale?: number; width?: number; height?: number; rotation?: number };
export const spr = (key: string | PIXI.Texture, options: SpriteOptions = {}) => {
	const sprite = new PIXI.Sprite(typeof key === 'string' ? tex(key) : key);
	const anchor = options.anchor ?? 0.5;
	if (Array.isArray(anchor)) sprite.anchor.set(anchor[0], anchor[1]);
	else sprite.anchor.set(anchor);
	if (options.add) sprite.blendMode = 'add';
	if (options.tint !== undefined) sprite.tint = options.tint;
	if (options.alpha !== undefined) sprite.alpha = options.alpha;
	if (options.width !== undefined) sprite.width = options.width;
	if (options.height !== undefined) sprite.height = options.height;
	if (options.scale !== undefined) sprite.scale.set(options.scale);
	if (options.rotation !== undefined) sprite.rotation = options.rotation;
	sprite.position.set(options.x ?? 0, options.y ?? 0);
	return sprite;
};
// a full-window wash (night dim, light flash): a white texel stretched and tinted
export const wash = (tint: number, add = false) => {
	const sprite = new PIXI.Sprite(PIXI.Texture.WHITE);
	sprite.tint = tint;
	sprite.alpha = 0;
	if (add) sprite.blendMode = 'add';
	return sprite;
};
export const group = (...children: PIXI.ContainerChild[]) => {
	const container = new PIXI.Container();
	if (children.length) container.addChild(...children);
	return container;
};

export const rand = (from: number, to: number) => from + Math.random() * (to - from);
export const pick = <T>(list: readonly T[]) => list[Math.floor(Math.random() * list.length)];
export const clamp = (value: number, min: number, max: number) => Math.max(min, Math.min(max, value));
export const mixTint = (a: number, b: number, t: number) => {
	const k = clamp(t, 0, 1);
	const channel = (shift: number) => Math.round(((a >> shift) & 255) + (((b >> shift) & 255) - ((a >> shift) & 255)) * k);
	return (channel(16) << 16) | (channel(8) << 8) | channel(0);
};

// autoplay / held Space: pages leave by themselves, quickly
export const isAuto = () => stateBetDerived.isContinuousBet() || stateBetDerived.hasAutoBetCounter();

// WIN TIERS, ascending (smoulder first), for the count-ups. Book amounts are hundredths of the bet.
export const TIER_LEVEL: Record<string, number> = { smoulder: 0, blaze: 1, inferno: 2, rebirth: 3, max: 4 };
export const tiersAscending = () => [...getWinTiers()].sort((a, b) => a.min - b.min);
export const tierLevelOf = (bookAmount: number) => {
	const reached = tiersAscending().filter((tier) => bookAmount / 100 >= tier.min);
	return reached.length ? TIER_LEVEL[reached[reached.length - 1].alias] : -1;
};
// heat of each level: tint of glows and sparks, cold steel to white-hot
export const TIER_HEAT = [0xffa24a, 0xffb43c, 0xff8a2a, 0xffd890, 0xfff2cc] as const;

// ---------------------------------------------------------------------------------------------
// GLYPH LINES
// ---------------------------------------------------------------------------------------------
type GlyphSet = {
	height: number; // cell height of the art, px
	frame: (char: string) => string | null;
	advance: (char: string, texture: PIXI.Texture) => number;
	space: number;
	dot?: number; // if set and the set has no '.', an ember dot of this size is drawn
	text: { size: number; fill: number; stroke: number; strokeWidth: number; y: number; family: string; pad: number };
};

const NUM_NAMES: Record<string, string> = {
	',': 'comma',
	'.': 'dot',
	x: 'x',
	'+': 'plus',
	K: 'K',
	M: 'M',
	B: 'B',
	$: 'dollar',
	'€': 'euro',
	'£': 'pound',
	'¥': 'yen',
	'₹': 'rupee',
	'₩': 'won',
	'₽': 'ruble',
	'₺': 'lira',
	'₱': 'peso',
};
// the molten-gold big numerals (type.json): digits sit in 96 px cells with ~70 px of ink
export const GLYPHS_NUM: GlyphSet = {
	height: 128,
	frame: (char) => (char >= '0' && char <= '9' ? `type_num_${char}.png` : NUM_NAMES[char] ? `type_num_${NUM_NAMES[char]}.png` : null),
	advance: (char, texture) => (char >= '0' && char <= '9' ? 70 : char === ',' || char === '.' ? 32 : char === 'x' || char === '+' ? 78 : texture.orig.width - 8),
	space: 34,
	text: { size: 104, fill: 0xf8c454, stroke: 0x3a1806, strokeWidth: 7, y: -6, family: FONT_DISPLAY, pad: 6 },
};
const hex = (char: string) => char.codePointAt(0)!.toString(16).padStart(4, '0');
// the bone readout set (hud.json), BMFont metrics: advance = frame width - 12
export const GLYPHS_MED: GlyphSet = {
	height: 108,
	frame: (char) => (char === ' ' ? null : `type_med_${hex(char)}.png`),
	advance: (_char, texture) => texture.orig.width - 12,
	space: 23,
	text: { size: 84, fill: 0xe9dcc0, stroke: 0x1a1410, strokeWidth: 5, y: -4, family: FONT_DISPLAY, pad: 4 },
};
// the white-hot multiplier digits (hud.json): 0-9 and x
export const GLYPHS_MULT: GlyphSet = {
	height: 196,
	frame: (char) => ((char >= '0' && char <= '9') || char === 'x' ? `type_mult_${hex(char)}.png` : null),
	advance: (_char, texture) => texture.orig.width - 34,
	space: 40,
	dot: 34,
	text: { size: 150, fill: 0xfff0c0, stroke: 0x7a2408, strokeWidth: 8, y: -8, family: FONT_DISPLAY, pad: 6 },
};

// One line of glyph sprites, centred on its origin. set(text) reuses sprites; characters the art
// does not cover (currency codes such as "GC", "kr", "CA$") become live text in the display face,
// coloured to sit beside the art. `width` is the laid-out width at scale 1.
export class GlyphLine {
	root = new PIXI.Container();
	width = 0;
	height: number;
	private sprites: PIXI.Sprite[] = [];
	private texts: PIXI.Text[] = [];
	private offsets: number[] = []; // per sprite y kick, decays in update()
	private chars: string[] = [];
	private last = '';
	private rolling = false;
	constructor(
		private set_: GlyphSet,
		private options: { tint?: number; tracking?: number } = {},
	) {
		this.height = set_.height;
	}
	set tint(value: number) {
		this.options.tint = value;
		this.sprites.forEach((sprite) => (sprite.tint = value));
	}
	private textFor(index: number) {
		if (!this.texts[index]) {
			const style = this.set_.text;
			const text = new PIXI.Text({
				text: '',
				style: { fontFamily: style.family, fontWeight: '800', fontSize: style.size, fill: style.fill, stroke: { color: style.stroke, width: style.strokeWidth, join: 'round' }, letterSpacing: 2 },
			});
			text.anchor.set(0.5);
			this.texts[index] = text;
			this.root.addChild(text);
		}
		return this.texts[index];
	}
	// roll: digits that change get a small downward kick (the rolling feel of a count-up)
	set(value: string, roll = false) {
		if (value === this.last) return;
		this.last = value;
		this.rolling = roll;
		const set = this.set_;
		const tracking = this.options.tracking ?? 0;
		type Item = { kind: 'glyph'; char: string; texture: PIXI.Texture; advance: number } | { kind: 'text'; value: string; advance: number } | { kind: 'space'; advance: number };
		const items: Item[] = [];
		let run = '';
		const flush = () => {
			if (run) items.push({ kind: 'text', value: run, advance: 0 });
			run = '';
		};
		for (const char of value) {
			if (char === ' ' || char === ' ') {
				flush();
				items.push({ kind: 'space', advance: set.space });
				continue;
			}
			const name = set.frame(char);
			const texture = name ? tex(name) : PIXI.Texture.EMPTY;
			if (texture !== PIXI.Texture.EMPTY) {
				flush();
				items.push({ kind: 'glyph', char, texture, advance: set.advance(char, texture) + tracking });
			} else if (char === '.' && set.dot) {
				flush();
				items.push({ kind: 'glyph', char, texture: tex('fx_ember_dot.png'), advance: set.dot });
			} else run += char;
		}
		flush();
		let glyphs = 0;
		let texts = 0;
		let cursor = 0;
		const placed: (() => void)[] = [];
		items.forEach((item) => {
			if (item.kind === 'space') {
				cursor += item.advance;
			} else if (item.kind === 'glyph') {
				const index = glyphs++;
				let sprite = this.sprites[index];
				if (!sprite) {
					sprite = new PIXI.Sprite();
					sprite.anchor.set(0.5);
					this.sprites[index] = sprite;
					this.offsets[index] = 0;
					this.root.addChild(sprite);
				}
				if (roll && this.chars[index] !== undefined && this.chars[index] !== item.char && item.char >= '0' && item.char <= '9') this.offsets[index] = set.height * 0.07;
				this.chars[index] = item.char;
				sprite.texture = item.texture;
				sprite.visible = true;
				const isDot = item.char === '.' && !!set.dot && !set.frame('.');
				sprite.scale.set(isDot ? (set.dot! * 1.5) / 32 : 1);
				sprite.blendMode = isDot ? 'add' : 'normal';
				sprite.tint = isDot ? 0xffe0a0 : (this.options.tint ?? 0xffffff);
				const x = cursor + item.advance / 2;
				const baseY = isDot ? set.height * 0.2 : 0;
				placed.push(() => sprite.position.set(x - cursor / 2 - 0, baseY + this.offsets[index]));
				(sprite as PIXI.Sprite & { baseY?: number }).baseY = baseY;
				cursor += item.advance;
			} else {
				const text = this.textFor(texts++);
				text.text = item.value;
				text.visible = true;
				const width = text.width + set.text.pad * 2;
				const x = cursor + width / 2;
				placed.push(() => text.position.set(x - cursor / 2, set.text.y));
				cursor += width;
			}
		});
		for (let index = glyphs; index < this.sprites.length; index += 1) {
			this.sprites[index].visible = false;
			this.chars[index] = undefined as unknown as string;
		}
		for (let index = texts; index < this.texts.length; index += 1) this.texts[index].visible = false;
		this.width = cursor;
		placed.forEach((place) => place());
	}
	// call every frame while a count runs: the kicked digits spring back
	update(dt: number) {
		if (!this.rolling) return;
		const k = Math.exp(-dt * 26);
		let moving = false;
		for (let index = 0; index < this.sprites.length; index += 1) {
			const sprite = this.sprites[index] as PIXI.Sprite & { baseY?: number };
			if (!sprite.visible) continue;
			if (this.offsets[index] > 0.2) {
				this.offsets[index] *= k;
				moving = true;
			} else this.offsets[index] = 0;
			sprite.y = (sprite.baseY ?? 0) + this.offsets[index];
		}
		if (!moving) this.rolling = false;
	}
	// scale that keeps the line inside maxWidth at the wanted glyph height
	fit(height: number, maxWidth: number) {
		const scale = height / this.height;
		return Math.min(scale, maxWidth / Math.max(1, this.width));
	}
}

// small live words in the text face (descriptions); art carries the titles
export const words = (text: string, size: number, fill: number = PAL.ash, wrap = 0) => {
	const node = new PIXI.Text({
		text,
		style: {
			fontFamily: FONT_TEXT,
			fontWeight: '700',
			fontSize: size,
			fill,
			align: 'center',
			lineHeight: size * 1.36,
			letterSpacing: size * 0.06,
			stroke: { color: PAL.night, width: Math.max(2, size * 0.14), join: 'round' },
			...(wrap ? { wordWrap: true, wordWrapWidth: wrap } : {}),
		},
	});
	node.anchor.set(0.5);
	return node;
};

// ---------------------------------------------------------------------------------------------
// PARTICLES: one pooled field of additive sprites. update(dt) from anim.tick.
// ---------------------------------------------------------------------------------------------
export type Spawn = {
	key?: string;
	x: number;
	y: number;
	vx?: number;
	vy?: number;
	gravity?: number;
	drag?: number; // share of speed lost per second
	life: number;
	size: number; // px at birth
	grow?: number; // size multiplier at death
	tint?: number;
	alpha?: number;
	spin?: number;
	rotation?: number;
	stretch?: number; // x scale multiplier (sparks are long)
	fadeIn?: number; // seconds
	delay?: number;
	normal?: boolean; // normal blend (smoke, debris)
	align?: boolean; // point along its velocity
	sway?: number; // sideways drift amplitude, px/s
};
type Particle = Required<Omit<Spawn, 'key' | 'normal' | 'align'>> & { sprite: PIXI.Sprite; age: number; base: number; align: boolean; seed: number };

export class Particles {
	root = new PIXI.Container();
	private pool: Particle[] = [];
	private live: Particle[] = [];
	constructor(private max = 220) {}
	get count() {
		return this.live.length;
	}
	spawn(options: Spawn) {
		if (this.live.length >= this.max) return;
		const key = options.key ?? 'fx_spark.png';
		const texture = tex(key);
		let particle = this.pool.pop();
		if (!particle) {
			const sprite = new PIXI.Sprite();
			sprite.anchor.set(0.5);
			this.root.addChild(sprite);
			particle = { sprite } as Particle;
		}
		const sprite = particle.sprite;
		sprite.texture = texture;
		sprite.blendMode = options.normal ? 'normal' : 'add';
		sprite.tint = options.tint ?? 0xffffff;
		sprite.visible = false;
		Object.assign(particle, {
			x: options.x,
			y: options.y,
			vx: options.vx ?? 0,
			vy: options.vy ?? 0,
			gravity: options.gravity ?? 0,
			drag: options.drag ?? 0,
			life: options.life,
			size: options.size,
			grow: options.grow ?? 0.3,
			alpha: options.alpha ?? 1,
			spin: options.spin ?? 0,
			rotation: options.rotation ?? 0,
			stretch: options.stretch ?? 1,
			fadeIn: options.fadeIn ?? 0.04,
			delay: options.delay ?? 0,
			sway: options.sway ?? 0,
			age: 0,
			base: options.size / Math.max(1, texture.orig.width),
			align: !!options.align,
			seed: Math.random() * 6.28,
			tint: options.tint ?? 0xffffff,
		});
		this.live.push(particle);
	}
	update(dt: number) {
		for (let index = this.live.length - 1; index >= 0; index -= 1) {
			const p = this.live[index];
			if (p.delay > 0) {
				p.delay -= dt;
				continue;
			}
			p.age += dt;
			if (p.age >= p.life) {
				p.sprite.visible = false;
				this.live.splice(index, 1);
				this.pool.push(p);
				continue;
			}
			const t = p.age / p.life;
			const keep = Math.max(0, 1 - p.drag * dt);
			p.vx *= keep;
			p.vy = p.vy * keep + p.gravity * dt;
			p.x += (p.vx + (p.sway ? Math.sin(p.age * 3 + p.seed) * p.sway : 0)) * dt;
			p.y += p.vy * dt;
			p.rotation += p.spin * dt;
			const sprite = p.sprite;
			const scale = p.base * (1 + (p.grow - 1) * t);
			sprite.visible = true;
			sprite.position.set(p.x, p.y);
			sprite.scale.set(scale * p.stretch, scale);
			sprite.rotation = p.align ? Math.atan2(p.vy, p.vx) : p.rotation;
			sprite.alpha = p.alpha * Math.min(1, p.age / p.fadeIn) * (t > 0.55 ? 1 - (t - 0.55) / 0.45 : 1);
		}
	}
	clear() {
		this.live.forEach((p) => {
			p.sprite.visible = false;
			this.pool.push(p);
		});
		this.live.length = 0;
	}
	// a radial burst of sparks: the hit accent of every stamp
	burst(x: number, y: number, count: number, options: { speed?: number; tint?: number; size?: number; life?: number; gravity?: number; spreadX?: number; spreadY?: number; up?: number } = {}) {
		const speed = options.speed ?? 420;
		for (let index = 0; index < count; index += 1) {
			const angle = Math.random() * Math.PI * 2;
			const v = speed * rand(0.35, 1);
			this.spawn({
				key: Math.random() < 0.7 ? 'fx_spark.png' : 'fx_ember_dot.png',
				x: x + rand(-1, 1) * (options.spreadX ?? 0),
				y: y + rand(-1, 1) * (options.spreadY ?? 0),
				vx: Math.cos(angle) * v,
				vy: Math.sin(angle) * v - (options.up ?? 0),
				gravity: options.gravity ?? 520,
				drag: 1.6,
				life: (options.life ?? 0.8) * rand(0.6, 1.1),
				size: (options.size ?? 26) * rand(0.6, 1.3),
				grow: 0.2,
				tint: options.tint ?? PAL.ember3,
				stretch: 1.5,
				align: true,
			});
		}
	}
	// embers rising from a line (the hearth below a page)
	rise(x0: number, x1: number, y: number, count: number, options: { tint?: number; speed?: number; size?: number; life?: number } = {}) {
		for (let index = 0; index < count; index += 1) {
			this.spawn({
				key: Math.random() < 0.75 ? 'fx_ember_dot.png' : 'fx_spark.png',
				x: rand(x0, x1),
				y: y + rand(-10, 10),
				vx: rand(-30, 30),
				vy: -(options.speed ?? 260) * rand(0.5, 1.3),
				gravity: -40,
				drag: 0.25,
				life: (options.life ?? 2.2) * rand(0.6, 1.2),
				size: (options.size ?? 16) * rand(0.5, 1.5),
				grow: 0.4,
				tint: options.tint ?? pick([PAL.ember1, PAL.ember2, PAL.ember3]),
				sway: 60,
				fadeIn: 0.2,
				alpha: rand(0.6, 1),
			});
		}
	}
}

// ---------------------------------------------------------------------------------------------
// FLAMES: the 24-frame loop of fx.json, stepped by hand so many flames share one clock.
// ---------------------------------------------------------------------------------------------
const FLAME_FRAMES = 24;
let flameCache: PIXI.Texture[] | null = null;
export const flameTextures = () => {
	if (!flameCache || flameCache[0] === PIXI.Texture.EMPTY) flameCache = Array.from({ length: FLAME_FRAMES }, (_, index) => tex(`fx_flame_${String(index).padStart(2, '0')}.png`));
	return flameCache;
};
export class Flames {
	root = new PIXI.Container();
	private items: { sprite: PIXI.Sprite; phase: number; rate: number }[] = [];
	private time = 0;
	add(x: number, y: number, scale: number, options: { tint?: number; alpha?: number; rotation?: number; flip?: boolean; scaleY?: number } = {}) {
		const sprite = new PIXI.Sprite(flameTextures()[0]);
		sprite.anchor.set(0.5, 0.9);
		sprite.blendMode = 'add';
		sprite.position.set(x, y);
		sprite.scale.set(scale * (options.flip ? -1 : 1), scale * (options.scaleY ?? 1));
		sprite.rotation = options.rotation ?? 0;
		if (options.tint !== undefined) sprite.tint = options.tint;
		sprite.alpha = options.alpha ?? 1;
		this.root.addChild(sprite);
		this.items.push({ sprite, phase: Math.random() * FLAME_FRAMES, rate: rand(20, 26) });
		return sprite;
	}
	update(dt: number) {
		if (!this.root.visible || this.root.alpha <= 0.001) return;
		this.time += dt;
		const frames = flameTextures();
		this.items.forEach((item) => {
			item.sprite.texture = frames[Math.floor(item.phase + this.time * item.rate) % FLAME_FRAMES];
		});
	}
}

let burstCache: PIXI.Texture[] | null = null;
export const burstTextures = () => {
	if (!burstCache || burstCache[0] === PIXI.Texture.EMPTY) burstCache = Array.from({ length: 12 }, (_, index) => tex(`fx_burst_${String(index).padStart(2, '0')}.png`));
	return burstCache;
};

// where the window's edges are, in the units of the main area (for art that runs to the screen edge)
export const windowInMain = (canvas: { width: number; height: number }, main: { width: number; height: number; scale: number }) => {
	const left = -(canvas.width / main.scale - main.width) / 2;
	const top = -(canvas.height / main.scale - main.height) / 2;
	return { left, top, right: main.width - left, bottom: main.height - top, width: canvas.width / main.scale, height: canvas.height / main.scale };
};

// ---------------------------------------------------------------------------------------------
// BACKDROP of a page (big win, intro, total): the night closes in and the hearth answers. A dim
// wash, a heat glow, two counter-turning ray wheels, a row of flames along the bottom edge of the
// window and embers rising from it; a light flash on top. The owner tweens `heat` (all 0..1 unless
// noted) and calls layout() on resize and update(dt) every frame.
// ---------------------------------------------------------------------------------------------
export type WindowBox = ReturnType<typeof windowInMain>;
export class Backdrop {
	back = new PIXI.Container(); // goes under the page's content
	flash = wash(0xffb468, true); // goes over it
	heat = { dim: 0, glow: 0, rays: 0, raysScale: 1, fire: 0, rate: 0, spin: 0.1 }; // rate: embers per second
	embers = new Particles(240);
	private dim = wash(PAL.night);
	private glow = spr('fx_glow.png', { add: true, tint: PAL.ember1, alpha: 0 });
	private raysA = spr('fx_bigwin_rays.png', { add: true, alpha: 0 });
	private raysB = spr('fx_bigwin_rays.png', { add: true, alpha: 0 });
	private fire = new PIXI.Container();
	private bed = spr('fx_glow.png', { add: true, tint: 0xff5a14, alpha: 0 }); // the glow of the fire bed along the bottom edge
	private flames = new Flames();
	private row: { sprite: PIXI.Sprite; base: number; seed: number }[] = [];
	private box: WindowBox | null = null;
	private unit = 1;
	private debt = 0;
	private time = 0;
	private rowWidth = 0;
	constructor() {
		this.back.addChild(this.dim, this.glow, this.raysA, this.raysB, this.fire, this.embers.root);
		this.fire.addChild(this.bed, this.flames.root);
	}
	set tint(value: number) {
		this.glow.tint = value;
		this.raysA.tint = mixTint(0xffffff, value, 0.35);
		this.raysB.tint = mixTint(0xffffff, value, 0.6);
	}
	layout(box: WindowBox, cx: number, cy: number, unit: number) {
		this.box = box;
		this.unit = unit;
		[this.dim, this.flash].forEach((sprite) => {
			sprite.position.set(box.left - 4, box.top - 4);
			sprite.width = box.width + 8;
			sprite.height = box.height + 8;
		});
		this.glow.position.set(cx, cy);
		this.glow.width = 1700 * unit;
		this.glow.height = 1000 * unit;
		this.raysA.position.set(cx, cy);
		this.raysB.position.set(cx, cy);
		if (Math.abs(this.rowWidth - box.width) > 1) {
			this.rowWidth = box.width;
			this.flames.root.destroy({ children: true });
			this.flames = new Flames();
			this.fire.addChild(this.flames.root);
			this.row = [];
			// two rows: tall dim flames behind, a dense bright hedge in front; taller towards the sides so
			// the middle stays clear for the amount
			for (const front of [false, true]) {
				const step = (front ? 58 : 104) * unit;
				const count = Math.ceil(box.width / step) + 2;
				for (let index = 0; index < count; index += 1) {
					const side = Math.abs(index / (count - 1) - 0.5) * 2;
					const base = (front ? 0.75 + 0.5 * side * side : 1.25 + 1.5 * side * side) * rand(0.7, 1.2);
					const sprite = this.flames.add(box.left + (index - 0.5) * step + rand(-16, 16) * unit, box.bottom + (front ? 34 : 18) * unit, base, {
						flip: Math.random() < 0.5,
						tint: front ? 0xffc890 : 0xff7a3a,
						alpha: front ? 0.95 : 0.6,
					});
					this.row.push({ sprite, base, seed: Math.random() * 6.28 });
				}
			}
			this.bed.position.set(box.left + box.width / 2, box.bottom);
			this.bed.width = box.width * 1.5;
		}
	}
	update(dt: number) {
		const heat = this.heat;
		const box = this.box;
		this.back.visible = heat.dim > 0.002 || this.embers.count > 0;
		this.flash.visible = this.flash.alpha > 0.002;
		if (!this.back.visible || !box) return;
		this.time += dt;
		this.dim.alpha = heat.dim;
		this.glow.alpha = heat.glow * (0.9 + 0.1 * Math.sin(this.time * 5.3));
		const raysScale = (heat.raysScale * this.unit * 1500) / 512;
		this.raysA.alpha = heat.rays;
		this.raysB.alpha = heat.rays * 0.7;
		this.raysA.visible = this.raysB.visible = heat.rays > 0.002;
		this.raysA.scale.set(raysScale);
		this.raysB.scale.set(-raysScale * 0.82, raysScale * 0.82);
		this.raysA.rotation += heat.spin * dt;
		this.raysB.rotation -= heat.spin * 0.7 * dt;
		this.fire.visible = heat.fire > 0.01;
		if (this.fire.visible) {
			this.bed.alpha = Math.min(0.85, heat.fire * 0.6);
			this.bed.height = (260 + 260 * heat.fire) * this.unit;
			this.flames.update(dt);
			this.row.forEach((item) => {
				const lick = 1 + 0.12 * Math.sin(this.time * 4 + item.seed);
				const scale = item.base * this.unit * heat.fire * lick;
				item.sprite.scale.set(scale * Math.sign(item.sprite.scale.x || 1), scale * 1.15);
			});
		}
		this.debt += heat.rate * dt;
		if (this.debt >= 1) {
			const count = Math.floor(this.debt);
			this.debt -= count;
			this.embers.rise(box.left, box.right, box.bottom + 10, count, { speed: 300 * this.unit + 160 * heat.fire, size: 15 * this.unit + 6, life: 2.6 });
		}
		if (this.embers.count) this.embers.update(dt);
	}
}
