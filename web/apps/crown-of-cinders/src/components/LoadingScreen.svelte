<script lang="ts">
	import { Container, Rectangle, Sprite } from 'pixi-svelte';
	import { FadeContainer } from 'components-pixi';
	import { MainContainer } from 'components-layout';

	import { getContext } from '../game/context';
	import { GAME_NAME, COLORS } from '../game/constants';
	import PressToContinue from './PressToContinue.svelte';
	import GameText from './GameText.svelte';

	type Props = {
		onloaded: () => void;
	};

	const props: Props = $props();
	const context = getContext();
	const BAR = { width: 420, height: 14 };

	let leaving = $state(false);
</script>

<FadeContainer show={!leaving} duration={350} oncomplete={() => leaving && props.onloaded()}>
	<MainContainer>
		<Container
			x={context.stateLayoutDerived.mainLayout().width * 0.5}
			y={context.stateLayoutDerived.mainLayout().height * 0.5}
		>
			<Rectangle anchor={0.5} width={3000} height={3000} backgroundColor={0x07040a} alpha={0.55} />
			<GameText anchor={0.5} y={-200} size={64} text={GAME_NAME} letterSpacing={6} wordWrapWidth={720} />
			<Sprite key="studioLogo" anchor={0.5} y={10} width={300} height={300 * (1140 / 1600)} />
			{#if !context.stateApp.loaded}
				<Container y={170} x={-BAR.width / 2}>
					<Rectangle {...BAR} borderRadius={7} backgroundColor={0x2a1220} />
					<Rectangle
						height={BAR.height}
						width={Math.max(BAR.height, BAR.width * (context.stateApp.loadingProgress / 100))}
						borderRadius={7}
						backgroundColor={COLORS.orange}
					/>
				</Container>
			{/if}
		</Container>
	</MainContainer>
	{#if context.stateApp.loaded && !leaving}
		<PressToContinue onpress={() => (leaving = true)} />
	{/if}
</FadeContainer>
