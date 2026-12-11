<script lang="ts">
	import { getContext } from '../game/context';
	import BoardContainer from './BoardContainer.svelte';
	import EmberCell from './EmberCell.svelte';
	import { getSymbolX, getSymbolY } from '../game/utils';

	type Props = { layer: 'tile' | 'label' };

	const props: Props = $props();
	const context = getContext();
</script>

<BoardContainer>
	{#each context.stateGame.embers as reel, reelIndex (reelIndex)}
		{#each reel as value, rowIndex (rowIndex)}
			<EmberCell {value} layer={props.layer} x={getSymbolX(reelIndex)} y={getSymbolY(rowIndex)} />
		{/each}
	{/each}
</BoardContainer>
