<script lang="ts">
	// The end-of-round win.
	//   winShow / winHide       the presentation appears / goes
	//   winUpdate (AWAITED)     { amount, tier, duration }: count up to amount over duration (ms).
	//     tier === null   an ordinary win: the total pops over the board, counts, stamps; resolve.
	//     tier !== null   THE BIG WIN PAGE (the bet bar is already hidden). The night closes in, the
	//                     first tier word slams down, the amount rolls up; every tier the count
	//                     reaches (getWinTiers(): smoulder, blaze, inferno, rebirth, max) slams its
	//                     own word in with more heat: taller fire, wider rays, more embers, harder
	//                     shake. The count lands with a stamp. MAX WIN first takes the light away.
	//                     Press / Space: first press jumps to the final amount, the next leaves.
	//                     It also leaves by itself after a hold (shorter in autoplay).
	// Broadcasts 'winTierReached' at every tier word and 'winCountComplete' when the count lands.
	// Amounts are book amounts (hundredths of the bet).
	import { onDestroy } from 'svelte';
	import * as PIXI from 'pixi.js';
	import { MainContainer } from 'components-layout';
	import { bookEventAmountToCurrencyString } from 'utils-shared/amount';

	import { getContext } from '../../../game/context';
	import Press from '../ui/Press.svelte';
	import { createAnim, EASE, type Timeline } from '../anim';
	import { PAL } from '../palette';
	import Mount from './Mount.svelte';
	import { Backdrop, GlyphLine, GLYPHS_NUM, Particles, TIER_HEAT, TIER_LEVEL, isAuto, mixTint, pick, rand, spr, tiersAscending, windowInMain } from './kit';

	const context = getContext();
	const anim = createAnim();

	// how each level burns (smoulder, blaze, inferno, rebirth, max)
	const LOOK = [
		{ title: 0.78, amount: 112, rays: 0.3, raysScale: 0.8, fire: 0.0, rate: 5, glow: 0.3, spin: 0.08, shake: 6, sparks: 26 },
		{ title: 0.86, amount: 124, rays: 0.5, raysScale: 0.95, fire: 0.5, rate: 12, glow: 0.42, spin: 0.12, shake: 10, sparks: 38 },
		{ title: 0.94, amount: 136, rays: 0.68, raysScale: 1.1, fire: 0.8, rate: 24, glow: 0.55, spin: 0.17, shake: 14, sparks: 52 },
		{ title: 1.16, amount: 148, rays: 0.85, raysScale: 1.25, fire: 0.95, rate: 38, glow: 0.68, spin: 0.22, shake: 18, sparks: 66 },
		{ title: 1.1, amount: 164, rays: 1, raysScale: 1.5, fire: 1.2, rate: 64, glow: 0.85, spin: 0.3, shake: 26, sparks: 90 },
	] as const;

	// ---- the page -------------------------------------------------------------------------------
	const root = new PIXI.Container();
	const backdrop = new Backdrop();
	const content = new PIXI.Container(); // at the centre of the page, in page units; shakes
	const titles = new PIXI.Container();
	const rings = new PIXI.Container();
	const amountBox = new PIXI.Container();
	const amountGlow = spr('fx_glow.png', { add: true, tint: PAL.ember1, alpha: 0, width: 1100, height: 330 });
	const amount = new GlyphLine(GLYPHS_NUM);
	const sparks = new Particles(260);
	amountBox.addChild(amountGlow, amount.root);
	content.addChild(rings, titles, amountBox, sparks.root);
	root.addChild(backdrop.back, content, backdrop.flash);
	root.visible = false;

	// ---- the ordinary win, over the board ------------------------------------------------------------
	const small = new PIXI.Container();
	const smallGlow = spr('fx_glow.png', { add: true, tint: PAL.ember1, alpha: 0.6, width: 520, height: 220 });
	const smallLine = new GlyphLine(GLYPHS_NUM);
	const smallSparks = new Particles(60);
	const smallShade = spr('fx_glow.png', { tint: 0x000000, alpha: 0.9, width: 520, height: 240 });
	small.addChild(smallShade, smallGlow, smallLine.root, smallSparks.root);
	small.visible = false;

	const centre = { x: 0, y: 0, unit: 1 };
	const jolt = { x: 0, y: 0 };
	let tall = 1; // upright phones: the amount is set larger and further from the word
	let titleY = -118;
	let amountY = 96;
	$effect(() => {
		const main = context.stateLayoutDerived.mainLayout();
		const canvas = context.stateLayoutDerived.canvasSizes();
		const board = context.stateGameDerived.boardLayout();
		const type = context.stateLayoutDerived.layoutType();
		const box = windowInMain(canvas, main);
		centre.unit = Math.min(1, (main.width * 0.96) / 1040, (box.height * 0.8) / 640);
		centre.x = main.width / 2;
		centre.y = type === 'portrait' ? board.y : Math.min(board.y + 20, box.top + box.height * 0.47);
		content.scale.set(centre.unit);
		tall = type === 'portrait' ? 1.3 : 1;
		backdrop.layout(box, centre.x, centre.y, centre.unit * (type === 'portrait' ? 1.6 : 1));
		small.position.set(board.x, board.y);
		small.scale.set(board.scale);
	});

	let stage: 'idle' | 'count' | 'hold' | 'exit' = 'idle';
	let pressable = $state(false);
	let prompting = $state(false);
	let level = -1;
	let finalLevel = 0;
	let finalAmount = 0;
	let value = 0;
	let amountHeight = 96;
	let amountPunch = { scale: 1 };
	let title: PIXI.Sprite | null = null;
	let countTl: Timeline | null = null;
	let resolveBig = () => {};
	let resolveSmall = () => {};
	let finishSmall = () => {};
	let smallOut: Timeline | null = null;

	const writeAmount = (roll = true) => {
		amount.set(bookEventAmountToCurrencyString(value), roll);
		amount.root.scale.set(amount.fit(amountHeight * tall, 980) * amountPunch.scale);
	};
	anim.tick((dt) => {
		if (root.visible) {
			backdrop.update(dt);
			amount.update(dt);
			if (sparks.count) sparks.update(dt);
			content.position.set(centre.x + jolt.x * centre.unit, centre.y + jolt.y * centre.unit);
			if (title && stage !== 'exit') {
				// the word never rests: a slow swell, stronger with the heat
				const k = 1 + (0.012 + 0.004 * level) * Math.sin(performance.now() / (level >= 4 ? 190 : 330));
				title.scale.set((title as PIXI.Sprite & { rest?: number }).rest! * k);
			}
		}
		if (small.visible) {
			smallLine.update(dt);
			if (smallSparks.count) smallSparks.update(dt);
		}
	});

	const flash = (strength: number, duration = 0.45) => anim.timeline().fromTo(backdrop.flash, { alpha: strength }, { alpha: 0, duration, ease: EASE.outSoft });
	const ring = (y: number, size: number, tint: number, duration = 0.6) => {
		const sprite = spr('fx_ring.png', { add: true, tint, y });
		rings.addChild(sprite);
		anim
			.timeline()
			.fromTo(sprite.scale, { x: size * 0.2, y: size * 0.12 }, { x: size * 2.2, y: size * 1.3, duration, ease: EASE.out })
			.fromTo(sprite, { alpha: 1 }, { alpha: 0, duration, ease: EASE.outSoft }, 0)
			.call(() => sprite.destroy());
	};
	const debris = (count: number, y: number) => {
		for (let index = 0; index < count; index += 1) {
			sparks.spawn({
				key: `fx_debris_${index % 4}.png`,
				normal: true,
				x: rand(-420, 420),
				y: y + rand(-30, 30),
				vx: rand(-380, 380),
				vy: rand(-620, -160),
				gravity: 1500,
				life: rand(0.9, 1.4),
				size: rand(22, 46),
				grow: 0.8,
				spin: rand(-9, 9),
				rotation: rand(0, 6),
			});
		}
	};
	const heatTo = (to: number, duration = 0.7) => {
		const look = LOOK[to];
		backdrop.tint = TIER_HEAT[to];
		amountGlow.tint = TIER_HEAT[to];
		anim.timeline().to(backdrop.heat, { rays: look.rays, raysScale: look.raysScale, fire: look.fire, rate: look.rate, glow: look.glow, spin: look.spin, duration, ease: EASE.out });
	};

	// A tier word comes down. Anticipation: it starts huge and close; action: it hits; settle: it rings.
	const slam = (alias: string) => {
		const to = TIER_LEVEL[alias] ?? 0;
		const first = level < 0;
		level = to;
		const look = LOOK[to];
		const isMax = to === 4;
		context.eventEmitter.broadcast({ type: 'winTierReached', alias, level: to });
		const old = title;
		if (old) {
			// the lower word is blown off the page
			anim
				.timeline()
				.to(old.scale, { x: old.scale.x * 1.5, y: old.scale.y * 1.5, duration: 0.22, ease: EASE.out })
				.to(old, { alpha: 0, y: old.y - 40, duration: 0.22, ease: EASE.out }, 0)
				.call(() => old.destroy());
		}
		const sprite = spr(`type_tier_${alias}.png`, { y: titleY }) as PIXI.Sprite & { rest?: number };
		sprite.rest = look.title * 3.4;
		sprite.alpha = 0;
		sprite.rotation = pick([-0.07, 0.07]);
		titles.addChild(sprite);
		title = sprite;
		const hit = isMax ? 0.62 : first ? 0.24 : 0.2;
		const tl = anim.timeline();
		if (isMax) {
			// the light is taken away before the crown lands
			tl.to(backdrop.heat, { dim: 0.96, rays: 0, glow: 0.1, fire: 0.2, duration: 0.3, ease: EASE.inOut }, 0).to(amountBox, { alpha: 0.35, duration: 0.3, ease: EASE.inOut }, 0);
		}
		tl.set(sprite, { alpha: 1 }, hit - 0.2)
			.fromTo(sprite, { rest: look.title * 3.4 }, { rest: look.title * 0.9, duration: 0.2, ease: 'power3.in' }, hit - 0.2)
			.to(sprite, { rotation: 0, duration: 0.2, ease: 'power2.in' }, hit - 0.2)
			.call(
				() => {
					// impact
					flash(isMax ? 0.8 : 0.16 + 0.06 * to, isMax ? 0.9 : 0.4);
					anim.shake(jolt, { intensity: look.shake, duration: 0.45 + 0.06 * to });
					anim.shake(context.stateGame.shake, { intensity: look.shake * 0.6, duration: 0.45 });
					ring(titleY, 2.6 + 0.5 * to, TIER_HEAT[to]);
					if (to >= 2) anim.timeline().call(() => ring(titleY, 3.4 + 0.5 * to, 0xffffff, 0.8), [], 0.09);
					sparks.burst(0, titleY, look.sparks, { speed: 760 + 120 * to, tint: TIER_HEAT[to], size: 30 + 4 * to, life: 1.1, spreadX: 330, spreadY: 40, up: 160 });
					debris(6 + 3 * to, titleY);
					heatTo(to, isMax ? 1.1 : 0.7);
					if (isMax) {
						anim.timeline().to(backdrop.heat, { dim: 0.9, duration: 0.6, ease: EASE.out }).to(amountBox, { alpha: 1, duration: 0.3 }, 0);
						// the hall keeps shuddering and flaring
						[0.5, 1.0, 1.6].forEach((at, index) =>
							anim.timeline().call(
								() => {
									if (stage === 'idle' || stage === 'exit') return;
									flash(0.26 - 0.05 * index, 0.5);
									anim.shake(jolt, { intensity: 12 - 2 * index, duration: 0.4 });
									ring(titleY, 4 + index, 0xfff2cc, 0.9);
									sparks.burst(0, titleY, 40, { speed: 900, tint: 0xfff2cc, size: 34, life: 1.2, spreadX: 400, up: 200 });
								},
								[],
								at,
							),
						);
					}
					// the amount takes the hit too and grows into the tier
					const grow = { height: amountHeight };
					anim
						.timeline()
						.to(grow, { height: look.amount, duration: 0.5, ease: EASE.pop, onUpdate: () => ((amountHeight = grow.height), writeAmount()) })
						.fromTo(amountPunch, { scale: 1.22 }, { scale: 1, duration: 0.5, ease: EASE.settle, onUpdate: () => writeAmount() }, 0)
						.fromTo(amountGlow, { alpha: 1 }, { alpha: 0.5 + 0.1 * to, duration: 0.6, ease: EASE.outSoft }, 0);
				},
				[],
				hit,
			)
			.to(sprite, { rest: look.title, duration: 0.7, ease: EASE.settle }, hit);
		return hit;
	};

	// the count lands: one last stamp on the number
	const stamp = () => {
		if (stage !== 'count') return;
		stage = 'hold';
		value = finalAmount;
		writeAmount(false);
		context.eventEmitter.broadcast({ type: 'winCountComplete' });
		const to = Math.max(0, level);
		flash(0.2 + 0.05 * to, 0.5);
		anim.shake(jolt, { intensity: 8 + 4 * to, duration: 0.5 });
		ring(amountY, 3 + 0.4 * to, 0xffe2b0, 0.7);
		sparks.burst(0, amountY, 40 + 12 * to, { speed: 820, tint: PAL.ember3, size: 30, life: 1.2, spreadX: amount.width * amount.root.scale.x * 0.45, spreadY: 30, up: 220 });
		const tint = { k: 1 };
		anim
			.timeline()
			.fromTo(amountPunch, { scale: 1.38 }, { scale: 1, duration: 0.75, ease: EASE.settle, onUpdate: () => writeAmount(false) })
			.fromTo(tint, { k: 1 }, { k: 0, duration: 0.6, ease: EASE.outSoft, onUpdate: () => (amount.tint = mixTint(0xffffff, 0xfff6e0, tint.k)) }, 0)
			.fromTo(amountGlow, { alpha: 1 }, { alpha: 0.6, duration: 0.8, ease: EASE.outSoft }, 0);
		prompting = true;
		// leaves by itself after the hold
		countTl = anim.timeline({ skippable: false }).call(leave, [], isAuto() ? 1.5 : 3.2 + 0.4 * to);
	};
	const leave = () => {
		if (stage !== 'hold') return;
		stage = 'exit';
		prompting = false;
		pressable = false;
		if (countTl) anim.kill(countTl);
		const sprite = title;
		const tl = anim.timeline({ skippable: false });
		if (sprite) tl.to(sprite, { y: titleY - 70, alpha: 0, duration: 0.3, ease: EASE.anticipate }, 0);
		tl.to(amountBox, { y: amountY + 50, alpha: 0, duration: 0.3, ease: EASE.in }, 0.04)
			.to(backdrop.heat, { dim: 0, glow: 0, rays: 0, fire: 0, rate: 0, duration: 0.45, ease: EASE.inOut }, 0.05)
			.call(() => resolveBig(), [], 0.42);
	};
	// first press: straight to the final amount, in its final tier
	const finish = () => {
		if (stage !== 'count') return;
		if (countTl) anim.kill(countTl);
		value = finalAmount;
		writeAmount(false);
		if (level < finalLevel) {
			const hit = slam(tiersAscending().find((tier) => TIER_LEVEL[tier.alias] === finalLevel)?.alias ?? 'smoulder');
			countTl = anim.timeline({ skippable: false }).call(stamp, [], hit + 0.25);
		} else stamp();
	};
	const press = () => (stage === 'count' ? finish() : leave());

	const reset = () => {
		titles.removeChildren().forEach((child) => child.destroy());
		rings.removeChildren().forEach((child) => child.destroy());
		sparks.clear();
		backdrop.embers.clear();
		title = null;
		level = -1;
		Object.assign(backdrop.heat, { dim: 0, glow: 0, rays: 0, raysScale: 0.6, fire: 0, rate: 0, spin: 0.08 });
		backdrop.flash.alpha = 0;
		jolt.x = jolt.y = 0;
		amountBox.alpha = 0;
		amountBox.position.set(0, amountY);
		amountGlow.position.set(0, 0);
		amountPunch.scale = 1;
		amount.tint = 0xffffff;
	};

	const big = (total: number) =>
		new Promise<void>((resolve) => {
			resolveBig = () => {
				stage = 'idle';
				pressable = false;
				prompting = false;
				resolve();
			};
			reset();
			root.visible = true;
			stage = 'count';
			pressable = true;
			finalAmount = total;
			value = 0;
			amountHeight = LOOK[0].amount;
			const tiers = tiersAscending().filter((tier) => total / 100 >= tier.min);
			const path = tiers.length ? tiers : tiersAscending().slice(0, 1);
			finalLevel = TIER_LEVEL[path[path.length - 1].alias] ?? 0;
			titleY = (-118 - 8 * finalLevel) * (tall > 1 ? 1.25 : 1);
			amountY = (104 + 7 * finalLevel) * (tall > 1 ? 1.25 : 1);
			amountBox.position.set(0, amountY);
			writeAmount(false);
			// the night closes in, then the first word
			anim.timeline().to(backdrop.heat, { dim: 0.86, duration: 0.35, ease: EASE.outSoft });
			const tl = anim.timeline({ skippable: false });
			countTl = tl;
			const first = TIER_LEVEL[path[0].alias] ?? 0;
			tl.call(() => void slam(path[0].alias), [], 0.12).fromTo(amountBox, { alpha: 0 }, { alpha: 1, duration: 0.25, ease: EASE.out }, 0.36);
			const proxy = { value: 0 };
			const write = () => {
				value = proxy.value;
				writeAmount();
			};
			// the count: each stretch runs faster into the next word; the last one eases onto the total
			const lead = first === 4 ? 1.1 : 0.55;
			const stretches = path.length;
			const pause = 0.42;
			const whole = Math.max(2.4, durationSeconds - lead - 0.3);
			const weights = path.map((_, index) => (index === stretches - 1 ? 1.5 : 1));
			const sum = weights.reduce((a, b) => a + b, 0);
			let at = lead;
			path.forEach((_tier, index) => {
				const last = index === stretches - 1;
				const to = last ? total : path[index + 1].min * 100;
				const time = Math.max(0.7, (whole - pause * (stretches - 1)) * (weights[index] / sum));
				tl.to(proxy, { value: to, duration: time, ease: last ? 'power2.out' : 'power2.in', onUpdate: write }, at);
				at += time;
				if (!last) {
					const next = path[index + 1].alias;
					const wait = next === 'max' ? 0.95 : pause;
					tl.call(() => void slam(next), [], at - (next === 'max' ? 0 : 0.2));
					at += wait;
				}
			});
			tl.call(stamp, [], at + 0.02);
		});
	let durationSeconds = 5;

	const ordinary = (total: number, seconds: number) =>
		new Promise<void>((resolve) => {
			resolveSmall = resolve;
			if (smallOut) anim.kill(smallOut);
			const bets = total / 100;
			const height = bets >= 5 ? 96 : bets >= 1 ? 82 : 66;
			const tint = bets >= 5 ? PAL.ember2 : PAL.ember1;
			small.visible = true;
			small.alpha = 1;
			smallGlow.tint = tint;
			smallLine.root.position.set(0, 0);
			const proxy = { value: 0, scale: 0, punch: 1 };
			const write = (roll = true) => {
				smallLine.set(bookEventAmountToCurrencyString(proxy.value), roll);
				const fit = smallLine.fit(height, 560);
				smallLine.root.scale.set(fit * proxy.scale * proxy.punch);
				smallGlow.width = smallLine.width * fit * 1.5 + 120;
				smallGlow.height = height * 3.2;
				smallShade.width = smallGlow.width * 1.1;
				smallShade.height = height * 3;
			};
			write(false);
			const count = Math.max(0.3, Math.min(seconds, 1.4));
			const tl = anim.timeline();
			tl.fromTo(proxy, { scale: 0.3 }, { scale: 1, duration: 0.3, ease: EASE.pop, onUpdate: () => write() }, 0)
				.fromTo(smallGlow, { alpha: 0 }, { alpha: 0.6, duration: 0.2, ease: EASE.out }, 0)
				.to(proxy, { value: total, duration: count, ease: EASE.outSoft, onUpdate: () => write() }, 0.05)
				.call(
					() => {
						proxy.value = total;
						smallSparks.burst(0, 0, bets >= 5 ? 26 : 14, { speed: 420, tint: PAL.ember3, size: 22, life: 0.7, spreadX: smallLine.width * smallLine.root.scale.x * 0.4 });
					},
					[],
					count + 0.05,
				)
				.fromTo(proxy, { punch: 1.3 }, { punch: 1, duration: 0.5, ease: EASE.settle, onUpdate: () => write(false) }, count + 0.05)
				.to(smallGlow, { alpha: 0.25, duration: 0.4, ease: EASE.outSoft }, count + 0.05)
				.to({}, { duration: 0.01 }, Math.max(seconds, count + 0.4) + 0.25);
			finishSmall = () => tl.progress(1);
			void anim.play(tl).then(resolve);
		});

	context.eventEmitter.subscribeOnMount({
		winShow: () => {},
		winHide: () => {
			root.visible = false;
			if (small.visible) {
				// lifts away while the round moves on
				smallOut = anim
					.timeline({ skippable: false })
					.to(small, { alpha: 0, duration: 0.25, ease: EASE.in })
					.to(smallLine.root, { y: -40, duration: 0.25, ease: EASE.in }, 0)
					.call(() => {
						small.visible = false;
						smallSparks.clear();
					});
			}
		},
		winUpdate: async (emitterEvent) => {
			if (!emitterEvent.tier) return ordinary(emitterEvent.amount, emitterEvent.duration / 1000);
			durationSeconds = emitterEvent.duration / 1000;
			await big(emitterEvent.amount);
		},
		stopButtonClick: () => finishSmall(),
	});
	onDestroy(() => {
		resolveBig();
		resolveSmall();
	});
</script>

<MainContainer>
	<Mount object={small} />
</MainContainer>
<MainContainer>
	<Mount object={root} />
</MainContainer>
{#if pressable}
	<Press onpress={press} hideText={!prompting} promptAfter={0.2} armAfter={400} />
{/if}
