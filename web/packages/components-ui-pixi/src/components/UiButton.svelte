<script lang="ts">
	import { Text } from 'pixi-svelte';
	import { Button, type ButtonProps } from 'components-pixi';

	import UiSprite from './UiSprite.svelte';
	import UiIcon from './UiIcon.svelte';
	import type { ButtonIcon } from '../types';
	import type { Snippet } from 'svelte';
	import { i18nDerived } from '../i18n/i18nDerived';
	import { UI_THEME } from '../theme';

	type Props = Omit<ButtonProps, 'children'> & {
		icon: ButtonIcon;
		sizes: { width: number; height: number };
		active?: boolean;
		children?: Snippet;
		variant?: 'dark' | 'light';
	};

	const {
		icon,
		active,
		variant = 'dark',
		children: childrenFromParent,
		...buttonProps
	}: Props = $props();

	// buttons in the menu stack carry a small caption so the icons are never a guess
	const CAPTIONED: ButtonIcon[] = ['payTable', 'info', 'settings', 'soundOn', 'soundOff', 'menuExit'];
	const captioned = $derived(CAPTIONED.includes(icon));
	const size = $derived(Math.min(buttonProps.sizes.width, buttonProps.sizes.height));
	const color = $derived(
		buttonProps.disabled ? 0x8a7f86 : active ? UI_THEME.emberHi : UI_THEME.gold,
	);
</script>

<Button {...buttonProps}>
	{#snippet children({ center, hovered, pressed })}
		<UiSprite
			{...center}
			anchor={0.5}
			width={buttonProps.sizes.width}
			height={buttonProps.sizes.height}
			{hovered}
			{pressed}
			{active}
			{...buttonProps.disabled ? { backgroundColor: 0xaaaaaa } : {}}
		/>

		<UiIcon
			name={icon}
			{size}
			{color}
			x={center.x}
			y={center.y + (pressed ? 3 : 0) - (captioned ? size * 0.09 : 0)}
		/>

		{#if captioned}
			<Text
				x={center.x}
				y={center.y + size * 0.27 + (pressed ? 3 : 0)}
				anchor={0.5}
				text={i18nDerived[icon]()}
				style={{
					align: 'center',
					fontFamily: 'Inter',
					fontWeight: '700',
					fontSize: size * 0.105,
					letterSpacing: 1,
					fill: 0xffffff,
				}}
			/>
		{/if}

		{@render childrenFromParent?.()}
	{/snippet}
</Button>
