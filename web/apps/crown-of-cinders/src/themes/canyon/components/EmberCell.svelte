<script lang="ts">
	import { untrack } from 'svelte';
	import { Tween } from 'svelte/motion';
	import { backOut, cubicIn, cubicOut, quadIn } from 'svelte/easing';

	import { Container, Sprite, Text } from 'pixi-svelte';

	import { SYMBOL_SIZE, FONT_FAMILY, COLORS } from '../../../game/constants';
	import { getEmberTier } from '../../../game/utils';
	import { getContext } from '../../../game/context';

	// Coyote Canyon's lit cell. The star tile is stamped onto the cell: it comes down from large and
	// a little turned, overshoots and sits. When the multiplier grows the number flips over to the new
	// value like a counter card. When the cell goes out the tile turns away and shrinks.
	type Props = { value: number; layer: 'tile' | 'label'; x: number; y: number };

	const props: Props = $props();
	const context = getContext();

	const alpha = new Tween(0);
	const stamp = new Tween(1); // tile size
	const turn = new Tween(0);
	const flip = new Tween(1); // height of the number, 0 while it turns over
	const pop = new Tween(1);
	let shown = $state(0); // keeps the last value on screen while the tile fades out

	const tier = $derived(getEmberTier(shown));
	const fill = $derived(tier === 'high' ? 0xffffff : tier === 'mid' ? COLORS.goldPale : COLORS.gold);
	// the ring in BoardFx closes on the cell first; the stamp lands as it arrives
	const RING = 200;

	let token = 0;
	$effect(() => {
		const value = props.value;
		untrack(async () => {
			const current = ++token;
			if (value > 0) {
				const fresh = shown === 0;
				if (props.layer === 'label' && value !== shown) {
					context.eventEmitter.broadcast({ type: 'fxEmber', x: props.x, y: props.y, value });
				}
				if (fresh) {
					shown = value;
					flip.set(1, { duration: 0 });
					turn.set(-0.5, { duration: 0 });
					stamp.set(1.8, { duration: 0 });
					pop.set(0.2, { duration: 0 });
					alpha.set(1, { duration: RING, easing: cubicIn });
					turn.set(0, { duration: RING, easing: quadIn });
					await stamp.set(0.9, { duration: RING, easing: quadIn });
					if (current !== token) return;
					stamp.set(1, { duration: 220, easing: backOut });
					pop.set(1, { duration: 260, easing: backOut });
				} else {
					alpha.set(1, { duration: 100 });
					turn.set(0, { duration: 120 });
					stamp.set(1.12, { duration: RING, easing: cubicOut }).then(() => current === token && stamp.set(1, { duration: 200, easing: backOut }));
					// the old number turns edge-on, the new one turns back up and jumps
					await flip.set(0, { duration: RING * 0.6, easing: quadIn });
					if (current !== token) return;
					shown = value;
					flip.set(1, { duration: 150, easing: backOut });
					await pop.set(1.5, { duration: 120, easing: cubicOut });
					if (current !== token) return;
					pop.set(1, { duration: 240, easing: backOut });
				}
			} else {
				turn.set(0.6, { duration: 300, easing: quadIn });
				stamp.set(0.5, { duration: 300, easing: quadIn });
				await alpha.set(0, { duration: 300, easing: quadIn });
				if (current !== token) return;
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
				rotation={turn.current}
				width={SYMBOL_SIZE * 1.12 * stamp.current}
				height={SYMBOL_SIZE * 1.12 * stamp.current}
			/>
		{:else}
			<Text
				text="x{shown}"
				anchor={{ x: 1, y: 1 }}
				x={SYMBOL_SIZE * 0.46}
				y={SYMBOL_SIZE * 0.47}
				scale={{ x: pop.current, y: pop.current * Math.max(0.02, flip.current) }}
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
