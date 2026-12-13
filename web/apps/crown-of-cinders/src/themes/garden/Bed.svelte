<script lang="ts">
	import { Sprite } from 'pixi-svelte';
	import { FadeContainer } from 'components-pixi';

	import { getContext } from '../../game/context';
	import { BOARD_SIZES, FRAME_SIZES } from '../../game/constants';
	import BoardContainer from '../../components/BoardContainer.svelte';

	// The board has no frame: thirty dishes raked into the ash, a little darker than the ground
	// around them. After dark the dishes are picked out by the glow from the cracks.
	const context = getContext();
	const place = {
		anchor: 0.5,
		x: BOARD_SIZES.width / 2,
		y: BOARD_SIZES.height / 2,
		width: FRAME_SIZES.width,
		height: FRAME_SIZES.height,
	};
</script>

<BoardContainer>
	<Sprite key="bed_day.png" {...place} />
	<FadeContainer show={context.stateGame.gameType === 'freegame'} duration={900}>
		<Sprite key="bed_night.png" {...place} alpha={0.8} />
	</FadeContainer>
</BoardContainer>
