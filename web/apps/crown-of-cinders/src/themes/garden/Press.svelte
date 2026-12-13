<script lang="ts">
	import { onMount } from 'svelte';

	import { MainContainer, OnPressFullScreen } from 'components-layout';
	import { OnHotkey } from 'components-shared';

	import { getContext } from '../../game/context';
	import Chunky from './Chunky.svelte';

	// "Press anywhere to continue", for the garden's banners. It breathes so that it reads as live.
	type Props = {
		onpress: () => void;
		autoContinueAfter?: number; // milliseconds, used while auto spinning
		hideText?: boolean;
	};

	const props: Props = $props();
	const context = getContext();
	let beat = $state(0);

	onMount(() => {
		const from = performance.now();
		let frame = requestAnimationFrame(function loop(now) {
			beat = (now - from) / 1000;
			frame = requestAnimationFrame(loop);
		});
		const timeout = props.autoContinueAfter ? setTimeout(() => props.onpress(), props.autoContinueAfter) : null;
		return () => {
			cancelAnimationFrame(frame);
			if (timeout) clearTimeout(timeout);
		};
	});
</script>

{#if !props.hideText}
	<MainContainer alignVertical="bottom">
		<Chunky
			text="PRESS ANYWHERE TO CONTINUE"
			size={28}
			ink="cream"
			anchor={{ x: 0.5, y: 1 }}
			x={context.stateLayoutDerived.mainLayout().width * 0.5}
			y={context.stateLayoutDerived.mainLayout().height - 44}
			alpha={0.7 + 0.3 * Math.sin(beat * 3)}
			scale={Math.min(1, context.stateLayoutDerived.mainLayout().width / 620)}
		/>
	</MainContainer>
{/if}
<OnHotkey hotkey="Space" onpress={() => props.onpress()} />
<OnPressFullScreen onpress={() => props.onpress()} />
