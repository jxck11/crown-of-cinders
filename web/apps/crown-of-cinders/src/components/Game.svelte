<script lang="ts">
	import { onMount } from 'svelte';

	import { EnablePixiExtension } from 'components-pixi';
	import { EnableHotkey } from 'components-shared';
	import { MainContainer } from 'components-layout';
	import { App, Sprite } from 'pixi-svelte';
	import { stateModal } from 'state-shared';

	import { UI, UiGameName } from 'components-ui-pixi';
	import { GameVersion, Modals } from 'components-ui-html';

	import { getContext } from '../game/context';
	import { GAME_NAME, GAME_VERSION } from '../game/constants';
	import EnableSound from './EnableSound.svelte';
	import EnableGameActor from './EnableGameActor.svelte';
	import ResumeBet from './ResumeBet.svelte';
	import Sound from './Sound.svelte';
	import Background from './Background.svelte';
	import LoadingScreen from './LoadingScreen.svelte';
	import BoardFrame from './BoardFrame.svelte';
	import Board from './Board.svelte';
	import Embers from './Embers.svelte';
	import EmberSwitch from './EmberSwitch.svelte';
	import Anticipations from './Anticipations.svelte';
	import AshKing from './AshKing.svelte';
	import AshKingFront from './AshKingFront.svelte';
	import TumbleBoard from './TumbleBoard.svelte';
	import TumbleWinAmount from './TumbleWinAmount.svelte';
	import WinPop from './WinPop.svelte';
	import BoardFx from './BoardFx.svelte';
	import BoardContainer from './BoardContainer.svelte';
	import PhoenixFlash from './PhoenixFlash.svelte';
	import Win from './Win.svelte';
	import FreeSpinIntro from './FreeSpinIntro.svelte';
	import FreeSpinCounter from './FreeSpinCounter.svelte';
	import FreeSpinRetrigger from './FreeSpinRetrigger.svelte';
	import FreeSpinOutro from './FreeSpinOutro.svelte';
	import Transition from './Transition.svelte';
	import PayTable from './PayTable.svelte';
	import GameRules from './GameRules.svelte';

	const context = getContext();

	onMount(() => (context.stateLayout.showLoadingScreen = true));

	context.eventEmitter.subscribeOnMount({
		buyBonusConfirm: () => {
			stateModal.modal = { name: 'buyBonusConfirm' };
		},
	});
</script>

<App>
	<EnableSound />
	<EnableHotkey />
	<EnableGameActor />
	<EnablePixiExtension />

	<Background />

	{#if context.stateLayout.showLoadingScreen}
		<LoadingScreen onloaded={() => (context.stateLayout.showLoadingScreen = false)} />
	{:else}
		<ResumeBet />
		<!-- Sound starts after the first press, because browsers block audio before that. -->
		<Sound />

		<MainContainer>
			<AshKing />
		</MainContainer>

		<MainContainer>
			<BoardFrame layer="back" />
			<Embers layer="tile" />
			<Anticipations layer="back" />
		</MainContainer>

		<MainContainer>
			<Board />
		</MainContainer>

		<MainContainer>
			<TumbleBoard />
		</MainContainer>

		<MainContainer>
			<Anticipations layer="front" />
			<BoardFrame layer="front" />
			<Embers layer="label" />
			<BoardContainer>
				<BoardFx />
			</BoardContainer>
			<TumbleWinAmount />
			<FreeSpinRetrigger />
		</MainContainer>

		<MainContainer>
			<AshKingFront level="over" />
		</MainContainer>

		<MainContainer>
			<WinPop />
		</MainContainer>

		<FreeSpinCounter />
		<PhoenixFlash />

		<UI>
			{#snippet gameName()}
				<UiGameName
					name={context.stateGameDerived.boardLayout().wide &&
					context.stateLayoutDerived.canvasSizes().width >= 760
						? GAME_NAME
						: ''}
				/>
			{/snippet}
			{#snippet logo()}
				{@const logoWidth = Math.min(
					context.stateGameDerived.boardLayout().wide ? 150 : 104,
					context.stateLayoutDerived.canvasSizes().width * 0.17,
				)}
				<Sprite key="studioLockup" anchor={{ x: 1, y: 0 }} y={8} width={logoWidth} height={logoWidth * (230 / 600)} />
			{/snippet}
		</UI>
		<EmberSwitch />
		<Win />
		<FreeSpinIntro />
		<FreeSpinOutro />
		<Transition />
	{/if}
</App>

<Modals>
	{#snippet version()}
		<GameVersion version={GAME_VERSION} />
	{/snippet}
	{#snippet payTable()}
		<PayTable />
	{/snippet}
	{#snippet gameRules()}
		<GameRules />
	{/snippet}
</Modals>
