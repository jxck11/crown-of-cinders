<script lang="ts">
	// EMBER SPINS switch, in the bar: the 3x side bet. Shows its price ("3x BET") and its state.
	// Turning it ON costs more than 2x the bet, so it asks first (the shared confirm page, with the
	// price on it); turning it off is one press. It never starts a spin. Off while a round or autoplay runs.
	import { Container, Sprite, Text } from 'pixi-svelte';
	import { stateBet, stateBetDerived, stateMeta } from 'state-shared';
	import { i18nDerived } from 'components-ui-pixi';
	import { stateBonus } from 'components-ui-html/src/stateBonus.svelte';

	import { getContext } from '../../../../game/context';
	import { createAnim, EASE, SPRING } from '../../anim';
	import Tap from './Tap.svelte';
	import Plate from './Plate.svelte';
	import { INK, label } from './style';

	const MODE = 'EMBER';
	type Props = { x: number; y: number; w: number; h: number; round?: boolean; captions: number };
	const props: Props = $props();
	const context = getContext();
	const anim = createAnim();
	const meta = $derived(stateMeta.betModeMeta?.[MODE]);
	const active = $derived(stateBet.activeBetModeKey.toUpperCase() === MODE);
	const disabled = $derived(!context.stateXstateDerived.isIdle() || stateBetDerived.hasAutoBetCounter());
	const price = $derived(`${meta?.costMultiplier ?? 3}x ${i18nDerived.bet()}`);

	const onpress = () => {
		context.eventEmitter.broadcast({ type: 'soundPressGeneral' });
		if (active) {
			stateBet.activeBetModeKey = 'BASE';
			context.eventEmitter.broadcast({ type: 'soundBetMode', betModeKey: 'BASE' });
			return;
		}
		// more than 2x the bet: confirm first
		stateBonus.selectedBetModeKey = MODE;
		stateBonus.returnTo = null;
		context.eventEmitter.broadcast({ type: 'buyBonusConfirm' });
	};

	// the glass lights and the plate jumps when the state changes
	let lit = $state(active ? 1 : 0);
	let punch = $state(1);
	const proxy = { lit: active ? 1 : 0, punch: 1 };
	const write = () => {
		lit = proxy.lit;
		punch = proxy.punch;
	};
	let before = active;
	$effect(() => {
		if (active === before) return;
		before = active;
		anim.to(proxy, { lit: active ? 1 : 0, duration: 0.28, ease: EASE.inOut, onUpdate: write });
		anim.fromTo(proxy, { punch: active ? 1.14 : 0.94 }, { punch: 1, ...SPRING.land, onUpdate: write });
	});
</script>

{#if meta}
	{#if props.round}
		<Container x={props.x} y={props.y} scale={punch}>
			<Plate x={0} y={0} size={props.w} icon="ember" iconLit="ember_lit" {active} {disabled} {onpress} />
		</Container>
		<Container x={props.x} y={props.y + props.w * 0.5 + props.captions * 0.42}>
			<Text anchor={{ x: 0.5, y: 0 }} text={`EMBER ${meta.costMultiplier}x`} alpha={disabled ? 0.5 : 1} style={label(props.captions, active ? INK.gold : INK.dim)} />
			<Text anchor={{ x: 0.5, y: 0 }} y={props.captions * 1.08} text={active ? 'ON' : 'OFF'} alpha={disabled ? 0.5 : 1} style={label(props.captions, active ? INK.hot : INK.dim)} />
		</Container>
	{:else}
		<Container x={props.x} y={props.y} scale={punch}>
			<Tap width={props.w} height={props.h} squash={0.95} {disabled} {onpress}>
				{#snippet children({ hovered })}
					{@const size = props.h * 0.215}
					<Container alpha={disabled ? 0.55 : 1}>
						<Sprite key="ui_ember_off.png" anchor={0.5} width={props.w} height={props.h} tint={hovered ? 0xfff0d8 : 0xffffff} />
						<Sprite key="ui_ember_on.png" anchor={0.5} width={props.w} height={props.h} alpha={lit} />
						<!-- off: words right of the knob. on: dark words on the lit glass, left of the knob -->
						<Container x={(205 / 320 - 0.5) * props.w} alpha={1 - lit}>
							<Text anchor={0.5} y={-size * 0.62} text="EMBER" style={label(size, INK.bone)} />
							<Text anchor={0.5} y={size * 0.62} text={price} style={label(size * 0.92, INK.dim)} />
						</Container>
						<Container x={(118 / 320 - 0.5) * props.w} alpha={lit}>
							<Text anchor={0.5} y={-size * 0.62} text="EMBER ON" style={label(size, INK.dark)} />
							<Text anchor={0.5} y={size * 0.62} text={price} style={label(size * 0.92, 0x5a2a08)} />
						</Container>
					</Container>
				{/snippet}
			</Tap>
		</Container>
	{/if}
{/if}
