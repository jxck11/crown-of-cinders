<script lang="ts">
	import { Container } from 'pixi-svelte';
	import { Button, type ButtonProps } from 'components-pixi';
	import { OnHotkey } from 'components-shared';
	import { stateBetDerived } from 'state-shared';

	import UiSprite from './UiSprite.svelte';
	import UiIcon from './UiIcon.svelte';
	import ButtonBetProvider from './ButtonBetProvider.svelte';
	import { BET_BUTTON_SIZE } from '../constants';

	const props: Partial<Omit<ButtonProps, 'children'>> = $props();
	const disabled = $derived(!stateBetDerived.isBetCostAvailable());
	const sizes = { width: BET_BUTTON_SIZE, height: BET_BUTTON_SIZE };
</script>

<ButtonBetProvider>
	{#snippet children({ key, onpress })}
		{@const off = disabled || ['spin_disabled', 'stop_disabled'].includes(key)}
		<OnHotkey hotkey="Space" {disabled} {onpress} />
		<Button {...props} {sizes} {onpress} {disabled}>
			{#snippet children({ center, hovered, pressed })}
				<Container {...center}>
					<UiSprite
						key="bet"
						width={sizes.width}
						height={sizes.height}
						anchor={0.5}
						{hovered}
						{pressed}
						{...off ? { backgroundColor: 0xaaaaaa } : {}}
					/>
					<UiIcon
						name={['spin_default', 'spin_disabled'].includes(key) ? 'spin' : 'stop'}
						size={sizes.width * 1.15}
						color={off ? 0x8a7f86 : 0xffffff}
						y={pressed ? 3 : 0}
					/>
				</Container>
			{/snippet}
		</Button>
	{/snippet}
</ButtonBetProvider>
