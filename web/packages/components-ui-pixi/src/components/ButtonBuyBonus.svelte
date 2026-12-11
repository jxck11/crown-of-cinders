<script lang="ts">
	import { Text } from 'pixi-svelte';
	import { Button, type ButtonProps } from 'components-pixi';
	import { stateModal, stateBet, stateBetDerived } from 'state-shared';

	import UiSprite from './UiSprite.svelte';
	import { BUY_BONUS_SIZES } from '../constants';
	import { UI_THEME } from '../theme';
	import { getContext } from '../context';
	import { i18nDerived } from '../i18n/i18nDerived';

	const props: Partial<Omit<ButtonProps, 'children'>> = $props();
	const { stateXstateDerived, eventEmitter } = getContext();
	const sizes = BUY_BONUS_SIZES;
	const disabled = $derived(!stateXstateDerived.isIdle());
	const active = $derived(stateBetDerived.activeBetMode()?.type === 'activate');

	const openModal = () => (stateModal.modal = { name: 'buyBonus' });
	const disableActiveBetMode = () => (stateBet.activeBetModeKey = 'BASE');
	const onpress = () => {
		eventEmitter.broadcast({ type: 'soundPressGeneral' });

		if (active) {
			disableActiveBetMode();
		} else {
			openModal();
		}
	};

	const getState = (value: {
		active: boolean;
		disabled: boolean;
		hovered: boolean;
		pressed: boolean;
	}) => {
		if (value.disabled) return 'disabled' as const;
		if (value.pressed) return 'pressed' as const;
		if (value.hovered) return 'hovered' as const;
		if (value.active) return 'active' as const;
		return 'default' as const;
	};
</script>

<Button {...props} {sizes} {disabled} {onpress}>
	{#snippet children({ center, hovered, pressed })}
		{@const state = getState({
			active,
			disabled,
			hovered,
			pressed,
		})}

		<UiSprite
			key={active ? 'buyBonusActive' : 'buyBonus'}
			{...center}
			anchor={0.5}
			width={sizes.width}
			height={sizes.height}
			{hovered}
			{pressed}
			{active}
			{...disabled ? { backgroundColor: 0xaaaaaa } : {}}
		/>

		<Text
			x={center.x}
			y={center.y + (pressed ? 3 : 0)}
			anchor={0.5}
			text={active ? i18nDerived.disable() : i18nDerived.buyBonus()}
			style={{
				align: 'center',
				fontFamily: 'Inter',
				fontWeight: '800',
				fontSize: 36,
				letterSpacing: 1,
				fill: disabled ? 0x8a7f86 : active ? UI_THEME.gold : UI_THEME.dark,
			}}
		/>
	{/snippet}
</Button>
