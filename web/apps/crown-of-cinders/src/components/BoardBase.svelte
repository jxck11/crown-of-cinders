<script lang="ts">
	import ReelSymbol from './ReelSymbol.svelte';
	import { getContext } from '../game/context';

	const context = getContext();
</script>

{#each context.stateGame.board as reel, reelIndex (reelIndex)}
	<!-- The first and last symbol of a reel rest outside the board. Drawing them made an extra
	     symbol drop through the column and out of the bottom on every spin, so they are skipped. -->
	{#each reel.reelState.symbols as reelSymbol, symbolIndex}
		{#if symbolIndex > 0 && symbolIndex < reel.reelState.symbols.length - 1}
			<ReelSymbol {reelIndex} {reelSymbol} />
		{/if}
	{/each}
{/each}
