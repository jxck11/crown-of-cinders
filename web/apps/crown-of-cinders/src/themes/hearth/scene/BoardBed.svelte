<script lang="ts">
	// THE HEARTH BED: the board has NO frame, the 6 x 5 slabs are part of this sprite (scene_bed,
	// 760 x 660 board units around the 600 x 500 board), relit in free spins (scene_bed_feature
	// crossfaded over it). Inside <BoardContainer>, so it moves and shakes with the board. Ember slabs
	// are drawn over it by symbols/EmberCells. Idle life: the coals under the slabs breathe, and
	// answer big moments (stage.state.bedFlare: a third Brazier, the Phoenix, a hot ember step).
	import { onDestroy } from 'svelte';
	import * as PIXI from 'pixi.js';

	import { getContext } from '../../../game/context';
	import BoardContainer from '../../../components/BoardContainer.svelte';
	import { createAnim, EASE } from '../anim';
	import { BOARD_UNITS, BED_UNITS } from '../layout';
	import { PAL } from '../palette';
	import { stage } from '../symbols/stage';
	import Attach from '../symbols/Attach.svelte';

	const context = getContext();
	const anim = createAnim();
	const tex = (key: string) => (context.stateApp.loadedAssets[key] ?? PIXI.Texture.EMPTY) as PIXI.Texture;

	const root = new PIXI.Container();
	const make = (key: string, add = false) => {
		const sprite = new PIXI.Sprite(tex(key));
		sprite.anchor.set(0.5);
		sprite.position.set(BOARD_UNITS.width / 2, BOARD_UNITS.height / 2);
		if (add) sprite.blendMode = 'add';
		root.addChild(sprite);
		return sprite;
	};
	const bed = make('sceneBed');
	const hot = make('sceneBedFeature');
	const warmth = make('fx_glow.png', true); // the coals under the bed
	const flare = make('sceneBedFeature', true); // the whole bed answering a big moment
	[bed, hot, flare].forEach((sprite) => sprite.setSize(BED_UNITS.width, BED_UNITS.height));
	warmth.tint = PAL.ember1;
	onDestroy(() => root.destroy({ children: true }));

	const state = { feature: context.stateGame.gameType === 'freegame' ? 1 : 0 };
	$effect(() => {
		const target = context.stateGame.gameType === 'freegame' ? 1 : 0;
		anim.to(state, { feature: target, duration: 0.9, ease: EASE.inOut });
	});

	anim.tick((_, time) => {
		stage.state.bedFeature = state.feature;
		const breathe = 0.5 + 0.5 * Math.sin(time * 0.9);
		const flicker = 0.04 * Math.sin(time * 6.3) + 0.03 * Math.sin(time * 11.1);
		hot.visible = state.feature > 0.002;
		// in free spins the bed itself flickers like firelight
		hot.alpha = state.feature * (0.92 + flicker + 0.04 * breathe);
		warmth.width = BED_UNITS.width * 1.1;
		warmth.height = BED_UNITS.height * 0.9;
		warmth.alpha = 0.05 + 0.05 * breathe + state.feature * (0.1 + flicker);
		flare.visible = stage.state.bedFlare > 0.01;
		flare.alpha = Math.min(0.8, stage.state.bedFlare * 0.8);
	});
</script>

<BoardContainer>
	<Attach node={root} />
</BoardContainer>
