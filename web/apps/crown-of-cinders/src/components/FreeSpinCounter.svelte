<script lang="ts" module>
	export type EmitterEventFreeSpinCounter =
		| { type: 'freeSpinCounterShow' }
		| { type: 'freeSpinCounterHide' }
		| { type: 'freeSpinCounterUpdate'; current?: number; total?: number };
</script>

<script lang="ts">
	import { Sprite } from 'pixi-svelte';
	import { MainContainer } from 'components-layout';
	import { FadeContainer } from 'components-pixi';

	import { getContext } from '../game/context';
	import { BOARD_SIZES, FEATURE_NAMES } from '../game/constants';
	import BoardContainer from './BoardContainer.svelte';
	import GameText from './GameText.svelte';

	const context = getContext();

	let show = $state(false);
	let current = $state(0);
	let total = $state(0);

	const isWide = $derived(context.stateGameDerived.boardLayout().wide);
	const position = $derived(context.stateGameDerived.panelLayout().counter);

	context.eventEmitter.subscribeOnMount({
		freeSpinCounterShow: () => (show = true),
		freeSpinCounterHide: () => (show = false),
		freeSpinCounterUpdate: (emitterEvent) => {
			if (emitterEvent.current !== undefined) current = emitterEvent.current;
			if (emitterEvent.total !== undefined) total = emitterEvent.total;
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
			<GameText anchor={0.5} y={16} size={40} fill={0xffffff} text={`${current} / ${total}`} />
		</FadeContainer>
	</BoardContainer>
</MainContainer>
