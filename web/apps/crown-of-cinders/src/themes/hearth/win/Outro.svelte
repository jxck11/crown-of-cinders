<script lang="ts">
	// The feature total page at the end of free spins.
	//   freeSpinOutroShow / Hide
	//   freeSpinOutroCountUp (AWAITED) { amount, skipCountUp }
	// The plaque falls into the fire, TOTAL WIN is hammered onto its head and the total rolls up. Each
	// win tier the count passes stamps its word under the amount and feeds the fire. The count lands
	// with a stamp ('winCountComplete'). With skipCountUp the big win page has just counted this
	// amount: it is stamped at once. First press finishes the count, the next leaves; it leaves by
	// itself 6 s after the count lands (2.5 s in autoplay). Resolves when the page has left.
	import { onDestroy } from 'svelte';
	import * as PIXI from 'pixi.js';
	import { MainContainer } from 'components-layout';
	import { bookEventAmountToCurrencyString } from 'utils-shared/amount';

	import { getContext } from '../../../game/context';
	import Press from '../ui/Press.svelte';
	import { createAnim, EASE, type Timeline } from '../anim';
	import { PAL } from '../palette';
	import Mount from './Mount.svelte';
	import { GlyphLine, GLYPHS_NUM, TIER_HEAT, TIER_LEVEL, isAuto, spr, tex, tiersAscending } from './kit';
	import { createPage } from './page';

	const context = getContext();
	const anim = createAnim();
	const page = createPage(anim);

	const title = spr('type_total_win.png', { y: -262 });
	const titleGlow = spr('fx_glow.png', { add: true, tint: PAL.ember1, alpha: 0, y: -262, width: 1100, height: 330 });
	const amountBox = new PIXI.Container();
	const amountGlow = spr('fx_glow.png', { add: true, tint: PAL.ember2, alpha: 0, width: 1000, height: 380 });
	const ring = spr('fx_ring.png', { add: true, tint: PAL.ember3, alpha: 0 });
	const amount = new GlyphLine(GLYPHS_NUM);
	amountBox.addChild(amountGlow, ring, amount.root);
	const tierWord = spr('type_tier_smoulder.png', { y: 170, alpha: 0 });
	const rule = spr('fx_ray.png', { add: true, tint: PAL.ember2, alpha: 0, anchor: 0.5, y: 96, width: 760, height: 26 });
	page.body.addChild(titleGlow, amountBox, rule, tierWord, title);

	$effect(() => {
		page.layout(context.stateLayoutDerived.mainLayout(), context.stateLayoutDerived.canvasSizes(), context.stateLayoutDerived.layoutType() === 'portrait');
	});

	const view = { value: 0, punch: 1, height: 170, title: 0 };
	const write = (roll = true) => {
		amount.set(bookEventAmountToCurrencyString(view.value), roll);
		amount.root.scale.set(amount.fit(view.height, 880) * view.punch);
	};
	anim.tick((dt, time) => {
		if (!page.root.visible) return;
		page.update(dt);
		amount.update(dt);
		titleGlow.alpha = view.title * (0.5 + 0.15 * Math.sin(time * 3.4));
	});

	let stage: 'idle' | 'enter' | 'count' | 'hold' | 'exit' = 'idle';
	let pressable = $state(false);
	let prompting = $state(false);
	let total = 0;
	let level = -1;
	let countTl: Timeline | null = null;
	let holdTl: Timeline | null = null;
	let resolve = () => {};

	const tierAt = (bookAmount: number) => {
		const reached = tiersAscending().filter((tier) => bookAmount / 100 >= tier.min);
		return reached.length ? reached[reached.length - 1].alias : null;
	};
	// a tier word is stamped under the amount, and the fire answers
	const showTier = (alias: string, quiet = false) => {
		const to = TIER_LEVEL[alias] ?? 0;
		if (to <= level) return;
		level = to;
		tierWord.texture = tex(`type_tier_${alias}.png`);
		const size = 0.5 + 0.03 * to;
		page.heatTo(0.5 + 0.125 * (to + 1), TIER_HEAT[to]);
		anim
			.timeline()
			.fromTo(tierWord, { alpha: 0 }, { alpha: 1, duration: 0.08 }, 0)
			.fromTo(tierWord.scale, { x: size * 2.2, y: size * 2.2 }, { x: size * 0.92, y: size * 0.92, duration: 0.15, ease: 'power3.in' }, 0)
			.call(() => {
				page.sparks.burst(0, 170, 24 + 8 * to, { speed: 640 + 60 * to, tint: TIER_HEAT[to], size: 26, life: 0.9, spreadX: 230, spreadY: 20, up: 80 });
				if (!quiet) {
					anim.shake(page.jolt, { intensity: 6 + 3 * to, duration: 0.35 });
					page.flash(0.1 + 0.03 * to, 0.3);
				}
			})
			.to(tierWord.scale, { x: size, y: size, duration: 0.55, ease: EASE.settle })
			.to(rule, { alpha: 0.7, duration: 0.3, ease: EASE.out }, 0.15);
	};
	const stamp = () => {
		if (stage !== 'count') return;
		stage = 'hold';
		view.value = total;
		write(false);
		const alias = tierAt(total);
		if (alias) showTier(alias, true);
		context.eventEmitter.broadcast({ type: 'winCountComplete' });
		page.flash(0.2, 0.45);
		anim.shake(page.jolt, { intensity: 11, duration: 0.45 });
		page.sparks.burst(0, amountBox.y, 54, { speed: 820, tint: PAL.ember3, size: 30, life: 1.1, spreadX: 300, spreadY: 30, up: 160 });
		anim
			.timeline()
			.fromTo(view, { punch: 1.36 }, { punch: 1, duration: 0.7, ease: EASE.settle, onUpdate: () => write(false) })
			.fromTo(amountGlow, { alpha: 1 }, { alpha: 0.55, duration: 0.8, ease: EASE.outSoft }, 0)
			.fromTo(ring, { alpha: 1 }, { alpha: 0, duration: 0.6, ease: EASE.outSoft }, 0)
			.fromTo(ring.scale, { x: 0.8, y: 0.5 }, { x: 6.5, y: 3.4, duration: 0.6, ease: EASE.out }, 0);
		prompting = true;
		holdTl = anim.timeline({ skippable: false }).call(() => void leave(), [], isAuto() ? 2.5 : 6);
	};
	const finish = () => {
		if (stage !== 'count') return;
		if (countTl) anim.kill(countTl);
		stamp();
	};
	const leave = async () => {
		if (stage !== 'hold') return;
		stage = 'exit';
		pressable = false;
		prompting = false;
		if (holdTl) anim.kill(holdTl);
		await page.exit();
		stage = 'idle';
		resolve();
	};
	const press = () => (stage === 'count' ? finish() : void leave());

	context.eventEmitter.subscribeOnMount({
		freeSpinOutroShow: () => {},
		freeSpinOutroHide: () => page.hide(),
		freeSpinOutroCountUp: ({ amount: bookAmount, skipCountUp }) =>
			new Promise<void>((done) => {
				resolve = done;
				total = bookAmount;
				level = -1;
				stage = 'enter';
				const finalAlias = tierAt(total);
				const finalLevel = finalAlias ? TIER_LEVEL[finalAlias] : -1;
				amountBox.position.set(0, finalAlias ? -58 : -20);
				rule.y = finalAlias ? 78 : 130;
				view.value = skipCountUp ? total : 0;
				view.punch = 1;
				view.height = finalAlias ? 168 : 190;
				view.title = 0;
				write(false);
				[title, tierWord, amountBox, rule].forEach((node) => (node.alpha = 0));
				amountGlow.alpha = 0.4;
				ring.alpha = 0;

				const { timeline: tl, hit } = page.enter({ delay: 0.05, heat: 0.5, tint: PAL.ember2 });
				tl.set(title, { alpha: 1 }, hit + 0.1)
					.fromTo(title.scale, { x: 2.4, y: 2.4 }, { x: 0.94, y: 0.94, duration: 0.16, ease: 'power3.in' }, hit + 0.1)
					.call(
						() => {
							page.sparks.burst(0, -262, 40, { speed: 800, tint: PAL.ember2, size: 30, life: 1, spreadX: 340, spreadY: 30, up: 120 });
							anim.shake(page.jolt, { intensity: 9, duration: 0.4 });
						},
						[],
						hit + 0.26,
					)
					.to(title.scale, { x: 1, y: 1, duration: 0.6, ease: EASE.settle }, hit + 0.26)
					.to(view, { title: 1, duration: 0.3 }, hit + 0.26)
					.fromTo(amountBox, { alpha: 0 }, { alpha: 1, duration: 0.2, ease: EASE.out }, hit + 0.34)
					.fromTo(amountBox.scale, { x: 0.5, y: 0.5 }, { x: 1, y: 1, duration: 0.4, ease: EASE.pop }, hit + 0.34)
					.call(
						() => {
							stage = 'count';
							pressable = true;
							if (skipCountUp || total <= 0) return stamp();
							// the count: quick off the mark, a long landing; tier words on the way
							const seconds = 2.2 + 0.5 * (finalLevel + 1);
							countTl = anim.timeline({ skippable: false });
							countTl
								.to(view, {
									value: total,
									duration: seconds,
									ease: 'power2.inOut',
									onUpdate: () => {
										write();
										const alias = tierAt(view.value);
										if (alias) showTier(alias);
									},
								})
								.call(stamp);
						},
						[],
						hit + 0.6,
					);
			}),
	});
	onDestroy(() => resolve());
</script>

<MainContainer>
	<Mount object={page.root} />
</MainContainer>
{#if pressable}
	<Press onpress={press} hideText={!prompting} promptAfter={0.4} armAfter={250} />
{/if}
