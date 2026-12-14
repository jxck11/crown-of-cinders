<script lang="ts">
	// The free-spin counter on its forged plaque, at LAYOUTS[..].counter (free spins only).
	//   freeSpinCounterShow / Hide, freeSpinCounterUpdate { current?, total? }
	// The spin being played is the large molten numeral; "/ total" sits beside it in the bone set.
	// A new spin flips the numeral over (it folds flat, the next one snaps open past its size) with a
	// few sparks; added spins punch the total. On the last spin the plaque burns: LAST SPIN replaces
	// the title and the glow behind it beats.
	import * as PIXI from 'pixi.js';

	import { getContext } from '../../../game/context';
	import { createAnim, EASE, SPRING, type Timeline } from '../anim';
	import { LAYOUTS, type LayoutType } from '../layout';
	import { PAL, display } from '../palette';
	import Mount from './Mount.svelte';
	import { GlyphLine, GLYPHS_MED, GLYPHS_NUM, Particles, spr } from './kit';

	const context = getContext();
	const anim = createAnim();

	const root = new PIXI.Container();
	const plate = new PIXI.Container();
	const glow = spr('fx_glow.png', { add: true, tint: PAL.ember2, alpha: 0, width: 1150, height: 700 });
	const panel = spr('ui_panel.png');
	const title = spr('type_free_spins.png', { y: -66, scale: 0.3 });
	const last = new PIXI.Text({ text: 'LAST SPIN', style: { ...display(50, 0xffd27a), letterSpacing: 4 } });
	last.anchor.set(0.5);
	last.position.set(0, -68);
	last.visible = false;
	const row = new PIXI.Container();
	row.position.set(0, 34);
	const current = new GlyphLine(GLYPHS_NUM);
	const total = new GlyphLine(GLYPHS_MED, { tint: 0xfff0d0 });
	row.addChild(current.root, total.root);
	const sparks = new Particles(50);
	plate.addChild(glow, panel, title, last, row);
	root.addChild(plate, sparks.root);
	root.visible = false;

	$effect(() => {
		const spot = LAYOUTS[context.stateLayoutDerived.layoutType() as LayoutType].counter;
		root.position.set(spot.x, spot.y);
		root.scale.set(spot.scale);
	});

	const view = { shown: 0, flip: 1, punch: 1, totalPunch: 1, heat: 0 };
	const values = { current: 0, total: 0 };
	let showTl: Timeline | null = null;
	let flipTl: Timeline | null = null;
	const place = () => {
		current.set(`${values.current}`);
		total.set(`/ ${values.total}`);
		const big = 96 / GLYPHS_NUM.height;
		const small = 62 / GLYPHS_MED.height;
		const gap = 14;
		const width = current.width * big + gap + total.width * small;
		current.root.position.set(-width / 2 + (current.width * big) / 2, 0);
		total.root.position.set(width / 2 - (total.width * small) / 2, 10);
		current.root.scale.set(big * view.punch, big * view.punch * view.flip);
		total.root.scale.set(small * view.totalPunch);
		row.scale.set(Math.min(1, 400 / width));
	};
	anim.tick((_dt, time) => {
		root.visible = view.shown > 0.001;
		if (!root.visible) return;
		plate.scale.set(0.7 + 0.3 * view.shown);
		plate.alpha = Math.min(1, view.shown * 1.4);
		place();
		glow.alpha = view.heat * (0.55 + 0.3 * Math.sin(time * 5.2));
		if (sparks.count) sparks.update(_dt);
	});
	const setLast = (on: boolean) => {
		if (last.visible === on) return;
		last.visible = on;
		title.visible = !on;
		current.tint = on ? 0xfff2d8 : 0xffffff;
		anim.timeline({ skippable: false }).to(view, { heat: on ? 1 : 0, duration: 0.4, ease: EASE.out });
		if (on) {
			anim.timeline().fromTo(last.scale, { x: 1.7, y: 1.7 }, { x: 1, y: 1, duration: 0.45, ease: EASE.pop });
			sparks.burst(0, -66, 22, { speed: 460, tint: PAL.ember3, size: 22, life: 0.7, spreadX: 120 });
		}
	};

	context.eventEmitter.subscribeOnMount({
		freeSpinCounterShow: () => {
			if (view.shown >= 1) return;
			if (showTl) anim.kill(showTl);
			showTl = anim.timeline({ skippable: false }).to(view, { shown: 1, ...SPRING.pop });
		},
		freeSpinCounterHide: () => {
			if (showTl) anim.kill(showTl);
			showTl = anim
				.timeline({ skippable: false })
				.to(view, { shown: 0, duration: 0.22, ease: EASE.in })
				.call(() => setLast(false));
		},
		freeSpinCounterUpdate: (emitterEvent) => {
			if (emitterEvent.total !== undefined && emitterEvent.total !== values.total) {
				const grew = values.total > 0 && emitterEvent.total > values.total;
				values.total = emitterEvent.total;
				anim.timeline().fromTo(view, { totalPunch: grew ? 1.7 : 1.25 }, { totalPunch: 1, duration: 0.55, ease: EASE.settle });
				if (grew) {
					sparks.burst(90, 44, 20, { speed: 440, tint: PAL.ember3, size: 22, life: 0.7 });
					anim.timeline().fromTo(view, { heat: 1 }, { heat: values.current === values.total ? 1 : 0, duration: 0.8, ease: EASE.outSoft });
				}
			}
			if (emitterEvent.current !== undefined && emitterEvent.current !== values.current) {
				const next = emitterEvent.current;
				if (flipTl) anim.kill(flipTl);
				// folds flat, the next numeral snaps open past its size
				flipTl = anim.timeline({ skippable: false });
				flipTl
					.to(view, { flip: 0.04, duration: 0.09, ease: EASE.in })
					.call(() => {
						values.current = next;
						sparks.burst(current.root.x, 34, 8, { speed: 300, tint: PAL.ember3, size: 18, life: 0.5 });
					})
					.to(view, { flip: 1, duration: 0.4, ease: 'back.out(3.4)' })
					.fromTo(view, { punch: 1.25 }, { punch: 1, duration: 0.45, ease: EASE.settle, immediateRender: false }, 0.09);
			}
			const next = emitterEvent.current ?? values.current;
			setLast(next > 0 && next >= values.total);
		},
	});
</script>

<Mount object={root} />
