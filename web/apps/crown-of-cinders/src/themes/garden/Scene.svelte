<script lang="ts">
	// The scene of the garden style: the Ash King's cinder garden seen from above. There is no board
	// frame; the symbols sit in dishes raked into the ash. Engine parts (the reels, the tumble, sound,
	// the interface) are shared with the other styles; everything that is drawn is this folder's own.
	import { MainContainer } from 'components-layout';
	import { Sprite } from 'pixi-svelte';
	import { UI, UiGameName } from 'components-ui-pixi';

	import { getContext } from '../../game/context';
	import { GAME_NAME } from '../../game/constants';
	import ResumeBet from '../../components/ResumeBet.svelte';
	import Sound from '../../components/Sound.svelte';
	import Board from '../../components/Board.svelte';
	import TumbleBoard from '../../components/TumbleBoard.svelte';
	import BoardContainer from '../../components/BoardContainer.svelte';
	import Backdrop from './Backdrop.svelte';
	import Loading from './Loading.svelte';
	import Bed from './Bed.svelte';
	import Embers from './Embers.svelte';
	import Anticipation from './Anticipation.svelte';
	import King from './King.svelte';
	import KingLayer from './KingLayer.svelte';
	import Fx from './Fx.svelte';
	import Logo from './Logo.svelte';
	import TumbleWin from './TumbleWin.svelte';
	import Counter from './Counter.svelte';
	import Retrigger from './Retrigger.svelte';
	import WinPop from './WinPop.svelte';
	import Phoenix from './Phoenix.svelte';
	import Toggle from './Toggle.svelte';
	import Win from './Win.svelte';
	import Intro from './Intro.svelte';
	import Outro from './Outro.svelte';
	import Transition from './Transition.svelte';

	const context = getContext();
	const ready = $derived(!!context.stateApp.loadedAssets?.['bed_day.png'] && !!context.stateApp.loadedAssets?.['g_glow.png']);
</script>

{#if ready}
	<Backdrop layer="ground" />
{/if}

{#if context.stateLayout.showLoadingScreen}
	<Loading onloaded={() => (context.stateLayout.showLoadingScreen = false)} />
{:else}
	<ResumeBet />
	<!-- Sound starts after the first press, because browsers block audio before that. -->
	<Sound />

	<MainContainer>
		<Bed />
		<BoardContainer>
			<Embers layer="under" />
		</BoardContainer>
		<Anticipation />
		<King />
	</MainContainer>

	<MainContainer>
		<Board />
	</MainContainer>

	<MainContainer>
		<TumbleBoard />
	</MainContainer>

	<MainContainer>
		<BoardContainer>
			<Embers layer="over" />
			<Fx />
		</BoardContainer>
		<KingLayer level="over" />
	</MainContainer>

	<Backdrop layer="canopy" />

	<MainContainer>
		<Logo />
		<TumbleWin />
		<Counter />
		<Retrigger />
		<WinPop />
	</MainContainer>
	<Phoenix />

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
	<Toggle />
	<Win />
	<Intro />
	<Outro />
	<Transition />
{/if}
