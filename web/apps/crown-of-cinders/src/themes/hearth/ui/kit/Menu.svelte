<script lang="ts">
	// THE MENU: a forged panel that rises from the menu button over the dimmed game.
	// Pay table, rules, settings, sound on/off, close. Escape and a press outside close it.
	import { Container, Rectangle, Sprite, Text } from 'pixi-svelte';
	import { OnHotkey } from 'components-shared';
	import { stateModal, stateSound, stateUi } from 'state-shared';
	import { i18nDerived } from 'components-ui-pixi';

	import { getContext } from '../../../../game/context';
	import { createAnim, EASE } from '../../anim';
	import Slice from './Slice.svelte';
	import Tap from './Tap.svelte';
	import { INK, label } from './style';

	type Props = {
		x: number; // left edge of the panel
		bottom: number; // its bottom edge
		row: { w: number; h: number };
		view: { left: number; top: number; width: number; height: number }; // the window, in these units
	};
	const props: Props = $props();
	const context = getContext();
	const anim = createAnim();
	const muted = $derived(stateSound.volumeValueMaster === 0);

	const close = () => (stateUi.menuOpen = false);
	const open = (name: 'payTable' | 'gameRules' | 'settings') => () => {
		stateModal.modal = { name };
		close();
	};
	const rows = $derived([
		{ icon: 'paytable', text: i18nDerived.payTable(), onpress: open('payTable') },
		{ icon: 'rules', text: i18nDerived.info() === 'INFO' ? 'GAME RULES' : i18nDerived.info(), onpress: open('gameRules') },
		{ icon: 'settings', text: i18nDerived.settings(), onpress: open('settings') },
		{
			icon: muted ? 'sound_off' : 'sound_on',
			text: muted ? i18nDerived.soundOff() : i18nDerived.soundOn(),
			onpress: () => (stateSound.volumeValueMaster = muted ? 50 : 0),
		},
		{ icon: 'close', text: 'CLOSE', onpress: close },
	]);
	const pad = $derived(props.row.h * 0.3);
	const width = $derived(props.row.w + pad * 2);
	const height = $derived(rows.length * props.row.h + pad * 2);

	// rises and unfolds; the rows follow one after another
	let shown = $state(0);
	const proxy = { shown: 0 };
	anim.to(proxy, { shown: 1, duration: 0.32, ease: EASE.out, onUpdate: () => (shown = proxy.shown) });
	const rowIn = (index: number) => Math.min(1, Math.max(0, shown * 2.2 - index * 0.24));
</script>

<OnHotkey hotkey="Escape" onpress={close} />
<Rectangle
	eventMode="static"
	cursor="pointer"
	x={props.view.left}
	y={props.view.top}
	width={props.view.width}
	height={props.view.height}
	backgroundColor={0x050609}
	alpha={0.66 * shown}
	onpointerup={close}
/>
<Container x={props.x} y={props.bottom - height + (1 - shown) * props.row.h * 0.6} alpha={Math.min(1, shown * 1.6)}>
	<Container eventMode="static">
		<Slice key="ui_panel9.png" x={width / 2} y={height / 2} {width} {height} slice={[72, 72, 72, 72]} k={Math.min(1, (props.row.h * 1.1) / 144)} />
	</Container>
	{#each rows as row, index (index)}
		{@const k = rowIn(index)}
		<Container x={pad + (1 - k) * -props.row.h * 0.3} y={pad + index * props.row.h} alpha={k}>
			<Tap
				x={props.row.w / 2}
				y={props.row.h / 2}
				width={props.row.w}
				height={props.row.h}
				squash={0.97}
				onpress={() => {
					context.eventEmitter.broadcast({ type: 'soundPressGeneral' });
					row.onpress();
				}}
			>
				{#snippet children({ hovered, pressed })}
					{#if hovered || pressed}
						<Sprite key="fx_glow.png" anchor={0.5} width={props.row.w * 1.1} height={props.row.h * 1.5} tint={INK.ember} alpha={pressed ? 0.3 : 0.2} blendMode="add" />
					{/if}
					<Sprite key={`ui_icon_${row.icon}.png`} anchor={0.5} x={-props.row.w / 2 + props.row.h * 0.5} width={props.row.h * 0.52} height={props.row.h * 0.52} tint={hovered ? INK.hot : 0xffffff} />
					<Text anchor={{ x: 0, y: 0.5 }} x={-props.row.w / 2 + props.row.h * 1.02} text={row.text.toUpperCase()} style={label(props.row.h * 0.3, hovered ? INK.hot : INK.bone)} />
				{/snippet}
			</Tap>
			{#if index > 0}
				<Rectangle x={props.row.h * 0.2} y={-0.5} width={props.row.w - props.row.h * 0.4} height={1} backgroundColor={INK.dim} alpha={0.22} />
			{/if}
		</Container>
	{/each}
</Container>
