<script lang="ts">
	import { Sprite, Text } from 'pixi-svelte';

	import { getContext } from '../game/context';
	import { BOARD_SIZES, FRAME_SIZES, GAME_NAME, FONT_FAMILY, COLORS, FEATURE_NAMES } from '../game/constants';
	import BoardContainer from './BoardContainer.svelte';

	type Props = { layer: 'back' | 'front' };

	const props: Props = $props();
	const context = getContext();
	const title = $derived(
		context.stateGame.gameType === 'freegame' && context.stateGame.feature
			? FEATURE_NAMES[context.stateGame.feature]
			: GAME_NAME,
	);
	// tablets show the title above the board; on upright phones the Ash King stands there instead
	const showTitle = $derived(
		!context.stateGameDerived.boardLayout().wide &&
			context.stateLayoutDerived.layoutType() !== 'portrait',
	);
</script>

<BoardContainer>
	<Sprite
		key={props.layer === 'back' ? 'frameBg' : 'frameEdge'}
		anchor={0.5}
		x={BOARD_SIZES.width / 2}
		y={BOARD_SIZES.height / 2}
		width={FRAME_SIZES.width}
		height={FRAME_SIZES.height}
	/>
	{#if props.layer === 'front' && context.stateGameDerived.boardLayout().wide}
		<!-- the game's name on a plaque that sits on the frame's top edge -->
		<Sprite key="logoPlaque" anchor={0.5} x={BOARD_SIZES.width / 2} y={-37} width={330} height={88} />
	{/if}
	{#if props.layer === 'front' && showTitle}
		<Text
			text={title}
			anchor={{ x: 0.5, y: 1 }}
			x={BOARD_SIZES.width / 2}
			y={-56}
			style={{
				fontFamily: FONT_FAMILY,
				fontWeight: '900',
				fontSize: 46,
				letterSpacing: 4,
				fill: COLORS.gold,
				stroke: { color: COLORS.stroke, width: 6, join: 'round' },
				dropShadow: { color: 0xff3d6e, alpha: 0.7, blur: 14, distance: 0 },
			}}
		/>
	{/if}
</BoardContainer>
