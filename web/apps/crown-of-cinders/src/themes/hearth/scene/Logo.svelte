<script lang="ts">
	// THE GAME LOGO at its spot of the layout (../layout.ts): the stacked lockup (logo, 1024 x 640)
	// or the one-line lockup (logoWide, 1600 x 400), each with its additive glow pass on top.
	//   idle      the glow breathes slowly with a firelight shiver; the logo floats a few units
	//   reacts    to the beats of the hall (hall.pulse: scatter landings, ember steps, big wins):
	//             the glow jumps and the logo swells a touch, then settles on a spring
	//   trigger   free spins triggered: it pulls in, punches out with a flare and rings down
	//   feature   in free spins the glow burns hotter, by feature tier (hall.heat)
	// It arrives with a settle when the game opens. Main-area units; it never leaves its spot, so it
	// cannot reach the board or the bar. No filters: two sprites and one round glow.
	import * as PIXI from 'pixi.js';

	import { getContextParent } from 'pixi-svelte';

	import { getContext } from '../../../game/context';
	import { createAnim, createSpring, EASE } from '../anim';
	import { LAYOUTS, type LayoutType } from '../layout';
	import { PAL } from '../palette';
	import { hall, flicker } from './hall';

	const context = getContext();
	const anim = createAnim();
	const texture = (key: string) => (context.stateApp.loadedAssets?.[key] ?? PIXI.Texture.EMPTY) as PIXI.Texture;

	const root = new PIXI.Container();
	const make = (add: boolean) => {
		const item = new PIXI.Sprite();
		item.anchor.set(0.5);
		if (add) item.blendMode = 'add';
		root.addChild(item);
		return item;
	};
	const halo = make(true);
	const face = make(false);
	const glow = make(true);
	halo.tint = PAL.ember1;
	root.eventMode = 'none';

	const view = { arrive: 0, punch: 0, flare: 0 };
	anim.timeline({ skippable: false }).to(view, { arrive: 1, duration: 0.9, ease: EASE.out, delay: 0.25 });
	const swell = createSpring(170, 11, 0);
	let lastPulse = 0;

	context.eventEmitter.subscribeOnMount({
		stagePose: ({ name }) => {
			if (name !== 'trigger') return;
			// anticipation -> action -> settle
			anim
				.timeline()
				.to(view, { punch: -0.07, duration: 0.22, ease: EASE.outSoft })
				.to(view, { punch: 0.16, flare: 1, duration: 0.16, ease: EASE.out })
				.to(view, { punch: 0, duration: 1.1, ease: EASE.settle })
				.to(view, { flare: 0, duration: 1.3, ease: EASE.outSoft }, '<');
		},
	});

	getContextParent().addToParent(root);

	let seen = '';
	anim.tick((_, __, real) => {
		const spot = LAYOUTS[context.stateLayoutDerived.layoutType() as LayoutType].logo;
		const key = spot.wide ? 'logoWide' : 'logo';
		if (seen !== key && context.stateApp.loadedAssets?.[key]) {
			seen = key;
			face.texture = texture(key);
			glow.texture = texture(`${key}Glow`);
			halo.texture = texture('fx_glow.png');
		}
		const time = hall.time;
		// a beat of the hall kicks the spring once, on its rising edge
		if (hall.pulse > lastPulse + 0.05) swell.kick(hall.pulse * 0.55);
		lastPulse = hall.pulse;
		const bump = swell.step(0, real);
		const hot = hall.fire * hall.heat;
		const breath = 0.5 + 0.5 * Math.sin(time * 1.4);
		const size = spot.scale * (0.9 + 0.1 * view.arrive) * (1 + view.punch + bump * 0.06 + 0.008 * Math.sin(time * 0.9));
		root.position.set(spot.x, spot.y + (1 - view.arrive) * -18 + 2.5 * Math.sin(time * 0.7));
		root.scale.set(size);
		root.alpha = Math.min(1, view.arrive * 1.5);
		glow.alpha = Math.min(1, 0.22 + 0.3 * breath + 0.1 * flicker(time, 4) + 0.3 * hot + 0.5 * Math.min(1, hall.pulse) + view.flare);
		const width = spot.wide ? 1600 : 1024;
		const height = spot.wide ? 400 : 640;
		halo.width = width * (1.5 + 0.3 * view.flare);
		halo.height = height * (1.5 + 0.3 * view.flare);
		halo.alpha = Math.min(0.9, 0.1 + 0.06 * breath + 0.14 * hot + 0.25 * Math.min(1, hall.pulse) + 0.6 * view.flare);
	});
</script>
