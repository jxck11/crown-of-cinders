<script lang="ts">
	// STUB (bar worker owns ui/). The Ember Spins switch (the 3x side bet), at LAYOUTS[..].toggle.
	// Base game only; hidden in free spins and in replays; disabled while a round or autoplay runs.
	// It only flips stateBet.activeBetModeKey between 'BASE' and 'EMBER': it never starts a spin.
	// Words and the price are live text (social mode swaps them via stateMeta.betModeMeta).
	import { THEME } from '$theme';
	import { Container, Sprite, Text } from 'pixi-svelte';
	import { Button } from 'components-pixi';
	import { MainContainer } from 'components-layout';
	import { stateBet, stateBetDerived, stateMeta, stateUrlDerived } from 'state-shared';
	import { numberToCurrencyString } from 'utils-shared/amount';

	import { getContext } from '../../../game/context';
	import { stateXstateDerived } from '../../../game/stateXstate';
	import { createAnim, SPRING } from '../anim';
	import { LAYOUTS, type LayoutType } from '../layout';
	import { PAL, display, small } from '../palette';

	const MODE = 'EMBER';
	const context = getContext();
	const anim = createAnim();
	const meta = $derived(stateMeta.betModeMeta?.[MODE]);
	const active = $derived(stateBet.activeBetModeKey.toUpperCase() === MODE);
	const busy = $derived(!stateXstateDerived.isIdle() || stateBetDerived.hasAutoBetCounter());
	const hidden = $derived(!meta || stateUrlDerived.replay() || context.stateGame.gameType === 'freegame');
	const times = $derived(`${meta?.costMultiplier ?? 3}x`);
	const price = $derived(numberToCurrencyString(stateBet.betAmount * (meta?.costMultiplier ?? 3)));
	const title = $derived(meta?.text.title ?? THEME.boostName);
	const spot = $derived(LAYOUTS[context.stateLayoutDerived.layoutType() as LayoutType].toggle);
	const sizes = $derived(spot.full ? { width: 552, height: 392 } : { width: 460, height: 140 });

	let punch = $state(1);
	const onpress = () => {
		if (busy) return;
		context.eventEmitter.broadcast({ type: 'soundPressGeneral' });
		stateBet.activeBetModeKey = active ? 'BASE' : MODE;
		const proxy = { punch: 0.92 };
		anim.to(proxy, { punch: 1, ...SPRING.punch, onUpdate: () => (punch = proxy.punch) });
	};
</script>

{#if !hidden}
	<MainContainer>
		<Container x={spot.x} y={spot.y} scale={spot.scale * punch} alpha={busy ? 0.6 : 1}>
			<Button anchor={0.5} {sizes} disabled={busy} {onpress}>
				{#snippet children({ center })}
					{@const key = `ui_toggle${spot.full ? '' : '_small'}_${active ? 'on' : 'off'}.png`}
					<Sprite {key} anchor={0.5} x={center.x} y={center.y} {...sizes} />
					{#if spot.full}
						<Text anchor={0.5} x={center.x} y={70} text={title} style={display(50, active ? PAL.ember3 : PAL.ash)} />
						<Text anchor={0.5} x={center.x} y={176} text={meta?.text.description ?? ''} style={{ ...small(26), align: 'center', lineHeight: 36, wordWrap: true, wordWrapWidth: 470 }} />
						<Text anchor={0.5} x={center.x} y={286} text={`${times}  ${price}`} style={small(32, PAL.ember3)} />
						<Text anchor={0.5} x={center.x} y={344} text={active ? 'ON' : 'OFF'} style={display(34, active ? PAL.ember3 : PAL.stone3)} />
					{:else}
						<Text anchor={{ x: 0, y: 0.5 }} x={30} y={46} text={title} scale={Math.min(1, 12 / title.length)} style={display(34, active ? PAL.ember3 : PAL.ash)} />
						<Text anchor={{ x: 0, y: 0.5 }} x={30} y={98} text={`${times}  ${price}`} style={small(28)} />
						<Text anchor={{ x: 1, y: 0.5 }} x={sizes.width - 30} y={70} text={active ? 'ON' : 'OFF'} style={display(40, active ? PAL.ember3 : PAL.stone3)} />
					{/if}
				{/snippet}
			</Button>
		</Container>
	</MainContainer>
{/if}
