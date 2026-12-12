<script lang="ts">
	import { untrack } from 'svelte';
	import { Tween } from 'svelte/motion';
	import { backOut, cubicIn, cubicOut, sineInOut } from 'svelte/easing';

	import { Container, Sprite } from 'pixi-svelte';
	import { stateBetDerived } from 'state-shared';

	import { SYMBOL_SIZE, SYMBOL_SIZE_RATIO } from '../game/constants';
	import type { SymbolState, RawSymbol } from '../game/types';
	import { getContext } from '../game/context';
	import PremiumSymbol, { PREMIUM_NAMES, type PremiumName } from './PremiumSymbol.svelte';

	type Props = {
		x?: number;
		y?: number;
		state: SymbolState;
		rawSymbol: RawSymbol;
		oncomplete?: () => void;
		stretch?: number; // taller and thinner by this much, used while the symbol is falling
	};

	const props: Props = $props();

	const scale = new Tween(1);
	const alpha = new Tween(1);
	const glow = new Tween(0);
	// squash: wider and shorter (positive) or taller and thinner (negative), with the foot kept in place
	const squash = new Tween(0);
	// flash: the symbol drawn again in light over itself
	const flash = new Tween(0);
	const tilt = new Tween(0);
	const size = $derived(SYMBOL_SIZE * (SYMBOL_SIZE_RATIO[props.rawSymbol.name] ?? 1));
	const isSpecial = $derived(['S', 'W', 'P'].includes(props.rawSymbol.name));

	// premium symbols are drawn from moving layers except while the reel spins or the symbol burns away
	const layered = $derived(
		// also while the reel spins: swapping between a flat picture and the layers on landing made
		// the glow behind the mask and crown pop in and out
		(PREMIUM_NAMES as readonly string[]).includes(props.rawSymbol.name) && props.state !== 'explosion',
	);

	const context = getContext();
	// goes dark while a win it is not part of is read out
	const dim = new Tween(0);
	$effect(() => {
		const out =
			context.stateGame.winFocus && !['win', 'postWinStatic', 'explosion', 'spin'].includes(props.state);
		untrack(() => dim.set(out ? 1 : 0, { duration: out ? 160 : 120 }));
	});

	// darkened by colour, not by fading: a faded layered symbol shows its own layers through each other
	const shadeTint = $derived.by(() => {
		const level = Math.round(255 * (1 - 0.68 * dim.current));
		return (level << 16) | (level << 8) | level;
	});

	let token = 0;

	// All symbol motion is done in code: the landing squash, the win dance and the burn-away.
	// Sparks, bursts and shards are drawn by BoardFx above the board.
	const run = async (state: SymbolState) => {
		const current = ++token;
		const speed = stateBetDerived.timeScale();

		if (state === 'land') {
			alpha.set(1, { duration: 0 });
			glow.set(0, { duration: 0 });
			scale.set(1, { duration: 0 });
			// hits the floor, spreads, springs up a little taller, then settles
			await squash.set(0.16, { duration: 70 / speed, easing: cubicOut });
			await squash.set(-0.07, { duration: 120 / speed, easing: sineInOut });
			await squash.set(0, { duration: 130 / speed, easing: sineInOut });
		} else if (state === 'win') {
			alpha.set(1, { duration: 0 });
			squash.set(0, { duration: 0 });
			glow.set(1, { duration: 120 / speed });
			flash.set(0.85, { duration: 90 / speed }).then(() => flash.set(0, { duration: 300 / speed }));
			tilt.set(-0.09, { duration: 120 / speed, easing: cubicOut })
				.then(() => tilt.set(0.08, { duration: 200 / speed, easing: sineInOut }))
				.then(() => tilt.set(-0.04, { duration: 180 / speed, easing: sineInOut }))
				.then(() => tilt.set(0, { duration: 180 / speed, easing: sineInOut }));
			await scale.set(1.24, { duration: 220 / speed, easing: backOut });
			await scale.set(1, { duration: 220 / speed, easing: sineInOut });
			flash.set(0.5, { duration: 80 / speed }).then(() => flash.set(0, { duration: 260 / speed }));
			await scale.set(1.14, { duration: 180 / speed, easing: cubicOut });
			await scale.set(1, { duration: 200 / speed, easing: sineInOut });
		} else if (state === 'explosion') {
			// swells and whitens for a beat, then is gone inside the burst
			glow.set(1, { duration: 60 });
			flash.set(1, { duration: 100 / speed });
			tilt.set(0.12, { duration: 45 / speed }).then(() => tilt.set(-0.12, { duration: 55 / speed }));
			await scale.set(1.26, { duration: 110 / speed, easing: cubicOut });
			scale.set(0.35, { duration: 170 / speed, easing: cubicIn });
			await alpha.set(0, { duration: 170 / speed, easing: cubicIn });
		} else if (state === 'postWinStatic') {
			scale.set(1, { duration: 0 });
			alpha.set(1, { duration: 0 });
			squash.set(0, { duration: 0 });
			flash.set(0, { duration: 0 });
			tilt.set(0, { duration: 0 });
			glow.set(0.45, { duration: 0 });
		} else {
			scale.set(1, { duration: 0 });
			alpha.set(1, { duration: 0 });
			squash.set(0, { duration: 0 });
			flash.set(0, { duration: 0 });
			tilt.set(0, { duration: 0 });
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
		{@const burning = props.state === 'explosion'}
		<Sprite
			key={burning ? 'glow.png' : 'win_frame.png'}
			anchor={0.5}
			blendMode="add"
			alpha={glow.current * (burning ? alpha.current : 0.82 + 0.18 * scale.current)}
			width={SYMBOL_SIZE * (burning ? 1.7 * scale.current : 1.2 + (scale.current - 1) * 0.5)}
			height={SYMBOL_SIZE * (burning ? 1.7 * scale.current : 1.2 + (scale.current - 1) * 0.5)}
		/>
	{/if}
	{#if isSpecial && props.state !== 'explosion'}
		<Sprite key="glow.png" anchor={0.5} alpha={0.35} width={SYMBOL_SIZE * 1.5} height={SYMBOL_SIZE * 1.5} />
	{/if}
	{#if layered}
		<!-- built once per symbol: when this cell is handed a different premium symbol it must be rebuilt,
		     or a crown keeps showing the mask that stood here before (and the other way round) -->
		{#key props.rawSymbol.name}
			<PremiumSymbol
				name={props.rawSymbol.name as PremiumName}
				mode={props.state === 'win' ? 'win' : props.state === 'land' ? 'land' : 'idle'}
				{size}
				scale={scale.current}
				squash={squash.current - (props.stretch ?? 0)}
				alpha={alpha.current}
				shade={dim.current}
				quiet={props.state === 'spin'}
			/>
		{/key}
	{:else}
		{@const press = squash.current - (props.stretch ?? 0)}
		{@const width = size * scale.current * (1 + press)}
		{@const height = size * scale.current * (1 - press)}
		{@const drop = (size * Math.max(0, press)) / 2}
		<Sprite
			key="{props.rawSymbol.name}.png"
			anchor={0.5}
			y={drop}
			rotation={tilt.current}
			alpha={alpha.current}
			tint={shadeTint}
			{width}
			{height}
		/>
		{#if flash.current > 0}
			<Sprite
				key="{props.rawSymbol.name}.png"
				anchor={0.5}
				y={drop}
				rotation={tilt.current}
				blendMode="add"
				alpha={flash.current * alpha.current}
				{width}
				{height}
			/>
		{/if}
	{/if}
</Container>
