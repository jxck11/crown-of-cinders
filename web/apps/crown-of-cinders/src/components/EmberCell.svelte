<script lang="ts">
	import { untrack } from 'svelte';
	import { Tween } from 'svelte/motion';
	import { backOut, cubicOut } from 'svelte/easing';

	import { Container, Sprite, Text } from 'pixi-svelte';

	import { SYMBOL_SIZE, FONT_FAMILY, COLORS } from '../game/constants';
	import { getEmberTier } from '../game/utils';
	import { getContext } from '../game/context';

	type Props = { value: number; layer: 'tile' | 'label'; x: number; y: number };

	const props: Props = $props();
	const context = getContext();

	const alpha = new Tween(0);
	const pulse = new Tween(1);
	let shown = $state(0); // keeps the last value on screen while the tile fades out

	const tier = $derived(getEmberTier(shown));
	const fill = $derived(tier === 'high' ? 0xffffff : tier === 'mid' ? COLORS.goldPale : COLORS.gold);

	$effect(() => {
		const value = props.value;
		untrack(async () => {
			if (value > 0) {
				// lighting up or growing throws a ring of sparks (once: the tile and label layers share a cell)
				if (props.layer === 'label' && value !== shown) {
					context.eventEmitter.broadcast({ type: 'fxEmber', x: props.x, y: props.y, value });
				}
				shown = value;
				alpha.set(1, { duration: 160 });
				await pulse.set(1.45, { duration: 110, easing: cubicOut });
				await pulse.set(1, { duration: 260, easing: backOut });
			} else {
				await alpha.set(0, { duration: 350 });
				shown = 0;
			}
		});
	});
</script>

{#if alpha.current > 0 && shown > 0}
	<Container x={props.x} y={props.y} alpha={alpha.current}>
		{#if props.layer === 'tile'}
			<Sprite
				key="ember_{tier}.png"
				anchor={0.5}
				width={SYMBOL_SIZE * 1.12 * (1 + (pulse.current - 1) * 0.25)}
				height={SYMBOL_SIZE * 1.12 * (1 + (pulse.current - 1) * 0.25)}
			/>
		{:else}
			<Text
				text="x{shown}"
				anchor={{ x: 1, y: 1 }}
				x={SYMBOL_SIZE * 0.46}
				y={SYMBOL_SIZE * 0.47}
				scale={pulse.current}
				style={{
					fontFamily: FONT_FAMILY,
					fontWeight: '900',
					fontSize: shown >= 100 ? 24 : 28,
					fill,
					stroke: { color: COLORS.stroke, width: 5, join: 'round' },
					dropShadow: { color: 0xff3d6e, alpha: 0.9, blur: 6, distance: 0 },
				}}
			/>
		{/if}
	</Container>
{/if}
