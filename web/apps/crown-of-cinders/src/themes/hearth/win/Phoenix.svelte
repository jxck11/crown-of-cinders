<script lang="ts">
	// 'phoenixFlash' { positions }: THE PHOENIX RISES (free spins). The hero moment, about 1.9 s:
	//   0.00  anticipation  the hall darkens, light is drawn into the Phoenix's cell
	//   0.26  action        it bursts: the golden bird tears up out of the cell and two wings of
	//                       fire unfold across the whole board, feather by feather, and beat down
	//   0.45  the doubling  (the logic doubles every ember here) a wave of flares runs out from the
	//                       Phoenix over every cell, the screen pulses with light, the board jolts
	//   0.75  settle        the wings lift and thin out, embers rain upward, the dark lifts
	// Not awaited: the round moves on after 0.9 s and the tail plays over the start of the tumble.
	// Board units inside <BoardContainer>; the washes are window-sized.
	import * as PIXI from 'pixi.js';
	import { MainContainer } from 'components-layout';

	import { getContext } from '../../../game/context';
	import BoardContainer from '../../../components/BoardContainer.svelte';
	import { createAnim, EASE } from '../anim';
	import { BOARD_UNITS, CELL, cellCentre } from '../layout';
	import { PAL } from '../palette';
	import Mount from './Mount.svelte';
	import { Flames, Particles, burstTextures, rand, spr, wash } from './kit';

	const context = getContext();
	const anim = createAnim();

	const dark = wash(PAL.night);
	const light = wash(0xff9a3a, true);
	const screen = new PIXI.Container();
	screen.addChild(dark);
	const over = new PIXI.Container();
	over.addChild(light);

	const root = new PIXI.Container(); // board units
	const gather = spr('fx_glow.png', { add: true, tint: PAL.ember3, alpha: 0 });
	const gatherRing = spr('fx_ring.png', { add: true, tint: PAL.white, alpha: 0 });
	const flares = new PIXI.Container();
	const bird = new PIXI.Container(); // at the Phoenix's cell
	const flames = new Flames();
	const body = spr('sym_P.png', { alpha: 0 });
	const core = spr('fx_glow.png', { add: true, tint: PAL.white, alpha: 0 });
	const rays = spr('fx_bigwin_rays.png', { add: true, tint: 0xffd890, alpha: 0 });
	const ring = spr('fx_ring.png', { add: true, tint: 0xffe2b0, alpha: 0 });
	const sparks = new Particles(260);
	const FEATHERS = 9;
	const wings = [-1, 1].map((side) => {
		const wing = new PIXI.Container();
		const feathers = Array.from({ length: FEATHERS }, (_, index) => {
			// along a spine that runs out and up from the body; the feathers fan from upright to outward
			const angle = side * (0.2 + index * 0.15);
			const length = 1.5 + 1.25 * Math.sin(((index + 1) / FEATHERS) * Math.PI) - index * 0.04;
			const sprite = flames.add(side * (34 + index * 35), -index * 15 + index * index * 1.7, 0, { rotation: angle, tint: index < 3 ? 0xffe2a8 : index < 6 ? 0xffa850 : 0xff6a28, alpha: 0.78 - index * 0.03, flip: side < 0 });
			wing.addChild(sprite);
			return { sprite, length, grow: 0, side };
		});
		return { wing, feathers, side };
	});
	bird.addChild(rays, ...wings.map((item) => item.wing), body, core);
	root.addChild(gather, gatherRing, flares, bird, ring, sparks.root);
	root.visible = false;
	screen.visible = false;
	over.visible = false;

	$effect(() => {
		const canvas = context.stateLayoutDerived.canvasSizes();
		[dark, light].forEach((sprite) => {
			sprite.width = canvas.width;
			sprite.height = canvas.height;
		});
	});

	const state = { on: false, rise: 0, bodyScale: 1 };
	anim.tick((dt, time) => {
		if (!state.on) return;
		flames.update(dt);
		wings.forEach(({ feathers }) =>
			feathers.forEach((feather, index) => {
				const lick = 1 + 0.07 * Math.sin(time * 9 + index * 1.3);
				const size = feather.length * feather.grow * lick;
				feather.sprite.scale.set(size * 0.55 * (feather.side < 0 ? -1 : 1), size);
			}),
		);
		rays.rotation += dt * 0.5;
		if (sparks.count) sparks.update(dt);
	});

	// one cell answers the Phoenix: a burn-up burst and a few sparks
	const flare = (x: number, y: number, delay: number, origin: boolean) => {
		const sprite = spr(burstTextures()[0], { add: true, tint: 0xffb468, x, y, scale: origin ? 1.2 : 0.82, alpha: 0 });
		flares.addChild(sprite);
		const frame = { index: 0 };
		anim
			.timeline({ delay })
			.set(sprite, { alpha: 0.85 })
			.to(frame, { index: 11, duration: 0.42, ease: 'none', onUpdate: () => (sprite.texture = burstTextures()[Math.round(frame.index)]) })
			.to(sprite.scale, { x: sprite.scale.x * 1.25, y: sprite.scale.y * 1.25, duration: 0.42, ease: EASE.out }, 0)
			.call(() => sparks.burst(x, y, 3, { speed: 260, tint: PAL.ember3, size: 18, life: 0.6, up: 160, gravity: 200 }), [], 0.04)
			.call(() => sprite.destroy());
	};

	context.eventEmitter.subscribeOnMount({
		phoenixFlash: ({ positions }) => {
			const cells = positions.length ? positions : [{ reel: 2, row: 3 }];
			const origin = cellCentre(cells[0].reel, cells[0].row - 1);
			anim.skip(); // a second Phoenix on the heels of the first starts clean
			flares.removeChildren().forEach((child) => child.destroy());
			state.on = true;
			root.visible = screen.visible = over.visible = true;
			bird.position.set(origin.x, origin.y);
			bird.alpha = 1;
			bird.scale.set(1);
			gather.position.set(origin.x, origin.y);
			gatherRing.position.set(origin.x, origin.y);
			ring.position.set(origin.x, origin.y);
			body.position.set(0, 0);
			wings.forEach(({ wing, feathers, side }) => {
				wing.rotation = -side * 1.1;
				wing.position.set(0, 0);
				wing.alpha = 1;
				feathers.forEach((feather) => (feather.grow = 0));
			});
			const burst = 0.26;
			const double = 0.45;
			const tl = anim.timeline();
			// anticipation: dark, light drawn in
			tl.fromTo(dark, { alpha: 0 }, { alpha: 0.5, duration: 0.24, ease: EASE.outSoft }, 0)
				.fromTo(gather, { alpha: 0 }, { alpha: 0.9, duration: 0.24, ease: EASE.in }, 0)
				.fromTo(gather.scale, { x: 4.4, y: 4.4 }, { x: 0.5, y: 0.5, duration: 0.26, ease: 'power2.in' }, 0)
				.fromTo(gatherRing, { alpha: 0 }, { alpha: 0.9, duration: 0.2, ease: EASE.in }, 0.04)
				.fromTo(gatherRing.scale, { x: 2.6, y: 2.6 }, { x: 0.1, y: 0.1, duration: 0.22, ease: 'power2.in' }, 0.04)
				.set([gather, gatherRing], { alpha: 0 }, burst)
				// action: the burst
				.call(
					() => {
						sparks.burst(origin.x, origin.y, 60, { speed: 900, tint: PAL.white, size: 30, life: 1, up: 200, gravity: 300 });
						anim.shake(context.stateGame.shake, { intensity: 9, duration: 0.3 });
					},
					[],
					burst,
				)
				.fromTo(light, { alpha: 0.35 }, { alpha: 0.08, duration: 0.2, ease: EASE.outSoft, immediateRender: false }, burst)
				.fromTo(core, { alpha: 0.9 }, { alpha: 0.35, duration: 0.5, ease: EASE.outSoft, immediateRender: false }, burst)
				.fromTo(core.scale, { x: 0.4, y: 0.4 }, { x: 1.9, y: 1.9, duration: 0.3, ease: EASE.out, immediateRender: false }, burst)
				.fromTo(rays, { alpha: 0 }, { alpha: 0.55, duration: 0.2, ease: EASE.out, immediateRender: false }, burst)
				.fromTo(rays.scale, { x: 0.3, y: 0.3 }, { x: 2.3, y: 2.3, duration: 0.5, ease: EASE.out, immediateRender: false }, burst)
				.fromTo(ring, { alpha: 1 }, { alpha: 0, duration: 0.7, ease: EASE.outSoft, immediateRender: false }, burst)
				.fromTo(ring.scale, { x: 0.3, y: 0.3 }, { x: 7.5, y: 7.5, duration: 0.7, ease: EASE.out, immediateRender: false }, burst)
				// the bird tears up out of the cell
				.fromTo(body, { alpha: 0 }, { alpha: 1, duration: 0.08, immediateRender: false }, burst)
				.fromTo(body.scale, { x: 0.8, y: 0.8 }, { x: 2.1, y: 2.1, duration: 0.5, ease: EASE.pop, immediateRender: false }, burst)
				.to(body, { y: -70, duration: 0.5, ease: EASE.out }, burst);
			// the wings unfold, feather by feather, and beat down
			wings.forEach(({ wing, feathers, side }) => {
				feathers.forEach((feather, index) => tl.to(feather, { grow: 1, duration: 0.34, ease: 'back.out(1.8)' }, burst + 0.02 + index * 0.026));
				tl.to(wing, { rotation: side * 0.3, duration: 0.42, ease: 'power3.out' }, burst)
					// settle: one slow beat upward as it leaves
					.to(wing, { rotation: -side * 0.42, duration: 0.95, ease: EASE.inOut }, burst + 0.5);
				feathers.forEach((feather, index) => tl.to(feather, { grow: 0, duration: 0.45, ease: EASE.in }, burst + 0.8 + (FEATHERS - index) * 0.03));
			});
			// the doubling: a wave of flares over every cell, out from the Phoenix
			for (let reel = 0; reel < BOARD_UNITS.width / CELL; reel += 1) {
				for (let row = 0; row < BOARD_UNITS.height / CELL; row += 1) {
					const centre = cellCentre(reel, row);
					const distance = Math.hypot(centre.x - origin.x, centre.y - origin.y) / CELL;
					flare(centre.x, centre.y, double - 0.05 + distance * 0.05, distance < 0.1);
				}
			}
			tl.call(
				() => {
					anim.shake(context.stateGame.shake, { intensity: 14, duration: 0.55 });
					for (let index = 0; index < 50; index += 1) {
						sparks.spawn({ key: Math.random() < 0.6 ? 'fx_ember_dot.png' : 'fx_spark.png', x: rand(0, BOARD_UNITS.width), y: rand(60, BOARD_UNITS.height), vx: rand(-40, 40), vy: rand(-420, -160), gravity: -60, drag: 0.4, life: rand(0.9, 1.6), size: rand(12, 28), tint: PAL.ember3, sway: 50, delay: rand(0, 0.3), fadeIn: 0.1 });
					}
				},
				[],
				double,
			)
				.fromTo(light, { alpha: 0.42 }, { alpha: 0, duration: 0.8, ease: EASE.outSoft, immediateRender: false }, double)
				// settle: it lifts away, the dark goes
				.to(bird, { y: origin.y - 190, duration: 1.1, ease: EASE.inOut }, burst + 0.45)
				.to(body, { alpha: 0, duration: 0.6, ease: EASE.in }, burst + 0.8)
				.to(body.scale, { x: 2.7, y: 2.7, duration: 0.9, ease: EASE.in }, burst + 0.6)
				.to([core, rays], { alpha: 0, duration: 0.7, ease: EASE.inOut }, burst + 0.75)
				.to(dark, { alpha: 0, duration: 0.7, ease: EASE.inOut }, burst + 0.85)
				.call(
					() => {
						state.on = false;
						root.visible = screen.visible = over.visible = false;
						sparks.clear();
					},
					[],
					1.95,
				);
		},
	});
</script>

<Mount object={screen} />
<MainContainer>
	<BoardContainer>
		<Mount object={root} />
	</BoardContainer>
</MainContainer>
<Mount object={over} />
