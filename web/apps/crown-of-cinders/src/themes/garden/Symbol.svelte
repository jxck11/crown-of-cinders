<script lang="ts">
	import { onMount, untrack } from 'svelte';
	import * as PIXI from 'pixi.js';

	import { getContextParent } from 'pixi-svelte';
	import { stateBetDerived } from 'state-shared';

	import { SYMBOL_SIZE } from '../../game/constants';
	import type { SymbolState, RawSymbol } from '../../game/types';
	import { getContext } from '../../game/context';
	import { PAL, clamp, lerp, hump, outBack, outCubic, inCubic, mixColor, smooth } from './kit';

	// A symbol of the garden style. It sits in its ring of raked ash and is never quite still:
	// it breathes in a slow ripple that crosses the board, comes down with a soft squash, lifts out of
	// its dish and rocks inside a ring of fire when it wins, and sinks into the dish as it burns away.
	// Flames, sparks and ash are drawn by Fx.svelte above the board.
	type Props = {
		x?: number;
		y?: number;
		state: SymbolState;
		rawSymbol: RawSymbol;
		oncomplete?: () => void;
		stretch?: number; // taller and thinner by this much, used while the symbol is falling
	};

	const props: Props = $props();
	const context = getContext();
	const texture = (key: string) => context.stateApp.loadedAssets[key] as PIXI.Texture;

	// size of the art relative to one cell
	const RATIO: Record<string, number> = { H1: 1.2, H2: 1.24, H3: 1.18, H4: 1.18, S: 1.2, P: 1.26, W: 1.2 };
	const SPECIAL = ['S', 'W', 'P'];
	const FOOT = 0.36; // the symbol squashes about this point below its middle

	const root = new PIXI.Container();
	const glow = new PIXI.Sprite();
	const ring = new PIXI.Sprite();
	const lift = new PIXI.Container();
	const body = new PIXI.Sprite();
	const flash = new PIXI.Sprite();
	[glow, ring].forEach((item) => {
		item.anchor.set(0.5);
		item.blendMode = 'add';
		item.visible = false;
	});
	body.anchor.set(0.5, 0.5 + FOOT);
	flash.anchor.set(0.5, 0.5 + FOOT);
	flash.blendMode = 'add';
	flash.visible = false;
	lift.addChild(body, flash);
	root.addChild(glow, ring, lift);

	let name = '';
	let size = SYMBOL_SIZE;
	const dress = () => {
		if (props.rawSymbol.name === name) return;
		name = props.rawSymbol.name;
		size = SYMBOL_SIZE * 1.04 * (RATIO[name] ?? 1);
		body.texture = flash.texture = texture(`${name}.png`);
		glow.texture = texture('g_glow.png');
		ring.texture = texture('g_ring.png');
		glow.tint = name === 'P' ? PAL.lava2 : name === 'S' ? PAL.gold2 : PAL.lava1;
	};

	let state: SymbolState = 'static';
	let elapsed = 0; // ms since the state began, at the speed of the game
	let done = true;
	let dim = 0;

	const LENGTH: Partial<Record<SymbolState, number>> = { land: 330, win: 860, explosion: 300 };

	const begin = (next: SymbolState) => {
		state = next;
		elapsed = 0;
		done = !LENGTH[next];
		if (done) props.oncomplete?.();
	};

	const tick = (ticker: PIXI.Ticker) => {
		dress();
		const delta = Math.min(ticker.deltaMS, 50);
		const speed = stateBetDerived.timeScale();
		elapsed += delta * speed;
		const length = LENGTH[state];
		const t = length ? clamp(elapsed / length) : 0;

		// the ripple: each symbol is a little behind its neighbour
		const place = root.getGlobalPosition();
		const now = performance.now() / 1000;
		const wave = now * 1.5 - place.x * 0.006 - place.y * 0.004;
		const special = SPECIAL.includes(name);

		let scaleX = 1;
		let scaleY = 1;
		let rise = 0;
		let turn = 0;
		let alpha = 1;
		let white = 0;
		let tint = 0xffffff;
		let ringAlpha = 0;
		let ringSize = 1;
		let glowAlpha = special ? 0.22 + 0.08 * Math.sin(wave * 1.4) : 0;
		let glowSize = 1.5;

		if (state === 'static' || state === 'postWinStatic') {
			const breath = Math.sin(wave);
			scaleY = 1 + 0.014 * breath;
			scaleX = 1 - 0.008 * breath;
			if (name === 'W') {
				// the little flame never holds its shape
				scaleX += 0.03 * Math.sin(now * 7.1);
				scaleY += 0.035 * Math.sin(now * 5.3 + 1);
			} else if (name === 'P') {
				rise = 3 * Math.sin(now * 2.2);
			} else if (name === 'H2' || name === 'H3') {
				turn = 0.025 * Math.sin(wave * 0.8);
			}
			if (state === 'postWinStatic') {
				ringAlpha = 0.5;
				ringSize = 1.02 + 0.02 * Math.sin(now * 6);
			}
		} else if (state === 'land') {
			// comes down, spreads, springs back a little tall, settles
			const press =
				t < 0.2 ? lerp(0, 0.2, outCubic(t / 0.2)) : t < 0.58 ? lerp(0.2, -0.08, smooth((t - 0.2) / 0.38)) : lerp(-0.08, 0, smooth((t - 0.58) / 0.42));
			scaleX = 1 + press;
			scaleY = 1 - press;
		} else if (state === 'win') {
			// lifts out of the dish, rocks twice inside a ring of fire, and sets down again
			const up = t < 0.22 ? outBack(t / 0.22, 2.4) : t > 0.82 ? 1 - smooth((t - 0.82) / 0.18) : 1;
			const grow = 1 + 0.2 * up + 0.05 * Math.sin(t * Math.PI * 4) * up;
			scaleX = scaleY = grow;
			rise = -9 * up;
			turn = 0.11 * Math.sin(t * Math.PI * 4) * (1 - t * 0.5) * up;
			white = 0.7 * (1 - clamp(t / 0.25)) + 0.3 * hump(clamp((t - 0.45) / 0.25));
			ringAlpha = clamp(t / 0.1) * (0.75 + 0.25 * Math.sin(t * Math.PI * 4));
			ringSize = lerp(0.7, 1.08, outBack(clamp(t / 0.25))) + 0.04 * Math.sin(t * Math.PI * 4);
			glowAlpha = 0.5 * up;
			glowSize = 1.7;
		} else if (state === 'explosion') {
			// swells for a beat, then sinks into the dish turning to coal
			const swell = t < 0.25 ? 1 + 0.14 * outCubic(t / 0.25) : lerp(1.14, 0.22, inCubic((t - 0.25) / 0.75));
			scaleX = scaleY = swell;
			const sink = clamp((t - 0.25) / 0.75);
			rise = 10 * sink;
			turn = 0.5 * sink * sink * (place.x % 2 < 1 ? 1 : -1);
			tint = mixColor(mixColor(0xffffff, PAL.lava2, clamp(t / 0.4)), PAL.lava0, clamp((t - 0.4) / 0.6));
			white = 0.8 * hump(clamp(t / 0.3));
			alpha = 1 - clamp((t - 0.7) / 0.3);
			ringAlpha = 1 - t;
			ringSize = 1.05 + 0.25 * t;
			glowAlpha = 0.7 * (1 - t);
			glowSize = 1.9;
		}
		const fall = props.stretch ?? 0;
		scaleX *= 1 - fall;
		scaleY *= 1 + fall;

		// goes dark while a win it is not part of is read out
		const out = context.stateGame.winFocus && !['win', 'postWinStatic', 'explosion', 'spin'].includes(state);
		dim = clamp(dim + ((out ? 1 : -1) * delta) / 150);
		if (dim > 0) tint = mixColor(tint, 0x565a86, dim * 0.85);

		lift.position.set(0, size * FOOT + rise);
		lift.rotation = turn;
		body.width = flash.width = size * scaleX;
		body.height = flash.height = size * scaleY;
		body.tint = tint;
		body.alpha = alpha;
		flash.visible = white > 0.01;
		flash.alpha = white * alpha;
		ring.visible = ringAlpha > 0.01;
		if (ring.visible) {
			ring.alpha = ringAlpha;
			ring.tint = state === 'explosion' ? PAL.lava3 : PAL.lava2;
			ring.width = ring.height = SYMBOL_SIZE * 1.08 * ringSize;
		}
		glow.visible = glowAlpha > 0.01;
		if (glow.visible) {
			glow.alpha = glowAlpha * (1 - dim);
			glow.width = glow.height = SYMBOL_SIZE * glowSize;
		}

		if (!done && t >= 1) {
			done = true;
			props.oncomplete?.();
		}
	};

	$effect(() => {
		const next = props.state;
		untrack(() => begin(next));
	});
	$effect(() => {
		root.position.set(props.x ?? 0, props.y ?? 0);
	});

	getContextParent().addToParent(root);

	onMount(() => {
		// sized before the first frame is drawn: a sprite is its picture's full size until told otherwise
		tick({ deltaMS: 0 } as PIXI.Ticker);
		PIXI.Ticker.shared.add(tick);
		return () => {
			PIXI.Ticker.shared.remove(tick);
		};
	});
</script>
