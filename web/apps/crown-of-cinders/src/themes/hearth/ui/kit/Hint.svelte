<script lang="ts">
	// Desktop only: a small forged tooltip over the spin button that says Space spins and holding it
	// is turbo. Shows for a few seconds when the game opens, then gets out of the way for good once
	// the player has spun.
	import { onMount } from 'svelte';
	import { Container, Sprite, Text } from 'pixi-svelte';
	import { stateConfig } from 'state-shared';

	import { getContext } from '../../../../game/context';
	import { createAnim, EASE } from '../../anim';
	import Slice from './Slice.svelte';
	import { INK, label } from './style';

	type Props = { x: number; y: number };
	const props: Props = $props();
	const context = getContext();
	const anim = createAnim();
	let shown = $state(0);
	const proxy = { shown: 0 };
	const to = (value: number, delay = 0) => anim.to(proxy, { shown: value, delay, duration: value ? 0.4 : 0.3, ease: value ? EASE.pop : EASE.in, onUpdate: () => (shown = proxy.shown) });
	onMount(() => {
		to(1, 0.8);
		const timer = setTimeout(() => to(0), 9000);
		return () => clearTimeout(timer);
	});
	context.eventEmitter.subscribeOnMount({ bet: () => void to(0) });
	const W = 178;
	const H = 34;
</script>

{#if shown > 0.01 && !stateConfig.jurisdiction.disabledSpacebar}
	<Container x={props.x} y={props.y - 8 * (1 - shown)} alpha={Math.min(1, shown)} scale={0.9 + 0.1 * shown}>
		<Sprite key="ui_tooltip_tip.png" anchor={{ x: 0.5, y: 0 }} y={-5} width={18} height={11.5} />
		<Slice key="ui_tooltip9.png" x={0} y={-H / 2 - 2} width={W} height={H} slice={[30, 30, 30, 30]} k={0.42} />
		<Text anchor={0.5} y={-H / 2 - 2.5} text="SPACE: SPIN · HOLD: TURBO" style={label(11.5, INK.bone)} />
	</Container>
{/if}
