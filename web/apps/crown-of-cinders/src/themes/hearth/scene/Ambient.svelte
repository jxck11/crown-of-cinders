<script lang="ts">
	// THE AIR OF THE HALL, never still. Mounted twice by the Scene over the whole window (and once by
	// the loading page):
	//   layer="back"   behind the board: far, small, slow, many
	//   layer="front"  in front of the board: near, large, soft, few; it thins out over the cells
	// Two populations share one pool per layer:
	//   ash    grey flakes sinking and tumbling in the cold hall (they thin out when the hearth roars)
	//   embers additive motes rising from the hearth: a few in the base game, a stream in free spins,
	//          a rush while the world relights (hall.surge) and on the beats of big moments (hall.pulse)
	// Depth: every particle has its own distance z (0 far .. 1 near) that sets size, speed, brightness
	// and how far a gust carries it, so the layers slide against each other. The state of the hall
	// (fire, surge, pulse, wind) is stepped by Background.svelte in ./hall.ts; this file only reads it.
	// 60 fps: plain pooled sprites, no filters, nothing allocated per frame; still while the tab is hidden.
	import * as PIXI from 'pixi.js';

	import { getContextParent } from 'pixi-svelte';

	import { getContext } from '../../../game/context';
	import { createAnim } from '../anim';
	import { PAL } from '../palette';
	import { hall, mix } from './hall';

	type Props = { layer: 'back' | 'front' };
	const props: Props = $props();
	const context = getContext();
	const anim = createAnim();
	const texture = (key: string) => (context.stateApp.loadedAssets?.[key] ?? PIXI.Texture.EMPTY) as PIXI.Texture;
	const front = props.layer === 'front';

	const ASH = front ? 12 : 34;
	const EMBERS = front ? 16 : 40;
	const ASH_FRAMES = ['fx_ash.png', 'fx_ash_1.png', 'fx_ash_2.png', 'fx_ash_3.png'];

	type Mote = {
		sprite: PIXI.Sprite;
		ember: boolean;
		dust: boolean; // ash only: a pale mote of dust that catches the light, instead of a dark flake
		x: number; // 0..1 across the window (may run a little past it)
		y: number; // 0..1 down the window
		z: number; // depth 0 far .. 1 near
		phase: number;
		spin: number;
		rank: number; // 0..1: embers with a high rank only fly when the fire is strong
		life: number; // embers: 0..1 through their flight
	};
	const root = new PIXI.Container();
	const ashLayer = new PIXI.Container();
	const emberLayer = new PIXI.Container();
	root.addChild(ashLayer, emberLayer);
	const motes: Mote[] = [];
	let made = false;
	const make = () => {
		made = true;
		for (let index = 0; index < ASH + EMBERS; index += 1) {
			const ember = index >= ASH;
			const dust = !ember && index % 5 < 3;
			const sprite = new PIXI.Sprite(texture(ember ? 'fx_ember_dot.png' : dust ? 'fx_glow.png' : ASH_FRAMES[index % 4]));
			sprite.anchor.set(0.5);
			if (ember || dust) sprite.blendMode = 'add';
			(ember ? emberLayer : ashLayer).addChild(sprite);
			motes.push({
				sprite,
				ember,
				dust,
				x: Math.random(),
				y: Math.random(),
				z: Math.random(),
				phase: Math.random() * 6.283,
				spin: (Math.random() - 0.5) * 1.6,
				rank: ember ? (index - ASH) / EMBERS : 0,
				life: Math.random(),
			});
		}
	};

	getContextParent().addToParent(root);

	anim.tick((_, __, real) => {
		if (typeof document !== 'undefined' && document.hidden) return;
		if (!made) {
			if (!context.stateApp.loadedAssets?.['fx_ember_dot.png']) return;
			make();
		}
		const { width, height } = context.stateLayoutDerived.canvasSizes();
		const unit = Math.min(width, height) / 800; // sizes follow the window
		const time = hall.time;
		const fire = hall.fire;
		const hot = fire * hall.heat;
		const beat = Math.min(1.5, hall.pulse);
		const rush = hall.surge * 2.6 + beat * 0.9;
		// how many embers fly: a few over the cold hearth, all of them when it roars
		const share = Math.min(1, 0.16 + 0.45 * hall.loading + 0.62 * hot + 0.5 * hall.surge + 0.3 * beat);
		const board = hall.board;
		// embers are born around the hearth mouth (the board) in the game, along the floor on the loading page
		const hearthX = (board.x + board.width / 2) / width;
		const spread = hall.loading > 0.5 ? 0.6 : Math.min(0.75, (board.width / width) * 0.75 + 0.25 * fire);

		for (const mote of motes) {
			const near = front ? 0.55 + 0.45 * mote.z : 0.25 + 0.4 * mote.z; // 0.25 far .. 1 near
			const sprite = mote.sprite;
			if (mote.ember) {
				if (mote.rank > share) {
					// resting: it leaves when its flight is over
					if (mote.life >= 1) {
						sprite.visible = false;
						continue;
					}
				}
				const rise = (0.07 + 0.11 * near) * (1 + 0.9 * hot + rush) * (0.7 + 0.6 * mote.rank);
				mote.life += real * rise * 0.95;
				mote.y -= real * rise;
				mote.x += real * (hall.wind * 0.16 * near + 0.018 * Math.sin(time * (1.1 + mote.spin) + mote.phase) + 0.012 * Math.sin(time * 2.9 + mote.phase * 2));
				if (mote.life >= 1 || mote.y < -0.05) {
					if (mote.rank > share) {
						mote.life = 1;
						sprite.visible = false;
						continue;
					}
					mote.life = 0;
					mote.z = Math.random();
					mote.x = hearthX + (Math.random() - 0.5) * spread * 2 * (0.5 + 0.5 * Math.random());
					mote.y = 0.72 + Math.random() * 0.34;
				}
				sprite.visible = true;
				const age = mote.life;
				const twinkle = 0.7 + 0.3 * Math.sin(time * (7 + mote.spin * 3) + mote.phase * 3);
				const size = (front ? 40 : 34) * near * unit * (1 - 0.45 * age) * (1 + 0.25 * hot);
				sprite.position.set(mote.x * width, mote.y * height);
				sprite.width = sprite.height = Math.max(1.5, size);
				sprite.tint = mix(PAL.ember3, PAL.ember1, age * 1.3);
				let alpha = Math.min(1, age * 7) * (1 - age * age) * twinkle * (front ? 1 : 0.95);
				// near embers stay off the symbols
				if (front) {
					const px = mote.x * width;
					const py = mote.y * height;
					if (px > board.x && px < board.x + board.width && py > board.y && py < board.y + board.height) alpha *= 0.3 + 0.4 * hall.surge;
				}
				sprite.alpha = alpha;
			} else {
				// ash: sinks, sways, tumbles; a gust carries the near flakes further than the far ones
				const fall = (0.014 + 0.03 * near) * (1 + 0.6 * hall.gust) * (1 - 1.5 * fire - 1.2 * hall.surge); // heat lifts it
				mote.y += real * fall;
				mote.x += real * (hall.wind * 0.22 * near + 0.014 * near * Math.sin(time * 0.6 + mote.phase) + 0.004);
				if (mote.y > 1.05) {
					mote.y = -0.05;
					mote.x = Math.random();
				} else if (mote.y < -0.06) {
					mote.y = 1.05;
					mote.x = Math.random();
				}
				if (mote.x > 1.06) mote.x -= 1.12;
				else if (mote.x < -0.06) mote.x += 1.12;
				const turn = time * (0.5 + Math.abs(mote.spin)) + mote.phase;
				sprite.position.set(mote.x * width, mote.y * height);
				let alpha: number;
				if (mote.dust) {
					// dust in the moonlight: soft, pale, glinting as it turns; the firelight warms it
					const size = (front ? 80 : 56) * near * unit;
					sprite.width = sprite.height = Math.max(3, size);
					sprite.tint = mix(0xb9cdf2, 0xffa860, 0.8 * fire + 0.3 * beat);
					alpha = (front ? 0.7 : 0.85) * (0.45 + 0.55 * Math.abs(Math.cos(turn * 0.7))) * (0.6 + 0.4 * mote.z) * (1 - 0.3 * fire);
				} else {
					const size = (front ? 44 : 40) * near * unit;
					sprite.rotation = turn * mote.spin;
					sprite.width = Math.max(1.5, size * (0.35 + 0.65 * Math.abs(Math.cos(turn)))); // edge-on, face-on
					sprite.height = Math.max(1.5, size);
					sprite.tint = mix(0xffffff, 0xffa860, 0.75 * fire + 0.3 * beat);
					alpha = (front ? 0.6 : 0.9) * (0.6 + 0.4 * mote.z) * (1 - 0.55 * fire);
				}
				if (front) {
					const px = mote.x * width;
					const py = mote.y * height;
					if (px > board.x && px < board.x + board.width && py > board.y && py < board.y + board.height) alpha *= 0.35;
				}
				sprite.alpha = alpha;
			}
		}
	});
</script>
