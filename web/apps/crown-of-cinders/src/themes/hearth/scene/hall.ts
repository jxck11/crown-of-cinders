// THE STATE OF THE HALL, shared by the scene's layers (Background, both Ambient layers, Logo,
// Transition). Background.svelte is mounted for the whole life of the game and steps it every
// frame; the others only read it. Plain numbers, no reactivity: everything here is read in tickers.
import * as PIXI from 'pixi.js';

import type { FeatureName } from '../../../game/types';

export const hall = {
	// where the background picture sits in the window (px) and its scale: art px -> window px
	x: 0,
	y: 0,
	scale: 1,
	tall: false,
	width: 1,
	height: 1,
	// the board in window px (the near air thins out over it)
	board: { x: 0, y: 0, width: 1, height: 1 },
	fire: 0, // 0 = base game (cold), 1 = free spins (the hearth roars); eased by Background
	heat: 1, // strength of the fire world by feature: rebirth 1, inferno 1.35, phoenix 1.7
	surge: 0, // the relight itself: jumps up while the world changes, then falls away
	pulse: 0, // a beat of light on big moments, decays by itself
	gust: 0, // 0..1 envelope of a gust of wind
	wind: 0, // its signed sideways push, -1..1
	loading: 1, // 1 while the loading page is up (its own, brighter picture of the hall)
	time: 0, // seconds of ambient time (stops while the tab is hidden)
};

export const HEAT: Record<FeatureName | 'none', number> = { none: 1, rebirth: 1, inferno: 1.35, phoenix: 1.7 };

// a beat of warm light through the hall (0..1.5); the strongest one wins
export const pulse = (amount: number) => {
	hall.pulse = Math.max(hall.pulse, amount);
};

let gustLeft = 0;
let gustLength = 1;
let gustSide = 1;
let gustPower = 1;
// wind rises quickly and dies slowly; side: -1 left, 1 right, 0 = pick one
export const gust = (power = 1, seconds = 3.2, side = 0) => {
	if (gustLeft > 0 && power < gustPower * (gustLeft / gustLength)) return;
	gustPower = power;
	gustLength = gustLeft = seconds;
	gustSide = side || (Math.random() < 0.5 ? -1 : 1);
};
export const stepGust = (seconds: number) => {
	if (gustLeft <= 0) {
		hall.gust = 0;
		hall.wind *= 1 - Math.min(1, seconds * 2);
		return;
	}
	gustLeft -= seconds;
	const t = 1 - Math.max(0, gustLeft) / gustLength; // 0..1 through the gust
	// fast attack (first 22%), long eased release
	const envelope = t < 0.22 ? Math.sin((t / 0.22) * Math.PI * 0.5) : Math.pow(Math.cos(((t - 0.22) / 0.78) * Math.PI * 0.5), 1.6);
	hall.gust = envelope * gustPower;
	hall.wind = hall.gust * gustSide;
};

// smooth, non-repeating flicker in 0..1 for firelight (three detuned sines and a fast shiver)
export const flicker = (time: number, seed: number) =>
	0.5 + 0.22 * Math.sin(time * 7.3 + seed * 1.7) + 0.16 * Math.sin(time * 12.9 + seed * 3.1) + 0.12 * Math.sin(time * 23.7 + seed * 5.3);

// blend two 0xRRGGBB colours
export const mix = (from: number, to: number, t: number) => {
	const k = Math.max(0, Math.min(1, t));
	const r = ((from >> 16) & 255) + (((to >> 16) & 255) - ((from >> 16) & 255)) * k;
	const g = ((from >> 8) & 255) + (((to >> 8) & 255) - ((from >> 8) & 255)) * k;
	const b = (from & 255) + ((to & 255) - (from & 255)) * k;
	return (Math.round(r) << 16) | (Math.round(g) << 8) | Math.round(b);
};

// THE FOG TILE with soft upper and lower edges, so that a band of it can lie on the floor of the
// hall (or rise as heat haze) without a visible border. Made once from the atlas frame fx_fog.png
// (which tiles both ways): the frame twice side by side, its alpha shaped top to bottom.
let fogTexture: PIXI.Texture | null = null;
export const softFog = (fog: PIXI.Texture | undefined) => {
	if (fogTexture) return fogTexture;
	if (!fog || fog === PIXI.Texture.EMPTY) return null;
	try {
		const image = fog.source.resource as CanvasImageSource;
		const { x, y, width, height } = fog.frame;
		const canvas = document.createElement('canvas');
		canvas.width = 512;
		canvas.height = 256;
		const pen = canvas.getContext('2d')!;
		pen.drawImage(image, x, y, width, height, 0, 0, 256, 256);
		pen.drawImage(image, x, y, width, height, 256, 0, 256, 256);
		const pixels = pen.getImageData(0, 0, 512, 256);
		for (let row = 0; row < 256; row += 1) {
			const t = row / 255;
			const shape = Math.pow(Math.sin(t * Math.PI), 1.5); // 0 at both edges, 1 in the middle
			for (let column = 0; column < 512; column += 1) pixels.data[(row * 512 + column) * 4 + 3] *= shape;
		}
		pen.putImageData(pixels, 0, 0);
		fogTexture = PIXI.Texture.from(canvas);
		fogTexture.source.addressMode = 'repeat';
	} catch {
		fogTexture = null; // the scene simply has no fog band
	}
	return fogTexture;
};
