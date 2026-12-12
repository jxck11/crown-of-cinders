<script lang="ts" module>
	export type EmitterEventFreeSpinCounter =
		| { type: 'freeSpinCounterShow' }
		| { type: 'freeSpinCounterHide' }
		| { type: 'freeSpinCounterUpdate'; current?: number; total?: number };
</script>

<script lang="ts">
	import { Tween } from 'svelte/motion';
	import { backOut, quadIn } from 'svelte/easing';

	import { Sprite } from 'pixi-svelte';
	import { MainContainer } from 'components-layout';
	import { FadeContainer } from 'components-pixi';

	import { getContext } from '../../../game/context';
	import { BOARD_SIZES, FEATURE_NAMES } from '../../../game/constants';
	import BoardContainer from '../../../components/BoardContainer.svelte';
	import GameText from '../../../components/GameText.svelte';

	// Coyote Canyon's free spins counter: each new spin turns the number over like a card, and extra
	// spins make it jump.
	const context = getContext();
	const face = new Tween(1);
	const jump = new Tween(1);
	let shown = $state('0 / 0');
	let token = 0;
	const turnTo = async (text: string, grew: boolean) => {
		if (text === shown) return;
		const mine = ++token;
		await face.set(0, { duration: 90, easing: quadIn });
		if (mine !== token) return;
		shown = text;
		face.set(1, { duration: 200, easing: backOut });
		if (grew) jump.set(1.35, { duration: 110 }).then(() => jump.set(1, { duration: 260, easing: backOut }));
	};

	let show = $state(false);
	let current = $state(0);
	let total = $state(0);

	const isWide = $derived(context.stateGameDerived.boardLayout().wide);
	const position = $derived(context.stateGameDerived.panelLayout().counter);

	context.eventEmitter.subscribeOnMount({
		freeSpinCounterShow: () => (show = true),
		freeSpinCounterHide: () => (show = false),
		freeSpinCounterUpdate: (emitterEvent) => {
			const grew = emitterEvent.total !== undefined && emitterEvent.total > total && total > 0;
			if (emitterEvent.current !== undefined) current = emitterEvent.current;
			if (emitterEvent.total !== undefined) total = emitterEvent.total;
			if (show) turnTo(`${current} / ${total}`, grew);
			else shown = `${current} / ${total}`;
		},
	});
</script>

<MainContainer>
	<BoardContainer>
		<FadeContainer {show} {...position}>
			<Sprite key="panel.png" anchor={0.5} width={230} height={150} />
			<GameText
				anchor={0.5}
				y={-30}
				size={context.stateGame.feature === 'phoenix' ? 17 : 19}
				text={isWide && context.stateGame.feature ? FEATURE_NAMES[context.stateGame.feature] : 'FREE SPINS'}
			/>
			<GameText anchor={0.5} y={16} size={40} fill={0xffffff} scale={{ x: jump.current, y: jump.current * Math.max(0.02, face.current) }} text={shown} />
		</FadeContainer>
	</BoardContainer>
</MainContainer>
