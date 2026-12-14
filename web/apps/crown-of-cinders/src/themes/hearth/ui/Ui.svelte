<script lang="ts">
	// THE BET BAR SEAM. The hearth theme draws its own bar (./Bar.svelte in play, ./Replay.svelte for a
	// replay link) from the rendered kit; the behaviour and state are the shared ones of
	// web/packages/components-ui-pixi and state-shared. Contract: UI_CONTRACT in ../contract.ts.
	// The HTML pages (bet menu, autoplay, buy page, settings, pay table, rules) get the hearth look
	// from ../modals/skin.css.
	import { Sprite } from 'pixi-svelte';
	import { stateUi } from 'state-shared';

	import { getContext } from '../../../game/context';
	import '../modals/skin';
	import Bar from './Bar.svelte';
	import Replay from './Replay.svelte';

	const context = getContext();
	const canvas = $derived(context.stateLayoutDerived.canvasSizes());
	const wide = $derived(context.stateGameDerived.boardLayout().wide);
	// 1000x Games mark, top right, out of the way of the logo and the board
	const markWidth = $derived(Math.min(wide ? 150 : 104, canvas.width * 0.17));
</script>

<Sprite key="studioLockup" anchor={{ x: 1, y: 0 }} x={canvas.width - 12} y={8} width={markWidth} height={markWidth * (230 / 600)} />

{#if stateUi.config.mode === 'replay'}
	<Replay />
{:else}
	<Bar />
{/if}
