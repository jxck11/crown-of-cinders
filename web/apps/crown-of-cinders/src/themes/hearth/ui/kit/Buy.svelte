<script lang="ts">
	// BUY BONUS (GET BONUS in social mode): opens the page of features. Never buys by itself: the page
	// has its own confirm step with the price. Off while a round or autoplay runs.
	import { Sprite, Text } from 'pixi-svelte';
	import { stateBetDerived, stateModal } from 'state-shared';
	import { i18nDerived } from 'components-ui-pixi';

	import { getContext } from '../../../../game/context';
	import Tap from './Tap.svelte';
	import Plate from './Plate.svelte';
	import { INK, label } from './style';

	type Props = { x: number; y: number; w: number; h: number; round?: boolean; captions: number };
	const props: Props = $props();
	const context = getContext();
	const disabled = $derived(!context.stateXstateDerived.isIdle() || stateBetDerived.hasAutoBetCounter());
	const onpress = () => {
		context.eventEmitter.broadcast({ type: 'soundPressGeneral' });
		stateModal.modal = { name: 'buyBonus' };
	};
	const words = $derived(i18nDerived.buyBonus());
	let wordsWidth = $state(1);
</script>

{#if props.round}
	<Plate x={props.x} y={props.y} size={props.w} icon="flame_lit" {disabled} caption={words} captionSize={props.captions} captionFill={INK.gold} {onpress} />
{:else}
	<Tap x={props.x} y={props.y} width={props.w} height={props.h} squash={0.95} {disabled} {onpress}>
		{#snippet children({ hovered, pressed })}
			{@const size = props.h * 0.27}
			<Sprite key={`ui_buy_${disabled ? 'disabled' : pressed ? 'pressed' : hovered ? 'hover' : 'idle'}.png`} anchor={0.5} width={props.w} height={props.h} />
			<Text
				anchor={0.5}
				x={(250 / 420 - 0.5) * props.w}
				y={pressed ? 1 : 0}
				text={words}
				scale={Math.min(1, (props.w * 0.52) / wordsWidth)}
				alpha={disabled ? 0.45 : 1}
				style={{ ...label(size, disabled ? INK.dim : 0xfff6e0), dropShadow: { color: 0x5a1400, alpha: disabled ? 0 : 0.9, blur: 1, distance: 1.5, angle: Math.PI / 2 } }}
				onresize={(sizes) => (wordsWidth = Math.max(wordsWidth, sizes.width))}
			/>
		{/snippet}
	</Tap>
{/if}
