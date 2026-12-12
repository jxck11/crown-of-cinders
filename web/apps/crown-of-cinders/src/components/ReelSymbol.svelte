<script lang="ts">
	import { untrack } from 'svelte';

	import { getContext } from '../game/context';
	import Symbol from './Symbol.svelte';
	import SymbolWrap from './SymbolWrap.svelte';
	import { getSymbolX } from '../game/utils';
	import type { ReelSymbol } from '../game/stateGame.svelte';

	type Props = {
		reelIndex: number;
		reelSymbol: ReelSymbol;
	};

	const props: Props = $props();
	const context = getContext();

	// dust and sparks where the symbol comes down
	$effect(() => {
		if (props.reelSymbol.symbolState !== 'land') return;
		untrack(() =>
			context.eventEmitter.broadcast({
				type: 'fxLand',
				x: getSymbolX(props.reelIndex),
				y: props.reelSymbol.symbolY.current,
				name: props.reelSymbol.rawSymbol.name,
			}),
		);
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
