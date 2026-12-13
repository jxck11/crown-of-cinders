<script lang="ts">
	import { THEME } from '$theme';
	import { Tween } from 'svelte/motion';
	import { cubicOut } from 'svelte/easing';

	import { Container, Graphics, Sprite, Text } from 'pixi-svelte';
	import { Button } from 'components-pixi';
	import { MainContainer } from 'components-layout';
	import { stateBet, stateBetDerived, stateMeta, stateUrlDerived } from 'state-shared';
	import { numberToCurrencyString } from 'utils-shared/amount';

	import { getContext } from '../../game/context';
	import { stateXstateDerived } from '../../game/stateXstate';
	import { LAYOUTS, type LayoutType } from './layout';
	import Chunky from './Chunky.svelte';
	import { PAL } from './kit';

	// Ember Spins on the main screen: a switch on a stone beside the board. Turning it on only arms
	// the mode, the next spin is still started by the player. Wide screens get a stone with the
	// details, small and upright screens a compact pill.
	const MODE = 'EMBER';
	const context = getContext();
	const meta = $derived(stateMeta.betModeMeta?.[MODE]);
	const active = $derived(stateBet.activeBetModeKey.toUpperCase() === MODE);
	const busy = $derived(!stateXstateDerived.isIdle() || stateBetDerived.hasAutoBetCounter());
	const hidden = $derived(!meta || stateUrlDerived.replay() || context.stateGame.gameType === 'freegame');
	const price = $derived(numberToCurrencyString(stateBet.betAmount * (meta?.costMultiplier ?? 3)));
	const times = $derived(`${meta?.costMultiplier ?? 3}x`);
	const title = $derived(meta?.text.title ?? THEME.boostName);

	const layout = $derived(LAYOUTS[context.stateLayoutDerived.layoutType() as LayoutType].toggle);
	const sizes = $derived(layout.full ? { width: 276, height: 196 } : { width: 230, height: 70 });

	const knob = new Tween(0, { duration: 180, easing: cubicOut });
	$effect(() => {
		knob.set(active ? 1 : 0);
	});

	const onpress = () => {
		if (busy) return;
		context.eventEmitter.broadcast({ type: 'soundPressGeneral' });
		stateBet.activeBetModeKey = active ? 'BASE' : MODE;
	};

	const small = { fontFamily: 'Inter', fontWeight: '700', letterSpacing: 0.4 } as const;
</script>

{#if !hidden}
	<MainContainer>
		<Container x={layout.x} y={layout.y} scale={layout.scale} alpha={busy ? 0.6 : 1}>
			<Button anchor={0.5} {sizes} disabled={busy} {onpress}>
				{#snippet children({ center, hovered })}
					{#if layout.full}
						{#if active}
							<Sprite key="g_glow.png" anchor={0.5} blendMode="add" tint={PAL.lava1} alpha={0.55} x={center.x} y={center.y} width={430} height={330} />
						{/if}
						<Sprite key="g_slab.png" anchor={0.5} x={center.x} y={center.y} width={sizes.width + 24} height={sizes.height + 22} tint={hovered ? 0xffffff : 0xe6e6f4} />
						<Chunky text={title} size={25} x={center.x} y={32} ink={active ? 'fire' : 'gold'} scale={Math.min(1, 12 / title.length)} />
						<Text
							anchor={0.5}
							x={center.x}
							y={78}
							text={meta?.text.description ?? ''}
							style={{ ...small, fontWeight: '600', fontSize: 13.5, align: 'center', fill: PAL.cream, lineHeight: 18.5, wordWrap: true, wordWrapWidth: 232 }}
						/>
						<Text
							anchor={0.5}
							x={center.x}
							y={127}
							text={`${times}  ${price} per spin`}
							scale={Math.min(1, 26 / `${times}  ${price} per spin`.length)}
							style={{ ...small, fontWeight: '800', fontSize: 15.5, fill: PAL.lava3 }}
						/>
					{:else}
						<Graphics
							draw={(graphics) => {
								graphics.clear();
								graphics.roundRect(0, 3, sizes.width, sizes.height, 35).fill({ color: PAL.deep, alpha: 0.6 });
								graphics
									.roundRect(0, 0, sizes.width, sizes.height, 35)
									.fill({ color: 0x27364a })
									.stroke({ color: active ? PAL.lava2 : hovered ? PAL.stone3 : 0x5f7c8e, width: active ? 3.5 : 2.5 });
							}}
						/>
						<Text
							anchor={{ x: 0, y: 0.5 }}
							x={22}
							y={24}
							text={title}
							scale={Math.min(1, 11 / title.length)}
							style={{ ...small, fontFamily: 'Titan One', fontWeight: '400', fontSize: 17, fill: active ? PAL.lava3 : PAL.gold3 }}
						/>
						<Text
							anchor={{ x: 0, y: 0.5 }}
							x={22}
							y={47}
							text={`${times}  ${price}`}
							scale={Math.min(1, 14 / `${times}  ${price}`.length)}
							style={{ ...small, fontSize: 15.5, fill: PAL.cream }}
						/>
					{/if}

					<!-- the switch: a groove in the stone with a coal that slides across and lights -->
					<Container x={layout.full ? sizes.width / 2 - 32 : sizes.width - 82} y={layout.full ? 150 : 21}>
						<Graphics
							draw={(graphics) => {
								graphics.clear();
								graphics
									.roundRect(0, 0, 64, 28, 14)
									.fill({ color: active ? PAL.lava0 : PAL.ash0 })
									.stroke({ color: active ? PAL.lava2 : PAL.ash3, width: 2.5 });
							}}
						/>
						<Text
							anchor={0.5}
							x={active ? 21 : 43}
							y={14}
							text={active ? 'ON' : 'OFF'}
							style={{ ...small, fontWeight: '800', fontSize: 10.5, fill: active ? PAL.lava3 : 0xa9a6c8 }}
						/>
						{#if active}
							<Sprite key="g_glow.png" anchor={0.5} blendMode="add" tint={PAL.lava2} x={14 + knob.current * 36} y={14} width={64} height={64} alpha={0.8} />
						{/if}
						<Sprite
							key="g_coal.png"
							anchor={0.5}
							x={14 + knob.current * 36}
							y={14}
							width={30}
							height={30}
							rotation={knob.current * 3}
							tint={active ? 0xffffff : 0x7c7a9c}
						/>
					</Container>
				{/snippet}
			</Button>
		</Container>
	</MainContainer>
{/if}
