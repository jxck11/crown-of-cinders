<script lang="ts">
	import { Tween } from 'svelte/motion';
	import { cubicInOut } from 'svelte/easing';

	import { stateUi } from 'state-shared';
	import { BLACK } from 'constants-shared/colors';
	import { FadeContainer } from 'components-pixi';
	import { MainContainer } from 'components-layout';
	import { Container, Rectangle } from 'pixi-svelte';
	import { waitForResolve } from 'utils-shared/wait';

	import LabelFreeSpinCounter from './LabelFreeSpinCounter.svelte';
	import UiBarBackdrop from './UiBarBackdrop.svelte';
	import ButtonDrawer from './ButtonDrawer.svelte';
	import type { LayoutUiProps } from '../types';
	import { getContext } from '../context';

	const props: LayoutUiProps = $props();
	const context = getContext();

	const DRAWER_Y = {
		unfold: 0,
		fold: 550,
	};
	const drawerTween = new Tween(stateUi.drawerFold ? DRAWER_Y.fold : DRAWER_Y.unfold, {
		easing: cubicInOut,
	});

	const DRAWER_BUTTON_Y = {
		unfold: 0,
		fold: 50,
	};
	const drawerButtonTween = new Tween(
		stateUi.drawerFold ? DRAWER_BUTTON_Y.fold : DRAWER_BUTTON_Y.unfold,
		{
			easing: cubicInOut,
		},
	);

	let drawerButtonFadeComplete = $state(() => {});

	context.eventEmitter.subscribeOnMount({
		drawerButtonShow: async () => {
			if (!stateUi.drawerButtonShow) {
				stateUi.drawerButtonShow = true;
				await waitForResolve((resolve) => (drawerButtonFadeComplete = resolve));
			}
		},
		drawerButtonHide: async () => {
			if (stateUi.drawerButtonShow) {
				stateUi.drawerButtonShow = false;
				await waitForResolve((resolve) => (drawerButtonFadeComplete = resolve));
			}
		},
		drawerUnfold: async () => {
			if (stateUi.drawerFold) {
				drawerButtonTween.set(DRAWER_BUTTON_Y.unfold);
				await drawerTween.set(DRAWER_Y.unfold);
			}
		},
		drawerFold: async () => {
			if (!stateUi.drawerFold) {
				drawerButtonTween.set(DRAWER_BUTTON_Y.fold);
				await drawerTween.set(DRAWER_Y.fold);
			}
		},
	});
	const W = $derived(context.stateLayoutDerived.mainLayoutStandard().width);
	const H = $derived(context.stateLayoutDerived.mainLayoutStandard().height);
</script>

<Container x={20}>
	{@render props.gameName()}
</Container>

<Container x={context.stateLayoutDerived.canvasSizes().width - 20}>
	{@render props.logo()}
</Container>

<MainContainer standard alignVertical="bottom">
	<UiBarBackdrop y={H - 760 + Math.min(drawerTween.current, 350)} height={1200} strength={0.72} />

	<!-- drawer container -->
	<Container y={drawerTween.current}>
		<Container x={W * 0.5 - 440} y={H - 440} scale={0.8}>
			{@render props.buttonMenu({ anchor: 0.5 })}
		</Container>
		<Container x={W * 0.5 - 250} y={H - 440} scale={0.95}>
			{@render props.buttonAutoSpin({ anchor: 0.5 })}
		</Container>
		<Container x={W * 0.5} y={H - 440} scale={1.4}>
			{@render props.buttonBet({ anchor: 0.5 })}
		</Container>
		<Container x={W * 0.5 + 250} y={H - 440} scale={0.95}>
			{@render props.buttonTurbo({ anchor: 0.5 })}
		</Container>
		<Container x={W * 0.5 + 432} y={H - 440} scale={0.68}>
			{@render props.buttonBuyBonus({ anchor: 0.5 })}
		</Container>
		<Container x={W * 0.5} y={H - 282} scale={1.05}>
			{@render props.amountBalance({ stacked: true })}
		</Container>
	</Container>

	<Container y={Math.min(drawerTween.current, 350)}>
		<Container x={W * 0.5} y={H - 708} scale={1.15}>
			{@render props.amountWin({ stacked: true })}
		</Container>
	</Container>
</MainContainer>

<MainContainer standard alignVertical="bottom">
	{#if stateUi.freeSpinCounterShow}
		<Container x={W * 0.5} y={H - 145}>
			<LabelFreeSpinCounter stacked />
		</Container>
	{:else}
		<Container x={W * 0.5} y={H - 145} scale={1.1}>
			{@render props.amountBet({ stacked: true })}
		</Container>
		<Container x={W * 0.5 - 270} y={H - 85} scale={0.7}>
			{@render props.buttonDecrease({ anchor: 0.5 })}
		</Container>
		<Container x={W * 0.5 + 270} y={H - 85} scale={0.7}>
			{@render props.buttonIncrease({ anchor: 0.5 })}
		</Container>
	{/if}

	<!-- drawer button -->
	<FadeContainer
		persistent
		show={stateUi.drawerButtonShow}
		oncomplete={drawerButtonFadeComplete}
		y={drawerButtonTween.current}
	>
		<Container x={W * 0.5 + 450} y={H - 135} scale={0.7}>
			<ButtonDrawer disabled={!stateUi.drawerButtonShow} anchor={0.5} />
		</Container>
	</FadeContainer>
</MainContainer>

{#if stateUi.menuOpen}
	<Rectangle
		eventMode="static"
		cursor="pointer"
		alpha={0.5}
		anchor={0.5}
		backgroundColor={BLACK}
		width={context.stateLayoutDerived.canvasSizes().width}
		height={context.stateLayoutDerived.canvasSizes().height}
		x={context.stateLayoutDerived.canvasSizes().width * 0.5}
		y={context.stateLayoutDerived.canvasSizes().height * 0.5}
		onpointerup={() => (stateUi.menuOpen = false)}
	/>

	<MainContainer standard alignVertical="bottom">
		<Container
			x={W * 0.5 - 440}
			y={H - 440}
		>
			<Container y={-218 * 4} scale={1.1}>
				{@render props.buttonPayTable({ anchor: 0.5 })}
			</Container>

			<Container y={-218 * 3} scale={1.1}>
				{@render props.buttonGameRules({ anchor: 0.5 })}
			</Container>

			<Container y={-218 * 2} scale={1.1}>
				{@render props.buttonSettings({ anchor: 0.5 })}
			</Container>

			<Container y={-218} scale={1.1}>
				{@render props.buttonSoundSwitch({ anchor: 0.5 })}
			</Container>

			<Container scale={1.1}>
				{@render props.buttonMenuClose({ anchor: 0.5 })}
			</Container>
		</Container>
	</MainContainer>
{/if}
