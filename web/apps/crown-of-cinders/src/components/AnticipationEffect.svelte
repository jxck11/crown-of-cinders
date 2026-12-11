<script lang="ts">
	import { onMount } from 'svelte';
	import * as PIXI from 'pixi.js';

	import { getContextParent } from 'pixi-svelte';

	import { getContext } from '../game/context';
	import { BOARD_SIZES, SYMBOL_SIZE } from '../game/constants';
	import { getSymbolX } from '../game/utils';

	// Highlight for a reel that is still spinning with a bonus in reach.
	// back: a lit frame, pulsing heat, chevrons running up the reel and flames at its foot (under the symbols)
	// front: a dark veil over the other reels so the lit one stands out
	type Props = { layer: 'back' | 'front' };

	const props: Props = $props();
	const context = getContext();
	const parentContext = getContextParent();

	const texture = (key: string) => context.stateApp.loadedAssets[key] as PIXI.Texture;
	const root = new PIXI.Container();
	const reels = context.stateGame.board.map((_, reelIndex) => {
		const group = new PIXI.Container();
		group.x = getSymbolX(reelIndex);
		group.alpha = 0;
		group.visible = false;
		root.addChild(group);

		if (props.layer === 'front') {
			const veil = new PIXI.Graphics()
				.rect(-SYMBOL_SIZE / 2, 0, SYMBOL_SIZE, BOARD_SIZES.height)
				.fill(0x05020a);
			group.addChild(veil);
			return { group, heat: null, chevrons: [], flames: [] };
		}

		const sprite = (key: string, width: number, height: number, add = false) => {
			const item = new PIXI.Sprite(texture(key));
			item.anchor.set(0.5);
			item.width = width;
			item.height = height;
			if (add) item.blendMode = 'add';
			return item;
		};

		const frame = sprite('antic_frame.png', 120, 520);
		frame.y = BOARD_SIZES.height / 2;
		const heat = sprite('antic_heat.png', 120, 520, true);
		heat.y = BOARD_SIZES.height / 2;

		const lane = new PIXI.Container();
		const mask = new PIXI.Graphics()
			.rect(-SYMBOL_SIZE / 2, 0, SYMBOL_SIZE, BOARD_SIZES.height)
			.fill(0xffffff);
		lane.addChild(mask);
		lane.mask = mask;
		const chevrons = Array.from({ length: 6 }, () => {
			const chevron = sprite('antic_chevron.png', 100, 100, true);
			lane.addChild(chevron);
			return chevron;
		});
		const flames = [-30, 0, 30].map((x, index) => {
			const flame = sprite('flame_0.png', 75, 112, true);
			flame.anchor.set(0.5, 1);
			flame.position.set(x, BOARD_SIZES.height + 6);
			flame.alpha = 0.6;
			lane.addChild(flame);
			return { flame, phase: index * 3 };
		});

		group.addChild(frame, heat, lane);
		return { group, heat, chevrons, flames };
	});

	parentContext.addToParent(root);

	onMount(() => {
		let time = 0;
		const tick = (ticker: PIXI.Ticker) => {
			const delta = Math.min(ticker.deltaMS, 50) / 1000;
			time += delta;
			const board = context.stateGame.board;
			const levels = reels.map(({ group }, reelIndex) => {
				const lit = board[reelIndex]?.reelState.anticipating ? 1 : 0;
				return { group, lit };
			});
			const anyLit = levels.some(({ lit }) => lit);
			reels.forEach((reel, reelIndex) => {
				const lit = levels[reelIndex].lit;
				// front veils cover the reels that are not lit, back effects show on the lit reel
				const target = props.layer === 'front' ? (anyLit && !lit ? 0.38 : 0) : lit;
				const step = delta / 0.15;
				const alpha = reel.group.alpha;
				reel.group.alpha =
					alpha < target ? Math.min(target, alpha + step) : Math.max(target, alpha - step);
				reel.group.visible = reel.group.alpha > 0.001;
				if (!reel.group.visible || props.layer === 'front') return;

				if (reel.heat) reel.heat.alpha = 0.7 + 0.2 * Math.sin((time / 0.6) * Math.PI * 2);
				const travel = ((time / 0.5) * SYMBOL_SIZE) % SYMBOL_SIZE;
				reel.chevrons.forEach((chevron, index) => {
					const y = BOARD_SIZES.height + SYMBOL_SIZE / 2 - index * SYMBOL_SIZE - travel;
					chevron.y = y;
					chevron.alpha = 0.2 + 0.4 * Math.max(0, Math.min(1, y / BOARD_SIZES.height));
				});
				reel.flames.forEach(({ flame, phase }) => {
					flame.texture = texture(`flame_${Math.floor(time * 14 + phase) % 8}.png`);
				});
			});
		};
		PIXI.Ticker.shared.add(tick);
		return () => {
			PIXI.Ticker.shared.remove(tick);
		};
	});
</script>
