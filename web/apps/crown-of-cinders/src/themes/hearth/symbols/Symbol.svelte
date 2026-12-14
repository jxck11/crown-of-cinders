<script lang="ts">
	// A SYMBOL OF THE HEARTH. Plain Pixi, driven by one tick: rendered still + contact shadow, the
	// additive emission pass (idle breathing, glints, win flare), the rendered win sequence and a
	// white-hot copy for the burn-away. Shared effects (dust, sparks, bursts) come from ./stage.
	//
	// THE CONTRACT (see ../contract.ts, rule 2): the engine sets `state`; after `land`, `win` and
	// `explosion` this component calls oncomplete() exactly once; for every other state at once.
	//   static         at rest: breathing glow, now and then a glint; stretches while it falls
	//   spin           the old symbol leaves: it drops out of the bed under its own weight (a ghost
	//                  on the stage, so it accelerates), this sprite hides
	//   land           waits for the real impact (the reel eases past its rest point), then squash,
	//                  ring-down, ash and slab kick; W / S / P hit harder                -> oncomplete
	//   win            dip, lift, flare, rendered win frames, hold                       -> oncomplete
	//   postWinStatic  stays lifted and lit until the tumble
	//   explosion      ignites white-hot, bursts, leaves smoke and a glowing slab        -> oncomplete
	// A Symbol is re-created whenever the engine moves it between its masked and unmasked boards, so
	// every state must also look right as the FIRST state of a new instance, and whatever has to
	// survive that (dimming, which cells won) lives on the stage.
	import { onDestroy, untrack } from 'svelte';
	import * as PIXI from 'pixi.js';

	import { getContextParent } from 'pixi-svelte';

	import { SYMBOL_SIZE, SYMBOL_FX_COLOR } from '../../../game/constants';
	import type { SymbolState, RawSymbol } from '../../../game/types';
	import { getContext } from '../../../game/context';
	import { createAnim, EASE, type Timeline } from '../anim';
	import { PAL } from '../palette';
	import { stage, rand } from './stage';

	type Props = {
		x?: number;
		y?: number;
		state: SymbolState;
		rawSymbol: RawSymbol;
		oncomplete?: () => void;
		stretch?: number;
	};

	const props: Props = $props();
	const context = getContext();
	const anim = createAnim();
	const texture = (key: string) => (context.stateApp.loadedAssets[key] ?? PIXI.Texture.EMPTY) as PIXI.Texture;
	stage.setTextures(texture);

	// every sym_ frame is 256 px = 1.28 cells: the art itself sets how large a symbol is in its cell
	const SIZE = SYMBOL_SIZE * 1.28;
	const WIN_FRAMES: Record<string, [number, number]> = { H1: [20, 16], W: [20, 16], S: [20, 16], P: [20, 16], H2: [14, 14], H3: [14, 14], H4: [14, 14] };
	const WIN_HOLD = 1.38; // every winner reports back together, so a mixed win reads as one beat
	const tierOf = (name: string) => (name === 'W' || name === 'S' || name === 'P' ? 2 : name.startsWith('H') ? 1 : 0);

	const root = new PIXI.Container();
	const shadow = new PIXI.Sprite();
	const flare = new PIXI.Sprite(texture('fx_glow.png'));
	const body = new PIXI.Sprite();
	const glow = new PIXI.Sprite();
	const hot = new PIXI.Sprite(); // the still again, additive: the symbol going white-hot
	[shadow, flare, body, glow, hot].forEach((sprite) => sprite.anchor.set(0.5));
	flare.blendMode = glow.blendMode = hot.blendMode = 'add';
	flare.alpha = hot.alpha = 0;
	root.addChild(shadow, flare, body, glow, hot);

	// what the timelines animate; applied every frame together with stretch, dimming and idle life
	const rest = { sx: 1, sy: 1, y: 0, alpha: 1, glow: 0, flare: 0, flareSize: 1.5, hot: 0, frame: -1, lift: 0 };
	const pose = { ...rest };
	const phase = Math.random() * 6.28;
	let name = '';
	let tier = 0;
	let frames: PIXI.Texture[] = [];
	let current: Timeline | null = null;
	let settling: Timeline | null = null; // the ring-down of a landing outlives the 'land' state
	let state: SymbolState = 'static';
	let done = true; // oncomplete of the current state has been called
	let lastY = NaN;
	let peak = 0; // fastest fall seen since the last impact (board units / s)
	let fall = 0;
	let waitingImpact = -1; // seconds since 'land' was set, -1 = not waiting
	let glint = rand(2, 9);
	let glintAmount = 0;
	let hidden = false;
	let announce: (() => void) | null = null;

	const setName = () => {
		if (props.rawSymbol.name === name) return;
		name = props.rawSymbol.name;
		tier = tierOf(name);
		body.texture = hot.texture = texture(`sym_${name}.png`);
		glow.texture = texture(`sym_${name}_glow.png`);
		shadow.texture = texture(`sym_${name}_shadow.png`);
		flare.tint = tier === 0 ? (SYMBOL_FX_COLOR[name] ?? PAL.ember2) : PAL.ember2;
		const [count] = WIN_FRAMES[name] ?? [12, 15];
		frames = stage.frames(`sym_${name}_win_`, count);
	};
	const where = () => ({ x: root.parent?.x ?? 0, y: root.parent?.y ?? 0 });
	const cell = () => {
		const at = where();
		return { x: Math.floor(at.x / SYMBOL_SIZE) * SYMBOL_SIZE + SYMBOL_SIZE / 2, y: Math.floor(at.y / SYMBOL_SIZE) * SYMBOL_SIZE + SYMBOL_SIZE / 2 };
	};
	const complete = () => {
		if (done) return;
		done = true;
		props.oncomplete?.();
	};

	const apply = (dt: number, time: number) => {
		setName();
		const at = where();
		if (announce && dt > 0) {
			announce();
			announce = null;
		}
		// how fast the engine is dropping us: stretch along the fall, remember the peak for the impact
		const vy = Number.isNaN(lastY) || dt <= 0 ? 0 : (at.y - lastY) / dt;
		const moved = Number.isNaN(lastY) ? 0 : at.y - lastY;
		lastY = at.y;
		if (vy > peak) peak = vy;
		const target = state === 'static' || state === 'land' ? Math.min(0.12, Math.max(0, vy) / 26000) : 0;
		fall += (target - fall) * 0.5;

		if (waitingImpact >= 0) {
			waitingImpact += dt;
			if ((waitingImpact > 0.02 && moved <= 0.05) || waitingImpact > 0.5) impact();
		}

		// winners of the read-out stay lit on every board; everything else goes dark and cold
		const winner = state === 'win' || state === 'postWinStatic' || state === 'explosion' || stage.isWinner(at.x, at.y);
		const dim = winner ? 0 : stage.state.focus;
		const lit = state === 'postWinStatic' || (state === 'static' && winner && stage.state.focusTarget > 0) ? 1 : 0;

		// idle life: the emission pass breathes, out of step with its neighbours; now and then a glint
		glint -= dt;
		if (glint <= 0) {
			glint = rand(5, 13) / (1 + tier * 0.5);
			glintAmount = 1;
		}
		glintAmount *= Math.exp(-dt * 3.2);
		const breathe = 0.5 + 0.5 * Math.sin(time * (1.1 + tier * 0.35) + phase);
		const idle = (0.06 + tier * 0.08) + (0.1 + tier * 0.08) * breathe + glintAmount * (0.45 + 0.1 * tier);

		const scale = SIZE / (body.texture.orig.width || 256);
		const lift = pose.lift + lit * 0.06;
		const sx = pose.sx * (1 + lift) * (1 - fall * 0.45);
		const sy = pose.sy * (1 + lift) * (1 + fall);
		const useFrame = pose.frame >= 0 && frames.length > 0 && frames[0] !== PIXI.Texture.EMPTY;
		if (useFrame) {
			const next = frames[Math.min(frames.length - 1, Math.floor(pose.frame)) % frames.length];
			if (body.texture !== next) body.texture = next;
		} else {
			const still = hot.texture;
			if (body.texture !== still) body.texture = still;
		}
		const frameScale = SIZE / (body.texture.orig.width || 256);
		body.scale.set(frameScale * sx, frameScale * sy);
		// squash keeps the foot of the symbol on its slab
		body.y = pose.y + (1 - pose.sy) * 40 - lift * 30;
		body.alpha = pose.alpha;
		const shade = 1 - dim * 0.62;
		const grey = Math.round(255 * shade);
		body.tint = (Math.round(grey * 0.9) << 16) | (Math.round(grey * 0.95) << 8) | grey;
		if (dim < 0.004) body.tint = 0xffffff;

		glow.scale.set(scale * sx, scale * sy);
		glow.y = body.y;
		glow.alpha = useFrame ? pose.glow * 0.5 : Math.min(1, (idle + pose.glow + lit * (0.4 + 0.2 * breathe)) * (1 - dim) * pose.alpha);
		hot.scale.copyFrom(glow.scale);
		hot.y = body.y;
		hot.alpha = pose.hot;
		flare.alpha = pose.flare + lit * 0.2;
		flare.width = flare.height = SIZE * pose.flareSize;
		// the shadow stays on the slab: it spreads and fades as the symbol lifts or falls
		shadow.scale.set(scale * 2 * (1 + lift * 1.5 + fall), scale * 2 * (1 + lift * 1.5));
		shadow.y = 6 + lift * 20;
		shadow.alpha = pose.alpha * (1 - lift * 1.6) * (1 - fall * 4);
		root.visible = !hidden;
	};

	// the symbol has really hit its slab
	const impact = () => {
		waitingImpact = -1;
		const strength = peak > 0 ? Math.max(0.4, Math.min(1.2, peak / 3000)) : 0.8;
		peak = 0;
		const at = cell();
		stage.land({ ...at, name, strength });
		const heavy = tier === 2 ? 1.45 : tier === 1 ? 1.15 : 1;
		const squash = Math.min(0.3, 0.19 * strength * heavy);
		const tl = anim.timeline();
		settling = tl;
		tl.to(pose, { sx: 1 + squash * 0.8, sy: 1 - squash, duration: 0.06, ease: EASE.out })
			.to(pose, { sy: 1 + squash * 0.32, sx: 1 - squash * 0.2, y: -3 * strength * heavy, duration: 0.11, ease: EASE.outSoft })
			.to(pose, { sx: 1, sy: 1, y: 0, duration: 0.5, ease: EASE.settle });
		if (tier === 2) {
			pose.glow = 1;
			pose.flare = 0.7;
			pose.flareSize = 1.9;
			tl.to(pose, { glow: 0, flare: 0, duration: 0.6, ease: EASE.linger }, 0.05);
		} else if (tier === 1) {
			pose.glow = 0.5;
			tl.to(pose, { glow: 0, duration: 0.45, ease: EASE.linger }, 0.05);
		}
		// the round carries on once the hit has read; the ring-down finishes by itself
		const gate = anim.timeline().to({}, { duration: 0.17 });
		anim.play(gate).then(() => state === 'land' && complete());
		anim.play(tl).then(() => settling === tl && (settling = null));
	};

	const begin = (next: SymbolState) => {
		const before = state;
		state = next;
		if (current) anim.kill(current);
		current = null;
		// a landing is still ringing down when the engine calls it static: let it finish
		const keep = settling && (next === 'static' || next === 'land');
		if (settling && !keep) {
			anim.kill(settling);
			settling = null;
		}
		if (!keep) Object.assign(pose, rest);
		waitingImpact = -1;
		hidden = false;
		done = false;
		announce = null;

		if (next === 'spin') {
			// the old symbol drops out of the bed; a new one arrives as 'static' from above
			if (mounted && before !== 'spin') {
				const at = where();
				stage.state.winners.clear();
				stage.drop({ texture: hot.texture, x: at.x, y: at.y, size: SIZE, tint: body.tint as number });
			}
			hidden = true;
			complete();
		} else if (next === 'land') {
			waitingImpact = 0;
		} else if (next === 'win') {
			// (a new instance does not know where it is until its wrapper has been placed: next frame)
			announce = () => stage.win({ ...cell(), name, tier, seconds: WIN_HOLD });
			const [count, fps] = WIN_FRAMES[name] ?? [12, 15];
			const up = [0.1, 0.16, 0.22][tier];
			const tl = anim.timeline();
			current = tl;
			// anticipation: a short dip into the slab
			tl.to(pose, { sx: 1.05, sy: 0.9, duration: 0.1, ease: EASE.outSoft })
				// action: it lifts off the slab and flares
				.to(pose, { sx: 1, sy: 1, lift: up, duration: 0.34, ease: 'back.out(2.6)' })
				.fromTo(pose, { flare: 0, flareSize: 0.9 }, { flare: 0.55 + 0.2 * tier, flareSize: 1.5 + 0.25 * tier, duration: 0.16, ease: EASE.out }, 0.1)
				.to(pose, { flare: 0.22 + 0.08 * tier, flareSize: 1.35 + 0.15 * tier, duration: 0.7, ease: EASE.linger }, 0.26)
				.fromTo(pose, { glow: 0 }, { glow: 1, duration: 0.12, ease: EASE.out }, 0.1)
				.to(pose, { glow: 0.45, duration: 0.5, ease: EASE.linger }, 0.22)
				.fromTo(pose, { frame: 0 }, { frame: count - 0.01, duration: count / fps, ease: 'none' }, 0.1)
				.set(pose, { frame: -1 }, 0.1 + count / fps);
			// lows have a short sequence: a second, smaller beat fills the hold
			const after = 0.1 + count / fps;
			if (after < WIN_HOLD - 0.3) {
				tl.to(pose, { lift: up + 0.05, glow: 0.8, duration: 0.14, ease: EASE.out }, after).to(pose, { lift: up, glow: 0.45, duration: 0.3, ease: EASE.inOut }, after + 0.14);
			}
			// settle: down to the lit rest pose it keeps until the tumble
			tl.to(pose, { lift: 0.06, glow: 0.4, flare: 0.2, flareSize: 1.5, duration: 0.2, ease: EASE.inOut }, WIN_HOLD - 0.2);
			anim.play(tl).then(() => state === 'win' && complete());
		} else if (next === 'explosion') {
			pose.lift = 0.06;
			pose.glow = 0.4;
			const tl = anim.timeline();
			current = tl;
			// ignite: it swells and goes white-hot ...
			tl.to(pose, { lift: 0.16, hot: 0.95, glow: 1, flare: 0.8, flareSize: 1.7, duration: 0.15, ease: EASE.in })
				// ... and is gone in the burst
				.call(() => stage.explode({ ...cell(), name, tint: SYMBOL_FX_COLOR[name] ?? PAL.ember2, tier }))
				.to(pose, { lift: 0.42, alpha: 0, hot: 0, glow: 0, duration: 0.13, ease: EASE.out })
				.to(pose, { flare: 0, flareSize: 2.2, duration: 0.2, ease: EASE.out }, '<')
				.to({}, { duration: 0.1 });
			anim.play(tl).then(() => state === 'explosion' && complete());
		} else {
			complete();
		}
	};

	let mounted = false;
	$effect(() => {
		const next = props.state;
		untrack(() => {
			setName();
			begin(next);
			mounted = true;
		});
	});
	$effect(() => {
		root.position.set(props.x ?? 0, props.y ?? 0);
	});
	context.eventEmitter.subscribeOnMount({ stopButtonClick: () => anim.skip() });

	getContextParent().addToParent(root);
	anim.tick(apply);
	untrack(() => {
		setName();
		apply(0, 0);
	});
	onDestroy(() => {
		// never leave the round waiting for a symbol that has gone
		if (state === 'land' || state === 'win' || state === 'explosion') complete();
		root.destroy({ children: true });
	});
</script>
