<script lang="ts">
	// STUB (scene worker owns this file). The hall is never still: ash drifts down in the base game,
	// embers rise in free spins. Mounted twice by the Scene, over the whole window:
	//   layer="back"   behind the board (far, small, slow)
	//   layer="front"  in front of the board (near, larger, faster; keep it sparse over the cells)
	// Also the place for the scene's reactions: 'stagePose' (spin, win_big, trigger, phoenix,
	// round_end) and 'stageScatter' (a Brazier landed). 60 fps: plain sprites, no filters.
	import * as PIXI from 'pixi.js';

	import { getContextParent } from 'pixi-svelte';

	import { getContext } from '../../../game/context';
	import { createAnim } from '../anim';
	import { PAL } from '../palette';

	type Props = { layer: 'back' | 'front' };
	const props: Props = $props();
	const context = getContext();
	const anim = createAnim();
	const texture = (key: string) => (context.stateApp.loadedAssets[key] ?? PIXI.Texture.EMPTY) as PIXI.Texture;

	const COUNT = props.layer === 'back' ? 36 : 14;
	const root = new PIXI.Container();
	const flakes = Array.from({ length: COUNT }, () => {
		const sprite = new PIXI.Sprite(texture('fx_ash.png'));
		sprite.anchor.set(0.5);
		root.addChild(sprite);
		return { sprite, x: Math.random(), y: Math.random(), size: 0.4 + Math.random() * 0.6, sway: Math.random() * 6.28, speed: 0.5 + Math.random() * 0.5 };
	});
	// a Brazier landing or a big moment makes the air jump for a moment
	let gust = 0;
	context.eventEmitter.subscribeOnMount({
		stageScatter: () => (gust = 1),
		stagePose: ({ name }) => {
			if (name === 'trigger' || name === 'win_big' || name === 'phoenix') gust = 1;
		},
	});

	getContextParent().addToParent(root);
	anim.tick((_, __, real) => {
		const { width, height } = context.stateLayoutDerived.canvasSizes();
		const fire = context.stateGame.gameType === 'freegame';
		const near = props.layer === 'front' ? 1.8 : 1;
		gust = Math.max(0, gust - real * 1.5);
		flakes.forEach((flake) => {
			// ash sinks, embers rise
			flake.y += (fire ? -0.09 : 0.035) * flake.speed * near * (1 + gust * 3) * real;
			flake.sway += real * flake.speed;
			if (flake.y > 1.05) flake.y = -0.05;
			if (flake.y < -0.05) flake.y = 1.05;
			const texturKey = fire ? 'fx_ember_dot.png' : 'fx_ash.png';
			if (flake.sprite.label !== texturKey) {
				flake.sprite.label = texturKey;
				flake.sprite.texture = texture(texturKey);
				flake.sprite.blendMode = fire ? 'add' : 'normal';
				flake.sprite.tint = fire ? PAL.ember2 : PAL.ash;
			}
			flake.sprite.position.set((flake.x + 0.02 * Math.sin(flake.sway)) * width, flake.y * height);
			flake.sprite.width = flake.sprite.height = 7 * flake.size * near;
			flake.sprite.alpha = (props.layer === 'front' ? 0.5 : 0.35) + 0.2 * Math.sin(flake.sway * 2);
		});
	});
</script>
