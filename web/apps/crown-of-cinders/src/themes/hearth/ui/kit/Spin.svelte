<script lang="ts">
	// THE SPIN BUTTON. Behaviour is the shared ButtonBetProvider, unchanged: idle -> 'bet' (or the
	// "not enough balance" message, no request), busy -> 'stopButtonClick' (ends autoplay, fast-forwards).
	// Space is mapped to it (not while a page is open, not when the jurisdiction turns Space off).
	// States: ready (breathing glow), hover, pressed (squash + spring), unaffordable (cold iron),
	// STOP (square glyph, sparks circling while the reels run), busy without stop (cold iron, arrows turning).
	import { Container, Sprite } from 'pixi-svelte';
	import { OnHotkey } from 'components-shared';
	import { stateConfig, stateModal } from 'state-shared';
	import ButtonBetProvider from 'components-ui-pixi/src/components/ButtonBetProvider.svelte';

	import { createAnim, EASE } from '../../anim';
	import Tap from './Tap.svelte';
	import { INK } from './style';

	type Props = { x: number; y: number; size: number };
	const props: Props = $props();
	const anim = createAnim();
	const face = $derived(props.size * 0.85);

	let time = $state(0);
	anim.tick((_dt, _time, real) => (time += real));

	// the answer to a press: a ring of heat leaves the button, the button kicks round and settles
	let ring = $state(0);
	let kick = $state(0);
	const proxy = { ring: 0, kick: 0 };
	const write = () => {
		ring = proxy.ring;
		kick = proxy.kick;
	};
	const answer = () => {
		anim.fromTo(proxy, { ring: 0.001 }, { ring: 1, duration: 0.5, ease: EASE.out, onUpdate: write });
		anim
			.timeline()
			.to(proxy, { kick: -0.12, duration: 0.07, ease: EASE.outSoft, onUpdate: write })
			.to(proxy, { kick: 0, duration: 0.6, ease: EASE.settle, onUpdate: write });
	};
</script>

<ButtonBetProvider>
	{#snippet children({ key, onpress })}
		{@const slam = !stateConfig.jurisdiction.disabledSlamstop}
		{@const stop = key === 'stop_default' && slam}
		{@const turning = key === 'stop_disabled' || (key === 'stop_default' && !slam)}
		{@const cold = key === 'spin_disabled' || turning}
		<OnHotkey hotkey="Space" disabled={!!stateModal.modal || stateConfig.jurisdiction.disabledSpacebar} {onpress} />
		<Container x={props.x} y={props.y}>
			<Sprite key="ui_spin_seat.png" anchor={0.5} width={props.size} height={props.size} />
			{#if !cold}
				<Sprite key="fx_glow.png" anchor={0.5} width={props.size * 1.5} height={props.size * 1.5} tint={INK.ember} alpha={0.3 + 0.12 * Math.sin(time * 2.2)} blendMode="add" />
			{/if}
			<Tap
				width={face}
				height={face}
				squash={0.93}
				disabled={turning}
				onpress={() => {
					if (!cold) answer();
					onpress();
				}}
			>
				{#snippet children({ hovered, pressed })}
					<Container rotation={kick}>
						<Sprite key={`ui_spin_${cold ? 'disabled' : stop ? 'stop' : pressed ? 'pressed' : hovered ? 'hover' : 'idle'}.png`} anchor={0.5} width={face} height={face} />
					</Container>
					{#if turning}
						<Sprite key="ui_icon_spin.png" anchor={0.5} width={face * 0.36} height={face * 0.36} rotation={time * 5} alpha={0.85} />
					{/if}
					{#if stop}
						{#each [0, 1, 2] as spark (spark)}
							{@const angle = time * 3.4 + (spark * Math.PI * 2) / 3}
							<Sprite key="fx_spark.png" anchor={0.5} x={Math.cos(angle) * face * 0.385} y={Math.sin(angle) * face * 0.385} width={face * 0.2} height={face * 0.2} rotation={angle + Math.PI / 2} tint={INK.hot} blendMode="add" />
						{/each}
					{/if}
				{/snippet}
			</Tap>
			{#if ring > 0 && ring < 1}
				<Sprite key="fx_ring.png" anchor={0.5} width={face * (0.9 + ring * 0.9)} height={face * (0.9 + ring * 0.9)} tint={INK.hot} alpha={(1 - ring) * 0.9} blendMode="add" />
			{/if}
		</Container>
	{/snippet}
</ButtonBetProvider>
