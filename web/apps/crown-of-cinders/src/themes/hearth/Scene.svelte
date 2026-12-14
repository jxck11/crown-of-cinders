<script lang="ts">
	// THE SCENE of the hearth theme: the fixed layer order, bottom to top, and the mount point of
	// every part. Integrator-owned: the workers change the components, not this file. Ask the
	// integrator for a new layer. Engine parts (reels, tumble, resume) are shared with the other themes.
	//
	//   layer                    component                 owner     notes
	//    1 the hall              scene/Background          scene     window-sized, also behind the loading page
	//    2 far air               scene/Ambient back        scene     window-sized
	//    3 hearth bed            scene/BoardBed            scene     board units, shakes with the board
	//    4 ember slabs           symbols/EmberCells under  symbols   board units
	//    5 anticipation          symbols/Anticipation      symbols   board units
	//    6 symbols               Board, TumbleBoard        engine    draw symbols/Symbol
	//    7 ember numbers, heat   symbols/EmberCells over   symbols   board units
	//    8 win amounts           win/WinPop                win       board units
	//    9 phoenix               win/Phoenix               win       window-sized
	//   10 near air              scene/Ambient front       scene     window-sized
	//   11 logo, readouts        scene/Logo, win/TumbleWin, win/Counter, win/Retrigger   main-area units (../layout.ts)
	//   12 bet bar               ui/Ui, ui/EmberToggle     bar
	//   13 pages                 win/BigWin, win/FreeSpinIntro, win/Outro                 cover the bar
	//   14 wipe                  scene/Transition          scene     covers everything
	//   -- no picture            audio/Audio               audio
	import { MainContainer } from 'components-layout';
	import { Container } from 'pixi-svelte';

	import { getContext } from '../../game/context';
	import ResumeBet from '../../components/ResumeBet.svelte';
	import Board from '../../components/Board.svelte';
	import TumbleBoard from '../../components/TumbleBoard.svelte';
	import BoardContainer from '../../components/BoardContainer.svelte';

	import Background from './scene/Background.svelte';
	import BoardBed from './scene/BoardBed.svelte';
	import Ambient from './scene/Ambient.svelte';
	import Transition from './scene/Transition.svelte';
	import Loading from './scene/Loading.svelte';
	import Logo from './scene/Logo.svelte';
	import EmberCells from './symbols/EmberCells.svelte';
	import Anticipation from './symbols/Anticipation.svelte';
	import WinPop from './win/WinPop.svelte';
	import TumbleWin from './win/TumbleWin.svelte';
	import BigWin from './win/BigWin.svelte';
	import FreeSpinIntro from './win/FreeSpinIntro.svelte';
	import Counter from './win/Counter.svelte';
	import Retrigger from './win/Retrigger.svelte';
	import Outro from './win/Outro.svelte';
	import Phoenix from './win/Phoenix.svelte';
	import Ui from './ui/Ui.svelte';
	import EmberToggle from './ui/EmberToggle.svelte';
	import Audio from './audio/Audio.svelte';

	const context = getContext();
</script>

<!-- Every layer has its own Container: a Pixi child that mounts late (an {#if} turning true) is added
     on top of its PARENT's children, so without these a late sprite would jump above later layers. -->
<Container><Background /></Container>

{#if context.stateLayout.showLoadingScreen}
	<Loading onloaded={() => (context.stateLayout.showLoadingScreen = false)} />
{:else}
	<ResumeBet />
	<Audio />

	<Container><Ambient layer="back" /></Container>

	<Container>
		<MainContainer>
			<BoardBed />
			<BoardContainer>
				<EmberCells layer="under" />
			</BoardContainer>
			<Container><Anticipation /></Container>
		</MainContainer>
	</Container>

	<Container>
		<MainContainer>
			<Board />
		</MainContainer>
		<MainContainer>
			<TumbleBoard />
		</MainContainer>
	</Container>

	<Container>
		<MainContainer>
			<BoardContainer>
				<EmberCells layer="over" />
			</BoardContainer>
			<Container><WinPop /></Container>
		</MainContainer>
	</Container>
	<Container><Phoenix /></Container>

	<Container><Ambient layer="front" /></Container>

	<Container>
		<MainContainer>
			<Container><Logo /></Container>
			<Container><TumbleWin /></Container>
			<Container><Counter /></Container>
		</MainContainer>
		<Container><Retrigger /></Container>
	</Container>

	<Container><Ui /></Container>
	<Container><EmberToggle /></Container>

	<Container><BigWin /></Container>
	<Container><FreeSpinIntro /></Container>
	<Container><Outro /></Container>
	<Container><Transition /></Container>
{/if}
