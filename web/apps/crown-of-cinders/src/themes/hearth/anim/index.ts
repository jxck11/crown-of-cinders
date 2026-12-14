// THE MOTION KIT of the hearth theme: GSAP, wrapped so that every animation
//   - runs at the speed of the game (turbo): durations are written for NORMAL speed, in SECONDS,
//     and the factory applies stateBetDerived.timeScale();
//   - dies with the component that made it (no tween outlives an unmounted sprite);
//   - can be fast-forwarded: skip() jumps every one-off timeline to its end, which also fires its
//     onComplete, so anything awaiting it carries on (stop button, press to continue);
//   - never stalls the round: a promise from play()/wait() also resolves when the component goes.
//
// Use (inside a component's <script>, at init, not in a callback):
//   const anim = createAnim();
//   const tl = anim.timeline().to(sprite.scale, { x: 1.2, y: 1.2, duration: 0.18, ease: EASE.pop })
//                             .to(sprite.scale, { x: 1, y: 1, duration: 0.4, ease: EASE.settle });
//   await anim.play(tl);            // resolves at the end, on skip() and on unmount
//   anim.tick((dt, time) => {...}); // every frame on Pixi's ticker, dt in seconds at game speed
// GSAP tweens plain objects and Pixi display objects alike. To drive a Svelte $state value, tween a
// plain object and copy it in onUpdate.
import gsap from 'gsap';
import * as PIXI from 'pixi.js';
import { onDestroy } from 'svelte';

import { stateBetDerived } from 'state-shared';

export { gsap };

// 1 at normal speed, 2 in turbo
export const speed = () => stateBetDerived.timeScale();

// SHARED EASES. Nothing in this game moves linearly or snaps: anticipation -> action -> settle.
export const EASE = {
	out: 'power3.out', // default for things arriving
	outSoft: 'power2.out',
	in: 'power2.in', // things leaving, gravity
	inOut: 'power2.inOut', // camera-like moves, crossfades
	anticipate: 'back.in(1.6)', // pulls back before it goes
	pop: 'back.out(2.2)', // overshoots and returns: stamps, numbers, banners
	popSoft: 'back.out(1.4)',
	settle: 'elastic.out(1, 0.45)', // rings down after an impact
	settleSoft: 'elastic.out(1, 0.7)',
	bounce: 'bounce.out', // a heavy thing coming to rest
	linger: 'expo.out', // fast start, long tail: glows, count-ups
	breathe: 'sine.inOut', // idle loops
} as const;

// SPRING / OVERSHOOT PRESETS: spread into a tween: anim.to(sprite.scale, { x: 1, y: 1, ...SPRING.pop })
export const SPRING = {
	pop: { duration: 0.38, ease: EASE.pop }, // quick stamp with one overshoot
	punch: { duration: 0.22, ease: 'back.out(3.2)' }, // hard hit, big overshoot
	land: { duration: 0.55, ease: EASE.settle }, // squash that rings down
	wobble: { duration: 0.9, ease: 'elastic.out(1.2, 0.3)' }, // loose, several swings
	gentle: { duration: 0.6, ease: EASE.settleSoft },
} as const;

// A damped spring stepped by hand, for parts that trail a moving target (a counter following a
// number, a glow following heat). Use inside anim.tick.
export const createSpring = (stiffness = 120, damping = 14, value = 0) => {
	const state = { value, velocity: 0 };
	return {
		get value() {
			return state.value;
		},
		set value(next: number) {
			state.value = next;
			state.velocity = 0;
		},
		kick: (velocity: number) => (state.velocity += velocity),
		step: (target: number, seconds: number) => {
			const dt = Math.min(seconds, 1 / 30);
			state.velocity += ((target - state.value) * stiffness - state.velocity * damping) * dt;
			state.value += state.velocity * dt;
			return state.value;
		},
	};
};

export type ShakeOptions = { intensity?: number; duration?: number; frequency?: number; axis?: 'both' | 'x' | 'y' };
export type CountUpOptions = {
	from?: number;
	to: number;
	duration: number; // seconds at normal speed
	ease?: string;
	onUpdate: (value: number) => void;
};
type Vars = gsap.TweenVars;
type TimelineVars = gsap.TimelineVars & { skippable?: boolean };

