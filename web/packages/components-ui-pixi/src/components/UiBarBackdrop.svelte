<script lang="ts">
	import { Graphics } from 'pixi-svelte';

	type Props = { y: number; height: number; strength?: number };
	const { y, height, strength = 0.82 }: Props = $props();
</script>

<!-- soft dark fade behind the controls; wide enough to cover any canvas ratio -->
<Graphics
	draw={(g) => {
		const fade = Math.min(height * 0.5, 140);
		const steps = 14;
		for (let i = 0; i < steps; i++) {
			g.rect(-4000, y + (fade / steps) * i, 10000, fade / steps + 1).fill({
				color: 0x0a0408,
				alpha: strength * Math.pow((i + 1) / steps, 1.6),
			});
		}
		g.rect(-4000, y + fade, 10000, height - fade + 400).fill({ color: 0x0a0408, alpha: strength });
	}}
/>
