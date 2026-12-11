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
</script>

<Container x={20}>
	{@render props.gameName()}
</Container>

<Container x={context.stateLayoutDerived.canvasSizes().width - 20}>
	{@render props.logo()}
</Container>

<MainContainer standard alignVertical="bottom">
	<UiBarBackdrop y={H - 520} height={520} />
	<Container y={H - 400}>
		<Container x={W * 0.5 - 600} y={0} scale={1.25}>
			{@render props.amountBalance({ stacked: true })}
		</Container>
		<Container x={W * 0.5} y={0} scale={1.25}>
			{@render props.amountWin({ stacked: true })}
		</Container>
		<Container x={W * 0.5 + 600} y={0} scale={1.15}>
			{@render props.amountBet({ stacked: true })}
		</Container>
	</Container>
	<Container y={H - 140}>
		<Container x={130} y={0}>
			{@render props.buttonMenu({ anchor: 0.5 })}
		</Container>
		<Container x={400} y={0} scale={1.2}>
			{@render props.buttonBuyBonus({ anchor: 0.5 })}
		</Container>
		<Container x={W * 0.5 - 260} y={0}>
			{@render props.buttonAutoSpin({ anchor: 0.5 })}
		</Container>
		<Container x={W * 0.5} y={-10} scale={1.3}>
			{@render props.buttonBet({ anchor: 0.5 })}
		</Container>
		<Container x={W * 0.5 + 260} y={0}>
			{@render props.buttonTurbo({ anchor: 0.5 })}
		</Container>
		<Container x={W - 400} y={0} scale={0.9}>
			{@render props.buttonDecrease({ anchor: 0.5 })}
		</Container>
		<Container x={W - 180} y={0} scale={0.9}>
			{@render props.buttonIncrease({ anchor: 0.5 })}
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
		<Container x={130} y={H - 140}>
			<Container scale={1.1} y={-190 * 4}>
				{@render props.buttonPayTable({ anchor: 0.5 })}
			</Container>
			<Container scale={1.1} y={-190 * 3}>
				{@render props.buttonGameRules({ anchor: 0.5 })}
			</Container>
			<Container scale={1.1} y={-190 * 2}>
				{@render props.buttonSettings({ anchor: 0.5 })}
			</Container>
			<Container scale={1.1} y={-190}>
				{@render props.buttonSoundSwitch({ anchor: 0.5 })}
			</Container>
			<Container scale={1.1}>
				{@render props.buttonMenuClose({ anchor: 0.5 })}
			</Container>
		</Container>
	</MainContainer>
{/if}
