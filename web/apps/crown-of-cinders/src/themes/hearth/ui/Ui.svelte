<script lang="ts">
	// THE BET BAR SEAM (bar worker owns ui/). Today this mounts the shared bar of
	// web/packages/components-ui-pixi unchanged. The bar worker replaces the inside of this file with
	// the theme's own bar; nothing outside ui/ needs to change. Whatever is mounted here must honour
	// UI_CONTRACT in ../contract.ts (uiHide / uiShow / drawer events are AWAITED by the round) and the
	// Stake rules in the research brief (Space = bet, autoplay confirm, sound off, all bet levels,
	// confirm for modes over 2x, replay variant, social wording).
	// The strip the bar may occupy in each layout is LAYOUTS[..].bar in ../layout.ts.
	import { Sprite } from 'pixi-svelte';
	import { UI, UiGameName } from 'components-ui-pixi';

	import { getContext } from '../../../game/context';
	import { GAME_NAME } from '../../../game/constants';

	const context = getContext();
	const wide = $derived(context.stateGameDerived.boardLayout().wide);
	const canvasWidth = $derived(context.stateLayoutDerived.canvasSizes().width);
</script>

<UI>
	{#snippet gameName()}
		<UiGameName name={wide && canvasWidth >= 760 ? GAME_NAME : ''} />
	{/snippet}
	{#snippet logo()}
		{@const width = Math.min(wide ? 150 : 104, canvasWidth * 0.17)}
		<Sprite key="studioLockup" anchor={{ x: 1, y: 0 }} y={8} {width} height={width * (230 / 600)} />
	{/snippet}
</UI>
