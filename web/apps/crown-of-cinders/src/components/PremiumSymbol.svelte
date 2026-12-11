<script lang="ts" module>
	export const PREMIUM_NAMES = ['H1', 'S', 'W', 'P'] as const;
	export type PremiumName = (typeof PREMIUM_NAMES)[number];
</script>

<script lang="ts">
	import { onMount } from 'svelte';
	import * as PIXI from 'pixi.js';

	import { getContextParent } from 'pixi-svelte';

	import { getContext } from '../game/context';
	import recipes from '../../static/assets/sprites/premium_anim.json';

	// The Ash King, Crown, Wild and Phoenix symbols are built from layers so they can move:
	// fire that always burns, a small idle motion, a flash when they land and a bigger move on a win.
	// premium_anim.json lists the layers, pivots and flame points; the motion is played here.
	type Props = {
		name: PremiumName;
		mode: 'idle' | 'land' | 'win';
		size: number;
		scale: number;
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

			root.scale.set((props.size / BOX) * props.scale);
			root.alpha = props.alpha;

			const win = props.mode === 'win';
			const landing = props.mode === 'land' ? Math.max(0, 1 - modeTime / 400) : 0;
			const swing = (period: number) => Math.sin((time / period) * Math.PI * 2);
			let flameBoost = 1;

			if (props.name === 'H1') {
				const blink = time % blinkEvery < 500 ? 0.75 + 0.25 * Math.abs(swing(250)) : 1;
				layers.h1_eyes.alpha = blink;
				layers.h1_flare.alpha = win ? 1 : landing * 0.8;
				layers.h1_jaw.y = home.h1_jaw.y + (win ? 0.045 * BOX : 0);
				layers.h1_mouth.y = home.h1_mouth.y + (win ? 0.02 * BOX : 0);
				root.x = win && modeTime < 400 ? (Math.floor(modeTime / 30) % 2 ? 1 : -1) * 0.01 * props.size : 0;
				flameBoost = win ? 1.7 : 1;
			} else if (props.name === 'S') {
				layers.s_back.rotation = (time / 20000) * Math.PI * 2;
				layers.s_back.scale.set((1.03 + 0.03 * swing(2400)) * (BOX / layers.s_back.texture.width));
				layers.s_hot.alpha = win ? 1 : Math.max(landing, 0.175 + 0.175 * swing(1800));
				layers.s_crown.rotation = win ? radians(6) * swing(600) : 0;
				flameBoost = win ? 1.3 : 1;
			} else if (props.name === 'W') {
				const grow = win ? 1 + 0.22 * Math.min(1, modeTime / 200) : 1;
				const unit = BOX / layers.w_text.texture.width;
				layers.w_text.scale.set(grow * unit);
				layers.w_hot.scale.set(grow * unit);
				layers.w_hot.alpha = win ? 0.8 : Math.max(landing, 0.15 + 0.15 * swing(2000));
				flameBoost = win ? 1.5 : 1;
			} else if (props.name === 'P') {
				// wings start folded on landing and snap open; a slow flap while idle; fast beats on a win
				const fold = landing * landing * 28;
				const beat = win ? 2 + 16 * swing(440) : 6 * swing(1600);
				layers.p_wing_r.rotation = radians(beat - fold);
				layers.p_wing_l.rotation = radians(-beat + fold);
				layers.p_tail.rotation = radians(win ? 5 : 4 * swing(2200));
				layers.p_body.y = home.p_body.y - Math.max(0, swing(1600)) * 0.01 * BOX;
			}

			const frame = Math.floor(time / 70);
			flames.forEach((entry) => {
				entry.item.texture = texture(`flame_${(frame + entry.phase) % 8}.png`);
				entry.item.height = entry.height * flameBoost;
				entry.item.width = entry.height * (128 / 192);
			});
		};
		PIXI.Ticker.shared.add(tick);
		return () => {
			PIXI.Ticker.shared.remove(tick);
		};
	});
</script>
