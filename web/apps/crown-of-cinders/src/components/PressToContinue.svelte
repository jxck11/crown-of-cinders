<script lang="ts">
	import { onMount } from 'svelte';

	import { MainContainer, OnPressFullScreen } from 'components-layout';
	import { OnHotkey } from 'components-shared';

	import { getContext } from '../game/context';
	import GameText from './GameText.svelte';

	type Props = {
		onpress: () => void;
		autoContinueAfter?: number; // milliseconds, used while auto spinning
		hideText?: boolean;
	};

	const props: Props = $props();
	const context = getContext();

	onMount(() => {
		if (!props.autoContinueAfter) return;
		const timeout = setTimeout(() => props.onpress(), props.autoContinueAfter);
		return () => clearTimeout(timeout);
	});
</script>

{#if !props.hideText}
	<MainContainer alignVertical="bottom">
		<GameText
			text="PRESS ANYWHERE TO CONTINUE"
			size={26}
			fill={0xffffff}
			anchor={{ x: 0.5, y: 1 }}
			x={context.stateLayoutDerived.mainLayout().width * 0.5}
			y={context.stateLayoutDerived.mainLayout().height - 40}
		/>
	</MainContainer>
{/if}
<OnHotkey hotkey="Space" onpress={() => props.onpress()} />
<OnPressFullScreen onpress={() => props.onpress()} />
