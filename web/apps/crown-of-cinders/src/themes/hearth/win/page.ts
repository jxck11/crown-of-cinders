// A PLAQUE PAGE: the forged plaque of the intro and the total pages, dropped onto the screen in
// front of the lit hearth. The owner fills `body` (plaque units: the plaque is 1024 x 640, origin at
// its centre), calls layout() from an $effect and update(dt) from its ticker.
import * as PIXI from 'pixi.js';

import type { Anim } from '../anim';
import { EASE } from '../anim';
import { PAL } from '../palette';
import { Backdrop, Flames, Particles, rand, spr, windowInMain } from './kit';

type Sizes = { width: number; height: number };
export const createPage = (anim: Anim) => {
	const root = new PIXI.Container();
	const backdrop = new Backdrop();
	const holder = new PIXI.Container(); // page centre, page scale, shakes
	const flames = new Flames(); // behind the plaque: the fire it stands in
	const plate = new PIXI.Container(); // the plaque and everything on it; drops in, leaves
	const shadow = spr('fx_glow.png', { tint: 0x000000, alpha: 0.6, width: 1500, height: 900 });
	const rim = spr('fx_glow.png', { add: true, tint: PAL.ember1, alpha: 0, width: 1500, height: 1000 });
	const panel = spr('ui_panel_wide.png');
	const body = new PIXI.Container();
	const sparks = new Particles(200);
	const fires = [
		flames.add(-430, 330, 0, { tint: 0xffb070 }),
		flames.add(430, 330, 0, { tint: 0xffb070, flip: true }),
		flames.add(-250, 350, 0, { tint: 0xff8a48, alpha: 0.8 }),
		flames.add(250, 350, 0, { tint: 0xff8a48, alpha: 0.8, flip: true }),
		flames.add(0, 360, 0, { tint: 0xff7a3a, alpha: 0.7 }),
	];
	const FIRE_SIZE = [3.6, 3.6, 2.9, 2.9, 2.4];
	plate.addChild(panel, body);
	holder.addChild(shadow, rim, flames.root, plate, sparks.root);
	root.addChild(backdrop.back, holder, backdrop.flash);
	root.visible = false;

	const centre = { x: 0, y: 0, unit: 1 };
	const jolt = { x: 0, y: 0 };
	const state = { fire: 0 };
	let open = false;

	const layout = (main: Sizes & { scale: number }, canvas: Sizes, portrait: boolean) => {
		const box = windowInMain(canvas, main);
		centre.unit = Math.min((main.width * 0.95) / 1024, (box.height * 0.74) / 640, 1.15);
		centre.x = main.width / 2;
		centre.y = box.top + box.height * (portrait ? 0.44 : 0.45);
		holder.scale.set(centre.unit);
		backdrop.layout(box, centre.x, centre.y, centre.unit * (portrait ? 1.5 : 1));
	};
	const update = (dt: number) => {
		if (!root.visible) return;
		backdrop.update(dt);
		holder.position.set(centre.x + jolt.x * centre.unit, centre.y + jolt.y * centre.unit);
		flames.root.visible = state.fire > 0.01;
		if (flames.root.visible) {
			flames.update(dt);
			const time = performance.now() / 1000;
			fires.forEach((sprite, index) => {
				const size = FIRE_SIZE[index] * state.fire * (1 + 0.08 * Math.sin(time * 3.1 + index * 1.7));
				sprite.scale.set(size * Math.sign(sprite.scale.x || 1), size);
			});
		}
		if (sparks.count) sparks.update(dt);
	};
	const flash = (strength: number, duration = 0.45) => anim.timeline().fromTo(backdrop.flash, { alpha: strength }, { alpha: 0, duration, ease: EASE.outSoft });

	// The plaque falls out of the dark above, hits, and the fire comes up round it. Returns the
	// timeline and the time of the impact, so the owner can stage its content after it.
	const enter = (options: { delay?: number; heat?: number; tint?: number } = {}) => {
		const heat = options.heat ?? 0.6;
		const delay = options.delay ?? 0;
		root.visible = true;
		open = true;
		sparks.clear();
		backdrop.tint = options.tint ?? PAL.ember2;
		Object.assign(backdrop.heat, { dim: 0, glow: 0, rays: 0, raysScale: 0.7, fire: 0, rate: 0, spin: 0.07 });
		state.fire = 0;
		plate.alpha = 1;
		plate.scale.set(1);
		plate.rotation = -0.035;
		plate.position.set(0, -1100);
		shadow.alpha = 0;
		rim.alpha = 0;
		const hit = delay + 0.42;
		const tl = anim.timeline({ skippable: false });
		tl.to(backdrop.heat, { dim: 0.62, duration: 0.4, ease: EASE.outSoft }, delay)
			.to(shadow, { alpha: 0.6, duration: 0.4, ease: EASE.in }, delay)
			.to(plate, { y: 0, duration: 0.42, ease: 'power2.in' }, delay)
			.to(plate, { rotation: 0, duration: 0.42, ease: 'power1.in' }, delay)
			.call(
				() => {
					flash(0.16 + 0.1 * heat, 0.35);
					anim.shake(jolt, { intensity: 16, duration: 0.5, axis: 'y' });
					sparks.burst(0, 300, 46, { speed: 900, tint: PAL.ember3, size: 30, life: 1.1, spreadX: 480, spreadY: 10, up: 380 });
					for (let index = 0; index < 10; index += 1) {
						sparks.spawn({ key: `fx_smoke_${1 + (index % 2)}.png`, normal: true, x: rand(-520, 520), y: 310, vx: rand(-260, 260), vy: rand(-90, -20), drag: 1.4, life: rand(0.8, 1.3), size: rand(180, 300), grow: 2, alpha: 0.35, tint: 0x8a8078, spin: rand(-0.6, 0.6), fadeIn: 0.08 });
					}
				},
				[],
				hit,
			)
			// squash on the hit, then it rings down
			.to(plate.scale, { x: 1.05, y: 0.93, duration: 0.07, ease: EASE.out }, hit)
			.to(plate.scale, { x: 1, y: 1, duration: 0.6, ease: EASE.settle }, hit + 0.07)
			.to(state, { fire: 1, duration: 0.7, ease: EASE.pop }, hit + 0.02)
			.to(rim, { alpha: 0.55, duration: 0.5, ease: EASE.out }, hit)
			.to(backdrop.heat, { glow: 0.35 + 0.3 * heat, rays: 0.25 + 0.5 * heat, raysScale: 0.9 + 0.4 * heat, fire: 0.35 + 0.6 * heat, rate: 8 + 30 * heat, spin: 0.08 + 0.12 * heat, duration: 0.8, ease: EASE.out }, hit);
		return { timeline: tl, hit };
	};
	// more fire while the page is up (the total grows into a tier)
	const heatTo = (heat: number, tint?: number) => {
		if (tint !== undefined) backdrop.tint = tint;
		anim.timeline().to(backdrop.heat, { glow: 0.35 + 0.3 * heat, rays: 0.25 + 0.5 * heat, raysScale: 0.9 + 0.4 * heat, fire: 0.35 + 0.6 * heat, rate: 8 + 30 * heat, spin: 0.08 + 0.12 * heat, duration: 0.6, ease: EASE.out });
	};
	// leaves: a short lift, then it drops away through the floor while the fire sinks
	const exit = () => {
		if (!open) return Promise.resolve();
		open = false;
		const tl = anim.timeline({ skippable: false });
		tl.to(plate, { y: -26, duration: 0.14, ease: EASE.outSoft }, 0)
			.to(plate, { y: 900, duration: 0.3, ease: 'power2.in' }, 0.14)
			.to(plate, { rotation: 0.03, duration: 0.3, ease: 'power1.in' }, 0.14)
			.to(state, { fire: 0, duration: 0.3, ease: EASE.in }, 0.08)
			.to([shadow, rim], { alpha: 0, duration: 0.3, ease: EASE.in }, 0.1)
			.to(backdrop.heat, { dim: 0, glow: 0, rays: 0, fire: 0, rate: 0, duration: 0.4, ease: EASE.inOut }, 0.1);
		return anim.play(tl);
	};
	const hide = () => {
		root.visible = false;
		open = false;
		sparks.clear();
		backdrop.embers.clear();
	};
	return { root, body, sparks, backdrop, jolt, layout, update, enter, exit, hide, heatTo, flash };
};
