<script lang="ts">
	import { untrack } from 'svelte';
	import { Tween } from 'svelte/motion';
	import { cubicOut, sineInOut } from 'svelte/easing';

	import { Container, Sprite } from 'pixi-svelte';
	import { stateBetDerived } from 'state-shared';

	import { SYMBOL_SIZE, SYMBOL_SIZE_RATIO } from '../game/constants';
	import type { SymbolState, RawSymbol } from '../game/types';
	import PremiumSymbol, { PREMIUM_NAMES, type PremiumName } from './PremiumSymbol.svelte';

	type Props = {
		x?: number;
		y?: number;
		state: SymbolState;
		rawSymbol: RawSymbol;
		oncomplete?: () => void;
	};

	const props: Props = $props();

	const scale = new Tween(1);
	const alpha = new Tween(1);
	const glow = new Tween(0);
	const size = $derived(SYMBOL_SIZE * (SYMBOL_SIZE_RATIO[props.rawSymbol.name] ?? 1));
	const isSpecial = $derived(['S', 'W', 'P'].includes(props.rawSymbol.name));

	// premium symbols are drawn from moving layers except while the reel spins or the symbol burns away
	const layered = $derived(
		(PREMIUM_NAMES as readonly string[]).includes(props.rawSymbol.name) &&
			props.state !== 'spin' &&
			props.state !== 'explosion',
	);

	let token = 0;

	// All symbol motion is done in code: land bounce, win pulse and the burn-away explosion.
	const run = async (state: SymbolState) => {
		const current = ++token;
		const speed = stateBetDerived.timeScale();

		if (state === 'land') {
			alpha.set(1, { duration: 0 });
			glow.set(0, { duration: 0 });
			// a soft squash from full size and back, with no jump in size at either end
			await scale.set(0.93, { duration: 80 / speed, easing: cubicOut });
			await scale.set(1, { duration: 200 / speed, easing: sineInOut });
		} else if (state === 'win') {
			alpha.set(1, { duration: 0 });
			glow.set(1, { duration: 120 / speed });
			await scale.set(1.18, { duration: 240 / speed, easing: cubicOut });
			await scale.set(1, { duration: 220 / speed, easing: sineInOut });
			await scale.set(1.1, { duration: 180 / speed, easing: cubicOut });
			await scale.set(1, { duration: 180 / speed, easing: sineInOut });
		} else if (state === 'explosion') {
			glow.set(1, { duration: 60 });
			scale.set(1.4, { duration: 280 / speed, easing: cubicOut });
			await alpha.set(0, { duration: 280 / speed });
		} else if (state === 'postWinStatic') {
			scale.set(1, { duration: 0 });
			alpha.set(1, { duration: 0 });
			glow.set(0.45, { duration: 0 });
		} else {
			scale.set(1, { duration: 0 });
			alpha.set(1, { duration: 0 });
			glow.set(0, { duration: 0 });
		}

		if (current === token) props.oncomplete?.();
	};

	$effect(() => {
		const state = props.state;
		untrack(() => run(state));
	});
</script>

<Container x={props.x} y={props.y}>
	{#if glow.current > 0}
		<Sprite
			key={props.state === 'explosion' ? 'glow.png' : 'win_frame.png'}
			anchor={0.5}
			alpha={glow.current * (props.state === 'explosion' ? alpha.current : 1)}
			width={SYMBOL_SIZE * (props.state === 'explosion' ? 1.7 * scale.current : 1.02)}
			height={SYMBOL_SIZE * (props.state === 'explosion' ? 1.7 * scale.current : 1.02)}
		/>
	{/if}
	{#if isSpecial && props.state !== 'explosion' && props.state !== 'spin'}
		<Sprite key="glow.png" anchor={0.5} alpha={0.35} width={SYMBOL_SIZE * 1.5} height={SYMBOL_SIZE * 1.5} />
	{/if}
	{#if layered}
		<PremiumSymbol
			name={props.rawSymbol.name as PremiumName}
			mode={props.state === 'win' ? 'win' : props.state === 'land' ? 'land' : 'idle'}
			{size}
			scale={scale.current}
			alpha={alpha.current}
		/>
	{:else}
		<Sprite
			key="{props.rawSymbol.name}.png"
			anchor={0.5}
			alpha={alpha.current}
			width={size * scale.current}
			height={size * scale.current}
		/>
	{/if}
</Container>
