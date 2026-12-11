<script lang="ts">
	import { EnableSpaceHold } from 'components-shared';

	import UiFadeContainer from './UiFadeContainer.svelte';
	import LabelWin from './LabelWin.svelte';
	import UiLabel from './UiLabel.svelte';
	import UiSprite from './UiSprite.svelte';
	import ButtonPayTable from './ButtonPayTable.svelte';
	import ButtonGameRules from './ButtonGameRules.svelte';
	import ButtonSettings from './ButtonSettings.svelte';
	import ButtonTurbo from './ButtonTurbo.svelte';
	import ButtonMenu from './ButtonMenu.svelte';
	import ButtonMenuClose from './ButtonMenuClose.svelte';
	import ButtonSoundSwitch from './ButtonSoundSwitch.svelte';
	import { stateUi, stateBet, stateBetDerived } from 'state-shared';
	import { numberToCurrencyString } from 'utils-shared/amount';
	import { Button } from 'components-pixi';
	import { i18nDerived } from '../i18n/i18nDerived';
	import { UI_THEME } from '../theme';
	import { BLACK } from 'constants-shared/colors';
	import { MainContainer } from 'components-layout';
	import { Container, Rectangle, Text } from 'pixi-svelte';
	import { getContext } from '../context';
	import type { LayoutUiProps } from '../types';
	import LabelFreeSpinCounter from './LabelFreeSpinCounter.svelte';

	type Props = {
		gameName: LayoutUiProps['gameName'];
		logo: LayoutUiProps['logo'];
	};

	const props: Props = $props();
	const context = getContext();

	// Replay shows one finished round. Nothing is sent to the wallet: the Play button starts the
	// saved round, and Play Again runs the same round once more.
	const PLAY_SIZES = { width: 300, height: 110 };
	let plays = $state(0);
	const idle = $derived(context.stateXstateDerived.isIdle());
	const mode = $derived(stateBetDerived.activeBetMode());
	const costMultiplier = $derived(mode?.costMultiplier ?? 1);
	const betLabel = $derived(costMultiplier > 1 && mode?.text.title ? mode.text.title : i18nDerived.bet());
	const play = () => {
		if (!idle || !stateBet.replayBet) return;
		context.eventEmitter.broadcast({ type: 'soundPressGeneral' });
		stateBet.betToResume = JSON.parse(JSON.stringify($state.snapshot(stateBet.replayBet)));
		plays += 1;
		// @ts-ignore the game listens for this
		context.eventEmitter.broadcast({ type: 'resumeBet' });
	};
	const compact = $derived(context.stateLayoutDerived.mainLayoutStandard().scale < 0.3);
</script>

<EnableSpaceHold />

