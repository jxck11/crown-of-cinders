<script lang="ts" module>
	import { Rectangle, type RectangleProps } from 'pixi-svelte';

	export type Props = RectangleProps & { key?: string };
</script>

<script lang="ts">
	const { key, ...props }: Props = $props();

	// Crown of Cinders theme: dark plum panels with an amber edge, drawn in code.
	const THEME = {
		panel: 0x1b0d1c,
		light: 0xffb020,
		disabled: 0x4a3f4a,
		primary: 0xff5a3c,
		edge: 0xffb020,
	};
	const backgroundColor = $derived.by(() => {
		if (props.backgroundColor === 0xaaaaaa) return THEME.disabled;
		if (props.backgroundColor === 0xffffff) return THEME.light;
		if (key === 'bet') return THEME.primary;
		return THEME.panel;
	});
</script>

<Rectangle
	borderRadius={50}
	{...props}
	{backgroundColor}
	backgroundAlpha={props.backgroundAlpha ?? 0.92}
	borderColor={props.borderColor ?? THEME.edge}
	borderWidth={props.borderWidth ?? 3}
	borderAlpha={props.borderWidth ? 1 : 0.7}
/>
