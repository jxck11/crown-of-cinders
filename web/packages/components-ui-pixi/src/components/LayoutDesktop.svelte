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
	<UiBarBackdrop y={H - 215} height={215} />
	<Container y={H - 88}>
		<Container x={80} y={0} scale={0.6}>
			{@render props.buttonMenu({ anchor: 0.5 })}
		</Container>
		<Container x={244} y={0} scale={0.72}>
			{@render props.buttonBuyBonus({ anchor: 0.5 })}
		</Container>
		<Container x={545} y={-52}>
			{@render props.amountBalance({ stacked: true })}
		</Container>
		<Container x={W * 0.5 - 180} y={0} scale={0.62}>
			{@render props.buttonAutoSpin({ anchor: 0.5 })}
		</Container>
		<Container x={W * 0.5} y={-12} scale={0.84}>
			{@render props.buttonBet({ anchor: 0.5 })}
		</Container>
		<Container x={W * 0.5 + 180} y={0} scale={0.62}>
			{@render props.buttonTurbo({ anchor: 0.5 })}
		</Container>
		<Container x={1300} y={-52}>
			{@render props.amountWin({ stacked: true })}
		</Container>
		<Container x={1495} y={0} scale={0.5}>
			{@render props.buttonDecrease({ anchor: 0.5 })}
		</Container>
		<Container x={1672} y={-50} scale={0.9}>
			{@render props.amountBet({ stacked: true })}
		</Container>
		<Container x={1849} y={0} scale={0.5}>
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
		<Container x={80} y={H - 88}>
			<Container scale={0.66} y={-112 * 4}>
				{@render props.buttonPayTable({ anchor: 0.5 })}
			</Container>
			<Container scale={0.66} y={-112 * 3}>
				{@render props.buttonGameRules({ anchor: 0.5 })}
			</Container>
			<Container scale={0.66} y={-112 * 2}>
				{@render props.buttonSettings({ anchor: 0.5 })}
			</Container>
			<Container scale={0.66} y={-112}>
				{@render props.buttonSoundSwitch({ anchor: 0.5 })}
			</Container>
			<Container scale={0.66}>
				{@render props.buttonMenuClose({ anchor: 0.5 })}
			</Container>
		</Container>
	</MainContainer>
{/if}