<UiFadeContainer>
	<Container x={20} scale={Math.min(1, context.stateLayoutDerived.canvasSizes().width / 800)}>
		{@render props.gameName()}
	</Container>

	<Container x={context.stateLayoutDerived.canvasSizes().width - 20}>
		{@render props.logo()}
	</Container>

	<MainContainer standard alignVertical="bottom">
		{#if stateUi.freeSpinCounterShow && ['portrait', 'tablet'].includes(context.stateLayoutDerived.layoutType())}
			<Container x={context.stateLayoutDerived.mainLayoutStandard().width * 0.5} y={120}>
				<LabelFreeSpinCounter stacked />
			</Container>
		{/if}

		{#if compact}
			<!-- very small frames: plain large lines instead of the tile, so every figure stays readable -->
			<Container
				x={context.stateLayoutDerived.mainLayoutStandard().width * 0.5}
				y={context.stateLayoutDerived.mainLayoutStandard().height - 300}
				scale={1.05}
			>
				<LabelWin stacked />
			</Container>
			{#each [`${betLabel}: ${numberToCurrencyString(stateBet.betAmount)}`, ...(costMultiplier > 1 ? [`${i18nDerived.realCost()}: ${numberToCurrencyString(stateBet.betAmount * costMultiplier)}`] : [])] as line, index}
				<Text
					anchor={0.5}
					x={context.stateLayoutDerived.mainLayoutStandard().width * 0.5}
					y={context.stateLayoutDerived.mainLayoutStandard().height - 150 + index * 62}
					text={line.toUpperCase()}
					style={{
						fontFamily: 'Inter',
						fontWeight: '800',
						fontSize: 40,
						fill: index ? UI_THEME.gold : UI_THEME.text,
						stroke: { color: 0x000000, width: 6, join: 'round' },
					}}
				/>
			{/each}
		{:else}
			<Container
				x={context.stateLayoutDerived.mainLayoutStandard().width * 0.5}
				y={context.stateLayoutDerived.mainLayoutStandard().height - 270}
				scale={0.8}
			>
				<LabelWin stacked />
			</Container>

			<Container
				x={context.stateLayoutDerived.mainLayoutStandard().width * 0.5}
				y={context.stateLayoutDerived.mainLayoutStandard().height - 150}
				scale={0.8}
			>
				<UiLabel tiled label={betLabel} value={numberToCurrencyString(stateBet.betAmount)} stacked />
				{#if costMultiplier > 1}
					<Text
						anchor={{ x: 0.5, y: 0 }}
						y={114}
						text={`${i18nDerived.realCost()}: ${numberToCurrencyString(stateBet.betAmount * costMultiplier)}`}
						style={{
							fontFamily: 'Inter',
							fontWeight: '700',
							fontSize: 26,
							letterSpacing: 1,
							fill: UI_THEME.gold,
						}}
					/>
				{/if}
			</Container>

		{/if}

		<Container
			x={context.stateLayoutDerived.mainLayoutStandard().width * 0.5 + 360}
			y={context.stateLayoutDerived.mainLayoutStandard().height - 210}
		>
			<Button anchor={0.5} sizes={PLAY_SIZES} disabled={!idle} onpress={play}>
				{#snippet children({ center, hovered, pressed })}
					<UiSprite
						key="buyBonus"
						{...center}
						anchor={0.5}
						width={PLAY_SIZES.width}
						height={PLAY_SIZES.height}
						{hovered}
						{pressed}
						{...!idle ? { backgroundColor: 0xaaaaaa } : {}}
					/>
					<Text
						x={center.x}
						y={center.y + (pressed ? 3 : 0)}
						anchor={0.5}
						text={plays > 0 ? i18nDerived.replayPlayAgain() : i18nDerived.replayPlay()}
						style={{
							align: 'center',
							fontFamily: 'Inter',
							fontWeight: '800',
							fontSize: plays > 0 ? 32 : 40,
							letterSpacing: 1,
							fill: idle ? UI_THEME.dark : 0x8a7f86,
						}}
					/>
				{/snippet}
			</Button>
		</Container>

		<Container
			x={context.stateLayoutDerived.mainLayoutStandard().width * 0.5 - 350}
			y={context.stateLayoutDerived.mainLayoutStandard().height - 270 - 15}
			scale={0.7}
		>
			<ButtonMenu />
		</Container>

		<Container
			x={context.stateLayoutDerived.mainLayoutStandard().width * 0.5 - 350}
			y={context.stateLayoutDerived.mainLayoutStandard().height - 150 - 15}
			scale={0.7}
		>
			<ButtonTurbo />
		</Container>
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
				x={context.stateLayoutDerived.mainLayoutStandard().width * 0.5 - 350}
				y={context.stateLayoutDerived.mainLayoutStandard().height - 270 - 15}
			>
				<Container scale={0.8} y={0 * 0.5 - 150 - 190 * 3}>
					<ButtonPayTable anchor={0.5} />
				</Container>

				<Container scale={0.8} y={0 * 0.5 - 150 - 190 * 2}>
					<ButtonGameRules anchor={0.5} />
				</Container>

				<Container scale={0.8} y={0 * 0.5 - 150 - 190 * 1}>
					<ButtonSettings anchor={0.5} />
				</Container>

				<Container scale={0.8} y={0 * 0.5 - 150 + 0}>
					<ButtonSoundSwitch anchor={0.5} />
				</Container>

				<Container scale={0.8} y={0 * 0.5}>
					<ButtonMenuClose anchor={0.5} />
				</Container>
			</Container>
		</MainContainer>
	{/if}
</UiFadeContainer>
