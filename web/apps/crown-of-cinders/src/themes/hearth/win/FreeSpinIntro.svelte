<script lang="ts">
	// The free-spins intro page. It appears while the transition still covers the screen; the world
	// behind is already relit.
	//   freeSpinIntroShow / Hide
	//   freeSpinIntroUpdate (AWAITED) { totalFreeSpins, feature }
	// The forged plaque falls into the fire, the feature's name is hammered onto its head, the
	// feature's emblems flare up either side, the number of spins counts in and is stamped, then the
	// line that says what the feature does. Press / Space (after the stamp) or 6 s (3 s in autoplay)
	// sends it away; the handler resolves when it has left.
	import { onDestroy } from 'svelte';
	import * as PIXI from 'pixi.js';
	import { MainContainer } from 'components-layout';
	import { THEME } from '$theme';

	import { getContext } from '../../../game/context';
	import type { FeatureName } from '../../../game/types';
	import Press from '../ui/Press.svelte';
	import { createAnim, EASE } from '../anim';
	import { PAL } from '../palette';
	import Mount from './Mount.svelte';
	import { GlyphLine, GLYPHS_NUM, isAuto, spr, tex, words } from './kit';
	import { createPage } from './page';

	const context = getContext();
	const anim = createAnim();
	const page = createPage(anim);

	const FEATURE: Record<FeatureName, { heat: number; tint: number; emblem: string; glow: number }> = {
		rebirth: { heat: 0.45, tint: PAL.ember2, emblem: 'sym_S.png', glow: PAL.ember1 },
		inferno: { heat: 0.8, tint: 0xff7a2a, emblem: 'sym_S.png', glow: 0xff5a14 },
		phoenix: { heat: 1, tint: 0xffe0a0, emblem: 'sym_P.png', glow: PAL.ember3 },
	};

	const title = spr('type_feature_rebirth.png', { y: -262 });
	const titleGlow = spr('fx_glow.png', { add: true, tint: PAL.ember1, alpha: 0, y: -262, width: 1150, height: 330 });
	const number = new GlyphLine(GLYPHS_NUM);
	const numberBox = new PIXI.Container();
	const numberGlow = spr('fx_glow.png', { add: true, tint: PAL.ember2, alpha: 0, width: 520, height: 420 });
	const ring = spr('fx_ring.png', { add: true, tint: PAL.ember3, alpha: 0 });
	numberBox.addChild(numberGlow, ring, number.root);
	numberBox.position.set(0, -66);
	const label = spr('type_free_spins.png', { y: 100, scale: 0.6 });
	const line = words('', 30, 0xe8dcc4, 900);
	line.position.set(0, 226);
	const emblems = [-1, 1].map((side) => {
		const box = new PIXI.Container();
		const glow = spr('fx_glow.png', { add: true, tint: PAL.ember1, alpha: 0.7, width: 420, height: 420 });
		const art = spr('sym_S.png', { scale: 1.02 });
		box.addChild(glow, art);
		box.position.set(side * 352, -50);
		return { box, glow, art, side };
	});
	page.body.addChild(titleGlow, ...emblems.map((item) => item.box), numberBox, label, line, title);

	$effect(() => {
		page.layout(context.stateLayoutDerived.mainLayout(), context.stateLayoutDerived.canvasSizes(), context.stateLayoutDerived.layoutType() === 'portrait');
	});
	anim.tick((dt, time) => {
		if (!page.root.visible) return;
		page.update(dt);
		number.update(dt);
		// the emblems hover in the heat
		emblems.forEach((item) => {
			item.art.y = Math.sin(time * 2.1 + item.side) * 6;
			item.glow.alpha = 0.55 + 0.2 * Math.sin(time * 4.3 + item.side * 2);
		});
		titleGlow.alpha = shown.title * (0.5 + 0.15 * Math.sin(time * 3.4));
	});

	const shown = { title: 0 };
	let pressable = $state(false);
	let leaving = false;
	let resolve = () => {};
	let autoTl: ReturnType<typeof anim.timeline> | null = null;

	const leave = async () => {
		if (leaving || !pressable) return;
		leaving = true;
		pressable = false;
		if (autoTl) anim.kill(autoTl);
		await page.exit();
		resolve();
	};

	context.eventEmitter.subscribeOnMount({
		freeSpinIntroShow: () => {},
		freeSpinIntroHide: () => page.hide(),
		freeSpinIntroUpdate: ({ totalFreeSpins, feature }) =>
			new Promise<void>((done) => {
				resolve = done;
				leaving = false;
				const look = FEATURE[feature] ?? FEATURE.rebirth;
				title.texture = tex(`type_feature_${feature}.png`);
				titleGlow.tint = look.glow;
				line.text = THEME.featureLines[feature];
				emblems.forEach((item) => {
					item.art.texture = tex(look.emblem);
					item.glow.tint = look.glow;
					item.box.scale.set(0);
				});
				number.set('0');
				number.root.scale.set(0);
				[title, label, line].forEach((node) => (node.alpha = 0));
				numberGlow.alpha = 0;
				ring.alpha = 0;
				shown.title = 0;

				// the wipe is still clearing: the plaque comes down as it opens
				const { timeline: tl, hit } = page.enter({ delay: 0.3, heat: look.heat, tint: look.tint });
				const count = { value: 0 };
				const numberScale = () => number.fit(210, 420);
				const stampAt = hit + 0.38 + 0.55;
				// the name is hammered on
				tl.set(title, { alpha: 1 }, hit + 0.1)
					.fromTo(title.scale, { x: 2.4, y: 2.4 }, { x: 0.94, y: 0.94, duration: 0.16, ease: 'power3.in' }, hit + 0.1)
					.call(
						() => {
							page.sparks.burst(0, -262, 44, { speed: 820, tint: look.tint, size: 30, life: 1, spreadX: 380, spreadY: 30, up: 120 });
							anim.shake(page.jolt, { intensity: 10, duration: 0.4 });
							page.flash(0.14, 0.3);
						},
						[],
						hit + 0.26,
					)
					.to(title.scale, { x: 1, y: 1, duration: 0.6, ease: EASE.settle }, hit + 0.26)
					.to(shown, { title: 1, duration: 0.3, ease: EASE.out }, hit + 0.26);
				// the emblems flare up, one after the other
				emblems.forEach((item, index) => {
					tl.to(item.box.scale, { x: 1, y: 1, duration: 0.5, ease: EASE.pop }, hit + 0.34 + index * 0.1).fromTo(item.box, { rotation: -0.3 * item.side }, { rotation: 0, duration: 0.7, ease: EASE.settle }, hit + 0.34 + index * 0.1);
				});
				// the spins count in and are stamped
				tl.fromTo(number.root.scale, { x: 0, y: 0 }, { x: numberScale() * 0.8, y: numberScale() * 0.8, duration: 0.2, ease: EASE.out, immediateRender: false }, hit + 0.38)
					.to(
						count,
						{
							value: totalFreeSpins,
							duration: 0.5,
							ease: EASE.outSoft,
							onUpdate: () => {
								number.set(`${Math.round(count.value)}`, true);
							},
						},
						hit + 0.42,
					)
					.call(
						() => {
							number.set(`${totalFreeSpins}`);
							page.sparks.burst(0, -66, 36, { speed: 700, tint: PAL.ember3, size: 28, life: 0.9, spreadX: 90, spreadY: 50 });
							anim.shake(page.jolt, { intensity: 7, duration: 0.3 });
							pressable = true;
						},
						[],
						stampAt,
					)
					.fromTo(number.root.scale, { x: numberScale() * 1.5, y: numberScale() * 1.5 }, { x: numberScale(), y: numberScale(), duration: 0.6, ease: EASE.settle, immediateRender: false }, stampAt)
					.fromTo(numberGlow, { alpha: 1 }, { alpha: 0.5, duration: 0.7, ease: EASE.outSoft, immediateRender: false }, stampAt)
					.fromTo(ring, { alpha: 1 }, { alpha: 0, duration: 0.55, ease: EASE.outSoft, immediateRender: false }, stampAt)
					.fromTo(ring.scale, { x: 0.5, y: 0.5 }, { x: 4.2, y: 3.2, duration: 0.55, ease: EASE.out }, stampAt)
					// FREE SPINS under it, then what the feature does
					.fromTo(label, { alpha: 0, y: 132 }, { alpha: 1, y: 100, duration: 0.35, ease: EASE.pop }, hit + 0.62)
					.fromTo(label.scale, { x: 0.4, y: 0.4 }, { x: 0.6, y: 0.6, duration: 0.35, ease: EASE.pop }, hit + 0.62)
					.fromTo(line, { alpha: 0, y: 246 }, { alpha: 1, y: 226, duration: 0.45, ease: EASE.out }, stampAt + 0.1);
				autoTl = anim.timeline({ skippable: false }).call(() => void leave(), [], isAuto() ? 3.2 : 6.5);
			}),
	});
	onDestroy(() => resolve());
</script>

<MainContainer>
	<Mount object={page.root} />
</MainContainer>
{#if pressable}
	<Press onpress={() => void leave()} promptAfter={0.5} armAfter={250} />
{/if}
