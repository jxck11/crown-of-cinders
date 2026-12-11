<script lang="ts" module>
	export type EmitterEventTumbleWinAmount =
		| { type: 'tumbleWinAmountShow' }
		| { type: 'tumbleWinAmountHide' }
		| { type: 'tumbleWinAmountReset' }
		| { type: 'tumbleWinAmountUpdate'; amount: number };
</script>

<script lang="ts">
	import { Tween } from 'svelte/motion';
	import { backOut } from 'svelte/easing';

	import { Sprite } from 'pixi-svelte';
	import { FadeContainer } from 'components-pixi';
	import { bookEventAmountToCurrencyString } from 'utils-shared/amount';

	import { getContext } from '../game/context';
	import { BOARD_SIZES } from '../game/constants';
	import BoardContainer from './BoardContainer.svelte';
	import GameText from './GameText.svelte';

	const context = getContext();
	const amount = new Tween(0);
	const pulse = new Tween(1);

	let show = $state(false);

	// long amounts (crypto) shrink to stay inside the plaque
	const text = $derived(bookEventAmountToCurrencyString(amount.current));
	const position = $derived(context.stateGameDerived.panelLayout().tumbleWin);

	context.eventEmitter.subscribeOnMount({
		tumbleWinAmountShow: () => (show = true),
		tumbleWinAmountHide: () => (show = false),
		// the number is cleared once the panel has faded out, so it never flashes zero
		tumbleWinAmountReset: () => {
			if (!show) amount.set(0, { duration: 0 });
		},
		tumbleWinAmountUpdate: async (emitterEvent) => {
			amount.set(emitterEvent.amount, { duration: 350 });
			await pulse.set(1.18, { duration: 100 });
			pulse.set(1, { duration: 240, easing: backOut });
		},
	});
</script>

<BoardContainer>
	<FadeContainer
		{show}
		duration={200}
		{...position}
		oncomplete={() => {
			if (!show) amount.set(0, { duration: 0 });
		}}
	>
		<Sprite key="panel.png" anchor={0.5} width={270} height={130} />
		<GameText anchor={0.5} y={-28} size={18} text="TUMBLE WIN" />
		<GameText
			anchor={0.5}
			y={14}
			size={34}
			scale={pulse.current * Math.min(1, 9.5 / text.length)}
			{text}
		/>
	</FadeContainer>
</BoardContainer>
