<script lang="ts">
	import { onMount } from 'svelte';
	import * as PIXI from 'pixi.js';

	import { getContextParent } from 'pixi-svelte';

	import { getContext } from '../../game/context';
	import { SYMBOL_SIZE, BOARD_DIMENSIONS } from '../../game/constants';
	import { getSymbolX, getSymbolY } from '../../game/utils';
	import { INKS, PAL, clamp, lerp, mixColor, outBack } from './kit';

	// Lit cells. layer "under" (below the symbols): the ring of the dish burns and a live coal lies in
	// it, seen whenever the dish is empty. layer "over": the multiplier, a fat tag at the foot of the
	// cell that jumps when it grows. The hotter the cell, the paler its fire: orange, yellow, white.
	type Props = { layer: 'under' | 'over' };
	const props: Props = $props();
	const context = getContext();
	const texture = (key: string) => context.stateApp.loadedAssets[key] as PIXI.Texture;

	const root = new PIXI.Container();
	const heat = (value: number) => clamp(Math.log2(Math.max(2, value)) / 7); // x2 = 0.14 ... x128 = 1

	type Cell = {
		value: number; // what is shown
		level: number; // 0 unlit to 1 fully lit
		pop: number; // seconds since the value last changed
		group: PIXI.Container;
		ring?: PIXI.Sprite;
		glow?: PIXI.Sprite;
		coal?: PIXI.Sprite;
		back?: PIXI.Text;
		front?: PIXI.Text;
		ink?: string;
	};

	const tagStyle = (size: number, ink: keyof typeof INKS) => ({
		back: { fontFamily: 'Titan One', fontSize: size, fill: PAL.deep, stroke: { color: PAL.deep, width: size * 0.36, join: 'round' as const }, padding: size * 0.4 },
		front: { fontFamily: 'Titan One', fontSize: size, fill: INKS[ink].fill, stroke: { color: INKS[ink].edge, width: size * 0.14, join: 'round' as const }, padding: size * 0.4 },
	});

	const cells: Cell[][] = Array.from({ length: BOARD_DIMENSIONS.x }, (_, reel) =>
		Array.from({ length: BOARD_DIMENSIONS.y }, (_, row) => {
			const group = new PIXI.Container();
			group.position.set(getSymbolX(reel), getSymbolY(row));
			group.visible = false;
			root.addChild(group);
			return { value: 0, level: 0, pop: 9, group };
		}),
	);

	const dress = (cell: Cell) => {
		if (props.layer === 'under') {
			if (cell.ring) return;
			cell.glow = new PIXI.Sprite(texture('g_glow.png'));
			cell.ring = new PIXI.Sprite(texture('g_dish_lit.png'));
			cell.coal = new PIXI.Sprite(texture('g_coal.png'));
			[cell.glow, cell.ring, cell.coal].forEach((item) => item.anchor.set(0.5));
			cell.glow.blendMode = 'add';
			cell.group.addChild(cell.glow, cell.ring, cell.coal);
			return;
		}
		const ink = cell.value >= 50 ? 'cream' : cell.value >= 10 ? 'gold' : 'fire';
		const size = cell.value >= 100 ? 25 : 30;
		const key = `${ink}${size}`;
		if (!cell.front) {
			const style = tagStyle(size, ink);
			cell.back = new PIXI.Text({ text: '', style: style.back });
			cell.front = new PIXI.Text({ text: '', style: style.front });
			[cell.back, cell.front].forEach((item) => item.anchor.set(0.5));
			cell.back.y = 2.5;
			cell.group.addChild(cell.back, cell.front);
		} else if (cell.ink !== key) {
			const style = tagStyle(size, ink);
			cell.back!.style = style.back;
			cell.front.style = style.front;
		}
		cell.ink = key;
		cell.back!.text = cell.front.text = `x${cell.value}`;
	};

	getContextParent().addToParent(root);

	onMount(() => {
		let time = 0;
		const tick = (ticker: PIXI.Ticker) => {
			const seconds = Math.min(ticker.deltaMS, 50) / 1000;
			time += seconds;
			cells.forEach((reel, reelIndex) =>
				reel.forEach((cell, rowIndex) => {
					const value = context.stateGame.embers[reelIndex]?.[rowIndex] ?? 0;
					if (value > 0 && value !== cell.value) {
						// lighting up or growing throws sparks (once: both layers share the cell)
						if (props.layer === 'over') {
							context.eventEmitter.broadcast({ type: 'fxEmber', x: cell.group.x, y: cell.group.y, value });
						}
						cell.value = value;
						cell.pop = 0;
						dress(cell);
					}
					const lit = value > 0;
					cell.level = clamp(cell.level + (lit ? seconds / 0.16 : -seconds / 0.4));
					cell.pop += seconds;
					if (!lit && cell.level <= 0) cell.value = 0;
					cell.group.visible = cell.level > 0 && cell.value > 0;
					if (!cell.group.visible) return;

					const hot = heat(cell.value);
					const punch = cell.pop < 0.42 ? 1 - cell.pop / 0.42 : 0; // 1 at the moment of change, 0 after
					const phase = reelIndex * 1.3 + rowIndex * 0.9;
					if (props.layer === 'under' && cell.ring && cell.glow && cell.coal) {
						const breath = 0.5 + 0.5 * Math.sin(time * (2.2 + hot * 2) + phase);
						cell.ring.texture = texture(hot > 0.45 ? 'g_dish_hot.png' : 'g_dish_lit.png');
						cell.ring.alpha = cell.level * (0.8 + 0.2 * breath);
						cell.ring.width = cell.ring.height = SYMBOL_SIZE * 1.28 * (1 + 0.22 * punch * punch);
						cell.ring.tint = mixColor(0xffffff, PAL.lava3, punch);
						cell.glow.tint = mixColor(PAL.lava1, PAL.lava3, hot);
						cell.glow.alpha = cell.level * (0.3 + 0.3 * hot + 0.14 * breath + 0.4 * punch);
						cell.glow.width = cell.glow.height = SYMBOL_SIZE * (1.35 + 0.3 * hot + 0.3 * punch);
						cell.coal.alpha = cell.level;
						cell.coal.width = cell.coal.height = SYMBOL_SIZE * 0.5 * (0.9 + 0.1 * breath) * (cell.pop < 0.3 ? outBack(cell.pop / 0.3) : 1);
						cell.coal.rotation = phase;
					} else if (cell.front && cell.back) {
						// the tag lands a beat after the ring lights, overshoots, and settles
						const t = clamp((cell.pop - 0.05) / 0.36);
						const jump = t < 1 ? lerp(1.7, 1, outBack(t, 3)) : 1;
						cell.group.alpha = cell.level * clamp(cell.pop / 0.08);
						const scale = jump * (1 + 0.03 * Math.sin(time * 3 + phase));
						[cell.back, cell.front].forEach((item) => {
							item.scale.set(scale);
							item.x = SYMBOL_SIZE * 0.24;
						});
						cell.front.y = SYMBOL_SIZE * 0.33 - 6 * Math.sin(t * Math.PI) * (t < 1 ? 1 : 0);
						cell.back.y = cell.front.y + 2.5;
						cell.front.rotation = cell.back.rotation = -0.06 + 0.2 * punch * Math.sin(cell.pop * 40);
					}
				}),
			);
		};
		PIXI.Ticker.shared.add(tick);
		return () => {
			PIXI.Ticker.shared.remove(tick);
		};
	});
</script>
