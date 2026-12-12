<script lang="ts" module>
	export const PREMIUM_NAMES = ['H1', 'S', 'W', 'P'] as const;
	export type PremiumName = (typeof PREMIUM_NAMES)[number];
</script>

<script lang="ts">
	import { onMount } from 'svelte';
	import * as PIXI from 'pixi.js';

	import { getContextParent } from 'pixi-svelte';

	import { getContext } from '../../../game/context';
	import recipes from '$themeStatic/assets/sprites/premium_anim.json';

	// Coyote Canyon's own motion for its four layered symbols (premium_anim.json lists the layers).
	//   Coyote    head sways; nods when he lands; throws his head back and howls on a win
	//   Dynamite  ticks like a clock; drops in with a bounce; swells, shivers and strobes on a win
	//   Wild      a sign swinging from its top edge; kicked on landing, swung hard on a win
	//   Eagle     glides on a slow bank; pops its wings open on landing; dives and soars on a win
	// Parts that move together sit in one group that turns about a joint.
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

	// the parts that move as one, and the joint they turn about (fractions of the box)
	const GROUPS: Record<PremiumName, { members: string[]; joint: { x: number; y: number } }> = {
		H1: { members: ['h1_head', 'h1_mouth', 'h1_jaw', 'h1_eyes', 'h1_flare'], joint: { x: 0.5, y: 0.8 } },
		S: { members: ['s_crown', 's_hot', 'flames_front'], joint: { x: 0.5, y: 0.62 } },
		W: { members: ['w_plate', 'w_text', 'w_hot'], joint: { x: 0.5, y: 0.1 } },
		P: { members: ['p_tail', 'p_wing_l', 'p_wing_r', 'p_body'], joint: { x: 0.5, y: 0.5 } },
	};
	const group = new PIXI.Container();
	group.pivot.copyFrom(at(GROUPS[props.name].joint));
	group.position.copyFrom(at(GROUPS[props.name].joint));
	const groupHome = { x: group.x, y: group.y };
	let groupPlaced = false;
	const holder = (layer: string) => {
		if (!GROUPS[props.name].members.includes(layer)) return root;
		if (!groupPlaced) {
			groupPlaced = true;
			root.addChild(group);
		}
		return group;
	};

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
					holder(layer).addChild(item);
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
		holder(layer).addChild(item);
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
			// a kick that rings and dies away, started by the landing
			const ring = (period: number, fade: number) => (flashTime < fade * 5 ? Math.sin(flashTime / period) * Math.exp(-flashTime / fade) : 0);
			group.position.set(groupHome.x, groupHome.y);
			group.scale.set(1);

			if (props.name === 'H1') {
				// howl: head back, jaw down, three calls
				const call = winning ? Math.abs(Math.sin(modeTime / 130)) : 0;
				group.rotation = radians(2.2 * swing(3400) * (1 - win) - 13 * win + 9 * ring(55, 150));
				group.scale.set(1 + 0.05 * win * call);
				layers.h1_jaw.y = home.h1_jaw.y + mix(0, (0.03 + 0.03 * call) * BOX);
				layers.h1_mouth.y = home.h1_mouth.y + mix(0, (0.012 + 0.014 * call) * BOX);
				layers.h1_flare.alpha = Math.max(win * (0.6 + 0.4 * call), landing * 0.6);
			} else if (props.name === 'S') {
				// tick, tock: snaps to one side, rests, snaps to the other
				const tick = swing(1000);
				const snap = Math.sign(tick) * Math.abs(tick) ** 0.35;
				const drop = flashTime < 600 ? 14 * Math.exp(-flashTime / 120) * Math.abs(Math.cos(flashTime / 70)) : 0;
				group.rotation = radians(4 * snap * (1 - win)) + (winning ? Math.sin(modeTime / 17) * 0.04 * win : 0);
				group.x = groupHome.x + (winning ? Math.sin(modeTime / 23) * 2.5 * win : 0);
				group.y = groupHome.y - drop;
				group.scale.set(1 + 0.12 * win + (winning ? 0.035 * Math.sin(modeTime / 35) * win : 0));
				// the back plate turns on in twelve steps, one a second, like a clock hand
				const second = time / 1000;
				const part = second % 1;
				layers.s_back.rotation = ((Math.floor(second) + Math.min(1, part / 0.22) ** 2) * Math.PI) / 6;
				layers.s_back.scale.set((1 + 0.05 * win) * (BOX / layers.s_back.texture.width));
				layers.s_hot.alpha = Math.max(win * (0.55 + 0.45 * Math.sin(modeTime / 45)), landing * 0.5, part < 0.22 ? 0.3 * (1 - part / 0.22) : 0);
				flameBoost = mix(1 + 0.25 * swing(260), 1.9);
			} else if (props.name === 'W') {
				// a sign on two hooks
				group.rotation = radians(2.5 * swing(2600) * (1 - win) + 10 * ring(70, 220) + (winning ? 9 * Math.sin(modeTime / 110) * win : 0));
				const beat = winning ? Math.abs(Math.sin(modeTime / 160)) : 0;
				const unit = BOX / layers.w_text.texture.width;
				layers.w_text.scale.set((1 + 0.14 * win * beat) * unit);
				layers.w_hot.scale.set((1 + 0.14 * win * beat) * unit);
				layers.w_hot.alpha = Math.max(0.8 * win * beat, landing * 0.8, 0.12 + 0.1 * swing(1700));
			} else if (props.name === 'P') {
				// glide; on a win a dive for 300 ms and then up with the wings thrown wide
				const dive = winning && modeTime < 300 ? Math.sin((modeTime / 300) * Math.PI) : 0;
				const soar = winning ? Math.min(1, Math.max(0, (modeTime - 240) / 200)) : 0;
				const open = 24 * ring(90, 150) * -1;
				group.rotation = radians(5 * swing(3800) * (1 - win) + 10 * dive);
				group.y = groupHome.y + 3 * swing(2500) * (1 - win) + 12 * dive - 10 * soar * win;
				group.scale.set(1 + 0.1 * win * soar);
				const hold = 3 * swing(2500) + mix(0, -20 * soar + 26 * dive + 3 * Math.sin(modeTime / 40));
				layers.p_wing_r.rotation = radians(hold + 24 * Math.exp(-flashTime / 150) * (flashTime < 900 ? 1 : 0) + open);
				layers.p_wing_l.rotation = -layers.p_wing_r.rotation;
				layers.p_tail.rotation = radians(3 * swing(1900) + (winning ? 8 * Math.sin(modeTime / 90) * win : 0));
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
