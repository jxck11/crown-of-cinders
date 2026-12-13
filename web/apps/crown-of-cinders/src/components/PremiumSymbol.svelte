<script lang="ts" module>
	export const PREMIUM_NAMES = ['H1', 'S', 'W', 'P'] as const;
	export type PremiumName = (typeof PREMIUM_NAMES)[number];
</script>

<script lang="ts">
	import { onMount } from 'svelte';
	import * as PIXI from 'pixi.js';

	import { getContextParent } from 'pixi-svelte';

	import { getContext } from '../game/context';
	import recipes from '$themeStatic/assets/sprites/premium_anim.json';

	// The Ash King, Crown, Wild and Phoenix symbols are built from layers so they can move:
	// fire that always burns, a small idle motion, a flash when they land and a bigger move on a win.
	// premium_anim.json lists the layers, pivots and flame points; the motion is played here.
	type Props = {
		name: PremiumName;
		mode: 'idle' | 'land' | 'win';
		size: number;
		scale: number;
		squash?: number;
		quiet?: boolean; // while the reel spins: no fire on the symbol, it lights once it has landed
		shade?: number; // 0 to 1: darkened while a win elsewhere is read out
		alpha: number;
	};
	type FlamePoint = { x: number; y: number; height: number; wide?: boolean };

	const props: Props = $props();
	const context = getContext();
	const texture = (key: string) => context.stateApp.loadedAssets[key] as PIXI.Texture;
	const radians = (degrees: number) => (degrees * Math.PI) / 180;
	const recipe = recipes.symbols[props.name] as unknown as {
		layers: string[];
		add: string[];
		pivots?: Record<string, { x: number; y: number }>;
		text_centre?: { x: number; y: number };
	} & Record<string, FlamePoint[]>;

	const BOX = 256; // every layer is drawn on a 256 box; the container is scaled to the symbol size
	const root = new PIXI.Container();
	const layers: Record<string, PIXI.Sprite> = {};
	const flames: { item: PIXI.Sprite; height: number; phase: number }[] = [];
	const at = (point: { x: number; y: number }) => ({ x: (point.x - 0.5) * BOX, y: (point.y - 0.5) * BOX });

	recipe.layers.forEach((layer) => {
		const points = recipe[layer];
		if (Array.isArray(points)) {
			// a spot for the flame strip; wide ones are three strips side by side
			points.forEach((point) => {
				const height = point.height * BOX;
				(point.wide ? [-0.55, 0, 0.55] : [0]).forEach((shift, index) => {
					const item = new PIXI.Sprite(texture('flame_0.png'));
					item.anchor.set(0.5, 1);
					item.blendMode = 'add';
					const position = at(point);
					item.position.set(position.x + shift * height * 0.6, position.y);
					// sized here, not only by the ticker: for one frame after it was built the flame used to be
					// drawn at the full size of its picture, a burst of giant fire over the mask or crown
					const tall = height * (shift ? 0.8 : 1);
					item.height = tall;
					item.width = tall * (128 / 192);
					item.alpha = props.quiet ? 0 : 1;
					root.addChild(item);
					flames.push({ item, height: height * (shift ? 0.8 : 1), phase: index * 3 + flames.length });
				});
			});
			return;
		}
		const item = new PIXI.Sprite(texture(`${layer}.png`));
		const pivot = recipe.pivots?.[layer] ?? (layer.endsWith('_text') || layer.endsWith('w_hot') ? recipe.text_centre : null) ?? { x: 0.5, y: 0.5 };
		item.anchor.set(pivot.x, pivot.y);
		item.position.copyFrom(at(pivot));
		item.width = item.height = BOX;
		if (recipe.add.includes(layer)) {
			item.blendMode = 'add';
			item.alpha = 0;
		}
		layers[layer] = item;
		root.addChild(item);
	});

	// sized before it is first drawn: the ticker below only runs from the next frame
	root.scale.set((props.size / BOX) * props.scale);
	root.alpha = props.alpha;

	const parentContext = getContextParent();
	parentContext.addToParent(root);

	let time = Math.random() * 5000;
	let modeTime = 0;
	let winMix = 0;
	let flashed = false;
	let lit = props.quiet ? 0 : 1;
	let flashTime = 10000;
	let lastMode = props.mode;
	const blinkEvery = 4000 + Math.random() * 3000;
	const home = Object.fromEntries(Object.entries(layers).map(([key, item]) => [key, { x: item.x, y: item.y }]));

	onMount(() => {
		const tick = (ticker: PIXI.Ticker) => {
			const delta = Math.min(ticker.deltaMS, 50);
			time += delta;
			if (props.mode !== lastMode) {
				lastMode = props.mode;
				modeTime = 0;
			}
			modeTime += delta;

			// the landing squash spreads the symbol and keeps its foot where it is
			const squash = props.squash ?? 0;
			const unit = (props.size / BOX) * props.scale;
			root.scale.set(unit * (1 + squash), unit * (1 - squash));
			root.y = (props.size * squash) / 2;
			root.alpha = props.alpha;

			// Nothing switches from one frame to the next: the win move eases in and out, and the landing
			// flash runs on its own clock so it fades fully even after the land bounce has ended.
			const winning = props.mode === 'win';
			winMix = Math.max(0, Math.min(1, winMix + (winning ? delta / 140 : -delta / 280)));
			const win = winMix * winMix * (3 - 2 * winMix);
			if (props.mode === 'land' && !flashed) {
				flashed = true;
				flashTime = 0;
			}
			if (props.mode !== 'land') flashed = false;
			flashTime += delta;
			// rises over the first 100 ms, then fades over the next 450
			const flash = flashTime < 100 ? flashTime / 100 : Math.max(0, 1 - (flashTime - 100) / 450);
			const landing = flash * flash;

			const mix = (rest: number, won: number) => rest + (won - rest) * win;
			const swing = (period: number) => Math.sin((time / period) * Math.PI * 2);
			let flameBoost = 1;

			if (props.name === 'H1') {
				// a slow dip in the eye glow now and then, with no hard edge at either end
				const blinkAt = (time % blinkEvery) / 600;
				const blink = blinkAt < 1 ? 1 - 0.3 * Math.sin(blinkAt * Math.PI) ** 2 : 1;
				layers.h1_eyes.alpha = blink;
				layers.h1_flare.alpha = Math.max(win, landing * 0.8);
				layers.h1_jaw.y = home.h1_jaw.y + mix(0, 0.045 * BOX);
				layers.h1_mouth.y = home.h1_mouth.y + mix(0, 0.02 * BOX);
				// a short shake that dies away as the win pulse starts
				const shake = winning ? Math.max(0, 1 - modeTime / 420) : 0;
				root.x = Math.sin(modeTime / 14) * 0.012 * props.size * shake;
				flameBoost = mix(1, 1.7);
			} else if (props.name === 'S') {
				layers.s_back.rotation = (time / 20000) * Math.PI * 2;
				layers.s_back.scale.set((1.03 + 0.03 * swing(2400)) * (BOX / layers.s_back.texture.width));
				layers.s_hot.alpha = Math.max(win, landing * 0.45, 0.175 + 0.175 * swing(1800));
				layers.s_crown.rotation = radians(6) * swing(600) * win;
				flameBoost = mix(1, 1.3);
			} else if (props.name === 'W') {
				const grow = mix(1, 1.22);
				const unit = BOX / layers.w_text.texture.width;
				layers.w_text.scale.set(grow * unit);
				layers.w_hot.scale.set(grow * unit);
				layers.w_hot.alpha = Math.max(0.8 * win, landing, 0.15 + 0.15 * swing(2000));
				flameBoost = mix(1, 1.5);
			} else if (props.name === 'P') {
				// wings start folded on landing and open; a slow flap while idle; fast beats on a win
				const fold = landing * 28;
				const beat = mix(6 * swing(1600), 2 + 16 * swing(440));
				layers.p_wing_r.rotation = radians(beat - fold);
				layers.p_wing_l.rotation = radians(-beat + fold);
				layers.p_tail.rotation = radians(mix(4 * swing(2200), 5));
				layers.p_body.y = home.p_body.y - Math.max(0, swing(1600)) * 0.01 * BOX;
			}

			// darkened by colour; the light-only layers and the fire go out with it
			const shade = props.shade ?? 0;
			const level = Math.round(255 * (1 - 0.68 * shade));
			const tint = (level << 16) | (level << 8) | level;
			Object.entries(layers).forEach(([key, item]) => {
				if (recipe.add.includes(key)) item.visible = shade < 0.5;
				else item.tint = tint;
			});
			lit = Math.max(0, Math.min(1, lit + (props.quiet ? -delta / 60 : delta / 350)));
			const frame = Math.floor(time / 70);
			flames.forEach((entry) => {
				entry.item.texture = texture(`flame_${(frame + entry.phase) % 8}.png`);
				entry.item.height = entry.height * flameBoost;
				entry.item.width = entry.height * (128 / 192);
				entry.item.alpha = (1 - shade) * lit;
			});
		};
		PIXI.Ticker.shared.add(tick);
		return () => {
			PIXI.Ticker.shared.remove(tick);
		};
	});
</script>
