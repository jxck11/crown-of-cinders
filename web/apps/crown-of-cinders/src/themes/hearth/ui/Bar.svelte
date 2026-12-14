<script lang="ts">
	// THE BET BAR of the hearth theme, in play. One arrangement table per layout type (./geometry.ts),
	// one set of controls (./kit). Behaviour and state are the shared ones of components-ui-pixi /
	// state-shared, unchanged: this file only places and draws.
	//   order everywhere: Menu, Sound | BALANCE | Buy Bonus, Ember Spins | WIN | - TOTAL BET + | Auto, SPIN, Turbo
	//   free spins: buy, ember and the bet steppers go; the bet readout becomes the spins counter, WIN the total
	//   uiHide / uiShow (awaited by the round): the bar sinks behind the lower edge and returns
	import { Container, Sprite } from 'pixi-svelte';
	import { MainContainer } from 'components-layout';
	import { EnableSpaceHold } from 'components-shared';
	import { stateBet, stateBetDerived, stateConfig, stateI18nDerived, stateModal, stateSound, stateUi, stateUrlDerived } from 'state-shared';
	import { bookEventAmountToCurrencyString, numberToCurrencyString } from 'utils-shared/amount';
	import { i18nDerived } from 'components-ui-pixi';

	import { getContext } from '../../../game/context';
	import { createAnim, EASE, SPRING } from '../anim';
	import type { LayoutType } from '../layout';
	import { GEOMETRY } from './geometry';
	import Dock from './kit/Dock.svelte';
	import Plate from './kit/Plate.svelte';
	import Readout from './kit/Readout.svelte';
	import Spin from './kit/Spin.svelte';
	import Buy from './kit/Buy.svelte';
	import Ember from './kit/Ember.svelte';
	import Menu from './kit/Menu.svelte';
	import Hint from './kit/Hint.svelte';
	import ReplayCard from './kit/ReplayCard.svelte';
	import { INK, value as valueStyle } from './kit/style';
	import { Text } from 'pixi-svelte';

	// replay: the bet controls and the balance go (nothing may be bet); the start card takes the board
	const props: { replay?: boolean } = $props();
	const replay = $derived(!!props.replay);
	const context = getContext();
	const anim = createAnim();
	const layoutType = $derived(context.stateLayoutDerived.layoutType() as LayoutType);
	const g = $derived(GEOMETRY[layoutType]);
	const main = $derived(context.stateLayoutDerived.mainLayout());
	const canvas = $derived(context.stateLayoutDerived.canvasSizes());
	// the window in the bar's units (the bar is bottom-aligned: its y = main.height is the window's lower edge)
	const view = $derived({
		left: (main.width - canvas.width / main.scale) / 2,
		width: canvas.width / main.scale,
		top: main.height - canvas.height / main.scale,
		height: canvas.height / main.scale,
	});

	const idle = $derived(context.stateXstateDerived.isIdle());
	const auto = $derived(stateBetDerived.hasAutoBetCounter());
	const freeSpins = $derived(context.stateGame.gameType === 'freegame');
	const social = $derived(stateUrlDerived.social());
	const flags = $derived(stateConfig.jurisdiction);
	const press = () => context.eventEmitter.broadcast({ type: 'soundPressGeneral' });

	// ---- uiHide / uiShow: always resolve (anim.play resolves on end, skip and unmount)
	let hidden = $state(0);
	const hideProxy = { hidden: 0 };
	let shown = true;
	const slide = (to: number) => anim.play(anim.to(hideProxy, { hidden: to, duration: to ? 0.3 : 0.42, ease: to ? EASE.in : EASE.out, onUpdate: () => (hidden = hideProxy.hidden) }));
	context.eventEmitter.subscribeOnMount({
		uiHide: async () => {
			if (!shown) return;
			shown = false;
			stateUi.menuOpen = false;
			await slide(1);
		},
		uiShow: async () => {
			if (shown) return;
			shown = true;
			await slide(0);
		},
		// free spins "fold the drawer": here the bar swaps to its free-spins set instead (see freeSpins)
		drawerButtonShow: () => void (stateUi.drawerButtonShow = true),
		drawerButtonHide: () => void (stateUi.drawerButtonShow = false),
		drawerFold: () => void (stateUi.drawerFold = true),
		drawerUnfold: () => void (stateUi.drawerFold = false),
		freeSpinCounterShow: () => void (stateUi.freeSpinCounterShow = true),
		freeSpinCounterHide: () => void (stateUi.freeSpinCounterShow = false),
		freeSpinCounterUpdate: (emitterEvent) => {
			if (emitterEvent.current !== undefined) stateUi.freeSpinCounterCurrent = emitterEvent.current;
			if (emitterEvent.total !== undefined) stateUi.freeSpinCounterTotal = emitterEvent.total;
			pulse('bet', 1.16);
		},
	});

	// ---- readouts: each value pulses when it changes; win and balance count to their new value
	let punch = $state({ balance: 1, win: 1, bet: 1 });
	const punchProxy = { balance: 1, win: 1, bet: 1 };
	const pulse = (name: 'balance' | 'win' | 'bet', from: number) =>
		anim.fromTo(punchProxy, { [name]: from }, { [name]: 1, ...SPRING.pop, onUpdate: () => (punch = { ...punchProxy }) });

	let win = $state(stateBet.winBookEventAmount);
	let winCount: ReturnType<typeof anim.countUp> | null = null;
	$effect(() => {
		const to = stateBet.winBookEventAmount;
		winCount?.timeline.kill();
		if (to <= 0 || to < win) return void (win = to);
		winCount = anim.countUp({ from: win, to, duration: 0.5, ease: EASE.linger, onUpdate: (next) => (win = next) });
		pulse('win', 1.22);
	});
	let balance = $state(stateBet.balanceAmount);
	let balanceCount: ReturnType<typeof anim.countUp> | null = null;
	$effect(() => {
		const to = stateBet.balanceAmount;
		balanceCount?.timeline.kill();
		if (Math.abs(to - balance) < 1e-9) return;
		const up = to > balance;
		balanceCount = anim.countUp({ from: balance, to, duration: up ? 0.6 : 0.25, ease: EASE.outSoft, onUpdate: (next) => (balance = next) });
		if (up) pulse('balance', 1.1);
	});
	const cost = $derived(stateBetDerived.betCost());
	let costBefore = cost;
	$effect(() => {
		if (cost === costBefore) return;
		pulse('bet', cost > costBefore ? 1.18 : 0.86);
		costBefore = cost;
	});

	// ---- the shared behaviours, word for word (components-ui-pixi ButtonIncrease / Decrease / AutoSpin / Turbo / SoundSwitch / LabelBet)
	const options = $derived([...stateConfig.betAmountOptions].sort((a, b) => a - b));
	const smallest = $derived(options[0]);
	const biggest = $derived(options[options.length - 1]);
	const increase = () => {
		press();
		stateBetDerived.setBetAmount(options.find((option) => option > stateBet.betAmount) || biggest);
	};
	const decrease = () => {
		press();
		stateBetDerived.setBetAmount([...options].reverse().find((option) => option < stateBet.betAmount) || smallest);
	};
	const autoDisabled = $derived(stateBet.isSpaceHold || (!idle && !auto) || !stateBetDerived.isBetCostAvailable());
	const pressAuto = () => {
		press();
		if (auto) stateBet.autoSpinsCounter = 0;
		else stateModal.modal = { name: 'autoSpin' };
	};
	const pressTurbo = () => {
		press();
		stateBetDerived.updateIsTurbo(!stateBet.isTurbo, { persistent: true });
	};
	context.eventEmitter.subscribeOnMount({
		stopButtonClick: () => stateBetDerived.updateIsTurbo(true, { persistent: false }),
		stopButtonEnable: () => stateBetDerived.updateIsTurbo(false, { persistent: false }),
	});
	const muted = $derived(stateSound.volumeValueMaster === 0);
	const pressSound = () => {
		press();
		stateSound.volumeValueMaster = muted ? 50 : 0;
	};
	const openBetMenu = () => {
		press();
		stateModal.modal = { name: 'betAmountMenu' };
	};

	const words = $derived({
		bet: social ? 'TOTAL PLAY' : stateI18nDerived.translate('TOTAL BET'),
		win: freeSpins ? stateI18nDerived.translate('TOTAL WIN') : i18nDerived.win(),
		auto: auto ? i18nDerived.stop() : 'AUTO',
	});
	const count = $derived(stateBet.autoSpinsCounter === Infinity ? '∞' : `${stateBet.autoSpinsCounter}`);
	const caption = (text: string) => (g.captions ? text : undefined);
