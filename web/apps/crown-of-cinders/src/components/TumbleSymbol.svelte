<script lang="ts">
	import { untrack } from 'svelte';

	import { getContext } from '../game/context';
	import { Symbol } from '$theme/parts';
	import SymbolWrap from './SymbolWrap.svelte';
	import { getSymbolX } from '../game/utils';
	import type { TumbleSymbol } from '../game/stateGame.svelte';

	type Props = {
		reelIndex: number;
		tumbleSymbol: TumbleSymbol;
	};

	const props: Props = $props();
	const context = getContext();

	// a falling symbol stretches a little along its path
	let lastY = props.tumbleSymbol.symbolY.current;
	let stretch = $state(0);
	$effect(() => {
		const y = props.tumbleSymbol.symbolY.current;
		const moved = y - lastY;
		lastY = y;
		stretch = props.tumbleSymbol.symbolState === 'static' ? Math.max(0, Math.min(0.14, moved / 160)) : 0;
	});

	// dust and sparks where the symbol comes down
	$effect(() => {
		if (props.tumbleSymbol.symbolState !== 'land') return;
		untrack(() =>
			context.eventEmitter.broadcast({
				type: 'fxLand',
				x: getSymbolX(props.reelIndex),
				y: props.tumbleSymbol.symbolY.current,
				name: props.tumbleSymbol.rawSymbol.name,
			}),
		);
	});
</script>

<SymbolWrap
	x={getSymbolX(props.reelIndex)}
	y={props.tumbleSymbol.symbolY.current}
	animating={props.tumbleSymbol.symbolState === 'explosion'}
>
	<Symbol
		{stretch}
		state={props.tumbleSymbol.symbolState}
		rawSymbol={props.tumbleSymbol.rawSymbol}
		oncomplete={() => {
			if (props.tumbleSymbol.symbolState !== 'static') props.tumbleSymbol.oncomplete();
		}}
	/>
</SymbolWrap>
