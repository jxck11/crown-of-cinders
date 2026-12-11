<script lang="ts">
	import { Rectangle } from 'pixi-svelte';

	import { BOARD_SIZES } from '../game/constants';
</script>

<Rectangle isMask width={BOARD_SIZES.width} height={BOARD_SIZES.height} />