export const createAnim = () => {
	const timelines = new Set<gsap.core.Timeline>();
	const resolvers = new Map<gsap.core.Timeline, () => void>();
	const tickers = new Set<(ticker: PIXI.Ticker) => void>();
	const fixed = new WeakSet<gsap.core.Timeline>(); // not touched by skip()
	let dead = false;

	// A timeline at game speed. skippable: false keeps it out of skip() (looping ones are kept out anyway).
	const timeline = (vars: TimelineVars = {}) => {
		const { skippable, ...rest } = vars;
		const tl = gsap.timeline(rest);
		tl.timeScale(speed());
		if (skippable === false) fixed.add(tl);
		timelines.add(tl);
		return tl;
	};
	const to = (target: gsap.TweenTarget, vars: Vars) => timeline().to(target, vars);
	const fromTo = (target: gsap.TweenTarget, from: Vars, vars: Vars) => timeline().fromTo(target, from, vars);

	// Resolves when the timeline ends, is skipped or killed, or the component unmounts.
	const play = (tl: gsap.core.Timeline) =>
		new Promise<void>((resolve) => {
			if (dead || tl.progress() >= 1) return resolve();
			const finish = () => {
				resolvers.delete(tl);
				timelines.delete(tl);
				resolve();
			};
			resolvers.set(tl, finish);
			tl.eventCallback('onComplete', finish);
		});
	// A pause at game speed (seconds). skip() ends it.
	const wait = (seconds: number) => play(timeline().to({}, { duration: Math.max(0.001, seconds) }));

	const isLoop = (tl: gsap.core.Timeline) => tl.repeat() === -1 || tl.getChildren(true, true, false).some((tween) => tween.repeat() === -1);
	// Fast-forward: every one-off timeline jumps to its last frame and completes.
	const skip = () => {
		[...timelines].forEach((tl) => {
			if (fixed.has(tl) || isLoop(tl)) return;
			tl.progress(1);
			timelines.delete(tl);
		});
	};
	const kill = (tl?: gsap.core.Timeline) => {
		const list = tl ? [tl] : [...timelines];
		list.forEach((item) => {
			item.kill();
			timelines.delete(item);
			resolvers.get(item)?.(); // whoever awaited it carries on
		});
		if (!tl) [...resolvers.values()].forEach((resolve) => resolve());
	};
	// keeps running timelines in step when turbo is switched while they play
	const syncSpeed = () => timelines.forEach((tl) => tl.timeScale(speed()));

	// PIXI-TICKER HELPER: fn(dt, time) every frame; dt in seconds at game speed (clamped so a
	// background tab does not jump), time in seconds since the first call, real is the unscaled dt.
	const tick = (fn: (dt: number, time: number, real: number) => void) => {
		let time = 0;
		const listener = (ticker: PIXI.Ticker) => {
			const real = Math.min(ticker.deltaMS, 50) / 1000;
			const dt = real * speed();
			time += dt;
			fn(dt, time, real);
		};
		tickers.add(listener);
		PIXI.Ticker.shared.add(listener);
		return () => {
			tickers.delete(listener);
			PIXI.Ticker.shared.remove(listener);
		};
	};

	// SCREEN SHAKE: decaying jolt of any { x, y } (stateGame.shake moves the whole board; a
	// container's position moves that container). Ends exactly at 0, 0.
	const shake = (target: { x: number; y: number }, options: ShakeOptions = {}) => {
		const { intensity = 8, duration = 0.4, frequency = 34, axis = 'both' } = options;
		const proxy = { k: 1 };
		const phase = Math.random() * 10;
		const tl = timeline({ skippable: true });
		tl.to(proxy, {
			k: 0,
			duration,
			ease: EASE.outSoft,
			onUpdate: () => {
				const t = tl.time() * frequency;
				target.x = axis === 'y' ? 0 : Math.sin(t + phase) * Math.cos(t * 0.63) * intensity * proxy.k;
				target.y = axis === 'x' ? 0 : Math.cos(t * 1.17 + phase) * intensity * proxy.k;
			},
			onComplete: () => {
				target.x = 0;
				target.y = 0;
			},
		});
		return tl;
	};

	// COUNT-UP: onUpdate(value) from `from` to `to`. `done` resolves at the end; finish() jumps there.
	const countUp = (options: CountUpOptions) => {
		const proxy = { value: options.from ?? 0 };
		const tl = timeline();
		tl.to(proxy, {
			value: options.to,
			duration: Math.max(0.001, options.duration),
			ease: options.ease ?? EASE.outSoft,
			onUpdate: () => options.onUpdate(proxy.value),
			onComplete: () => options.onUpdate(options.to),
		});
		return { timeline: tl, done: play(tl), finish: () => tl.progress(1) };
	};

	onDestroy(() => {
		dead = true;
		kill();
		tickers.forEach((listener) => PIXI.Ticker.shared.remove(listener));
		tickers.clear();
	});

	return { timeline, to, fromTo, play, wait, skip, kill, syncSpeed, tick, shake, countUp };
};

export type Anim = ReturnType<typeof createAnim>;
export type Timeline = gsap.core.Timeline;
