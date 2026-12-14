<script lang="ts">
	// Extra free spins were awarded.
	//   freeSpinRetriggerShow (AWAITED) { total }
	// Quick and loud, about 1.3 s: RETRIGGER is hammered in over the board, "+N" stamps under it with
	// FREE SPINS, a ring and sparks; then the lot shrinks and flies to the counter, which takes the
	// new total as it arrives. The stop button skips it. Resolves when it has gone.
	import * as PIXI from 'pixi.js';
	import { MainContainer } from 'components-layout';

	import { getContext } from '../../../game/context';
	import { createAnim, EASE } from '../anim';
	import { LAYOUTS, type LayoutType } from '../layout';
	import { PAL } from '../palette';
	import Mount from './Mount.svelte';
	import { GlyphLine, GLYPHS_NUM, Particles, spr } from './kit';

	const context = getContext();
	const anim = createAnim();

	const root = new PIXI.Container();
	const box = new PIXI.Container();
	const shade = spr('fx_glow.png', { tint: 0x000000, alpha: 0.7, width: 1300, height: 760 });
	const glow = spr('fx_glow.png', { add: true, tint: PAL.ember1, alpha: 0, width: 1200, height: 620 });
	const ring = spr('fx_ring.png', { add: true, tint: PAL.ember3, alpha: 0 });
	const word = spr('type_word_retrigger.png', { y: -92 });
	const plus = new GlyphLine(GLYPHS_NUM);
	const label = spr('type_free_spins.png', { scale: 0.42 });
	const lower = new PIXI.Container();
	lower.addChild(plus.root, label);
	lower.position.set(0, 62);
	const sparks = new Particles(110);
	box.addChild(shade, glow, ring, word, lower);
	root.addChild(box, sparks.root);
	root.visible = false;

	let known = 0;
	anim.tick((dt) => {
		if (!root.visible) return;
		if (sparks.count) sparks.update(dt);
	});

	context.eventEmitter.subscribeOnMount({
		freeSpinCounterUpdate: (emitterEvent) => {
			if (emitterEvent.total !== undefined) known = emitterEvent.total;
		},
		freeSpinRetriggerShow: async ({ total }) => {
			const added = Math.max(0, total - known);
			const main = context.stateLayoutDerived.mainLayout();
			const board = context.stateGameDerived.boardLayout();
			const type = context.stateLayoutDerived.layoutType() as LayoutType;
			const counter = LAYOUTS[type].counter;
			const size = Math.min(0.78, (main.width * 0.9) / 800) * (type === 'portrait' ? 0.95 : 1);
			root.visible = true;
			root.position.set(board.x, board.y);
			root.scale.set(size);
			box.position.set(0, 0);
			box.scale.set(1);
			box.alpha = 1;
			// "+N FREE SPINS" on one line, centred
			plus.set(added ? `+${added}` : `${total}`);
			const plusScale = 118 / GLYPHS_NUM.height;
			const width = plus.width * plusScale + 420;
			plus.root.scale.set(plusScale);
			plus.root.position.set(-width / 2 + (plus.width * plusScale) / 2, 0);
			label.position.set(width / 2 - 210, 4);
			const tl = anim.timeline();
			tl.fromTo(shade, { alpha: 0 }, { alpha: 0.7, duration: 0.15 }, 0)
				// the word is hammered in
				.fromTo(word, { alpha: 0 }, { alpha: 1, duration: 0.06 }, 0)
				.fromTo(word.scale, { x: 2.6, y: 2.6 }, { x: 0.92, y: 0.92, duration: 0.16, ease: 'power3.in' }, 0)
				.fromTo(word, { rotation: -0.08 }, { rotation: 0, duration: 0.16, ease: 'power2.in' }, 0)
				.call(
					() => {
						sparks.burst(0, -92, 46, { speed: 820, tint: PAL.ember3, size: 30, life: 0.9, spreadX: 300, spreadY: 30, up: 100 });
						anim.shake(context.stateGame.shake, { intensity: 9, duration: 0.35 });
					},
					[],
					0.16,
				)
				.to(word.scale, { x: 1, y: 1, duration: 0.5, ease: EASE.settle }, 0.16)
				.fromTo(glow, { alpha: 0 }, { alpha: 0.85, duration: 0.12, ease: EASE.out }, 0.14)
				.to(glow, { alpha: 0.45, duration: 0.5, ease: EASE.outSoft }, 0.26)
				.fromTo(ring, { alpha: 1 }, { alpha: 0, duration: 0.5, ease: EASE.outSoft }, 0.16)
				.fromTo(ring.scale, { x: 1, y: 0.6 }, { x: 7, y: 3.6, duration: 0.5, ease: EASE.out }, 0.16)
				// +N stamps under it
				.fromTo(lower, { alpha: 0 }, { alpha: 1, duration: 0.08 }, 0.26)
				.fromTo(lower.scale, { x: 0.3, y: 0.3 }, { x: 1, y: 1, duration: 0.34, ease: 'back.out(3)' }, 0.26)
				.call(() => sparks.burst(plus.root.x, 62, 26, { speed: 560, tint: PAL.white, size: 26, life: 0.7, spreadX: 60 }), [], 0.34)
				// off to the counter
				.to(box, { x: (counter.x - board.x) / size, y: (counter.y - board.y) / size, duration: 0.36, ease: EASE.anticipate }, 1.0)
				.to(box.scale, { x: 0.16, y: 0.16, duration: 0.36, ease: EASE.in }, 1.0)
				.to(box, { alpha: 0, duration: 0.12, ease: EASE.in }, 1.24);
			await anim.play(tl);
			root.visible = false;
			sparks.clear();
		},
		stopButtonClick: () => anim.skip(),
	});
</script>

<MainContainer>
	<Mount object={root} />
</MainContainer>