</script>

{#if !flags.disabledSpacebar && !replay}
	<EnableSpaceHold />
{/if}

{#snippet winReadout()}
	<Readout x={g.win.x} y={g.win.y} width={g.win.w} height={g.win.h} label={words.win} value={bookEventAmountToCurrencyString(win)} fill={win > 0 ? INK.gold : INK.bone} punch={punch.win} />
{/snippet}

<Container alpha={1 - hidden} visible={hidden < 0.999} eventMode={hidden > 0.01 ? 'none' : 'passive'}>
	{#if g.win.main}
		<MainContainer>
			<Container y={hidden * 40}>
				{@render winReadout()}
			</Container>
		</MainContainer>
	{/if}

	{#if replay}
		<MainContainer>
			<ReplayCard />
		</MainContainer>
	{/if}

	<MainContainer alignVertical="bottom">
		<Container y={hidden * g.dock.height * 0.7}>
			<Container>
				<Dock left={view.left} right={view.left + view.width} bottom={main.height} height={g.dock.height} tile={g.dock.tile} />
				{#if g.divider}
					<Sprite key="ui_divider_v.png" anchor={0.5} x={g.divider.x} y={g.divider.y} width={(g.divider.h * 30) / 140} height={g.divider.h} />
				{/if}
			</Container>

			<Container>
				<Plate {...g.menu} icon={stateUi.menuOpen ? 'close' : 'menu'} caption={caption(i18nDerived.menu())} captionSize={g.captions} onpress={() => (press(), (stateUi.menuOpen = !stateUi.menuOpen))} />
				<Plate {...g.sound} icon={muted ? 'sound_off' : 'sound_on'} caption={caption(layoutType === 'desktop' ? 'SOUND' : '')} captionSize={g.captions} onpress={pressSound} />
				{#if replay}
					<Readout x={g.balance.x} y={g.balance.y} width={g.balance.w} height={g.balance.h} label={i18nDerived.replay()} value={(stateBetDerived.activeBetMode()?.text.title || 'BASE').toUpperCase()} fill={INK.gold} />
				{:else}
					<Readout x={g.balance.x} y={g.balance.y} width={g.balance.w} height={g.balance.h} label={i18nDerived.balance()} value={numberToCurrencyString(balance)} punch={punch.balance} />
				{/if}

				{#if !g.win.main}
					{@render winReadout()}
				{/if}

				{#if replay}
					<Readout x={g.bet.x} y={g.bet.y} width={g.bet.w + g.minus.size} height={g.bet.h} label={i18nDerived.realCost()} value={numberToCurrencyString((stateBet.betAmount || 1) * stateBetDerived.modeCostMultiplier())} />
				{:else if freeSpins}
					<Readout x={g.bet.x} y={g.bet.y} width={g.bet.w + g.minus.size} height={g.bet.h} label={i18nDerived.freeSpins()} value={`${stateUi.freeSpinCounterCurrent} / ${stateUi.freeSpinCounterTotal}`} fill={INK.gold} punch={punch.bet} />
				{:else}
					{#if !flags.disabledBuyFeature}
						<Buy {...g.buy} captions={g.captions} />
					{/if}
					<Ember {...g.ember} captions={g.captions} />
					<Plate {...g.minus} art="step" icon="minus" repeat disabled={!idle || auto || stateBet.betAmount <= smallest} onpress={decrease} />
					<Readout
						x={g.bet.x}
						y={g.bet.y}
						width={g.bet.w}
						height={g.bet.h}
						label={words.bet}
						value={numberToCurrencyString(cost)}
						fill={stateBet.activeBetModeKey.toUpperCase() === 'EMBER' ? INK.gold : INK.bone}
						punch={punch.bet}
						disabled={!idle || auto}
						onpress={openBetMenu}
					/>
					<Plate {...g.plus} art="step" icon="plus" repeat disabled={!idle || auto || stateBet.betAmount >= biggest} onpress={increase} />
				{/if}

				{#if !flags.disabledAutoplay && !replay && (!freeSpins || auto)}
					<Plate {...g.auto} icon="autoplay" hideIcon={auto} active={auto} disabled={autoDisabled} caption={caption(words.auto)} captionSize={g.captions} onpress={pressAuto}>
						{#if auto}
							<!-- running: the spins left, and the press that stops it -->
							<Text anchor={0.5} text={count} style={valueStyle(g.auto.size * (count.length > 2 ? 0.24 : count === '∞' ? 0.42 : 0.32), INK.hot)} />
						{/if}
					</Plate>
				{/if}
				{#if !flags.disabledTurbo}
					<Plate {...g.turbo} icon="turbo" iconLit="turbo_on_lit" active={stateBet.isTurbo} disabled={stateBet.isSpaceHold} caption={caption(i18nDerived.turbo())} captionSize={g.captions} onpress={pressTurbo} />
				{/if}
				{#if !replay}
					<Spin {...g.spin} />
				{/if}
				{#if g.hint && !replay}
					<Hint x={g.spin.x} y={g.spin.y - g.spin.size * 0.5 - 8} />
				{/if}
			</Container>
		</Container>

		{#if stateUi.menuOpen}
			<Menu x={Math.max(view.left + 8, g.menu.x - g.menu.size * 0.5)} bottom={g.menu.y - g.menu.size * 0.5 - 6} row={g.menuRow} {view} />
		{/if}
	</MainContainer>
</Container>
