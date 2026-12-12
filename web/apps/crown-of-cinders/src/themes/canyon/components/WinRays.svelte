<script lang="ts">
	import { onMount } from 'svelte';
	import * as PIXI from 'pixi.js';

	import { getContextParent } from 'pixi-svelte';

	import { getContext } from '../../../game/context';

	// Coyote Canyon's light behind the big win sign and the free spins panel: a sunburst that jumps
	// round one notch on every beat and swells with it, like a fairground sign, with a ring of stars
	// running round it. `pulse` changes when the banner climbs a tier: two rings go out, one after
	// the other.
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
	const rays = sprite('rays.png');
	const rings = [sprite('shock.png'), sprite('shock.png')];
	const STARS = 10;
	const stars = Array.from({ length: STARS }, () => sprite('flare.png'));

	parentContext.addToParent(root);

	onMount(() => {
		const BEAT = 0.46;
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
			const intro = Math.min(1, time / 0.3);
			const beats = time / BEAT;
			const part = beats % 1;
			// the notch: a quick turn in the first fifth of the beat, then held
			const step = Math.min(1, part / 0.2);
			const eased = 1 - (1 - step) ** 3;
			rays.rotation = ((Math.floor(beats) + eased) * Math.PI) / 8;
			const swell = 1 + 0.09 * (1 - Math.min(1, part / 0.5)) ** 2;
			rays.width = rays.height = size * 1.7 * swell * intro;
			rays.alpha = 0.62;
			glow.width = size * 1.5 * swell;
			glow.height = size * 0.9 * swell;
			glow.alpha = 0.45 + 0.2 * (swell - 1) * 10;
			rings.forEach((ring, index) => {
				const at = Math.min(1, Math.max(0, (ringTime - index * 0.16) / 0.65));
				ring.visible = at > 0 && at < 1;
				ring.width = ring.height = size * (0.35 + 1.8 * (1 - (1 - at) ** 3));
				ring.alpha = (1 - at) * 0.85;
			});
			stars.forEach((star, index) => {
				// one star after another lights as the run goes round
				const angle = (index / STARS) * Math.PI * 2 - Math.PI / 2;
				const lit = 1 - Math.min(1, ((((beats * 2.5 - index) % STARS) + STARS) % STARS) / 3.5);
				star.position.set(Math.cos(angle) * size * 0.62, Math.sin(angle) * size * 0.36);
				star.width = star.height = size * (0.07 + 0.12 * lit) * intro;
				star.alpha = 0.25 + 0.75 * lit;
				star.rotation = time * 1.5;
			});
		};
		PIXI.Ticker.shared.add(tick);
		return () => {
			PIXI.Ticker.shared.remove(tick);
		};
	});
</script>
