<script lang="ts">
	import { untrack } from 'svelte';
	import { Tween } from 'svelte/motion';
	import { backOut, cubicIn, cubicOut, quadIn, quadOut, sineInOut } from 'svelte/easing';

	import { Container, Sprite } from 'pixi-svelte';
	import { stateBetDerived } from 'state-shared';

	import { SYMBOL_SIZE, SYMBOL_SIZE_RATIO } from '../../../game/constants';
	import type { SymbolState, RawSymbol } from '../../../game/types';
	import { getContext } from '../../../game/context';
	import PremiumSymbol, { PREMIUM_NAMES, type PremiumName } from './PremiumSymbol.svelte';

	// Coyote Canyon's own symbol motion. Nothing here is shared with the other themes:
	//   land       drops like a coin on a bar top: a short press into the floor, then it rocks to rest
	//   win        tossed like a coin: hops up, turns once edge-on in the air, lands, a second small hop
	//   explosion  blown sky-high: ducks for a beat, then is kicked up spinning and is gone
	type Props = {
		x?: number;
		y?: number;
		state: SymbolState;
		rawSymbol: RawSymbol;
		oncomplete?: () => void;
		stretch?: number; // how fast it is falling; here it only leans the symbol into the fall
	};

	const props: Props = $props();

	const lift = new Tween(0); // pixels above its cell
	const turn = new Tween(0); // radians
	const spin = new Tween(0); // turns about its upright axis: the width follows |cos|
	const scale = new Tween(1);
	const press = new Tween(0); // wider and shorter, foot kept in place
	const alpha = new Tween(1);
	const frame = new Tween(0); // the win frame behind the symbol
	const flash = new Tween(0);
	const size = $derived(SYMBOL_SIZE * (SYMBOL_SIZE_RATIO[props.rawSymbol.name] ?? 1));
	const isSpecial = $derived(['S', 'W', 'P'].includes(props.rawSymbol.name));
	const layered = $derived(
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
	const shadeTint = $derived.by(() => {
		const level = Math.round(255 * (1 - 0.68 * dim.current));
		return (level << 16) | (level << 8) | level;
	});

	// which way it rocks and spins, fixed per symbol so a row does not move as one block
	const side = Math.random() < 0.5 ? -1 : 1;
	let token = 0;

	let held = $state(false); // after the win: the frame stays, dimmer
	const rest = (frameLevel: number) => {
		held = false;
		lift.set(0, { duration: 0 });
		turn.set(0, { duration: 0 });
		spin.set(0, { duration: 0 });
		scale.set(1, { duration: 0 });
		press.set(0, { duration: 0 });
		alpha.set(1, { duration: 0 });
		flash.set(0, { duration: 0 });
		frame.set(frameLevel, { duration: 0 });
	};

	const run = async (state: SymbolState) => {
		const current = ++token;
		const speed = stateBetDerived.timeScale();
		const alive = () => current === token;

		if (state === 'land') {
			rest(0);
			press.set(0.1, { duration: 60 / speed, easing: quadOut }).then(() => press.set(0, { duration: 110 / speed, easing: quadIn }));
			await turn.set(0.1 * side, { duration: 90 / speed, easing: quadOut });
			if (!alive()) return;
			await turn.set(-0.06 * side, { duration: 110 / speed, easing: sineInOut });
			if (!alive()) return;
			await turn.set(0, { duration: 120 / speed, easing: sineInOut });
		} else if (state === 'win') {
			rest(0);
			frame.set(1, { duration: 200 / speed, easing: backOut });
			// crouch, then the toss
			await press.set(0.14, { duration: 70 / speed, easing: quadOut });
			if (!alive()) return;
			press.set(-0.06, { duration: 90 / speed, easing: quadOut }).then(() => press.set(0, { duration: 120 / speed }));
			spin.set(1, { duration: 360 / speed, easing: sineInOut });
			scale.set(1.16, { duration: 200 / speed, easing: quadOut });
			await lift.set(26, { duration: 190 / speed, easing: quadOut });
			if (!alive()) return;
			scale.set(1, { duration: 170 / speed, easing: quadIn });
			await lift.set(0, { duration: 170 / speed, easing: quadIn });
			if (!alive()) return;
			// lands: a flash, a press, and one more small hop
			flash.set(0.7, { duration: 0 }).then(() => flash.set(0, { duration: 280 / speed }));
			await press.set(0.13, { duration: 60 / speed, easing: quadOut });
			if (!alive()) return;
			press.set(0, { duration: 130 / speed, easing: quadIn });
			turn.set(0.07 * side, { duration: 110 / speed, easing: quadOut }).then(() => turn.set(0, { duration: 130 / speed, easing: sineInOut }));
			await lift.set(10, { duration: 110 / speed, easing: quadOut });
			if (!alive()) return;
			await lift.set(0, { duration: 120 / speed, easing: quadIn });
		} else if (state === 'explosion') {
			frame.set(0, { duration: 80 / speed });
			flash.set(0.8, { duration: 70 / speed });
			await press.set(0.2, { duration: 80 / speed, easing: quadOut });
			if (!alive()) return;
			press.set(-0.12, { duration: 60 / speed });
			turn.set(side * 5.2, { duration: 220 / speed, easing: quadOut });
			lift.set(52, { duration: 220 / speed, easing: cubicOut });
			scale.set(0.3, { duration: 220 / speed, easing: cubicIn });
			await alpha.set(0, { duration: 220 / speed, easing: cubicIn });
		} else if (state === 'postWinStatic') {
			rest(1);
			held = true;
		} else {
			rest(0);
		}

		if (alive()) props.oncomplete?.();
	};

	$effect(() => {
		const state = props.state;
		untrack(() => run(state));
	});

	// edge-on halfway through each half turn; never drawn mirrored
	const face = $derived(Math.max(0.06, Math.abs(Math.cos(spin.current * Math.PI))));
	const lean = $derived(Math.min(0.1, props.stretch ?? 0) * 0.5 * side);
</script>

<Container x={props.x} y={props.y}>
	{#if frame.current > 0 && props.state !== 'explosion'}
		<!-- the frame snaps in from large and a quarter turned -->
		<Sprite
			key="win_frame.png"
			anchor={0.5}
			blendMode="add"
			alpha={Math.min(1, frame.current) * (held ? 0.45 : 0.9)}
			rotation={(1 - Math.min(1, frame.current)) * 0.5 * side}
			width={SYMBOL_SIZE * (1.2 + (1 - Math.min(1, frame.current)) * 0.5)}
			height={SYMBOL_SIZE * (1.2 + (1 - Math.min(1, frame.current)) * 0.5)}
		/>
	{/if}
	{#if isSpecial && props.state !== 'explosion'}
		<Sprite key="glow.png" anchor={0.5} alpha={0.35} width={SYMBOL_SIZE * 1.5} height={SYMBOL_SIZE * 1.5} />
	{/if}
	<Container y={-lift.current} rotation={turn.current + lean} scale={{ x: face, y: 1 }}>
		{#if layered}
			{#key props.rawSymbol.name}
				<PremiumSymbol
					name={props.rawSymbol.name as PremiumName}
					mode={props.state === 'win' ? 'win' : props.state === 'land' ? 'land' : 'idle'}
					{size}
					scale={scale.current}
					squash={press.current}
					alpha={alpha.current}
					shade={dim.current}
					quiet={props.state === 'spin'}
				/>
			{/key}
		{:else}
			{@const width = size * scale.current * (1 + press.current)}
			{@const height = size * scale.current * (1 - press.current)}
			{@const drop = (size * Math.max(0, press.current)) / 2}
			<Sprite
				key="{props.rawSymbol.name}.png"
				anchor={0.5}
				y={drop}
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
					blendMode="add"
					alpha={flash.current * alpha.current}
					{width}
					{height}
				/>
			{/if}
		{/if}
	</Container>
</Container>
