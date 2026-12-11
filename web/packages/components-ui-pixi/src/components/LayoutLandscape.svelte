<script lang="ts">
	import { stateUi } from 'state-shared';
	import { BLACK } from 'constants-shared/colors';
	import { MainContainer } from 'components-layout';
	import { Container, Rectangle } from 'pixi-svelte';

	import { getContext } from '../context';
	import type { LayoutUiProps } from '../types';
	import UiBarBackdrop from './UiBarBackdrop.svelte';

	const props: LayoutUiProps = $props();
	const context = getContext();
	const W = $derived(context.stateLayoutDerived.mainLayoutStandard().width);
	const H = $derived(context.stateLayoutDerived.mainLayoutStandard().height);
	// the spin column sits just outside the standard area on wide phones, and moves in on 16:9 screens
	const spinColumnX = $derived.by(() => {
		const layout = context.stateLayoutDerived.mainLayoutStandard();
		const rightEdge = W / 2 + context.stateLayoutDerived.canvasSizes().width / 2 / layout.scale;
		return Math.min(W + 20, rightEdge - 165);
	});
</script>

<Container x={20} scale={Math.min(1, context.stateLayoutDerived.canvasSizes().width / 800)}>
	{@render props.gameName()}
</Container>

<Container x={context.stateLayoutDerived.canvasSizes().width - 20}>
	{@render props.logo()}
</Container>

<MainContainer standard alignVertical="bottom">
	<UiBarBackdrop y={H - 250} height={250} />
	<Container y={H - 110}>
		<Container x={60} y={0} scale={0.85}>
			{@render props.buttonMenu({ anchor: 0.5 })}
		</Container>
		<Container x={300} y={0} scale={1.05}>
			{@render props.buttonBuyBonus({ anchor: 0.5 })}
		</Container>
		<Container x={660} y={-66} scale={1.3}>
			{@render props.amountBalance({ stacked: true })}
		</Container>
		<Container x={1060} y={-66} scale={1.3}>
			{@render props.amountWin({ stacked: true })}
		</Container>
		<Container x={1280} y={0} scale={0.75}>
			{@render props.buttonDecrease({ anchor: 0.5 })}
		</Container>
		<Container x={1500} y={-60} scale={1.15}>
			{@render props.amountBet({ stacked: true })}
		</Container>
		<Container x={1720} y={0} scale={0.75}>
			{@render props.buttonIncrease({ anchor: 0.5 })}
		</Container>
	</Container>

	<Container x={spinColumnX} y={H * 0.5 - 20}>
		<Container x={0} y={-215} scale={0.9}>
			{@render props.buttonAutoSpin({ anchor: 0.5 })}
		</Container>
		<Container x={0} y={0} scale={1.45}>
			{@render props.buttonBet({ anchor: 0.5 })}
		</Container>
		<Container x={0} y={215} scale={0.9}>
			{@render props.buttonTurbo({ anchor: 0.5 })}
		</Container>
	</Container>
</MainContainer>

{#if stateUi.menuOpen}
	<Rectangle
		eventMode="static"
		cursor="pointer"
		alpha={0.6}
		anchor={0.5}
		backgroundColor={BLACK}
		width={context.stateLayoutDerived.canvasSizes().width}
		height={context.stateLayoutDerived.canvasSizes().height}
		x={context.stateLayoutDerived.canvasSizes().width * 0.5}
		y={context.stateLayoutDerived.canvasSizes().height * 0.5}
		onpointerup={() => (stateUi.menuOpen = false)}
	/>

	<MainContainer standard alignVertical="bottom">
		<Container x={60} y={H - 110}>
			<Container scale={1.0} y={-200 * 4}>
				{@render props.buttonPayTable({ anchor: 0.5 })}
			</Container>
			<Container scale={1.0} y={-200 * 3}>
				{@render props.buttonGameRules({ anchor: 0.5 })}
			</Container>
			<Container scale={1.0} y={-200 * 2}>
				{@render props.buttonSettings({ anchor: 0.5 })}
			</Container>
			<Container scale={1.0} y={-200}>
				{@render props.buttonSoundSwitch({ anchor: 0.5 })}
			</Container>
			<Container scale={1.0}>
				{@render props.buttonMenuClose({ anchor: 0.5 })}
			</Container>
		</Container>
	</MainContainer>
{/if}
