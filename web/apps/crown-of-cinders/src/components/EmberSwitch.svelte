<script lang="ts">
	import { THEME } from '$theme';
	import { Tween } from 'svelte/motion';
	import { cubicOut } from 'svelte/easing';

	import { Container, Graphics, Text } from 'pixi-svelte';
	import { Button } from 'components-pixi';
	import { MainContainer } from 'components-layout';
	import { stateBet, stateBetDerived, stateMeta, stateUrlDerived } from 'state-shared';
	import { numberToCurrencyString } from 'utils-shared/amount';

	import { getContext } from '../game/context';
	import { stateXstateDerived } from '../game/stateXstate';
	import GameText from './GameText.svelte';

	// Ember Spins on the main screen: a switch beside the board. Turning it on only arms the mode,
	// the next spin is still started by the player. Wide screens get a panel with the details,
	// small and upright screens a compact pill.
	const MODE = 'EMBER';
	const context = getContext();
	const meta = $derived(stateMeta.betModeMeta?.[MODE]);
	const active = $derived(stateBet.activeBetModeKey.toUpperCase() === MODE);
	const busy = $derived(!stateXstateDerived.isIdle() || stateBetDerived.hasAutoBetCounter());
	const hidden = $derived(
		!meta || stateUrlDerived.replay() || context.stateGame.gameType === 'freegame',
	);
	const price = $derived(numberToCurrencyString(stateBet.betAmount * (meta?.costMultiplier ?? 3)));
	const times = $derived(`${meta?.costMultiplier ?? 3}x`);

	const layout = $derived.by(() => {
		const type = context.stateLayoutDerived.layoutType();
		if (type === 'desktop') return { full: true, x: 1222, y: 318, scale: 1 };
		// the Ash King stands on the left, so on wide phones the switch sits right of the board, above the bet
		if (type === 'landscape') return { full: false, x: 1245, y: 690, scale: 1.05 };
		if (type === 'tablet') return { full: false, x: 150, y: 150, scale: 1 };
		return { full: false, x: 162, y: 985, scale: 1.2 };
	});
	const sizes = $derived(layout.full ? { width: 270, height: 196 } : { width: 230, height: 70 });

	const knob = new Tween(0, { duration: 160, easing: cubicOut });
	$effect(() => {
		knob.set(active ? 1 : 0);
	});

	const onpress = () => {
		if (busy) return;
		context.eventEmitter.broadcast({ type: 'soundPressGeneral' });
		stateBet.activeBetModeKey = active ? 'BASE' : MODE;
	};

	const small = { fontFamily: 'Inter', fontWeight: '700', letterSpacing: 0.5 } as const;
</script>

{#if !hidden}
	<MainContainer>
		<Container x={layout.x} y={layout.y} scale={layout.scale} alpha={busy ? 0.55 : 1}>
			<Button anchor={0.5} {sizes} disabled={busy} {onpress}>
				{#snippet children({ center, hovered })}
					<Graphics
						draw={(graphics) => {
							graphics.clear();
							graphics
								.roundRect(0, 0, sizes.width, sizes.height, layout.full ? 16 : 35)
								.fill({ color: 0x140a14, alpha: 0.9 })
								.stroke({
									color: active ? 0xff8a2a : hovered ? 0xffd56b : 0xb98a3a,
									width: active ? 3 : 2,
								});
						}}
					/>

					{#if layout.full}
						<GameText anchor={0.5} x={center.x} y={30} size={25} text={meta?.text.title ?? THEME.boostName} />
						<Text
							anchor={0.5}
							x={center.x}
							y={72}
							text={meta?.text.description ?? ''}
							style={{
								...small,
								fontWeight: '500',
								fontSize: 14,
								align: 'center',
								fill: 0xe9dccf,
								lineHeight: 19,
								wordWrap: true,
								wordWrapWidth: 236,
							}}
						/>
						<Text
							anchor={0.5}
							x={center.x}
							y={126}
							text={`${times}  ${price} per spin`}
							scale={Math.min(1, 26 / `${times}  ${price} per spin`.length)}
							style={{ ...small, fontSize: 16, fill: 0xffd56b }}
						/>
					{:else}
						<Text
							anchor={{ x: 0, y: 0.5 }}
							x={22}
							y={24}
							text={meta?.text.title ?? THEME.boostName}
							scale={Math.min(1, 11 / (meta?.text.title ?? THEME.boostName).length)}
							style={{ ...small, fontWeight: '800', fontSize: 17, fill: 0xffd56b }}
						/>
						<Text
							anchor={{ x: 0, y: 0.5 }}
							x={22}
							y={47}
							text={`${times}  ${price}`}
							scale={Math.min(1, 14 / `${times}  ${price}`.length)}
							style={{ ...small, fontSize: 16, fill: 0xe9dccf }}
						/>
					{/if}

					<!-- the switch -->
					<Container x={layout.full ? sizes.width / 2 - 29 : sizes.width - 78} y={layout.full ? 150 : 21}>
						<Graphics
							draw={(graphics) => {
								graphics.clear();
								graphics
									.roundRect(0, 0, 58, 28, 14)
									.fill({ color: active ? 0xe2571c : 0x3a2c34 })
									.stroke({ color: active ? 0xffc65a : 0x6b5a60, width: 2 });
								graphics.circle(14 + knob.current * 30, 14, 10).fill({ color: active ? 0xfff3be : 0xa8989c });
							}}
						/>
						<Text
							anchor={0.5}
							x={active ? 20 : 39}
							y={14}
							text={active ? 'ON' : 'OFF'}
							style={{ ...small, fontWeight: '800', fontSize: 10, fill: active ? 0xfff3be : 0xa8989c }}
						/>
					</Container>
				{/snippet}
			</Button>
		</Container>
	</MainContainer>
{/if}
