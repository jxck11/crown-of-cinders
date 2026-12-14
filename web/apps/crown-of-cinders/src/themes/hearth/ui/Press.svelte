<script lang="ts">
	// Press anywhere / Space to continue, with an optional timeout (used by pages that the round
	// waits on, so autoplay never hangs). The words are live text (social mode safe).
	import { onMount } from 'svelte';

	import { MainContainer, OnPressFullScreen } from 'components-layout';
	import { OnHotkey } from 'components-shared';
	import { Text } from 'pixi-svelte';

	import { getContext } from '../../../game/context';
	import { small } from '../palette';

	type Props = {
		onpress: () => void;
		autoContinueAfter?: number; // milliseconds
		hideText?: boolean;
	};
	const props: Props = $props();
	const context = getContext();
	const main = $derived(context.stateLayoutDerived.mainLayout());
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
		<Text
			anchor={{ x: 0.5, y: 1 }}
			x={main.width * 0.5}
			y={main.height - 40}
			alpha={0.7 + 0.3 * Math.sin(beat * 3)}
			scale={Math.min(1, main.width / 700)}
			text={context.stateLayoutDerived.layoutType() === 'desktop' ? 'CLICK ANYWHERE TO CONTINUE' : 'TAP ANYWHERE TO CONTINUE'}
			style={small(26)}
		/>
	</MainContainer>
{/if}
<OnHotkey hotkey="Space" onpress={() => props.onpress()} />
<OnPressFullScreen onpress={() => props.onpress()} />
