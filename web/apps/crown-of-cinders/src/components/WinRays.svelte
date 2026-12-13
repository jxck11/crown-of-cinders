<script lang="ts">
	import { onMount } from 'svelte';
	import * as PIXI from 'pixi.js';

	import { getContextParent } from 'pixi-svelte';

	import { getContext } from '../game/context';

	// Light behind the big win banner: two fans of rays turning against each other and a breathing glow.
	// `pulse` changes each time the banner climbs a tier, which throws out a ring of light.
	type Props = { size: number; pulse: number };

	const props: Props = $props();
	const context = getContext();
	const parentContext = getContextParent();
	const texture = (key: string) => context.stateApp.loadedAssets[key] as PIXI.Texture;

	const root = new PIXI.Container();
	const sprite = (key: string) => {
		const item = new PIXI.Sprite(texture(key));
		item.anchor.set(0.5);
		item.blendMode = 'add';
		root.addChild(item);
		return item;
	};
	const glow = sprite('glow.png');
	const raysA = sprite('rays.png');
	const raysB = sprite('rays.png');
	const ring = sprite('shock.png');
	const flare = sprite('flare.png');
	raysB.rotation = 1;

	parentContext.addToParent(root);

	onMount(() => {
		let time = 0;
		let ringTime = 10;
		let lastPulse = props.pulse;
		const tick = (ticker: PIXI.Ticker) => {
			const delta = Math.min(ticker.deltaMS, 50) / 1000;
			time += delta;
			if (props.pulse !== lastPulse) {
				lastPulse = props.pulse;
				ringTime = 0;
			}
			ringTime += delta;
			const size = props.size;
			const breathe = 1 + 0.05 * Math.sin(time * 2.4);
			const intro = Math.min(1, time / 0.35);
			const kick = Math.max(0, 1 - ringTime / 0.5);
			raysA.rotation += delta * 0.22;
			raysB.rotation -= delta * 0.15;
			raysA.width = raysA.height = size * 1.75 * breathe * intro * (1 + kick * 0.12);
			raysB.width = raysB.height = size * 1.35 * (2 - breathe) * intro;
			raysA.alpha = 0.6;
			raysB.alpha = 0.45;
			glow.width = size * 1.5 * breathe;
			glow.height = size * 0.9 * breathe;
			glow.alpha = 0.5 + kick * 0.35;
			const ringAt = Math.min(1, ringTime / 0.7);
			ring.visible = ringAt < 1;
			ring.width = ring.height = size * (0.3 + 1.9 * (1 - (1 - ringAt) ** 3));
			ring.alpha = (1 - ringAt) * 0.9;
			flare.visible = kick > 0;
			flare.width = flare.height = size * (0.6 + 1.2 * (1 - kick));
			flare.alpha = kick;
		};
		PIXI.Ticker.shared.add(tick);
		return () => {
			PIXI.Ticker.shared.remove(tick);
		};
	});
</script>
