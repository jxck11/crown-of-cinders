<script lang="ts">
	import { Rectangle, Sprite } from 'pixi-svelte';
	import { FadeContainer } from 'components-pixi';
	import { SECOND } from 'constants-shared/time';

	import { getContext } from '../game/context';
	import BackgroundEmbers from './BackgroundEmbers.svelte';
	import BackgroundLife from './BackgroundLife.svelte';

	const context = getContext();
	const canvas = $derived(context.stateLayoutDerived.canvasSizes());
	// square art that always covers the canvas
	const size = $derived(Math.max(canvas.width, canvas.height) * 1.02);
	const spriteProps = $derived({
		anchor: 0.5,
		x: canvas.width / 2,
		y: canvas.height / 2,
		width: size,
		height: size,
	});
	const isFeature = $derived(context.stateGame.gameType === 'freegame');
	const featureReady = $derived(!!context.stateApp.loadedAssets?.bgFeature);
</script>

<Rectangle {...canvas} backgroundColor={0x07040a} zIndex={-3} />

<Sprite key="bgBase" {...spriteProps} zIndex={-2} />

{#if featureReady}
	<FadeContainer show={isFeature} duration={SECOND} zIndex={-1}>
		<Sprite key="bgFeature" {...spriteProps} />
	</FadeContainer>
{/if}

{#if context.stateApp.loadedAssets?.['flame_0.png'] && context.stateApp.loadedAssets?.['rays.png'] && context.stateApp.loadedAssets?.fog}
	<BackgroundLife />
{/if}

{#if context.stateApp.loadedAssets?.['spark.png']}
	<BackgroundEmbers count={isFeature ? 70 : 36} />
{/if}
