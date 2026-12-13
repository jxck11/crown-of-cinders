<script lang="ts">
	import { Tween } from 'svelte/motion';
	import { backOut, quadOut, sineInOut } from 'svelte/easing';

	import { Container, Sprite } from 'pixi-svelte';
	import { FadeContainer } from 'components-pixi';
	import { bookEventAmountToCurrencyString } from 'utils-shared/amount';

	import { getContext } from '../../../game/context';
	import BoardContainer from '../../../components/BoardContainer.svelte';
	import GameText from '../../../components/GameText.svelte';

	// Coyote Canyon's tumble win plaque. It hangs like a sign: each time winnings are collected into
	// it the sign is knocked and swings to rest, and the new number drops in from above.
	const context = getContext();
	const amount = new Tween(0);
	const swing = new Tween(0);
	const drop = new Tween(0);

	let show = $state(false);

	const text = $derived(bookEventAmountToCurrencyString(amount.current));
	const position = $derived(context.stateGameDerived.panelLayout().tumbleWin);

	context.eventEmitter.subscribeOnMount({
		tumbleWinAmountShow: () => (show = true),
		tumbleWinAmountHide: () => (show = false),
		tumbleWinAmountReset: () => {
			if (!show) amount.set(0, { duration: 0 });
		},
		tumbleWinAmountUpdate: async (emitterEvent) => {
			amount.set(emitterEvent.amount, { duration: 350 });
			drop.set(1, { duration: 0 }).then(() => drop.set(0, { duration: 260, easing: backOut }));
			await swing.set(0.09, { duration: 90, easing: quadOut });
			await swing.set(-0.05, { duration: 170, easing: sineInOut });
			await swing.set(0.02, { duration: 150, easing: sineInOut });
			swing.set(0, { duration: 130, easing: sineInOut });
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
		<!-- turns about the top edge of the plaque, where it hangs -->
		<Container y={-65} rotation={swing.current}>
			<Container y={65}>
				<Sprite key="panel.png" anchor={0.5} width={270} height={130} />
				<GameText anchor={0.5} y={-28} size={18} text="TUMBLE WIN" />
				<GameText
					anchor={0.5}
					y={14 - drop.current * 16}
					alpha={1 - drop.current * 0.6}
					size={34}
					scale={Math.min(1, 9.5 / text.length)}
					{text}
				/>
			</Container>
		</Container>
	</FadeContainer>
</BoardContainer>
