// Shared by the garden components: the palette of the art (see /art/garden/lib.py), small maths
// helpers and the chunky lettering style.
import * as PIXI from 'pixi.js';

export const PAL = {
	deep: 0x1b1224,
	ash0: 0x1d1930,
	ash1: 0x282341,
	ash2: 0x363058,
	ash3: 0x575182,
	stone1: 0x3e556a,
	stone3: 0x93b0bc,
	lava0: 0xc2321c,
	lava1: 0xf2661b,
	lava2: 0xffa62b,
	lava3: 0xffe48a,
	cream: 0xfff3d6,
	gold1: 0xe0962a,
	gold2: 0xf8c445,
	gold3: 0xffeba0,
	teal0: 0x167a86,
	teal1: 0x2fbcb7,
	teal2: 0xa6f0df,
	leaf0: 0xa82b25,
	leaf1: 0xde4a2a,
	leaf2: 0xf5852b,
	leaf3: 0xfbc44a,
	night: 0x22348a,
};

export const clamp = (value: number, low = 0, high = 1) => Math.max(low, Math.min(high, value));
export const lerp = (from: number, to: number, t: number) => from + (to - from) * t;
export const smooth = (t: number) => t * t * (3 - 2 * t);
export const random = (low: number, high: number) => low + Math.random() * (high - low);
export const outBack = (t: number, s = 1.70158) => 1 + (s + 1) * (t - 1) ** 3 + s * (t - 1) ** 2;
export const outCubic = (t: number) => 1 - (1 - t) ** 3;
export const inCubic = (t: number) => t * t * t;
// a value that rises to 1 and falls back to 0 over t = 0..1
export const hump = (t: number) => Math.sin(clamp(t) * Math.PI);
// moves toward a target at a rate that does not depend on the frame rate
export const approach = (value: number, target: number, rate: number, seconds: number) =>
	target + (value - target) * Math.exp(-rate * seconds);
export const mixColor = (from: number, to: number, t: number) => {
	const k = clamp(t);
	const r = lerp((from >> 16) & 255, (to >> 16) & 255, k);
	const g = lerp((from >> 8) & 255, (to >> 8) & 255, k);
	const b = lerp(from & 255, to & 255, k);
	return (Math.round(r) << 16) | (Math.round(g) << 8) | Math.round(b);
};

// A damped spring, for parts that trail and settle (the king's beard, crown and cloak).
export const spring = (stiffness = 120, damping = 12) => {
	const state = { value: 0, speed: 0 };
	return {
		get value() {
			return state.value;
		},
		kick: (speed: number) => (state.speed += speed),
		step: (target: number, seconds: number) => {
			const force = (target - state.value) * stiffness - state.speed * damping;
			state.speed += force * seconds;
			state.value += state.speed * seconds;
			return state.value;
		},
	};
};

// Fat storybook lettering: a pale top running down to a hot foot, a coloured edge and a deep outline.
const gradient = (stops: [number, number][]) =>
	new PIXI.FillGradient({
		type: 'linear',
		start: { x: 0, y: 0 },
		end: { x: 0, y: 1 },
		textureSpace: 'local',
		colorStops: stops.map(([offset, color]) => ({ offset, color })),
	});

export const INKS = {
	fire: { fill: gradient([[0, 0xffffff], [0.3, PAL.lava3], [0.62, PAL.lava2], [1, PAL.lava1]]), edge: 0x8a2a10 },
	gold: { fill: gradient([[0, 0xffffff], [0.32, PAL.gold3], [0.65, PAL.gold2], [1, PAL.gold1]]), edge: 0x7a3d10 },
	teal: { fill: gradient([[0, 0xffffff], [0.4, PAL.teal2], [1, PAL.teal1]]), edge: 0x0e4f5c },
	cream: { fill: gradient([[0, 0xffffff], [1, PAL.cream]]), edge: 0x4a3a6a },
} as const;
export type Ink = keyof typeof INKS;
