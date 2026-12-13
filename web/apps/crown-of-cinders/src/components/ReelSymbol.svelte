<script lang="ts">
	import { untrack } from 'svelte';

	import { getContext } from '../game/context';
	import { Symbol } from '$theme/parts';
	import SymbolWrap from './SymbolWrap.svelte';
	import { getSymbolX } from '../game/utils';
	import type { ReelSymbol } from '../game/stateGame.svelte';

	type Props = {
		reelIndex: number;
		reelSymbol: ReelSymbol;
	};

	const props: Props = $props();
	const context = getContext();

	// Dust and sparks where the symbol comes down. The reel is still easing into place when the
	// symbol is marked as landed, so the effect waits until the symbol has stopped moving; fired
	// straight away it was drawn half a cell too high, across the symbol above.
	$effect(() => {
		if (props.reelSymbol.symbolState !== 'land') return;
		let last = NaN;
		let tries = 0;
		const settle = () => {
			const y = props.reelSymbol.symbolY.current;
			if ((Number.isNaN(last) || Math.abs(y - last) > 0.01) && tries < 40) {
				last = y;
				tries += 1;
				requestAnimationFrame(settle);
				return;
			}
			context.eventEmitter.broadcast({
				type: 'fxLand',
				x: getSymbolX(props.reelIndex),
				y,
				name: props.reelSymbol.rawSymbol.name,
			});
		};
		untrack(settle);
	});
</script>

<SymbolWrap
	x={getSymbolX(props.reelIndex)}
	y={props.reelSymbol.symbolY.current}
	animating={props.reelSymbol.symbolState === 'win'}
>
	<Symbol
		state={props.reelSymbol.symbolState}
		rawSymbol={props.reelSymbol.rawSymbol}
		oncomplete={() => {
			if (props.reelSymbol.symbolState === 'win') props.reelSymbol.oncomplete();
			if (props.reelSymbol.symbolState === 'land') props.reelSymbol.symbolState = 'static';
		}}
	/>
</SymbolWrap>
