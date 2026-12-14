<script lang="ts">
	// The tumble-win readout: the running win of this spin on its forged plaque, stepping up on every
	// tumble (Stake rule: the payout must update incrementally). Spot: LAYOUTS[..].tumbleWin.
	//   tumbleWinAmountShow / Hide / Reset / Update { amount } (book amount: hundredths of the bet)
	// Each step rolls the digits up and lands with a hit: the number punches, the plaque kicks,
	// sparks fly. When the win ran over lit embers ('winPopShow' carries the multiplier of each way)
	// the multiplier is stamped on the plaque's corner first, white-hot, and the count runs from it.
	import * as PIXI from 'pixi.js';
	import { bookEventAmountToCurrencyString } from 'utils-shared/amount';

	import { getContext } from '../../../game/context';
	import { createAnim, EASE, SPRING, type Timeline } from '../anim';
	import { LAYOUTS, type LayoutType } from '../layout';
	import { PAL } from '../palette';
	import Mount from './Mount.svelte';
	import { GlyphLine, GLYPHS_MULT, GLYPHS_NUM, Particles, spr } from './kit';

	const context = getContext();
	const anim = createAnim();

	const root = new PIXI.Container();
	const plate = new PIXI.Container();
	const glow = spr('fx_glow.png', { add: true, tint: PAL.ember1, alpha: 0, width: 1050, height: 620 });
	const panel = spr('ui_panel.png');
	const title = spr('type_label_win.png', { y: -66, scale: 0.92 });
	const value = new GlyphLine(GLYPHS_NUM);
	value.root.position.set(0, 34);
	const chip = new PIXI.Container();
	const chipGlow = spr('fx_glow.png', { add: true, tint: PAL.ember2, alpha: 0.9, width: 300, height: 240 });
	const chipText = new GlyphLine(GLYPHS_MULT);
	chip.addChild(chipGlow, chipText.root);
	chip.position.set(150, -104);
	chip.scale.set(0);
	const sparks = new Particles(70);
	plate.addChild(glow, panel, title, value.root, chip);
	root.addChild(plate, sparks.root);
	root.visible = false;

	$effect(() => {
		const spot = LAYOUTS[context.stateLayoutDerived.layoutType() as LayoutType].tumbleWin;
		root.position.set(spot.x, spot.y);
		root.scale.set(spot.scale);
	});

	const view = { shown: 0, value: 0, punch: 1 };
	let target = 0;
	let pendingMult = 1;
	let showTl: Timeline | null = null;
	let countTl: Timeline | null = null;
	let chipTl: Timeline | null = null;
	const write = (roll = true) => {
		value.set(bookEventAmountToCurrencyString(view.value), roll);
		value.root.scale.set(value.fit(92, 410) * view.punch);
	};
	const multText = (mult: number) => `x${mult >= 10 || Math.abs(mult - Math.round(mult)) < 0.05 ? Math.round(mult) : mult.toFixed(1)}`;
	anim.tick((dt) => {
		root.visible = view.shown > 0.001;
		if (!root.visible) return;
		plate.scale.set(0.7 + 0.3 * view.shown);
		plate.alpha = Math.min(1, view.shown * 1.4);
		value.update(dt);
		if (sparks.count) sparks.update(dt);
	});
	const show = (to: number) => {
		if (showTl) anim.kill(showTl);
		showTl = anim.timeline({ skippable: false }).to(view, to ? { shown: 1, ...SPRING.pop } : { shown: 0, duration: 0.22, ease: EASE.in });
	};

	context.eventEmitter.subscribeOnMount({
		winPopShow: ({ wins }) => {
			pendingMult = Math.max(1, ...(wins ?? []).map((win) => win.mult ?? 1));
		},
		tumbleWinAmountShow: () => view.shown < 1 && show(1),
		tumbleWinAmountHide: () => {
			show(0);
			pendingMult = 1;
		},
		tumbleWinAmountReset: () => {
			if (countTl) anim.kill(countTl);
			view.value = target = 0;
			write(false);
		},
		tumbleWinAmountUpdate: ({ amount }) => {
			const from = target;
			target = amount;
			const mult = pendingMult;
			pendingMult = 1;
			if (countTl) anim.kill(countTl);
			const hot = mult > 1.001;
			const lead = hot ? 0.24 : 0;
			if (hot) {
				// the ember multiplier is stamped on the corner, then the count runs
				chipText.set(multText(mult));
				chipText.root.scale.set(Math.min(0.62, 250 / Math.max(1, chipText.width)));
				if (chipTl) anim.kill(chipTl);
				chipTl = anim.timeline({ skippable: false });
				chipTl
					.fromTo(chip.scale, { x: 2.2, y: 2.2 }, { x: 1, y: 1, duration: 0.2, ease: 'power3.in' })
					.fromTo(chip, { alpha: 0, rotation: 0.3 }, { alpha: 1, rotation: 0.1, duration: 0.2, ease: EASE.out }, 0)
					.call(() => sparks.burst(chip.x, chip.y, 16, { speed: 460, tint: PAL.white, size: 22, life: 0.6 }))
					.to(chip.scale, { x: 1.12, y: 1.12, duration: 0.12, ease: EASE.out })
					.to(chip.scale, { x: 1, y: 1, duration: 0.4, ease: EASE.settle })
					.to(chip.scale, { x: 0, y: 0, duration: 0.2, ease: EASE.anticipate }, '+=0.75');
			}
			view.value = from;
			countTl = anim.timeline({ skippable: false });
			countTl
				.to(view, { value: amount, duration: 0.45, ease: EASE.outSoft, onUpdate: () => write() }, lead)
				// the hit: at the start of the roll the plaque takes the blow
				.fromTo(view, { punch: 1.3 }, { punch: 1, duration: 0.5, ease: EASE.settle, immediateRender: false }, lead)
				.fromTo(plate, { y: 10 }, { y: 0, duration: 0.45, ease: EASE.settle, immediateRender: false }, lead)
				.fromTo(glow, { alpha: hot ? 1 : 0.7 }, { alpha: 0.18, duration: 0.7, ease: EASE.outSoft, immediateRender: false }, lead)
				.call(() => sparks.burst(0, 34, hot ? 22 : 12, { speed: 420, tint: hot ? PAL.white : PAL.ember3, size: 22, life: 0.6, spreadX: 130 }), [], lead)
				.call(() => {
					view.value = amount;
					write(false);
				});
			glow.tint = hot ? PAL.ember2 : PAL.ember1;
		},
	});
	write(false);
</script>

<Mount object={root} />
