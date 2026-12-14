<script lang="ts">
	// 'winPopShow': the amount of each winning way pops over the middle of its cells: a hard pop with
	// overshoot, a ring and sparks, a hold while the symbols celebrate, then it lifts away. Size and
	// heat follow the size of the win; a win that ran over lit embers carries its multiplier.
	// Not awaited. Board units, inside <BoardContainer>; book rows count the hidden top row.
	import * as PIXI from 'pixi.js';
	import { bookEventAmountToCurrencyString } from 'utils-shared/amount';

	import { getContext } from '../../../game/context';
	import BoardContainer from '../../../components/BoardContainer.svelte';
	import { createAnim, EASE } from '../anim';
	import { BOARD_UNITS, cellCentre } from '../layout';
	import { PAL } from '../palette';
	import Mount from './Mount.svelte';
	import { GlyphLine, GLYPHS_MULT, GLYPHS_NUM, Particles, clamp, spr } from './kit';

	const context = getContext();
	const anim = createAnim();
	const root = new PIXI.Container();
	const pops = new PIXI.Container();
	const sparks = new Particles(120);
	root.addChild(pops, sparks.root);
	anim.tick((dt) => sparks.count && sparks.update(dt));

	// how a win looks by its size in bets (book amounts are hundredths of the bet)
	const CLASSES = [
		{ height: 50, tint: 0xfff0d8, glow: PAL.ember1, glowAlpha: 0.5, sparks: 5, hold: 0.8, speed: 240 },
		{ height: 62, tint: 0xffffff, glow: PAL.ember2, glowAlpha: 0.7, sparks: 10, hold: 0.9, speed: 320 },
		{ height: 80, tint: 0xffffff, glow: PAL.ember3, glowAlpha: 0.95, sparks: 18, hold: 1.05, speed: 420 },
	] as const;
	const classOf = (amount: number) => CLASSES[amount >= 1000 ? 2 : amount >= 100 ? 1 : 0];
	const multText = (mult: number) => `x${mult >= 10 || Math.abs(mult - Math.round(mult)) < 0.05 ? Math.round(mult) : mult.toFixed(1)}`;
	const MARGIN = 34; // how far past the board a pop may reach (the bed's kerb)

	context.eventEmitter.subscribeOnMount({
		winPopShow: ({ amount, wins }) => {
			const list = wins?.length ? wins : [{ amount, positions: [], mult: 1 }];
			const laid = list.map((win) => {
				const centres = win.positions.map((position) => cellCentre(position.reel, position.row - 1));
				const look = classOf(win.amount);
				const line = new GlyphLine(GLYPHS_NUM, { tint: look.tint });
				line.set(bookEventAmountToCurrencyString(win.amount));
				const scale = line.fit(look.height, BOARD_UNITS.width * 0.8);
				const width = line.width * scale;
				const x = centres.length ? centres.reduce((sum, centre) => sum + centre.x, 0) / centres.length : BOARD_UNITS.width / 2;
				const y = centres.length ? centres.reduce((sum, centre) => sum + centre.y, 0) / centres.length : BOARD_UNITS.height / 2;
				return {
					win,
					look,
					line,
					scale,
					width,
					height: look.height * 0.8,
					x: clamp(x, width / 2 - MARGIN, BOARD_UNITS.width - width / 2 + MARGIN),
					y: clamp(y, 30, BOARD_UNITS.height - 30),
				};
			});
			// amounts of neighbouring ways must not sit on each other: push later ones down (or up at the edge)
			laid.sort((a, b) => a.y - b.y);
			for (let index = 1; index < laid.length; index += 1) {
				for (let other = 0; other < index; other += 1) {
					const a = laid[other];
					const b = laid[index];
					if (Math.abs(a.x - b.x) < (a.width + b.width) / 2 + 8 && Math.abs(a.y - b.y) < (a.height + b.height) / 2) b.y = a.y + (a.height + b.height) / 2 + 2;
				}
			}
			const over = Math.max(0, ...laid.map((item) => item.y + item.height / 2 - (BOARD_UNITS.height + 10)));
			laid.forEach((item) => (item.y -= over));

			laid.forEach((item, order) => {
				const { look, line } = item;
				const pop = new PIXI.Container();
				pop.position.set(item.x, item.y);
				const glow = spr('fx_glow.png', { add: true, tint: look.glow, alpha: 0, width: item.width * 1.7 + 60, height: look.height * 3.4 });
				// a pool of shadow keeps the gold readable over gold symbols
				const shade = spr('fx_glow.png', { tint: 0x000000, alpha: 0, width: item.width * 1.45 + 80, height: look.height * 2.7 });
				const ring = spr('fx_ring.png', { add: true, tint: look.glow, alpha: 0 });
				const body = new PIXI.Container();
				line.root.scale.set(item.scale);
				body.addChild(line.root);
				body.scale.set(0);
				let chip: PIXI.Container | null = null;
				const mult = item.win.mult ?? 1;
				if (mult > 1.001) {
					const text = new GlyphLine(GLYPHS_MULT);
					text.set(multText(mult));
					const chipScale = (look.height * 0.78) / GLYPHS_MULT.height;
					text.root.scale.set(chipScale);
					chip = new PIXI.Container();
					chip.addChild(text.root);
					// above the amount, kept on the board
					chip.position.set(clamp(item.width / 2 - 6, -item.x + 30, BOARD_UNITS.width - item.x - 30), -look.height * 0.72);
					if (item.y + chip.y < 10) chip.y = look.height * 0.72;
					chip.scale.set(0);
					chip.rotation = -0.12;
				}
				pop.addChild(shade, glow, ring, body);
				if (chip) pop.addChild(chip);
				pops.addChild(pop);

				const base = ((look.height * 2.2) / 256) * 0.3;
				ring.scale.set(base);
				const tl = anim.timeline({ delay: order * 0.09 });
				tl.call(() => sparks.burst(item.x, item.y, look.sparks, { speed: look.speed, tint: look.glow, size: 14 + look.height * 0.22, life: 0.6, spreadX: item.width * 0.3 }), [], 0.06)
					// action: slams out past its size, tilted, and rings down
					.fromTo(body.scale, { x: 0.2, y: 0.2 }, { x: 1.28, y: 1.28, duration: 0.13, ease: EASE.out }, 0)
					.fromTo(body, { rotation: -0.1, alpha: 0 }, { rotation: 0.02, alpha: 1, duration: 0.13, ease: EASE.out }, 0)
					.to(body.scale, { x: 1, y: 1, duration: 0.5, ease: EASE.settle }, 0.13)
					.to(body, { rotation: 0, duration: 0.4, ease: EASE.settle }, 0.13)
					.fromTo(shade, { alpha: 0 }, { alpha: 0.9, duration: 0.14, ease: EASE.out }, 0)
					.fromTo(glow, { alpha: 0 }, { alpha: look.glowAlpha, duration: 0.12, ease: EASE.out }, 0)
					.to(glow, { alpha: look.glowAlpha * 0.3, duration: 0.5, ease: EASE.outSoft }, 0.14)
					.fromTo(ring, { alpha: 0.9 }, { alpha: 0, duration: 0.42, ease: EASE.outSoft }, 0.04)
					.to(ring.scale, { x: base * 5.5, y: base * 4, duration: 0.42, ease: EASE.out }, 0.04);
				if (chip) {
					tl.to(chip.scale, { x: 1, y: 1, duration: 0.3, ease: 'back.out(3.2)' }, 0.2).to(chip, { rotation: 0.06, duration: 0.4, ease: EASE.settle }, 0.2);
				}
				// settle: a slow breath while it is read
				tl.to(body.scale, { x: 1.05, y: 1.05, duration: look.hold * 0.5, ease: EASE.breathe, yoyo: true, repeat: 1 }, 0.64);
				// leaves: lifts and thins out
				const out = 0.64 + look.hold;
				tl.to(pop, { y: item.y - 44, alpha: 0, duration: 0.3, ease: EASE.in }, out)
					.to(pop.scale, { x: 0.86, y: 0.86, duration: 0.3, ease: EASE.in }, out)
					.call(() => {
						pops.removeChild(pop);
						pop.destroy({ children: true });
					});
			});
		},
	});
</script>

<BoardContainer>
	<Mount object={root} />
</BoardContainer>
