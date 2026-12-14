<script lang="ts">
	// STUB (scene worker owns this file). The hall behind everything: bg_base (night, cold) and,
	// crossfaded over it in free spins, bg_feature (the hearth roaring). Cover-fitted to the window
	// with the hearth mouth of the picture on the centre of the board, in every layout.
	// Mounted first by the Scene, also behind the loading page.
	import { Sprite } from 'pixi-svelte';

	import { getContext } from '../../../game/context';
	import { createAnim, EASE } from '../anim';
	import { BACKGROUND } from '../layout';

	const context = getContext();
	const anim = createAnim();

	const canvas = $derived(context.stateLayoutDerived.canvasSizes());
	const art = $derived(canvas.height > canvas.width * 1.1 ? BACKGROUND.tall : BACKGROUND.wide);
	// the centre of the board in window pixels
	const hearth = $derived.by(() => {
		const main = context.stateLayoutDerived.mainLayout();
		const board = context.stateGameDerived.boardLayout();
		return { x: canvas.width / 2 + (board.x - main.width / 2) * main.scale, y: canvas.height / 2 + (board.y - main.height / 2) * main.scale };
	});
	const place = $derived.by(() => {
		const { width, height, focus } = art;
		const scale = Math.max(hearth.x / (focus.x * width), (canvas.width - hearth.x) / ((1 - focus.x) * width), hearth.y / (focus.y * height), (canvas.height - hearth.y) / ((1 - focus.y) * height));
		return { x: hearth.x - focus.x * width * scale, y: hearth.y - focus.y * height * scale, width: width * scale, height: height * scale };
	});

	// 0 = base game, 1 = free spins; changed behind the transition
	let feature = $state(context.stateGame.gameType === 'freegame' ? 1 : 0);
	const proxy = { value: context.stateGame.gameType === 'freegame' ? 1 : 0 };
	$effect(() => {
		const target = context.stateGame.gameType === 'freegame' ? 1 : 0;
		anim.to(proxy, { value: target, duration: 0.9, ease: EASE.inOut, onUpdate: () => (feature = proxy.value) });
	});
</script>

{#if context.stateApp.loadedAssets?.[art.key]}
	<Sprite key={art.key} {...place} />
{/if}
{#if feature > 0.001 && context.stateApp.loadedAssets?.[art.feature]}
	<Sprite key={art.feature} {...place} alpha={feature} />
{/if}
